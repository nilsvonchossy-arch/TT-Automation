# Faceless TikTok Business – Haushalt & Clean-Tok

Ein komplettes Faceless-TikTok-Business für den deutschen Markt, das ausschließlich über das **Creator Rewards
Program (CRP)** und den **TikTok Shop** (Affiliate, Foto-Karussells, Shop-LIVE) Geld verdient – inklusive
Werkzeugen, mit denen Claude Skripte, Produktbewertung, Schnitt, Posting-Pakete und Analyse übernimmt.

## Strategie

| Datei | Inhalt |
|---|---|
| [01_Nischen-Analyse.md](01_Nischen-Analyse.md) | 3 Nischen im Vergleich, Empfehlung, Positionierung, Produktauswahl |
| [02_30-Hooks.md](02_30-Hooks.md) | 30 Hooks mit Bild für Sekunde 0–2 + Hook-Baukasten |
| [03_10-Video-Skripte.md](03_10-Video-Skripte.md) | 6 CRP-Langvideos + 4 Shop-Videos, drehfertig |
| [04_30-Tage-Posting-Plan.md](04_30-Tage-Posting-Plan.md) | 02.11.–01.12.2026, 85 Posts, Meilensteine, Wenn-dann-Regeln |
| [05_Monetarisierung-und-Rechnung.md](05_Monetarisierung-und-Rechnung.md) | Wie das Geld fließt + Basisrechnung bis 1.000 €/Tag |
| [06_Turbo-Plan.md](06_Turbo-Plan.md) | **Engpass-Analyse, schnellster Weg zum Ziel, Arbeitsteilung, KPI-Gates** |
| [07_Infrastruktur.md](07_Infrastruktur.md) | **Einrichtung: Claude Code, Skills & Befehle, Deutschland/Österreich, Sicherheit** |
| [08_Werkzeuge-und-Erweiterungen.md](08_Werkzeuge-und-Erweiterungen.md) | Was zusätzlich hilft (TikTok-Studio-Planer, faster-whisper, Kalender, Export, Connectoren) – und was nicht |

## Produktion

| Pfad | Inhalt |
|---|---|
| [content/drehliste-woche-1.md](content/drehliste-woche-1.md) | Drehliste für die ersten 13 Videos, nach Ort sortiert |
| `content/<ID>/video.json` | 17 drehfertige Skripte (S01–S10, T01–T07) als Spezifikation für die Pipeline |
| `content/F01/karussell.json` | Beispiel für ein Foto-Karussell (Shop) |
| `tools/ttvideo/tt.py` | Schnitt-Pipeline: Clips + Aufnahme → fertiges 9:16-Video mit Overlays, Untertiteln, Cover, Posting-Paket |
| `tools/produkte.py` + `daten/produkte.csv` | Produktbewertung mit „€ pro 1.000 Views“ |
| `tools/analyse.py` + `daten/video-kpis.csv` | Wochenbericht: Gewinner, Diagnose, Hochrechnung |
| `.claude/skills/` | 8 Skills: `tt-setup`, `tt-woche`, `tt-skript`, `tt-produktsuche`, `tt-video`, `tt-posting`, `tt-analyse`, `tt-live` |
| [CLAUDE.md](CLAUDE.md) | Projektwissen und Regeln für jede Claude-Session |

## So geht es los

1. Einrichtung nach [07_Infrastruktur.md](07_Infrastruktur.md) (Netzwerk-Freigaben, Konten) und persönliches
   TikTok-Konto anlegen (kein Business-Konto).
2. Woche 1 nach [content/drehliste-woche-1.md](content/drehliste-woche-1.md) drehen und einsprechen.
3. Clips + `voiceover.m4a` in den Dropbox-Ordner `TT-Automation/rohmaterial/<ID>/` laden.
4. Im Chat mit Claude: **„Schneide S01 bis S06“** – fertige Videos und Posting-Pakete kommen aufs Handy.
5. Tag 1 = Montag, 02.11.2026, 18:00 Uhr.

## Technik (lokal)

Python 3.10+, ffmpeg mit libass, Pillow. Test: `python3 tools/ttvideo/selbsttest.py`.
Optional für die KI-Stimme: `pip install piper-tts` und
`python3 -m piper.download_voices --download-dir tools/ttvideo/stimmen de_DE-thorsten-high`.
