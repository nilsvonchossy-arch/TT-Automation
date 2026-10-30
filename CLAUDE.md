# TT-Automation – Faceless TikTok Business (Haushalt & Clean-Tok)

Ziel: 1.000 € pro Tag, **ausschließlich** über das Creator Rewards Program (CRP) und den TikTok Shop
(Affiliate-Videos, Foto-Karussells, Shop-LIVE). Märkte: Deutschland und Österreich, je Konto (siehe Konten).
Alles auf Deutsch – Dateien und Antworten. Infrastruktur und Befehle: `07_Infrastruktur.md`.

## Rollen

- **Nutzer:** filmt (nur Hände, gelbe Handschuhe, kein Gesicht), spricht ein, postet in der TikTok-App, setzt
  Produktlinks, bestellt Samples, geht LIVE.
- **Claude:** Analyse, Wochenplanung, Skripte, Produktbewertung, Drehlisten, Schnitt, Untertitel, Cover,
  Posting-Pakete, Kommentar-Antworten, LIVE-Ablauf, Wochenberichte.

## Konten

| Konto | Inhaber / Wohnsitz | Programme | Video-Typen |
|---|---|---|---|
| DE | offen – braucht einen Inhaber mit Wohnsitz in Deutschland | CRP + TikTok Shop DE | `CRP`, `SHOP` |
| AT | offen – Inhaber mit Wohnsitz in Österreich | TikTok Shop AT (CRP laut Recherche nicht verfügbar) | `REICHWEITE`, `SHOP` |

- Nutzer (Stand 30.10.2026): Adressen in DE und AT, lebt überwiegend in AT. Vorschlag: Hauptkonto DE (größerer
  Markt + CRP), sofern TikTok die Anmeldung mit den wahrheitsgemäßen Angaben zulässt; AT-Konto ab Woche 3 mit
  Varianten der DE-Gewinner. Steuerberatung (DE/AT) vor der ersten Auszahlung. Entscheidung des Nutzers abwarten.
- Nie zu falschen Angaben, VPN oder Umgehung von Länder-Prüfungen raten.
- Varianten fürs zweite Konto: `<ID>-AT` bzw. `<ID>-DE` mit neuem Hook und eigener Aufnahme; Clips über
  `"rohmaterial_von": "<ID>"`. Nie dasselbe Video 1:1 auf beiden Konten.
- Felder: `video.json` → `konto`; `daten/produkte.csv` → `markt`; `daten/video-kpis.csv` → `konto`.

## Dateien

| Pfad | Inhalt |
|---|---|
| `01_…` bis `08_….md` | Strategie: Nische, Hooks, Skripte, 30-Tage-Plan, Monetarisierung, Turbo-Plan, Infrastruktur, Werkzeuge |
| `content/<ID>/video.json` | Skript als Spezifikation (Abschnitte mit `bild`, `voiceover`, `text`) |
| `content/<ID>/rohmaterial/`, `audio/`, `export/` | Clips + Aufnahme, geteilte Stimme, Ergebnisse (nicht im Repo) |
| `content/F##/karussell.json` | Foto-Karussells für den Shop |
| `content/drehliste-woche-*.md`, `content/plan-woche-*.md` | Drehliste und Plan pro Woche |
| `daten/produkte.csv` → `tools/produkte.py` → `daten/produkt-ranking.md` | Produktbewertung |
| `daten/video-kpis.csv` → `tools/analyse.py` → `daten/berichte/` | Wochenanalyse |
| `tools/ttvideo/tt.py` | Schnitt-Pipeline (ffmpeg + libass + Pillow); Selbsttest `tools/ttvideo/selbsttest.py` |

## IDs

S## Original-Skripte · T## CRP-Themen · P## Shop-Videos (P1–P4 = S07–S10) · R## Remakes ·
K## Kommentar-Antworten · F## Foto-Karussells · A## Produkte (Artikel in `daten/produkte.csv`) ·
`<ID>-AT` / `<ID>-DE` Varianten fürs zweite Konto

## Skills (`.claude/skills/`)

| Skill | Wann |
|---|---|
| `tt-setup` | Infrastruktur prüfen: Werkzeuge, Selbsttest, Dropbox, Stimme, Git, Konten |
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
- REICHWEITE-Videos (Konten ohne CRP, z. B. AT): ohne Produktlink, Länge frei, `min_dauer: null`.
- Shop-Inhalte: Caption beginnt mit „Werbung“, Schalter „Kommerzielle Inhalte offenlegen“, nur selbst
  getestete Produkte.
- Biozide: Pflichtsatz „Biozidprodukte vorsichtig verwenden. Vor Gebrauch stets Etikett und
  Produktinformationen lesen.“ Keine Begriffe wie „ungiftig“, „unschädlich“, „umweltfreundlich“.
- Chemie: immer Sicherheitshinweis (Handschuhe, lüften, nie Chlor mit Säure mischen).
- Keine erfundenen Testergebnisse, Rabatte oder Verknappung. Platzhalter `[…]` bleiben, bis der Nutzer echte
  Werte liefert; `render` verweigert Videos mit Platzhaltern.
- KI-Stimme → beim Posten als KI-generiert kennzeichnen. Eigene Stimme wird bevorzugt.
- Claude postet, kommentiert oder automatisiert nie etwas im TikTok-Konto – auch nicht über Connectoren oder
  Drittanbieter (deren Veröffentlichen-Werkzeuge bleiben aus). Vorplanen in TikTok Studio macht nur der Nutzer.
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
  In die Umgebung gehört der Inhalt des Skripts (jede Zeile mit `|| true`), nie nur der Pfad – ein fehlerhaftes
  Setup-Skript verhindert den Start neuer Sessions. Netzwerk-Freigabe seit 30.10.2026 aktiv: KI-Stimme und
  Dropbox-Download (über `download_link` + `curl`, Prüfsumme stimmte) erfolgreich getestet.
- Marke: Profilbilder in `marke/` (`profilbild_haken.png` empfohlen, `profilbild_text.png`), Name „Sauber
  getestet“, Bio „Putz-Hacks, die wirklich funktionieren 🧽 Ehrlich getestet · Vorher/Nachher“ (74 Zeichen).
- Lokal: Python 3.10+, ffmpeg mit libass, Pillow. Optional `pip install piper-tts` für die KI-Stimme.
- Große Mediendateien nie committen (siehe `.gitignore`).
- Git: Routine-Änderungen (Skripte, Pläne, Berichte, Daten, Skills, Doku) direkt auf `master` committen und
  pushen – vom Nutzer am 30.10.2026 erlaubt. Größere Umbauten an den Werkzeugen vorher kurz ankündigen.
- Geplante Aufgaben (Routinen): vorerst keine – Nutzer hat am 30.10.2026 abgelehnt.
- `.claude/settings.json` erlaubt Routinebefehle ohne Rückfrage (Pipeline, ffmpeg, git ohne push, Dropbox lesen).

## Befehle

```
python3 tools/ttvideo/tt.py status
python3 tools/ttvideo/tt.py pruefen ID…
python3 tools/ttvideo/tt.py drehliste ID… [--ausgabe DATEI]
python3 tools/ttvideo/tt.py vorschau ID…
python3 tools/ttvideo/tt.py stimme ID [--aufnahme DATEI | --tts]
python3 tools/ttvideo/tt.py render ID… [--klein] [--luecken-erlauben]
python3 tools/ttvideo/tt.py karussell ID
python3 tools/produkte.py [--markt DE|AT]
python3 tools/analyse.py [--tage 14] [--konto DE|AT]
```
