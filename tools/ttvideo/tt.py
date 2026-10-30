#!/usr/bin/env python3
"""Schnitt-Pipeline: aus Skript, Rohclips und Voiceover wird ein fertiges 9:16-TikTok-Video.

Jedes Video liegt in content/<ID>/:
  video.json      Skript als Spezifikation (Abschnitte mit Bild, Voiceover, Text)
  rohmaterial/    deine Clips (in Drehreihenfolge oder als 01.mp4, 02.mov …) + voiceover.m4a
  audio/          Voiceover in Abschnitte geteilt (vo_01.wav …), erzeugt von „stimme"
  export/         fertiges Video, Vorschau, Cover, Untertitel (SRT), Posting-Paket

Befehle:
  importieren DATEI             Skripte aus 03_10-Video-Skripte.md nach content/<ID>/video.json
  status                        Stand aller Videos (Stimme, Clips, Export)
  pruefen ID…                   Regeln prüfen (Länge, Overlays, Werbung, Platzhalter, Sicherheit)
  drehliste ID… [--ausgabe D]   Drehliste mit Clip-Längen und Sprechertext
  vorschau ID…                  Animatic mit Platzhaltern: zeigt, was wie lange gedreht wird
  stimme ID (--aufnahme D | --tts)
                                eigene Aufnahme in Abschnitte teilen oder KI-Stimme erzeugen
  render ID… [--klein] [--luecken-erlauben]
                                fertiges Video + Cover + Untertitel + Posting-Paket
  karussell ID                  Foto-Karussell für den Shop aus content/<ID>/karussell.json

Voraussetzungen: Python 3.10+, ffmpeg/ffprobe mit libass, Pillow.
KI-Stimme (optional): pip install piper-tts
  python3 -m piper.download_voices --download-dir tools/ttvideo/stimmen de_DE-thorsten-high
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import wave
from dataclasses import dataclass
from pathlib import Path

HIER = Path(__file__).resolve().parent
REPO = HIER.parents[1]
CONTENT = REPO / "content"
FONTS = HIER / "fonts"
STIMMEN = HIER / "stimmen"

W, H, FPS = 1080, 1920, 30
WORTE_PRO_SEK = 2.5            # ruhiges Sprechtempo, ca. 150 Wörter pro Minute
PAUSE_NACH_ABSCHNITT = 0.25    # Luft zwischen zwei Abschnitten
ENDE_HALTEN = 0.8              # Nachher-Bild am Schluss stehen lassen
MIN_DAUER_CRP = 65.0           # CRP verlangt mehr als 60 Sek., wir planen mit Puffer
MAX_DAUER_SHOP = 60.0
MAX_WOERTER_OVERLAY = 8
VIDEO_ENDUNGEN = {".mp4", ".mov", ".m4v", ".mkv"}
AUDIO_ENDUNGEN = {".m4a", ".mp3", ".wav", ".aac", ".ogg", ".flac", ".caf", ".opus"}
GELB_BOX = "&H0000D4FF"        # #FFD400 im ASS-Format &HAABBGGRR
GELB_TEXT = "&H00D4FF&"
WEISS_TEXT = "&HFFFFFF&"
STIMME_STANDARD = "de_DE-thorsten-high"
MOTOR_NAMEN = {"CRP": "Creator Rewards (CRP)", "SHOP": "TikTok Shop", "REICHWEITE": "Reichweite (ohne Produktlink)"}


# ---------------------------------------------------------------- Hilfsfunktionen

def fehler(msg: str):
    sys.exit(f"FEHLER: {msg}")


def run(cmd: list[str], cwd: Path | None = None) -> subprocess.CompletedProcess:
    res = subprocess.run(cmd, capture_output=True, text=True, cwd=cwd)
    if res.returncode != 0:
        rest = "\n".join(res.stderr.strip().splitlines()[-12:])
        fehler(f"{cmd[0]} fehlgeschlagen:\n{rest}")
    return res


def ffmpeg(*args: str, cwd: Path | None = None) -> None:
    run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *args], cwd=cwd)


def probe(pfad: Path) -> dict:
    res = run(["ffprobe", "-v", "error", "-print_format", "json",
               "-show_format", "-show_streams", str(pfad)])
    return json.loads(res.stdout)


def dauer(pfad: Path) -> float:
    return float(probe(pfad)["format"]["duration"])


def hat_audio(pfad: Path) -> bool:
    return any(s.get("codec_type") == "audio" for s in probe(pfad)["streams"])


def ist_quer(pfad: Path) -> bool:
    v = next((s for s in probe(pfad)["streams"] if s.get("codec_type") == "video"), None)
    if not v:
        return False
    breite, hoehe = v.get("width", 0), v.get("height", 0)
    drehung = 0
    for sd in v.get("side_data_list") or []:
        if "rotation" in sd:
            drehung = int(sd["rotation"])
    drehung = int(v.get("tags", {}).get("rotate", drehung))
    if abs(drehung) % 180 == 90:
        breite, hoehe = hoehe, breite
    return breite > hoehe


def aufnahmezeit(pfad: Path) -> str:
    tags = probe(pfad).get("format", {}).get("tags", {})
    for key in ("com.apple.quicktime.creationdate", "creation_time"):
        if key in tags:
            return tags[key]
    return ""


def normiere_id(roh: str) -> str:
    m = re.fullmatch(r"([A-Za-z]+)0*(\d+)([a-z]?)", roh.strip())
    return f"{m.group(1).upper()}{int(m.group(2)):02d}{m.group(3)}" if m else roh


def video_ordner(roh: str) -> Path:
    pfad = Path(roh)
    if pfad.is_dir() and (pfad / "video.json").exists():
        return pfad
    ordner = CONTENT / normiere_id(roh)
    if not (ordner / "video.json").exists():
        fehler(f"{ordner / 'video.json'} nicht gefunden")
    return ordner


def kurz(pfad: Path) -> Path:
    """Pfad für Ausgaben: relativ zum Repo, falls möglich."""
    return pfad.relative_to(REPO) if pfad.is_relative_to(REPO) else pfad


def lade(ordner: Path) -> dict:
    return json.loads((ordner / "video.json").read_text(encoding="utf-8"))


# ---------------------------------------------------------------- Text

EMOJI_ERSATZ = {"✅": "✓", "✔️": "✓", "❌": "✗", "⚠️": "⚠", "👇": "↓"}


def overlay_text(text: str) -> str:
    """Bildschirmtext ohne Emojis (die Schrift hat keine), Pfeile und Haken bleiben."""
    for alt, neu in EMOJI_ERSATZ.items():
        text = text.replace(alt, neu)
    text = "".join(ch for ch in text if ord(ch) < 0x1F000 and ch not in "️‍⏱✨")
    return re.sub(r"\s{2,}", " ", text).strip()


def ass_escape(text: str) -> str:
    return text.replace("\\", "/").replace("{", "(").replace("}", ")")


def wortliste(text: str) -> list[tuple[str, bool]]:
    """Wörter für Untertitel und ob danach eine Sprechpause zu erwarten ist."""
    woerter: list[list] = []
    for tok in text.replace("…", "… ").split():
        if tok in {"–", "—", "-"}:
            if woerter:
                woerter[-1][1] = True
            continue
        sauber = tok.strip("„“”\"'»«")
        if not sauber:
            continue
        woerter.append([sauber, sauber[-1] in ",.;:!?…"])
    return [(w, p) for w, p in woerter]


def anzeige(wort: str) -> str:
    return re.sub(r"[,.;:…]+$", "", wort)


def geschaetzte_sprechdauer(text: str) -> float:
    woerter = wortliste(text)
    return len(woerter) / WORTE_PRO_SEK + 0.15 * sum(1 for _, p in woerter if p)


def platzhalter(text: str) -> list[str]:
    return re.findall(r"\[[^\]]+\]", text)


# ---------------------------------------------------------------- Audio-Analyse

def stille_bereiche(wav: Path, schwelle_db: float, min_dauer: float) -> list[tuple[float, float]]:
    res = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(wav), "-af",
                          f"silencedetect=noise={schwelle_db:.1f}dB:d={min_dauer}", "-f", "null", "-"],
                         capture_output=True, text=True)
    starts = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", res.stderr)]
    enden = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", res.stderr)]
    if len(enden) < len(starts):
        enden.append(dauer(wav))
    return [(max(0.0, s), e) for s, e in zip(starts, enden)]


def mittlere_lautheit(wav: Path) -> float:
    res = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(wav), "-af", "volumedetect",
                          "-f", "null", "-"], capture_output=True, text=True)
    m = re.search(r"mean_volume: (-?[\d.]+) dB", res.stderr)
    return float(m.group(1)) if m else -25.0


def zuordnen(grenzen: list[tuple[int, float]], stillen: list[tuple[float, float]],
             toleranz: float) -> list[tuple[int, tuple[float, float]]]:
    """Ordnet erwartete Satzpausen echten Pausen in der Aufnahme zu (monoton, per DP)."""
    n, m = len(grenzen), len(stillen)
    if not n or not m:
        return []
    dp = [[0.0] * (m + 1) for _ in range(n + 1)]
    wahl = [[""] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            best, wie = dp[i - 1][j], "g"
            if dp[i][j - 1] > best:
                best, wie = dp[i][j - 1], "s"
            s0, s1 = stillen[j - 1]
            abstand = abs(grenzen[i - 1][1] - (s0 + s1) / 2)
            if abstand <= toleranz:
                wert = dp[i - 1][j - 1] + 1.0 + min(s1 - s0, 1.0) - abstand / toleranz
                if wert > best:
                    best, wie = wert, "m"
            dp[i][j], wahl[i][j] = best, wie
    paare, i, j = [], n, m
    while i > 0 and j > 0:
        if wahl[i][j] == "m":
            paare.append((grenzen[i - 1][0], stillen[j - 1]))
            i, j = i - 1, j - 1
        elif wahl[i][j] == "g":
            i -= 1
        else:
            j -= 1
    return list(reversed(paare))


def woerter_timen(text: str, wav: Path | None, sprechdauer: float) -> list[dict]:
    """Start/Ende je Wort, relativ zum Abschnitt.

    Ohne Aufnahme: gleichmäßig nach Wortlänge verteilt. Mit Aufnahme: Satzzeichen werden
    an echte Sprechpausen gekoppelt, dazwischen wird nach Wortlänge verteilt."""
    woerter = wortliste(text)
    if not woerter:
        return []
    start, ende = 0.0, max(0.3, sprechdauer)
    stillen: list[tuple[float, float]] = []
    if wav is not None:
        laenge = dauer(wav)
        alle = stille_bereiche(wav, max(-55.0, mittlere_lautheit(wav) - 16.0), 0.12)
        if alle and alle[0][0] <= 0.05:
            start = min(alle[0][1], laenge - 0.3)
            alle = alle[1:]
        ende = laenge
        if alle and alle[-1][1] >= laenge - 0.05:
            ende = max(start + 0.3, alle[-1][0])
            alle = alle[:-1]
        stillen = [s for s in alle if start < s[0] < s[1] < ende]
    gewicht = [len(w) + 1.5 for w, _ in woerter]
    gesamt = sum(gewicht)
    grenzen, kum = [], 0.0
    for i, (_, pause) in enumerate(woerter[:-1]):
        kum += gewicht[i]
        if pause:
            grenzen.append((i, start + (ende - start) * kum / gesamt))
    anker = zuordnen(grenzen, stillen, toleranz=max(0.8, 0.2 * (ende - start)))
    spannen, w0, t0 = [], 0, start
    for idx, (s0, s1) in anker:
        spannen.append((w0, idx, t0, s0))
        w0, t0 = idx + 1, s1
    spannen.append((w0, len(woerter) - 1, t0, ende))
    ergebnis = []
    for von, bis, t_a, t_b in spannen:
        summe = sum(gewicht[von:bis + 1]) or 1.0
        t = t_a
        for idx in range(von, bis + 1):
            d = (t_b - t_a) * gewicht[idx] / summe
            ergebnis.append({"w": woerter[idx][0], "pause": woerter[idx][1], "s": t, "e": t + d})
            t += d
    return ergebnis


def in_bloecke(woerter: list[dict], max_woerter: int = 3, max_zeichen: int = 20) -> list[list[dict]]:
    bloecke, akt = [], []
    for w in woerter:
        akt.append(w)
        if w["pause"] or len(akt) >= max_woerter or sum(len(x["w"]) + 1 for x in akt) >= max_zeichen:
            bloecke.append(akt)
            akt = []
    if akt:
        bloecke.append(akt)
    return bloecke


# ---------------------------------------------------------------- Zeitplan

@dataclass
class Abschnitt:
    nr: int
    seg: dict
    vo: Path | None
    sprechdauer: float
    dauer: float
    start: float = 0.0


def stimme_vorhanden(spec: dict, ordner: Path) -> bool:
    return all((ordner / "audio" / f"vo_{s['nr']:02d}.wav").exists() for s in spec["segmente"])


def zeitplan(spec: dict, ordner: Path, mit_stimme: bool) -> list[Abschnitt]:
    plan = []
    for seg in spec["segmente"]:
        vo = ordner / "audio" / f"vo_{seg['nr']:02d}.wav"
        if mit_stimme:
            sprech, datei = dauer(vo), vo
        else:
            sprech, datei = geschaetzte_sprechdauer(seg.get("voiceover", "")), None
        d = max(1.0, sprech + PAUSE_NACH_ABSCHNITT, float(seg.get("min_dauer") or 0))
        plan.append(Abschnitt(seg["nr"], seg, datei, sprech, d))
    plan[-1].dauer += ENDE_HALTEN
    fehlt = float(spec.get("min_dauer") or 0) - sum(a.dauer for a in plan)
    if fehlt > 0:
        plan[-1].dauer += fehlt + 0.2
    t = 0.0
    for a in plan:
        a.dauer = round(a.dauer * FPS) / FPS     # auf ganze Frames, damit Bild und Ton synchron bleiben
        a.start = t
        t += a.dauer
    return plan


# ---------------------------------------------------------------- Clips

def clips_zuordnen(spec: dict, ordner: Path) -> dict[int, list[Path]]:
    """Clips je Abschnitt: explizit (segment.clip), per Nummer im Dateinamen oder nach Aufnahmezeit."""
    def videos(roh: Path) -> list[Path]:
        return sorted(p for p in roh.iterdir() if p.is_file() and p.suffix.lower() in VIDEO_ENDUNGEN) \
            if roh.is_dir() else []
    roh = ordner / "rohmaterial"
    dateien = videos(roh)
    if not dateien and spec.get("rohmaterial_von"):   # Variante (z. B. T01-AT) nutzt die Clips des Originals
        roh = CONTENT / spec["rohmaterial_von"] / "rohmaterial"
        dateien = videos(roh)
    zuordnung: dict[int, list[Path]] = {s["nr"]: [] for s in spec["segmente"]}
    benutzt: set[Path] = set()
    for seg in spec["segmente"]:
        clip = seg.get("clip")
        for name in ([clip] if isinstance(clip, str) else clip or []):
            pfad = roh / name
            if not pfad.exists():
                fehler(f"Abschnitt {seg['nr']}: Clip {pfad} fehlt")
            zuordnung[seg["nr"]].append(pfad)
            benutzt.add(pfad)
    nummeriert: dict[int, list[Path]] = {}
    for pfad in dateien:
        m = re.match(r"(\d{1,2})(?!\d)", pfad.stem)
        if m:
            nummeriert.setdefault(int(m.group(1)), []).append(pfad)
    if nummeriert:
        for nr, pfade in nummeriert.items():
            if nr in zuordnung and not zuordnung[nr]:
                zuordnung[nr] = sorted(pfade)
        return zuordnung
    rest = sorted((p for p in dateien if p not in benutzt), key=lambda p: (aufnahmezeit(p), p.name))
    offen = [nr for nr, pfade in zuordnung.items() if not pfade]
    if rest and len(rest) != len(offen):
        print(f"WARNUNG: {len(rest)} Clips für {len(offen)} Abschnitte – Zuordnung nach Aufnahmezeit, "
              f"überzählige Clips werden ignoriert.")
    for nr, pfad in zip(offen, rest):
        zuordnung[nr] = [pfad]
    return zuordnung


def skalieren(label_in: str, label_out: str, quer: bool) -> str:
    deckend = f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},setsar=1"
    if not quer:
        return f"[{label_in}]{deckend}[{label_out}]"
    # Querformat: unscharfer Hintergrund, Clip vollständig darüber
    return (f"[{label_in}]split=2[{label_out}a][{label_out}b];"
            f"[{label_out}a]{deckend},gblur=sigma=40,eq=brightness=-0.08[{label_out}bg];"
            f"[{label_out}b]scale={W}:{H}:force_original_aspect_ratio=decrease:flags=lanczos[{label_out}fg];"
            f"[{label_out}bg][{label_out}fg]overlay=(W-w)/2:(H-h)/2,setsar=1[{label_out}]")


def clip_versatz(a: Abschnitt, clips: list[Path]) -> tuple[float, float]:
    tempo = float(a.seg.get("tempo") or 1.0)
    laenge = sum(dauer(c) for c in clips) / tempo
    if a.seg.get("start") is not None:
        versatz = float(a.seg["start"]) / tempo
    elif a.seg.get("ausrichtung") == "ende":
        versatz = max(0.0, laenge - a.dauer)
    elif a.seg.get("ausrichtung") == "mitte":
        versatz = max(0.0, (laenge - a.dauer) / 2)
    else:
        versatz = 0.0
    return min(versatz, max(0.0, laenge - 0.1)), laenge


def segment_video(a: Abschnitt, clips: list[Path], ziel: Path, schnell: bool) -> None:
    qualitaet = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "23" if schnell else "16",
                 "-pix_fmt", "yuv420p", "-r", str(FPS), "-an"]
    if not clips:
        ffmpeg("-f", "lavfi", "-i", f"color=c=0x1E1E1E:s={W}x{H}:r={FPS}:d={a.dauer:.4f}", *qualitaet, str(ziel))
        return
    tempo = float(a.seg.get("tempo") or 1.0)
    versatz, _ = clip_versatz(a, clips)
    eingaben, teile = [], []
    for i, clip in enumerate(clips):
        eingaben += ["-i", str(clip)]
        teile.append(f"[{i}:v]setpts=(PTS-STARTPTS)/{tempo},fps={FPS}[r{i}]")
        teile.append(skalieren(f"r{i}", f"v{i}", ist_quer(clip)))
    if len(clips) > 1:
        teile.append("".join(f"[v{i}]" for i in range(len(clips))) + f"concat=n={len(clips)}:v=1:a=0[vc]")
    else:
        teile.append("[v0]null[vc]")
    kette = (f"[vc]trim=start={versatz:.4f}:duration={a.dauer:.4f},setpts=PTS-STARTPTS,"
             f"tpad=stop_mode=clone:stop_duration={a.dauer:.4f},trim=duration={a.dauer:.4f},setpts=PTS-STARTPTS")
    if a.seg.get("zoom"):
        frames = max(1, round(a.dauer * FPS))
        kette += (f",scale={2 * W}:{2 * H},zoompan=z='1+0.06*on/{frames}':x='iw/2-(iw/zoom/2)'"
                  f":y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS}")
    teile.append(kette + ",format=yuv420p[vout]")
    ffmpeg(*eingaben, "-filter_complex", ";".join(teile), "-map", "[vout]", *qualitaet, str(ziel))


def stille(d: float, ziel: Path) -> None:
    ffmpeg("-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono", "-t", f"{d:.4f}", "-c:a", "pcm_s16le", str(ziel))


def segment_originalton(a: Abschnitt, clips: list[Path], ziel: Path) -> bool:
    lautstaerke = float(a.seg.get("originalton", 0.3))
    tempo = float(a.seg.get("tempo") or 1.0)
    if not clips or lautstaerke <= 0 or abs(tempo - 1.0) > 1e-3 or not all(hat_audio(c) for c in clips):
        stille(a.dauer, ziel)
        return False
    versatz, _ = clip_versatz(a, clips)
    eingaben, teile = [], []
    for i, clip in enumerate(clips):
        eingaben += ["-i", str(clip)]
        teile.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=mono[a{i}]")
    if len(clips) > 1:
        teile.append("".join(f"[a{i}]" for i in range(len(clips))) + f"concat=n={len(clips)}:v=0:a=1[ac]")
    else:
        teile.append("[a0]anull[ac]")
    teile.append(f"[ac]atrim=start={versatz:.4f},asetpts=PTS-STARTPTS,apad,atrim=duration={a.dauer:.4f},"
                 f"volume={lautstaerke}[aout]")
    ffmpeg(*eingaben, "-filter_complex", ";".join(teile), "-map", "[aout]", "-c:a", "pcm_s16le", str(ziel))
    return True


def segment_stimme(a: Abschnitt, eigene: bool, ziel: Path) -> None:
    if a.vo is None:
        stille(a.dauer, ziel)
        return
    # Handyaufnahmen: Brummen weg, leicht entrauschen, gleichmäßiger machen
    klang = "highpass=f=80,afftdn=nf=-25,acompressor=threshold=0.1:ratio=3:attack=10:release=200," if eigene else ""
    ffmpeg("-i", str(a.vo), "-af", f"{klang}aresample=48000,aformat=channel_layouts=mono,apad,"
           f"atrim=duration={a.dauer:.4f}", "-c:a", "pcm_s16le", str(ziel))


# ---------------------------------------------------------------- Untertitel & Overlays (ASS)

def ass_zeit(t: float) -> str:
    cs = int(round(max(0.0, t) * 100))
    h, rest = divmod(cs, 360000)
    m, rest = divmod(rest, 6000)
    s, cs = divmod(rest, 100)
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def ass_kopf() -> str:
    stile = [
        # Name, Schrift, Größe, Primär, Sekundär, Rand/Box, Schatten/Box, Fett, Kursiv, U, S,
        # ScaleX, ScaleY, Abstand, Winkel, Randstil, Rand, Schatten, Ausrichtung, MarginL, MarginR, MarginV
        f"Hook,Inter ExtraBold,86,&H00111111,&H00111111,{GELB_BOX},{GELB_BOX},0,0,0,0,100,100,0,0,3,18,0,8,70,70,250,1",
        f"Overlay,Inter ExtraBold,70,&H00111111,&H00111111,{GELB_BOX},{GELB_BOX},0,0,0,0,100,100,0,0,3,16,0,8,80,80,260,1",
        "Untertitel,Inter ExtraBold,66,&H00FFFFFF,&H00FFFFFF,&H00000000,&H78000000,0,0,0,0,100,100,0,0,1,6,2,2,90,170,560,1",
        "PlatzhalterNr,Inter ExtraBold,110,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,5,90,90,0,1",
        "Platzhalter,Inter,44,&H00E6E6E6,&H00E6E6E6,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,8,110,110,0,1",
        "Info,Inter,34,&H00B4B4B4,&H00B4B4B4,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,40,40,40,1",
    ]
    return "\n".join([
        "[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 0",
        "ScaledBorderAndShadow: yes", "", "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, "
        "Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, "
        "MarginL, MarginR, MarginV, Encoding",
        *[f"Style: {s}" for s in stile], "", "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text", ""])


def dialog(ebene: int, start: float, ende: float, stil: str, text: str) -> str:
    return f"Dialogue: {ebene},{ass_zeit(start)},{ass_zeit(ende)},{stil},,0,0,0,,{text}"


def untertitel(plan: list[Abschnitt]) -> list[list[dict]]:
    """Untertitel-Blöcke mit absoluten Zeiten für das ganze Video."""
    alle = []
    for a in plan:
        for block in in_bloecke(woerter_timen(a.seg.get("voiceover", ""), a.vo, a.sprechdauer)):
            alle.append([{**w, "s": w["s"] + a.start, "e": w["e"] + a.start} for w in block])
    return alle


def ass_datei(spec: dict, plan: list[Abschnitt], bloecke: list[list[dict]], vorschau: bool) -> str:
    zeilen = [ass_kopf()]
    animation = r"{\fad(60,0)\fscx90\fscy90\t(0,140,\fscx104\fscy104)\t(140,230,\fscx100\fscy100)}"
    for a in plan:
        text = overlay_text(a.seg.get("text", ""))
        if text:
            zeilen.append(dialog(2, a.start, a.start + a.dauer, "Hook" if a.nr == 1 else "Overlay",
                                 animation + ass_escape(text)))
        if vorschau:
            ende = a.start + a.dauer
            zeilen.append(dialog(0, a.start, ende, "PlatzhalterNr", rf"{{\pos({W // 2},{H // 2 - 260})}}CLIP {a.nr:02d}"))
            zeilen.append(dialog(0, a.start, ende, "Platzhalter",
                                 rf"{{\pos({W // 2},{H // 2 - 170})}}{a.dauer:.1f} Sek. · {spec.get('ort', '')}".replace(".", ",", 1)))
            zeilen.append(dialog(0, a.start, ende, "Platzhalter",
                                 rf"{{\pos({W // 2},{H // 2 - 70})}}" + ass_escape(a.seg.get("bild", ""))))
    if vorschau:
        zeilen.append(dialog(0, 0, plan[-1].start + plan[-1].dauer, "Info",
                             ass_escape(f"{spec['id']} · VORSCHAU · {spec['titel']}")))
    for i, block in enumerate(bloecke):
        ende = block[-1]["e"]
        naechster = bloecke[i + 1][0]["s"] if i + 1 < len(bloecke) else None
        ende = naechster if naechster is not None and naechster - ende < 0.35 else ende + 0.15
        for k, wort in enumerate(block):
            bis = block[k + 1]["s"] if k + 1 < len(block) else ende
            teile = [rf"{{\c{GELB_TEXT}}}{ass_escape(anzeige(w['w']))}{{\c{WEISS_TEXT}}}" if j == k
                     else ass_escape(anzeige(w["w"])) for j, w in enumerate(block)]
            zeilen.append(dialog(1, wort["s"], bis, "Untertitel", " ".join(teile)))
    return "\n".join(zeilen) + "\n"


def srt_zeit(t: float) -> str:
    ms = int(round(max(0.0, t) * 1000))
    h, rest = divmod(ms, 3600000)
    m, rest = divmod(rest, 60000)
    s, ms = divmod(rest, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def srt_datei(bloecke: list[list[dict]]) -> str:
    teile = []
    for i, block in enumerate(bloecke, 1):
        text = " ".join(anzeige(w["w"]) for w in block)
        teile.append(f"{i}\n{srt_zeit(block[0]['s'])} --> {srt_zeit(block[-1]['e'] + 0.15)}\n{text}\n")
    return "\n".join(teile)


# ---------------------------------------------------------------- Cover & Posting-Paket

def umbrechen(zeichnen, text: str, schrift, max_breite: int) -> list[str]:
    zeilen, akt = [], ""
    for wort in text.split():
        probe_zeile = f"{akt} {wort}".strip()
        if zeichnen.textlength(probe_zeile, font=schrift) > max_breite and akt:
            zeilen.append(akt)
            akt = wort
        else:
            akt = probe_zeile
    return zeilen + ([akt] if akt else [])


def text_boxen(zeichnen, text: str, schrift, y: int) -> int:
    """Schwarzer Text auf gelben Boxen, zentriert. Gibt die y-Position unter dem Block zurück."""
    for zeile in umbrechen(zeichnen, text, schrift, 920):
        x0, y0, x1, y1 = zeichnen.textbbox((0, 0), zeile, font=schrift)
        x = (W - (x1 - x0)) // 2
        zeichnen.rounded_rectangle([x - 28, y - 18, x + (x1 - x0) + 28, y + (y1 - y0) + 30], radius=18,
                                   fill=(255, 212, 0))
        zeichnen.text((x - x0, y - y0), zeile, font=schrift, fill=(17, 17, 17))
        y += (y1 - y0) + 58
    return y


def cover_bild(video: Path, zeitpunkt: float, text: str, ziel: Path) -> None:
    from PIL import Image, ImageDraw, ImageFont
    frame = ziel.with_name(ziel.stem + "_frame.png")
    ffmpeg("-ss", f"{zeitpunkt:.2f}", "-i", str(video), "-frames:v", "1", str(frame))
    bild = Image.open(frame).convert("RGB")
    text_boxen(ImageDraw.Draw(bild), text, ImageFont.truetype(str(FONTS / "Inter-ExtraBold.otf"), 92), 300)
    bild.save(ziel, quality=92)
    frame.unlink()


def folie(foto: Path | None, text: str, unten: str, beschreibung: str, ziel: Path) -> None:
    """Eine Karussell-Folie (1080×1920): Foto formatfüllend, Text oben, Zusatz unten."""
    from PIL import Image, ImageDraw, ImageFont, ImageOps
    if foto is not None:
        bild = ImageOps.fit(ImageOps.exif_transpose(Image.open(foto)).convert("RGB"), (W, H), Image.LANCZOS)
    else:
        bild = Image.new("RGB", (W, H), (30, 30, 30))
    zeichnen = ImageDraw.Draw(bild)
    fett = str(FONTS / "Inter-ExtraBold.otf")
    if text:
        text_boxen(zeichnen, overlay_text(text), ImageFont.truetype(fett, 84), 260)
    if foto is None and beschreibung:
        schrift = ImageFont.truetype(str(FONTS / "Inter-Regular.otf"), 46)
        y = 880
        for zeile in umbrechen(zeichnen, f"FOTO: {beschreibung}", schrift, 900):
            zeichnen.text((W // 2, y), zeile, font=schrift, fill=(220, 220, 220), anchor="ma")
            y += 62
    if unten:
        schrift = ImageFont.truetype(fett, 56)
        y = 1380
        for zeile in umbrechen(zeichnen, overlay_text(unten), schrift, 880):
            zeichnen.text((W // 2 - 40, y), zeile, font=schrift, fill=(255, 255, 255), anchor="ma",
                          stroke_width=6, stroke_fill=(0, 0, 0))
            y += 72
    bild.save(ziel, quality=92)


def posting_paket(spec: dict, video: Path, laenge: float, stimme_quelle: str) -> str:
    shop = spec["motor"] == "SHOP"
    caption = spec.get("caption", "").strip()
    hashtags = " ".join(spec.get("hashtags", []))
    check = [
        f"Datei: `{video.name}` ({laenge:.1f} Sek., 1080×1920)".replace(".", ",", 1),
        "Cover: Nachher-Bild wählen (Vorlage: `" + video.stem.replace("_final", "") + "_cover.jpg`)",
        "Caption + Hashtags unten kopieren",
    ]
    if shop:
        check += ["**Produkt verlinken** (orangener Warenkorb) – Produkt: " + str(spec.get("produkt") or spec.get("link") or "laut Skript"),
                  "**Kommerzielle Inhalte offenlegen** einschalten",
                  "Caption beginnt mit „Werbung“"]
    elif spec["motor"] == "CRP":
        check += ["**Kein Produktlink** (CRP-Video)",
                  f"Länge über 60 Sek. bestätigt ({laenge:.0f} Sek.)"]
    else:
        check.append("**Kein Produktlink** (Reichweiten-Video)")
    if spec.get("konto"):
        check.insert(0, f"Konto: **{spec['konto']}**")
    if stimme_quelle == "tts":
        check.append("**KI-generierte Inhalte kennzeichnen** (KI-Stimme verwendet)")
    check += ["Ersten Kommentar selbst setzen und anpinnen (Vorschlag unten)",
              "Nach dem Posten 30 Min. aktiv bleiben und Kommentare beantworten"]
    frage = "Welches Produkt soll ich als Nächstes ehrlich testen?" if shop else \
        "Was soll ich als Nächstes putzen? Schreib es mir 👇"
    teile = [f"# Posting-Paket {spec['id']} – {spec['titel']}", "",
             f"**Motor:** {MOTOR_NAMEN.get(spec['motor'], spec['motor'])}"
             + (f" · **Geplant:** {spec['posten']}" if spec.get("posten") else ""), "",
             "## Checkliste", "", *[f"- [ ] {c}" for c in check], "",
             "## Caption", "", "```", f"{caption}\n\n{hashtags}".strip(), "```", "",
             "## Erster Kommentar (anpinnen)", "", "```", frage, "```", ""]
    if spec.get("hinweise"):
        teile += ["## Hinweise aus dem Skript", "", *[f"- {h}" for h in spec["hinweise"]], ""]
    return "\n".join(teile)


# ---------------------------------------------------------------- Video bauen

def baue_video(ordner: Path, vorschau: bool, klein: bool, luecken: bool) -> Path:
    spec = lade(ordner)
    mit_stimme = stimme_vorhanden(spec, ordner)
    if not vorschau:
        offen = [f"Abschnitt {s['nr']}: {', '.join(platzhalter(s.get('voiceover', '') + s.get('text', '')))}"
                 for s in spec["segmente"] if platzhalter(s.get("voiceover", "") + s.get("text", ""))]
        if offen:
            fehler("Platzhalter erst durch echte Testergebnisse ersetzen (video.json):\n  " + "\n  ".join(offen))
        if not mit_stimme:
            fehler(f"Voiceover fehlt. Erst: python3 tools/ttvideo/tt.py stimme {spec['id']} --aufnahme DATEI")
    plan = zeitplan(spec, ordner, mit_stimme)
    clips = {a.nr: [] for a in plan} if vorschau else clips_zuordnen(spec, ordner)
    if not vorschau:
        fehlend = [a.nr for a in plan if not clips.get(a.nr)]
        if fehlend and not luecken:
            fehler(f"Kein Clip für Abschnitt {', '.join(map(str, fehlend))}. Clips in {ordner / 'rohmaterial'} "
                   f"ablegen (Drehreihenfolge oder 01.mp4, 02.mov …) oder --luecken-erlauben nutzen.")
    quelle_datei = ordner / "audio" / "stimme.json"
    quelle = json.loads(quelle_datei.read_text())["quelle"] if quelle_datei.exists() else "keine"
    export = ordner / "export"
    export.mkdir(exist_ok=True)
    name = f"{spec['id']}_{'vorschau' if vorschau else 'final'}"
    ziel = export / f"{name}.mp4"
    with tempfile.TemporaryDirectory(prefix="tt_") as tmp_name:
        tmp = Path(tmp_name)
        shutil.copytree(FONTS, tmp / "fonts")
        v_liste, o_liste, s_liste, originalton = [], [], [], False
        for a in plan:
            print(f"  Abschnitt {a.nr:02d}: {a.dauer:5.2f} Sek. {'(Platzhalter)' if not clips.get(a.nr) else ''}")
            segment_video(a, clips.get(a.nr, []), tmp / f"v{a.nr:02d}.mp4", schnell=vorschau)
            originalton |= segment_originalton(a, clips.get(a.nr, []), tmp / f"o{a.nr:02d}.wav")
            segment_stimme(a, quelle == "eigene", tmp / f"s{a.nr:02d}.wav")
            v_liste.append(f"file 'v{a.nr:02d}.mp4'")
            o_liste.append(f"file 'o{a.nr:02d}.wav'")
            s_liste.append(f"file 's{a.nr:02d}.wav'")
        for datei, liste in (("v.txt", v_liste), ("o.txt", o_liste), ("s.txt", s_liste)):
            (tmp / datei).write_text("\n".join(liste) + "\n")
        ffmpeg("-f", "concat", "-safe", "0", "-i", "v.txt", "-c", "copy", "bild.mp4", cwd=tmp)
        ffmpeg("-f", "concat", "-safe", "0", "-i", "o.txt", "-c", "copy", "original.wav", cwd=tmp)
        ffmpeg("-f", "concat", "-safe", "0", "-i", "s.txt", "-c", "copy", "stimme.wav", cwd=tmp)
        bloecke = untertitel(plan)
        (tmp / "text.ass").write_text(ass_datei(spec, plan, bloecke, vorschau), encoding="utf-8")
        if mit_stimme:
            # Originalton (Schrubben, Sprühen) leiser, sobald gesprochen wird
            ton = ("[1:a]asplit=2[sv][sk];[2:a][sk]sidechaincompress=threshold=0.02:ratio=8:attack=15:release=400[duck];"
                   "[sv][duck]amix=inputs=2:normalize=0[mix];"
                   "[mix]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,aformat=channel_layouts=stereo[a]")
        elif originalton:
            ton = "[2:a]loudnorm=I=-16:TP=-1.5,aresample=48000,aformat=channel_layouts=stereo[a]"
        else:
            ton = "[1:a]aresample=48000,aformat=channel_layouts=stereo[a]"
        kodierung = ["-c:v", "libx264", "-preset", "veryfast" if klein or vorschau else "medium",
                     "-crf", "26" if klein or vorschau else "19", "-maxrate", "4M" if klein or vorschau else "12M",
                     "-bufsize", "8M" if klein or vorschau else "24M", "-profile:v", "high", "-pix_fmt", "yuv420p",
                     "-r", str(FPS), "-g", str(2 * FPS), "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                     "-movflags", "+faststart"]
        ffmpeg("-i", "bild.mp4", "-i", "stimme.wav", "-i", "original.wav", "-filter_complex",
               f"[0:v]subtitles=filename=text.ass:fontsdir=fonts[v];{ton}", "-map", "[v]", "-map", "[a]",
               *kodierung, "-shortest", "ende.mp4", cwd=tmp)
        shutil.move(str(tmp / "ende.mp4"), ziel)
        if not vorschau:
            letzter = plan[-1]
            cover_bild(tmp / "bild.mp4", letzter.start + min(1.0, letzter.dauer / 2),
                       overlay_text(plan[0].seg.get("text", "")), export / f"{spec['id']}_cover.jpg")
    laenge = dauer(ziel)
    (export / f"{spec['id']}_untertitel.srt").write_text(srt_datei(bloecke), encoding="utf-8")
    if not vorschau:
        (export / f"{spec['id']}_posting.md").write_text(posting_paket(spec, ziel, laenge, quelle), encoding="utf-8")
    pruefe_export(spec, ziel, laenge)
    return ziel


def pruefe_export(spec: dict, ziel: Path, laenge: float) -> None:
    info = probe(ziel)
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    meldungen = []
    if (v["width"], v["height"]) != (W, H):
        meldungen.append(f"Auflösung {v['width']}×{v['height']} statt {W}×{H}")
    if spec["motor"] == "CRP" and laenge < float(spec.get("min_dauer") or MIN_DAUER_CRP) - 0.05:
        meldungen.append(f"nur {laenge:.1f} Sek. – CRP braucht mehr als 60 Sek.")
    if not any(s["codec_type"] == "audio" for s in info["streams"]):
        meldungen.append("keine Tonspur")
    status = "OK" if not meldungen else "PRÜFEN: " + "; ".join(meldungen)
    print(f"  → {kurz(ziel)} · {laenge:.1f} Sek. · {status}")


# ---------------------------------------------------------------- Stimme

def finde_aufnahme(ordner: Path) -> Path:
    roh = ordner / "rohmaterial"
    kandidaten = sorted(p for p in roh.iterdir() if p.suffix.lower() in AUDIO_ENDUNGEN) if roh.is_dir() else []
    bevorzugt = [p for p in kandidaten if p.stem.lower().startswith(("voiceover", "stimme", "vo"))]
    if bevorzugt or len(kandidaten) == 1:
        return (bevorzugt or kandidaten)[0]
    fehler(f"Keine eindeutige Aufnahme in {roh} gefunden (erwartet: voiceover.m4a)")


def aufnahme_teilen(aufnahme: Path, spec: dict, ziel: Path) -> None:
    segmente = spec["segmente"]
    n = len(segmente)
    with tempfile.TemporaryDirectory(prefix="tt_") as tmp_name:
        wav = Path(tmp_name) / "aufnahme.wav"
        ffmpeg("-i", str(aufnahme), "-vn", "-ac", "1", "-ar", "48000", "-c:a", "pcm_s16le", str(wav))
        laenge = dauer(wav)
        stillen = stille_bereiche(wav, max(-55.0, mittlere_lautheit(wav) - 16.0), 0.35)
        anfang, ende = 0.0, laenge
        if stillen and stillen[0][0] <= 0.05:
            anfang = stillen[0][1]
            stillen = stillen[1:]
        if stillen and stillen[-1][1] >= laenge - 0.05:
            ende = stillen[-1][0]
            stillen = stillen[:-1]
        if len(stillen) < n - 1:
            fehler(f"In der Aufnahme sind nur {len(stillen)} deutliche Pausen, für {n} Abschnitte brauche ich "
                   f"{n - 1}. Bitte zwischen den Abschnitten 2 Sekunden Pause lassen und neu aufnehmen.")
        grenzen = sorted(sorted(stillen, key=lambda s: s[1] - s[0], reverse=True)[:n - 1])
        teile, t0 = [], anfang
        for s0, s1 in grenzen:
            teile.append((t0, s0 + 0.08))
            t0 = s1 - 0.08
        teile.append((t0, min(laenge, ende + 0.08)))
        ziel.mkdir(parents=True, exist_ok=True)
        gesamt_soll = sum(geschaetzte_sprechdauer(s.get("voiceover", "")) for s in segmente) or 1.0
        gesamt_ist = sum(b - a for a, b in teile)
        for seg, (a, b) in zip(segmente, teile):
            ffmpeg("-i", str(wav), "-af", f"atrim=start={a:.3f}:end={b:.3f},asetpts=PTS-STARTPTS,"
                   "afade=t=in:d=0.02", "-c:a", "pcm_s16le", str(ziel / f"vo_{seg['nr']:02d}.wav"))
            soll = geschaetzte_sprechdauer(seg.get("voiceover", "")) / gesamt_soll * gesamt_ist
            hinweis = "  ← ungewöhnlich, Pause vergessen oder Abschnitt ausgelassen?" \
                if soll and not 0.5 < (b - a) / soll < 1.8 else ""
            print(f"  Abschnitt {seg['nr']:02d}: {b - a:5.2f} Sek.{hinweis}")


def tts_erzeugen(spec: dict, ziel: Path) -> None:
    kandidaten = (Path(os.environ.get("TT_PIPER_STIMME", "")), STIMMEN / f"{STIMME_STANDARD}.onnx",
                  Path("/opt/tt-stimmen") / f"{STIMME_STANDARD}.onnx")
    modell = next((p for p in kandidaten if p.is_file()), None)
    if modell is None:
        fehler("Keine KI-Stimme gefunden. Cloud: tools/cloud-setup.sh als Setup-Skript der Umgebung eintragen. "
               "Lokal einmalig: pip install piper-tts && python3 -m piper.download_voices "
               f"--download-dir tools/ttvideo/stimmen {STIMME_STANDARD}")
    try:
        from piper import PiperVoice
    except ImportError:
        fehler("piper-tts fehlt: pip install piper-tts")
    stimme = PiperVoice.load(str(modell))
    ziel.mkdir(parents=True, exist_ok=True)
    for seg in spec["segmente"]:
        text = seg.get("voiceover", "")
        if platzhalter(text):
            fehler(f"Abschnitt {seg['nr']}: erst Platzhalter ersetzen: {platzhalter(text)}")
        fertig = ziel / f"vo_{seg['nr']:02d}.wav"
        roh = fertig.with_suffix(".roh.wav")
        with wave.open(str(roh), "wb") as wf:
            if hasattr(stimme, "synthesize_wav"):
                stimme.synthesize_wav(text.replace(" – ", ", "), wf)
            else:
                stimme.synthesize(text.replace(" – ", ", "), wf)
        ffmpeg("-i", str(roh), "-af", "atempo=1.06,aresample=48000", "-ac", "1", "-c:a", "pcm_s16le", str(fertig))
        roh.unlink()
        print(f"  Abschnitt {seg['nr']:02d}: {dauer(fertig):5.2f} Sek.")


# ---------------------------------------------------------------- Import & Prüfung

FELD_RE = re.compile(r"\*\*([^*]+?):\*\*\s*(.+?)(?=\s+·\s+\*\*|$)")
ORTE = [
    ("Fenster", r"fenster|kondens"),
    ("Wäsche", r"waschmaschine|wäsche|fussel|pullover"),
    ("Küche", r"backofen|herd|spüle\b|spülbecken|topf|kühlschrank|mikrowelle|ceran|geschirr|küche|backblech"),
    ("Bad", r"dusch|fuge|silikon|\bbad|wasserhahn|armatur|toilette|fliese"),
    ("Wohnung", r"boden|regal|wohnzimmer|raum|mopp|staub|teppich|matratze"),
]


def ort_erkennen(text: str) -> str:
    text = text.lower()
    treffer = [(len(re.findall(muster, text)), ort) for ort, muster in ORTE]
    anzahl, ort = max(treffer, key=lambda t: t[0])
    return ort if anzahl else "Tisch"


def baue_spec(video: dict) -> dict:
    felder = video["felder"]
    motor = "SHOP" if felder.get("Motor", "").lower().startswith("shop") else "CRP"
    segmente = []
    for zeile in video["zeilen"]:
        zellen = [z.strip() for z in zeile.strip().strip("|").split("|")]
        if len(zellen) != 4 or zellen[0].lower() == "zeit" or set(zellen[0]) <= set("-: "):
            continue
        m = re.match(r"(\d+)\s*[–-]\s*(\d+)", zellen[0])
        segmente.append({"nr": len(segmente) + 1, "zeit_plan": [int(m[1]), int(m[2])] if m else None,
                         "bild": zellen[1], "voiceover": zellen[2].strip().strip("„“”\"").strip(),
                         "text": zellen[3], "originalton": 0.35 if motor == "CRP" else 0.25,
                         "ausrichtung": "start", "tempo": 1.0, "zoom": False})
    if segmente:
        segmente[0]["zoom"] = True
        segmente[-1]["ausrichtung"] = "ende"
    hook = re.sub(r"\D", "", felder.get("Hook", ""))
    alles = " ".join([video["titel"], felder.get("Drehliste", ""), *(s["bild"] for s in segmente)])
    return {
        "id": video["id"], "titel": video["titel"], "motor": motor,
        "hook": int(hook) if hook else None,
        "suchbegriff": felder.get("Suchbegriff", "").strip("„“”\" ") or None,
        "ort": ort_erkennen(alles),
        "min_dauer": MIN_DAUER_CRP if motor == "CRP" else None,
        "material": [m.strip() for m in felder.get("Drehliste", "").split(",") if m.strip()],
        "produkt": felder.get("Produkt"), "link": felder.get("Link"), "posten": felder.get("Posten"),
        "caption": felder.get("Caption", ""), "hashtags": felder.get("Hashtags", "").split(),
        "hinweise": [felder[k] for k in ("Hinweis", "Wichtig", "Shop-Brücke") if k in felder],
        "segmente": segmente,
    }


def parse_skripte(md: str) -> list[dict]:
    videos, aktuell = [], None
    for zeile in md.splitlines():
        m = re.match(r"^## (S\d+) – (.+)$", zeile)
        if m:
            aktuell = {"id": normiere_id(m[1]), "titel": m[2].strip(), "felder": {}, "zeilen": []}
            videos.append(aktuell)
        elif zeile.startswith(("## ", "# ")):
            aktuell = None
        elif aktuell is not None:
            if zeile.startswith("|"):
                aktuell["zeilen"].append(zeile)
            else:
                for f in FELD_RE.finditer(zeile):
                    aktuell["felder"][f[1].strip()] = f[2].strip()
    return [baue_spec(v) for v in videos]


def pruefe_spec(spec: dict) -> tuple[list[str], list[str]]:
    fehlerliste, warnungen = [], []
    segmente = spec.get("segmente") or []
    if not segmente:
        return ["keine Abschnitte"], []
    caption = spec.get("caption", "")
    for seg in segmente:
        if not seg.get("voiceover"):
            warnungen.append(f"Abschnitt {seg['nr']}: kein Voiceover")
        offen = platzhalter(seg.get("voiceover", "") + " " + seg.get("text", ""))
        if offen:
            warnungen.append(f"Abschnitt {seg['nr']}: Platzhalter vor dem Rendern ersetzen: {', '.join(offen)}")
        if len(re.findall(r"\w+", overlay_text(seg.get("text", "")))) > MAX_WOERTER_OVERLAY:
            warnungen.append(f"Abschnitt {seg['nr']}: Bildschirmtext hat mehr als {MAX_WOERTER_OVERLAY} Wörter")
    geschaetzt = sum(geschaetzte_sprechdauer(s.get("voiceover", "")) + PAUSE_NACH_ABSCHNITT for s in segmente) \
        + ENDE_HALTEN
    if spec["motor"] == "CRP":
        minimum = float(spec.get("min_dauer") or MIN_DAUER_CRP)
        if geschaetzt < minimum:
            warnungen.append(f"Sprechtext reicht für ca. {geschaetzt:.0f} Sek. – das Nachher wird auf "
                             f"{minimum:.0f} Sek. verlängert. Besser: 1–2 Sätze ergänzen.")
        if "werbung" in caption.lower():
            warnungen.append("CRP-Video mit „Werbung“ in der Caption – CRP-Videos ohne Produktlink planen")
    elif spec["motor"] == "REICHWEITE":
        if "werbung" in caption.lower():
            warnungen.append("Reichweiten-Video mit „Werbung“ in der Caption – ohne Produktlink planen")
    else:
        if not caption.lower().startswith(("werbung", "anzeige")):
            fehlerliste.append("Shop-Video: Caption muss mit „Werbung“ beginnen")
        if geschaetzt > MAX_DAUER_SHOP:
            warnungen.append(f"Shop-Video ca. {geschaetzt:.0f} Sek. – kürzer verkauft meist besser")
        if not (spec.get("produkt") or spec.get("link")):
            warnungen.append("kein Produkt hinterlegt")
    such = spec.get("suchbegriff")
    if such:
        staemme = [w.lower()[:5] for w in such.split() if len(w) > 3]
        hook = (segmente[0].get("voiceover", "") + " " + segmente[0].get("text", "")).lower()
        if staemme and not any(s in hook for s in staemme):
            warnungen.append(f"Suchbegriff „{such}“ kommt im Hook nicht vor")
        if staemme and not any(s in caption.lower() for s in staemme):
            warnungen.append(f"Suchbegriff „{such}“ kommt in der Caption nicht vor")
    alles = " ".join(s.get("voiceover", "") + " " + s.get("text", "") for s in segmente).lower()
    if re.search(r"chlor|säure|schimmel|abflussreiniger", alles) and \
            not re.search(r"handschuh|nie[^.]*misch|nicht[^.]*misch|lüft|fenster auf", alles):
        warnungen.append("Chemie-Thema ohne Sicherheitshinweis (Handschuhe, lüften, nicht mischen)")
    if spec["motor"] == "SHOP" and re.search(r"schimmelentferner|desinfektion|antibakteriell|biozid",
                                             alles + caption.lower()):
        if "biozidprodukte vorsichtig verwenden" not in (caption + " ".join(spec.get("hinweise", []))).lower():
            fehlerliste.append("Biozid-Produkt: Pflichtsatz „Biozidprodukte vorsichtig verwenden. Vor Gebrauch "
                               "stets Etikett und Produktinformationen lesen.“ fehlt")
    if not spec.get("hashtags"):
        warnungen.append("keine Hashtags")
    elif len(spec["hashtags"]) > 8:
        warnungen.append("mehr als 8 Hashtags")
    return fehlerliste, warnungen


DREH_TIPPS = [
    (r"makro|nahaufnahme", "Ganz nah ran, Fokus antippen und gedrückt halten (AE/AF-Sperre)"),
    (r"gegenlicht|glanz", "Licht von hinten oder schräg, dann sieht man den Glanz"),
    (r"split|nachher|vorher", "Exakt dieselbe Position wie beim Vorher – Stativ nicht verschieben"),
    (r"schwenk|zeitraffer", "Langsam und gleichmäßig bewegen, lieber zu lang filmen"),
    (r"produkt|dose|set|gerät|packung", "Produkt mittig, Etikett lesbar, ruhiger Hintergrund"),
    (r"hand|finger|wisch|schrubb|sprüh", "Gelbe Handschuhe an, Bewegung startet sofort"),
]


def dreh_tipp(bild: str) -> str:
    tipps = [t for muster, t in DREH_TIPPS if re.search(muster, bild.lower())]
    return " · ".join(tipps[:2]) or "Hochkant, Stativ, 30 fps"


def drehliste_md(spec: dict, ordner: Path) -> str:
    plan = zeitplan(spec, ordner, stimme_vorhanden(spec, ordner))
    gesamt = plan[-1].start + plan[-1].dauer
    zeilen = [f"## {spec['id']} – {spec['titel']}", "",
              f"**Ort:** {spec.get('ort', '?')} · **Motor:** {MOTOR_NAMEN.get(spec['motor'], spec['motor'])} · "
              f"**Länge:** ca. {gesamt:.0f} Sek. · " + (
                  f"**Clips:** aus `rohmaterial/{spec['rohmaterial_von']}/` · **Nur Aufnahme nach:** "
                  f"`rohmaterial/{spec['id']}/`" if spec.get("rohmaterial_von")
                  else f"**Upload nach:** `rohmaterial/{spec['id']}/`"), ""]
    if spec.get("material"):
        zeilen += ["**Material:** " + ", ".join(spec["material"]), ""]
    if spec.get("produkt"):
        zeilen += [f"**Produkt:** {spec['produkt']}", ""]
    zeilen += ["| Clip | Was filmen | Mind. Länge | Tipp |", "|---|---|---|---|"]
    for a in plan:
        mindestens = math.ceil(a.dauer * float(a.seg.get("tempo") or 1.0) + 2)
        zeilen.append(f"| {a.nr:02d} | {a.seg.get('bild', '')} | {mindestens} Sek. | {dreh_tipp(a.seg.get('bild', ''))} |")
    zeilen += ["", "**Sprechertext** – ein Durchgang, zwischen den Abschnitten **2 Sekunden Pause**:", ""]
    zeilen += [f"{a.nr}. {a.seg.get('voiceover', '')}" for a in plan]
    return "\n".join(zeilen) + "\n"


DREH_REGELN = """# Drehliste

**So drehst du (gilt für jeden Clip):**

1. Hochformat 9:16, 30 fps (4K oder 1080p), Kamera-Raster an.
2. Fokus und Belichtung sperren: auf das Objekt tippen und gedrückt halten.
3. Gelbe Handschuhe an, kein Gesicht im Bild, ruhiger Hintergrund.
4. Jeden Clip 2 Sekunden früher starten und 2 Sekunden länger laufen lassen.
5. **Clips in der Reihenfolge der Tabelle filmen.** Missglückte Takes sofort löschen – dann ordnet die
   Pipeline die Clips automatisch zu. Alternative: Dateien umbenennen in 01.mov, 02.mov …
6. Vorher und Nachher immer aus exakt derselben Position.

**So sprichst du ein (eine Datei pro Video):**

- Leiser Raum (Kleiderschrank oder Schlafzimmer), Handy 15–20 cm vor dem Mund, Sprachmemo-App.
- Den Sprechertext eines Videos in einem Durchgang lesen, **zwischen den Abschnitten 2 Sekunden Pause**.
- Versprecher? Kurz stoppen, den ganzen Abschnitt neu sagen – oder das Video neu aufnehmen.

**Upload:** Clips + Aufnahme (`voiceover.m4a`) in den Dropbox-Ordner `TT-Automation/rohmaterial/<ID>/`.
Dann im Chat: „Schneide <ID>“.

"""


# ---------------------------------------------------------------- Befehle

def cmd_importieren(args) -> None:
    specs = parse_skripte(Path(args.datei).read_text(encoding="utf-8"))
    if not specs:
        fehler(f"Keine Skripte (## S1 – …) in {args.datei} gefunden")
    for spec in specs:
        ziel = CONTENT / spec["id"] / "video.json"
        if ziel.exists() and not args.ueberschreiben:
            print(f"  {spec['id']}: existiert schon (--ueberschreiben zum Ersetzen)")
            continue
        ziel.parent.mkdir(parents=True, exist_ok=True)
        ziel.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"  {spec['id']}: {len(spec['segmente'])} Abschnitte · {spec['motor']} · Ort {spec['ort']} → "
              f"{ziel.relative_to(REPO)}")


def cmd_status(_args) -> None:
    print(f"{'ID':5} {'Motor':5} {'Stimme':7} {'Clips':7} {'Export':7} Titel")
    for json_datei in sorted(CONTENT.glob("*/video.json")):
        ordner = json_datei.parent
        spec = lade(ordner)
        n = len(spec["segmente"])
        roh = ordner / "rohmaterial"
        clips = len([p for p in roh.iterdir() if p.suffix.lower() in VIDEO_ENDUNGEN]) if roh.is_dir() else 0
        stimme_ok = "ja" if stimme_vorhanden(spec, ordner) else "–"
        export = "ja" if (ordner / "export" / f"{spec['id']}_final.mp4").exists() else "–"
        print(f"{spec['id']:5} {spec['motor']:5} {stimme_ok:7} {f'{clips}/{n}':7} {export:7} {spec['titel']}")


def cmd_pruefen(args) -> None:
    fehler_gesamt = 0
    for vid in args.ids:
        spec = lade(video_ordner(vid))
        fehlerliste, warnungen = pruefe_spec(spec)
        geschaetzt = zeitplan(spec, video_ordner(vid), False)
        laenge = geschaetzt[-1].start + geschaetzt[-1].dauer
        print(f"{spec['id']} – {spec['titel']} · ca. {laenge:.0f} Sek. · "
              f"{'OK' if not fehlerliste and not warnungen else ''}")
        for f in fehlerliste:
            print(f"  FEHLER:  {f}")
        for w in warnungen:
            print(f"  HINWEIS: {w}")
        fehler_gesamt += len(fehlerliste)
    if fehler_gesamt:
        sys.exit(1)


def cmd_drehliste(args) -> None:
    teile = []
    for vid in args.ids:
        ordner = video_ordner(vid)
        md = drehliste_md(lade(ordner), ordner)
        (ordner / "drehliste.md").write_text(DREH_REGELN + md, encoding="utf-8")
        teile.append((lade(ordner).get("ort", "Tisch"), md))
    if args.ausgabe:
        teile.sort(key=lambda t: t[0])
        text = DREH_REGELN + "Sortiert nach Ort, damit du nicht ständig umbauen musst.\n\n"
        for ort in dict.fromkeys(o for o, _ in teile):
            text += f"# Ort: {ort}\n\n" + "\n".join(md for o, md in teile if o == ort) + "\n"
        Path(args.ausgabe).write_text(text, encoding="utf-8")
        print(f"  → {args.ausgabe}")
    else:
        for vid in args.ids:
            print(f"  → {kurz(video_ordner(vid) / 'drehliste.md')}")


def cmd_stimme(args) -> None:
    ordner = video_ordner(args.id)
    spec = lade(ordner)
    ziel = ordner / "audio"
    if args.tts:
        tts_erzeugen(spec, ziel)
        quelle = {"quelle": "tts", "stimme": STIMME_STANDARD}
    else:
        aufnahme = Path(args.aufnahme) if args.aufnahme else finde_aufnahme(ordner)
        aufnahme_teilen(aufnahme, spec, ziel)
        quelle = {"quelle": "eigene", "datei": aufnahme.name}
    (ziel / "stimme.json").write_text(json.dumps(quelle, ensure_ascii=False) + "\n")


def cmd_vorschau(args) -> None:
    for vid in args.ids:
        print(f"{normiere_id(vid)}: Vorschau")
        baue_video(video_ordner(vid), vorschau=True, klein=True, luecken=True)


def cmd_render(args) -> None:
    for vid in args.ids:
        print(f"{normiere_id(vid)}: Render")
        baue_video(video_ordner(vid), vorschau=False, klein=args.klein, luecken=args.luecken_erlauben)


def cmd_karussell(args) -> None:
    """Foto-Karussell für den Shop aus content/<ID>/karussell.json (+ Fotos in rohmaterial/)."""
    ordner = CONTENT / normiere_id(args.id) if not Path(args.id).is_dir() else Path(args.id)
    spec_datei = ordner / "karussell.json"
    if not spec_datei.exists():
        fehler(f"{spec_datei} nicht gefunden")
    spec = json.loads(spec_datei.read_text(encoding="utf-8"))
    if not spec.get("caption", "").lower().startswith(("werbung", "anzeige")):
        print("HINWEIS: Shop-Karussell – Caption sollte mit „Werbung“ beginnen")
    offen = [f"Folie {i}: {', '.join(platzhalter(f.get('text', '') + f.get('unten', '')))}"
             for i, f in enumerate(spec["folien"], 1) if platzhalter(f.get("text", "") + f.get("unten", ""))]
    if offen:
        print("HINWEIS: Platzhalter vor dem Posten ersetzen – " + "; ".join(offen))
    export = ordner / "export"
    export.mkdir(parents=True, exist_ok=True)
    fehlend = []
    for i, f in enumerate(spec["folien"], 1):
        foto = ordner / "rohmaterial" / f["foto"] if f.get("foto") else None
        if foto is not None and not foto.exists():
            fehlend.append(f["foto"])
            foto = None
        folie(foto, f.get("text", ""), f.get("unten", ""), f.get("beschreibung", ""),
              export / f"{spec['id']}_folie_{i:02d}.jpg")
    caption = f"{spec.get('caption', '')}\n\n{' '.join(spec.get('hashtags', []))}".strip()
    (export / f"{spec['id']}_posting.md").write_text(
        f"# Posting-Paket {spec['id']} – {spec.get('titel', '')} (Foto-Karussell)\n\n## Checkliste\n\n"
        f"- [ ] {len(spec['folien'])} Folien in der Reihenfolge hochladen (Fotomodus)\n"
        f"- [ ] **Produkt verlinken** – {spec.get('produkt', '')}\n- [ ] **Kommerzielle Inhalte offenlegen** einschalten\n"
        f"- [ ] Sound aus der kommerziellen Musikbibliothek wählen\n\n## Caption\n\n```\n{caption}\n```\n",
        encoding="utf-8")
    hinweis = f" · Platzhalter für fehlende Fotos: {', '.join(fehlend)}" if fehlend else ""
    print(f"  → {len(spec['folien'])} Folien in {kurz(export)}"
          f"{hinweis}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="befehl", required=True)
    p = sub.add_parser("importieren", help="Skripte aus Markdown nach content/<ID>/video.json")
    p.add_argument("datei")
    p.add_argument("--ueberschreiben", action="store_true")
    p.set_defaults(func=cmd_importieren)
    p = sub.add_parser("status", help="Stand aller Videos")
    p.set_defaults(func=cmd_status)
    p = sub.add_parser("pruefen", help="Regeln prüfen")
    p.add_argument("ids", nargs="+")
    p.set_defaults(func=cmd_pruefen)
    p = sub.add_parser("drehliste", help="Drehliste erzeugen")
    p.add_argument("ids", nargs="+")
    p.add_argument("--ausgabe", help="Sammel-Drehliste (nach Ort sortiert) in diese Datei")
    p.set_defaults(func=cmd_drehliste)
    p = sub.add_parser("stimme", help="Voiceover vorbereiten")
    p.add_argument("id")
    gruppe = p.add_mutually_exclusive_group()
    gruppe.add_argument("--aufnahme", help="eigene Aufnahme (ein Durchgang mit Pausen)")
    gruppe.add_argument("--tts", action="store_true", help="KI-Stimme (Piper) erzeugen")
    p.set_defaults(func=cmd_stimme)
    p = sub.add_parser("vorschau", help="Animatic mit Platzhaltern")
    p.add_argument("ids", nargs="+")
    p.set_defaults(func=cmd_vorschau)
    p = sub.add_parser("render", help="fertiges Video")
    p.add_argument("ids", nargs="+")
    p.add_argument("--klein", action="store_true", help="kleinere Datei (schneller, für Tests)")
    p.add_argument("--luecken-erlauben", action="store_true", help="fehlende Clips als Platzhalter")
    p.set_defaults(func=cmd_render)
    p = sub.add_parser("karussell", help="Foto-Karussell (Shop) aus karussell.json")
    p.add_argument("id")
    p.set_defaults(func=cmd_karussell)
    args = parser.parse_args()
    if shutil.which("ffmpeg") is None:
        fehler("ffmpeg nicht gefunden (Mac: brew install ffmpeg · Linux: apt install ffmpeg)")
    args.func(args)


if __name__ == "__main__":
    main()
