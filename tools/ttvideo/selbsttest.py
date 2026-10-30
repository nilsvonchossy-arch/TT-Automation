#!/usr/bin/env python3
"""Selbsttest der Schnitt-Pipeline mit künstlichem Material (kein echtes Video nötig).

Erzeugt Testclips (Hochformat, Querformat, 4K, Zeitraffer) und eine Test-„Aufnahme" mit Pausen,
teilt die Aufnahme, rendert das Video und prüft Auflösung, Länge, Ton und Nebendateien.

  python3 tools/ttvideo/selbsttest.py
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

HIER = Path(__file__).resolve().parent
TT = HIER / "tt.py"

SPEC = {
    "id": "T99", "titel": "Selbsttest", "motor": "CRP", "hook": 1, "suchbegriff": "Kalk entfernen",
    "ort": "Bad", "min_dauer": 65.0, "material": [], "produkt": None, "link": None, "posten": None,
    "caption": "Kalk entfernen im Test", "hashtags": ["#test"], "hinweise": [],
    "segmente": [
        {"nr": 1, "bild": "Hochformat mit Ton", "voiceover": "Dieser Trick löst Kalk, ganz ohne Schrubben.",
         "text": "KALK WEG ✅", "originalton": 0.35, "ausrichtung": "start", "tempo": 1.0, "zoom": True},
        {"nr": 2, "bild": "Querformat, zu kurz", "voiceover": "Du brauchst nur Zitronensäure. Zwei Esslöffel, "
         "kaltes Wasser, fertig.", "text": "2 EL · kalt", "originalton": 0.35, "ausrichtung": "start",
         "tempo": 1.0, "zoom": False},
        {"nr": 3, "bild": "4K, zu lang", "voiceover": "Nach einer halben Stunde ist der Kalk weich. "
         "Einmal drüber, abspülen, trocken polieren.", "text": "30 Min. warten", "originalton": 0.35,
         "ausrichtung": "ende", "tempo": 1.0, "zoom": False},
        {"nr": 4, "bild": "Zeitraffer", "voiceover": "Nie mit Chlor mischen. Sauber getestet.",
         "text": "Folgen → Teil 2", "originalton": 0.35, "ausrichtung": "start", "tempo": 2.0, "zoom": False},
    ],
}

CLIPS = [  # Dateiname (absichtlich nicht sortiert), Größe, Dauer, mit Ton, Aufnahmezeit
    ("zz_erster.mp4", "1080x1920", 5, True, "2026-10-31T10:00:01Z"),
    ("aa_zweiter.mp4", "1920x1080", 3, False, "2026-10-31T10:00:02Z"),
    ("mm_dritter.mp4", "2160x3840", 14, True, "2026-10-31T10:00:03Z"),
    ("bb_vierter.mp4", "720x1280", 16, True, "2026-10-31T10:00:04Z"),
]


def sh(*cmd: str) -> str:
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        sys.exit(f"FEHLGESCHLAGEN: {' '.join(cmd[:4])} …\n{res.stdout[-1500:]}\n{res.stderr[-1500:]}")
    return res.stdout


def test_aufnahme(ziel: Path) -> list[float]:
    """Rauschblöcke als „Sprache", 0,3 s Pausen an Satzzeichen, 2 s Pause zwischen Abschnitten."""
    quellen, laengen = [], []
    for seg in SPEC["segmente"]:
        saetze = [s for s in seg["voiceover"].replace(",", ".").split(".") if s.strip()]
        block = 0.0
        for i, satz in enumerate(saetze):
            d = max(0.6, len(satz.split()) / 2.5)
            quellen.append(f"anoisesrc=color=pink:amplitude=0.3:d={d:.2f}:seed={len(quellen) + 1}")
            block += d
            if i < len(saetze) - 1:
                quellen.append("anoisesrc=color=white:amplitude=0.0004:d=0.3")
                block += 0.3
        laengen.append(block)
        quellen.append("anoisesrc=color=white:amplitude=0.0004:d=2.0")
    eingaben = []
    for q in quellen:
        eingaben += ["-f", "lavfi", "-i", q]
    filt = "".join(f"[{i}:a]" for i in range(len(quellen))) + f"concat=n={len(quellen)}:v=0:a=1[a]"
    sh("ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *eingaben, "-filter_complex", filt, "-map", "[a]",
       "-ar", "48000", "-ac", "1", "-c:a", "aac", str(ziel))
    return laengen


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="tt_selbsttest_") as tmp_name:
        ordner = Path(tmp_name) / "T99"
        roh = ordner / "rohmaterial"
        roh.mkdir(parents=True)
        (ordner / "video.json").write_text(json.dumps(SPEC, ensure_ascii=False, indent=2), encoding="utf-8")
        for name, groesse, d, ton, zeit in CLIPS:
            eingaben = ["-f", "lavfi", "-i", f"testsrc2=s={groesse}:r=30:d={d}"]
            if ton:
                eingaben += ["-f", "lavfi", "-i", f"sine=f=440:d={d}"]
            sh("ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *eingaben, "-c:v", "libx264", "-preset",
               "ultrafast", "-pix_fmt", "yuv420p", *(["-c:a", "aac", "-shortest"] if ton else []),
               "-metadata", f"creation_time={zeit}", str(roh / name))
        soll = test_aufnahme(roh / "voiceover.m4a")
        print("1/3 Aufnahme teilen")
        print(sh(sys.executable, str(TT), "stimme", str(ordner)), end="")
        ist = [float(sh("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                        str(ordner / "audio" / f"vo_{i:02d}.wav"))) for i in range(1, 5)]
        for i, (s, j) in enumerate(zip(soll, ist), 1):
            if abs(s - j) > 0.4:
                sys.exit(f"FEHLGESCHLAGEN: Abschnitt {i} ist {j:.2f} Sek. statt ca. {s:.2f} Sek.")
        print("2/3 Rendern")
        print(sh(sys.executable, str(TT), "render", str(ordner), "--klein"), end="")
        video = ordner / "export" / "T99_final.mp4"
        info = json.loads(sh("ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams",
                             str(video)))
        v = next(s for s in info["streams"] if s["codec_type"] == "video")
        laenge = float(info["format"]["duration"])
        print("3/3 Prüfen")
        pruefungen = {
            "Auflösung 1080×1920": (v["width"], v["height"]) == (1080, 1920),
            "Länge ≥ 65 Sek. (CRP)": laenge >= 64.95,
            "Tonspur vorhanden": any(s["codec_type"] == "audio" for s in info["streams"]),
            "Cover vorhanden": (ordner / "export" / "T99_cover.jpg").exists(),
            "Untertitel (SRT) vorhanden": (ordner / "export" / "T99_untertitel.srt").stat().st_size > 50,
            "Posting-Paket vorhanden": (ordner / "export" / "T99_posting.md").exists(),
        }
        for name, ok in pruefungen.items():
            print(f"  {'OK    ' if ok else 'FEHLER'} {name}")
        if not all(pruefungen.values()):
            sys.exit(1)
        if len(sys.argv) > 1:  # optional: Ergebnis zum Ansehen kopieren
            Path(sys.argv[1]).write_bytes(video.read_bytes())
        print(f"Selbsttest bestanden ({laenge:.1f} Sek.)")


if __name__ == "__main__":
    main()
