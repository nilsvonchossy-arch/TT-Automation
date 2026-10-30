---
name: tt-video
description: Schneidet fertige TikTok-Videos mit der Pipeline tools/ttvideo/tt.py – holt Rohclips und Voiceover (Dropbox, lokaler Ordner oder Upload), teilt die Aufnahme in Abschnitte, rendert das 9:16-Video mit Text-Overlays, Wort-für-Wort-Untertiteln, Cover und Posting-Paket, prüft das Ergebnis und schickt es dem Nutzer. Auch für Vorschau-Animatics und Foto-Karussells. Nutzen bei „schneide S01“, „Video fertig machen“, „Rohmaterial ist hochgeladen“, „Vorschau“, „Karussell“.
---

# Video schneiden

Antworte auf Deutsch. Werkzeug: `python3 tools/ttvideo/tt.py` (Hilfe mit `-h`). Bei Zweifeln an der
Umgebung einmal `python3 tools/ttvideo/selbsttest.py` (dauert ca. 1 Minute).

## 1. Rohmaterial holen → `content/<ID>/rohmaterial/`

- **Dropbox** (falls Tools `mcp__Dropbox__*` verfügbar, per ToolSearch laden): Ordner
  `/TT-Automation/rohmaterial/<ID>` auflisten, je Datei `download_link` holen (bevorzugt mit `id:`) und
  `curl -L --fail -o content/<ID>/rohmaterial/<Name> "<Link>"`. Blockiert das Netzwerk den Download-Host,
  dem Nutzer sagen, welcher Host in den Netzwerkeinstellungen der Umgebung freigegeben werden muss.
- **Lokal** (Claude Code auf dem Rechner des Nutzers): Dateien in den Ordner kopieren.
- Erwartet: Clips in Drehreihenfolge (oder `01.mov`, `02.mov` …) und `voiceover.m4a`.

## 2. Stimme vorbereiten

```
python3 tools/ttvideo/tt.py stimme <ID>                 # eigene Aufnahme, findet voiceover.* selbst
python3 tools/ttvideo/tt.py stimme <ID> --aufnahme DATEI
python3 tools/ttvideo/tt.py stimme <ID> --tts            # KI-Stimme (Piper), nur wenn gewünscht
```

Ausgabe prüfen: Zeilen mit „ungewöhnlich“ → Pause vergessen oder Abschnitt ausgelassen. Dann den Nutzer
fragen oder neu aufnehmen lassen. Die KI-Stimme braucht das Stimmmodell (Cloud: Setup-Skript
`tools/cloud-setup.sh` → `/opt/tt-stimmen`; lokal: `tools/ttvideo/stimmen/`) und verpflichtet zum KI-Label
beim Posten.

## 3. Rendern und prüfen

```
python3 tools/ttvideo/tt.py render <ID>          # fertiges Video, Cover, SRT, Posting-Paket
python3 tools/ttvideo/tt.py render <ID> --klein  # kleinere Datei zum Ansehen
python3 tools/ttvideo/tt.py vorschau <ID>         # Animatic ohne Clips: zeigt, was wie lange gedreht wird
python3 tools/ttvideo/tt.py karussell <ID>        # Foto-Karussell aus karussell.json
```

Qualitätskontrolle, bevor du etwas schickst:
1. Ausgabe muss „OK“ zeigen (1080×1920, CRP ≥ 65 Sek., Ton vorhanden).
2. Drei Bilder ansehen (Hook, Mitte, Schluss):
   `ffmpeg -ss 1.5 -i content/<ID>/export/<ID>_final.mp4 -frames:v 1 -vf scale=540:-1 /tmp/f1.png` → Read.
   Verdeckt ein Text das Wichtige? Passt der Clip zum Gesprochenen?
3. Probleme lösen über Felder in `video.json`: `ausrichtung` (start/mitte/ende), `start` (Sekunde im Clip),
   `tempo` (Zeitraffer), `originalton`, `zoom`, `clip`. Dann neu rendern.

## 4. Ausliefern

SendUserFile (status „normal“) mit `export/<ID>_final.mp4`, `export/<ID>_cover.jpg` und
`export/<ID>_posting.md`. Bei sehr großen Dateien `--klein` nutzen. Videos werden nicht ins Repo committet
(`.gitignore`), Posting-Paket und SRT schon.

## Häufige Fehler

| Meldung | Lösung |
|---|---|
| „nur X deutliche Pausen“ | Neu aufnehmen mit 2 Sek. Pause oder Abschnitte einzeln als `01.m4a` … |
| „Kein Clip für Abschnitt …“ | Clips umbenennen in `01.mov` … oder `"clip"` im Segment setzen |
| „Platzhalter erst ersetzen“ | Echte Testwerte vom Nutzer erfragen und in `video.json` eintragen |
| Querformat-Clip | wird automatisch mit unscharfem Hintergrund eingepasst |
