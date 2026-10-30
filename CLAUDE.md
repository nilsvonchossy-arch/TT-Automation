# TT-Automation – Faceless TikTok Business (Haushalt & Clean-Tok)

Ziel: 1.000 € pro Tag, **ausschließlich** über das Creator Rewards Program (CRP) und den TikTok Shop
(Affiliate-Videos, Foto-Karussells, Shop-LIVE). Markt: Deutschland. Alles auf Deutsch – Dateien und Antworten.

## Rollen

- **Nutzer:** filmt (nur Hände, gelbe Handschuhe, kein Gesicht), spricht ein, postet in der TikTok-App, setzt
  Produktlinks, bestellt Samples, geht LIVE.
- **Claude:** Analyse, Wochenplanung, Skripte, Produktbewertung, Drehlisten, Schnitt, Untertitel, Cover,
  Posting-Pakete, Kommentar-Antworten, LIVE-Ablauf, Wochenberichte.

## Dateien

| Pfad | Inhalt |
|---|---|
| `01_…` bis `06_….md` | Strategie: Nische, Hooks, Skripte, 30-Tage-Plan, Monetarisierung, Turbo-Plan |
| `content/<ID>/video.json` | Skript als Spezifikation (Abschnitte mit `bild`, `voiceover`, `text`) |
| `content/<ID>/rohmaterial/`, `audio/`, `export/` | Clips + Aufnahme, geteilte Stimme, Ergebnisse (nicht im Repo) |
| `content/F##/karussell.json` | Foto-Karussells für den Shop |
| `content/drehliste-woche-*.md`, `content/plan-woche-*.md` | Drehliste und Plan pro Woche |
| `daten/produkte.csv` → `tools/produkte.py` → `daten/produkt-ranking.md` | Produktbewertung |
| `daten/video-kpis.csv` → `tools/analyse.py` → `daten/berichte/` | Wochenanalyse |
| `tools/ttvideo/tt.py` | Schnitt-Pipeline (ffmpeg + libass + Pillow); Selbsttest `tools/ttvideo/selbsttest.py` |

## IDs

S## Original-Skripte · T## CRP-Themen · P## Shop-Videos (P1–P4 = S07–S10) · R## Remakes ·
K## Kommentar-Antworten · F## Foto-Karussells · A## Produkte (Artikel in `daten/produkte.csv`)

## Skills (`.claude/skills/`)

| Skill | Wann |
|---|---|
| `tt-woche` | Woche planen und steuern – Einstieg, wenn unklar ist, was als Nächstes kommt |
| `tt-skript` | neues Skript, Remake, Teil 2, Kommentar-Antwort |
| `tt-produktsuche` | Produkte finden und bewerten, Samples, Provision verhandeln |
| `tt-video` | Rohmaterial holen, schneiden, Vorschau, Karussell, ausliefern |
| `tt-posting` | heute posten, Posting-Paket, Kommentare beantworten |
| `tt-analyse` | Zahlen auswerten, Wochenbericht, KPI-Gates |
| `tt-live` | Shop-LIVE vorbereiten und auswerten |

## Feste Regeln

- CRP-Videos: über 60 Sek. (die Pipeline sorgt für mind. 65 Sek.), original, ohne Produktlink.
  Persönliches Konto, kein Business-Konto.
- Shop-Inhalte: Caption beginnt mit „Werbung“, Schalter „Kommerzielle Inhalte offenlegen“, nur selbst
  getestete Produkte.
- Biozide: Pflichtsatz „Biozidprodukte vorsichtig verwenden. Vor Gebrauch stets Etikett und
  Produktinformationen lesen.“ Keine Begriffe wie „ungiftig“, „unschädlich“, „umweltfreundlich“.
- Chemie: immer Sicherheitshinweis (Handschuhe, lüften, nie Chlor mit Säure mischen).
- Keine erfundenen Testergebnisse, Rabatte oder Verknappung. Platzhalter `[…]` bleiben, bis der Nutzer echte
  Werte liefert; `render` verweigert Videos mit Platzhaltern.
- KI-Stimme → beim Posten als KI-generiert kennzeichnen. Eigene Stimme wird bevorzugt.
- Claude postet, kommentiert oder automatisiert nie etwas im TikTok-Konto.
- Look: gelbe Handschuhe, gelbe Text-Boxen (#FFD400), Schrift Inter ExtraBold, Schlusssatz „Sauber getestet.“

## Fakten (Stand 10/2026 – vor wichtigen Entscheidungen neu prüfen)

- CRP: 18+, 10.000 Follower, 100.000 Views in 30 Tagen, Deutschland berechtigt. Erfahrungswerte DE: ca.
  0,40–0,80 € pro 1.000 qualifizierte Views.
- Shop-Affiliate: Follower-Schwelle laut Quellen 1.000–5.000 (im Konto prüfen), Provision meist 10–20 %,
  berechnet auf Umsatz abzüglich Erstattungen, Gutschrift nach dem Rückgabefenster.
- Unklar, ob Videos mit Produktlink CRP-Geld bringen → CRP- und Shop-Videos werden getrennt geplant.
- Österreich: TikTok Shop dort seit 15.06.2026; CRP laut Recherche nicht verfügbar. Das Land des TikTok-
  Kontos (Wohnsitz) entscheidet, welche Programme gelten – beim Nutzer klären, bevor Pläne angepasst werden.

## Umgebung

- Cloud-Netzwerk: Für Dropbox-Downloads (Clips) und die KI-Stimme braucht die Umgebung Netzwerkzugriff
  „Custom“ mit `*.dropboxusercontent.com`, `content.dropboxapi.com`, `huggingface.co`, `*.huggingface.co`,
  `*.hf.co` plus Standardliste der Paketmanager. Fehlt das, enden Downloads mit 403 → Nutzer bitten, nicht umgehen.
- KI-Stimme in der Cloud: Setup-Skript `tools/cloud-setup.sh` installiert Piper + Stimme nach `/opt/tt-stimmen`.
- Lokal: Python 3.10+, ffmpeg mit libass, Pillow. Optional `pip install piper-tts` für die KI-Stimme.
- Große Mediendateien nie committen (siehe `.gitignore`).

## Befehle

```
python3 tools/ttvideo/tt.py status
python3 tools/ttvideo/tt.py pruefen ID…
python3 tools/ttvideo/tt.py drehliste ID… [--ausgabe DATEI]
python3 tools/ttvideo/tt.py vorschau ID…
python3 tools/ttvideo/tt.py stimme ID [--aufnahme DATEI | --tts]
python3 tools/ttvideo/tt.py render ID… [--klein] [--luecken-erlauben]
python3 tools/ttvideo/tt.py karussell ID
python3 tools/produkte.py
python3 tools/analyse.py [--tage 14]
```
