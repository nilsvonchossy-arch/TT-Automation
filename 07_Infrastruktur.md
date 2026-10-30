# 07 · Infrastruktur: Claude Code, Skills, Befehle, zwei Länder

**Stand:** 30.10.2026

## Kurzantwort

| Frage | Antwort |
|---|---|
| Claude Code, Claude-Projekt oder beides? | **Claude Code ist die Zentrale.** Ein Claude-Projekt ist optional – nur für schnelle Text-Aufgaben unterwegs. |
| Weitere Skills? | Die 8 Skills im Repo decken alles ab (neu: `tt-setup`). Neue Skills erst, wenn sich eine Aufgabe 3× wiederholt. |
| Welche Befehle? | Normale Sätze reichen, Claude wählt den Skill selbst. Mit `/tt-…` erzwingst du einen Skill (Spickzettel unten). |
| Deutschland und Österreich? | Geht – aber jedes Konto braucht einen Inhaber mit Wohnsitz im jeweiligen Land. Technisch ist alles vorbereitet (Abschnitt 6). |

---

## 1. Das Gesamtbild

| Baustein | Wofür | Status |
|---|---|---|
| Claude Code (Cloud) + Repo `TT-Automation` | Zentrale: Skripte, Schnitt, Produkte, Analyse, Skills | ✅ läuft |
| GitHub (privat) | Gedächtnis: Skripte, Pläne, Daten, Skills | ✅ privat, `master` aktuell |
| Dropbox `/TT-Automation/rohmaterial/<ID>/` | Übergabe deiner Clips und Sprachaufnahmen | ✅ Ordner S01–S10, T01–T07 angelegt |
| Cloud-Umgebung (Netzwerk, Setup-Skript) | Downloads aus Dropbox, KI-Stimme | ⬜ du (Schritt 3) |
| Claude-App auf dem Handy | Chat mit Claude Code, fertige Videos empfangen | ✅ |
| TikTok-App | Posten, Produktlinks, LIVE | ⬜ du |
| Claude-Projekt | schnelle Text-Aufgaben | optional |
| Geplante Aufgaben | Montagsplan, tägliche Erinnerung | optional |

**Der Weg eines Videos:** Handy-Kamera → Dropbox-Ordner → Claude Code (Pipeline) → fertiges Video in der
Claude-App → in die Mediathek speichern → TikTok-App.
**Der Weg der Zahlen:** Screenshots aus TikTok Studio → Claude Code → Wochenbericht → nächster Wochenplan.

---

## 2. Claude Code, Claude-Projekt oder beides?

| | Claude Code (Cloud) | Claude-Projekt (claude.ai) |
|---|---|---|
| Videos schneiden | ✅ | ❌ |
| Skripte, Produkte, Zahlen im Repo ändern | ✅ | ❌ nur lesen |
| Skills aus dem Repo | ✅ automatisch | ❌ |
| Rohmaterial aus Dropbox holen | ✅ | ❌ |
| Geplante Aufgaben | ✅ | ❌ |
| Am Handy nutzbar | ✅ (Code in der Claude-App) | ✅ |
| Wissen immer aktuell | ✅ | nur nach Synchronisieren |

**Empfehlung:** Claude Code als einzige Zentrale. Wenn du zusätzlich ein Projekt willst („TT-Büro“), dann mit dem
GitHub-Repo als Projektwissen – für Captions, Kommentar-Antworten und Ideen unterwegs. **Regel:** Alles, was Daten
ändert (Skripte, Produkte, Zahlen, Videos), passiert in Claude Code. Sonst gibt es zwei Wahrheiten.

**Sessions:** Eine Session pro Aufgabe („Montag Planung“, „Mittwoch Schnitt“). Jede neue Session lädt
`CLAUDE.md` und die Skills automatisch. Fertige Videos liegen nur in der Session, in der sie gerendert
wurden – direkt aus der Claude-App speichern.

---

## 3. Einrichtung Schritt für Schritt (einmalig, ca. 30 Minuten)

| # | Schritt | Wer | Status |
|---|---|---|---|
| 1 | GitHub-Repo verbunden, privat, `master` enthält alles | Claude | ✅ |
| 2 | Dropbox verbunden, Ordner `/TT-Automation/rohmaterial/S01…T07` | Claude | ✅ |
| 3 | **Netzwerk der Cloud-Umgebung** (siehe unten) | du | ⬜ |
| 4 | **Setup-Skript** – nur wenn du die KI-Stimme willst | du | ⬜ |
| 5 | Handy-Kamera auf 1080p / 30 fps (statt 4K) – spart Speicher, mehr braucht die Pipeline nicht | du | ⬜ |
| 6 | Dropbox-App: Kamera-Upload aus, Clips manuell in den Ordner der Video-ID laden | du | ⬜ |
| 7 | TikTok-Konto(s) anlegen: persönliches Konto, kein Business-Konto, 2-Faktor-Anmeldung an | du | ⬜ |
| 8 | `.claude/settings.json` mit Erlaubnisliste (weniger Rückfragen) | Claude | ✅ |
| 9 | Geplante Aufgaben (Abschnitt 8) | – | vorerst nicht gewünscht |
| 10 | Erste Session nach den Freigaben: **„/tt-setup“** – ich prüfe alles | du + Claude | ⬜ |

**Schritt 3 – Netzwerk:** Pfeil neben dem Session-Titel → **Edit cloud environment** → **Network access:
Custom** → unter **Allowed domains** eintragen und **„Also include default list of common package managers“**
anhaken:

```
*.dropboxusercontent.com
content.dropboxapi.com
huggingface.co
*.huggingface.co
*.hf.co
```

**Schritt 4 – Setup-Skript:** im selben Dialog unter **Setup script** den **Inhalt** von `tools/cloud-setup.sh`
einfügen – nicht den Dateipfad. Wichtig: Endet ein Setup-Skript mit Fehler, startet keine neue Session mehr,
auch nicht in anderen Projekten derselben Umgebung. Deshalb endet jede Zeile mit `|| true`:

```bash
pip install --break-system-packages --quiet piper-tts || true
mkdir -p /opt/tt-stimmen || true
python3 -m piper.download_voices --download-dir /opt/tt-stimmen de_DE-thorsten-high || true
exit 0
```

Es läuft einmal und wird für neue Sessions zwischengespeichert. Optional sauberer: eine eigene Umgebung
„TT-Automation“ anlegen, damit Netzwerk-Freigaben und Setup-Skript deine anderen Projekte nicht berühren.

**Schritt 8 – Erlaubnisliste** (`.claude/settings.json`), damit Routinebefehle ohne Rückfrage laufen –
bewusst ohne `git push` und ohne Schreib- oder Löschrechte in Dropbox:

```json
{
  "permissions": {
    "allow": [
      "Bash(python3 tools/ttvideo/tt.py *)",
      "Bash(python3 tools/ttvideo/selbsttest.py *)",
      "Bash(python3 tools/produkte.py *)",
      "Bash(python3 tools/analyse.py *)",
      "Bash(ffmpeg *)",
      "Bash(ffprobe *)",
      "Bash(git status *)",
      "Bash(git diff *)",
      "Bash(git log *)",
      "Bash(git add *)",
      "Bash(git commit *)",
      "mcp__Dropbox__list_folder",
      "mcp__Dropbox__download_link",
      "mcp__Dropbox__get_file_metadata"
    ]
  }
}
```

---

## 4. Skills & Befehle (Spickzettel)

| Befehl | Beispiel | Was passiert |
|---|---|---|
| `/tt-setup` | „Prüf die Umgebung“ | Werkzeuge, Selbsttest, Dropbox, Stimme, Git, Konten |
| `/tt-woche` | „Plane Woche 2 für DE und AT“ | Analyse → Plan → Skripte → Drehliste → Vorschau |
| `/tt-skript` | „Schreib ein Remake von S06 mit neuem Hook“ | neues `video.json`, automatisch geprüft |
| `/tt-produktsuche` | „Hier sind 6 Produkte aus dem Marktplatz“ + Screenshots | Ranking, Empfehlung, Sample-Anfrage |
| `/tt-video` | „Schneide S01 bis S06“ | Rohmaterial holen, Stimme teilen, rendern, prüfen, schicken |
| `/tt-posting` | „Was poste ich heute?“ oder Kommentare einfügen | Posting-Pakete, Antworten, Kommentar-Antwort-Videos |
| `/tt-analyse` | „Hier sind meine Zahlen“ + Screenshots | Wochenbericht, Gewinner, KPI-Gates |
| `/tt-live` | „Bereite mein LIVE am Freitag vor“ | Ablaufplan, Sprechzettel |

**Neue Skills:** erst bei echtem Bedarf. Absehbarer Kandidat: `tt-seller` für ein eigenes Produkt im TikTok Shop
(ab Phase 5 im Turbo-Plan). Hooks oder Plugins brauchst du nicht – Recherche dazu:
[08_Werkzeuge-und-Erweiterungen.md](08_Werkzeuge-und-Erweiterungen.md).

### Dein Wochenablauf mit Befehlen

| Tag | Du | Du schreibst |
|---|---|---|
| Montag | Statistik-Screenshots aus TikTok Studio | „Hier sind meine Zahlen“ → danach „/tt-woche“ |
| Dienstag | Screenshots aus dem Affiliate-Marktplatz, Samples bestellen | „Hier sind Produkte“ |
| Mittwoch + Samstag | Drehen, einsprechen, in Dropbox laden | „Schneide S07 bis S12“ |
| Täglich | Posten, Kommentare kopieren | „Was poste ich heute?“ / „Hier sind Kommentare“ |
| Freitag (ab Januar) | LIVE | „/tt-live“ |

---

## 5. Deutschland und Österreich: der eigentliche Unterschied

Der Unterschied ist **nicht das Publikum** – deutschsprachige Videos laufen in Deutschland, Österreich und der
Schweiz. Der Unterschied ist **der Wohnsitz des Konto-Inhabers**. Er entscheidet, welche Programme TikTok
freischaltet, wohin ausgezahlt wird und wo Steuern anfallen. VPN oder Spracheinstellung ändern daran nichts.

| | Konto in Deutschland | Konto in Österreich |
|---|---|---|
| Creator Rewards (CRP) | ✅ verfügbar | ❌ laut Recherche nicht verfügbar |
| TikTok Shop Affiliate | ✅ seit 2025 | ✅ seit 15.06.2026 – neu, weniger Konkurrenz |
| Einwohner im Shop-Markt | ca. 84 Mio. | ca. 9 Mio. |
| Voraussetzung | Wohnsitz DE: Ausweis, Steuerdaten, Auszahlungskonto | Wohnsitz AT |
| Video-Typ für Reichweite | CRP-Langvideo (> 60 Sek., bringt Geld) | Reichweiten-Video (Länge frei, kürzer wächst oft schneller) |
| Steuern, Gewerbe | deutsches Recht | österreichisches Recht |

**Offene Frage mit großer Wirkung:** Ob deutsche Zuschauer über die Produktlinks eines österreichischen Kontos
kaufen können, ist nicht belegt. Wenn nicht, ist der Käufermarkt eines AT-Kontos rund 9-mal kleiner – dann sind
1.000 €/Tag mit AT allein deutlich schwerer, und Möglichkeit B oder C wird wichtig. Das klären wir, sobald das
Shop-Konto freigeschaltet ist (Herkunft der Käufer in der Shop-Statistik, Support des Creator-Centers).

### Was „beides“ legal bedeutet

| Möglichkeit | Wie | Einschätzung |
|---|---|---|
| **A · Du wohnst in AT** | AT-Konto mit Shop AT (Affiliate, Karussells, LIVE), Reichweiten-Videos statt CRP. Im Turbo-Zielbild fehlen dann die ca. 90 €/Tag aus dem CRP – das entspricht rund 14.000 Shop-Views pro Tag mehr. | sofort machbar |
| **B · Zweites Konto in DE** | Nur mit einem Inhaber, der wirklich in DE wohnt (z. B. Partnerin/Partner, Familie, Mitgründer): dessen Ausweis, dessen Auszahlung, schriftliche Vereinbarung, Steuerberatung. Du produzierst mit derselben Pipeline. | gut, wenn es so jemanden gibt |
| **C · Eigenes Produkt (später)** | Als Seller in AT über „Sell Across Europe“ auch nach DE verkaufen; deutsche Creator verkaufen dein Produkt als Affiliates. | legaler Weg in den DE-Markt ohne DE-Wohnsitz, ab Phase 5 |
| **Nicht machen** | DE-Konto mit falscher Adresse, VPN oder fremden Daten | Sperre und einbehaltene Auszahlungen |

### So ist die Infrastruktur für zwei Konten vorbereitet

- **Ein Dreh, zwei Videos:** Original (z. B. `T01` fürs DE-Konto) und Variante `T01-AT` mit neuem Hook und eigener
  Sprachaufnahme. Die Variante nutzt die Clips des Originals (`"rohmaterial_von": "T01"`), in ihren
  Dropbox-Ordner kommt nur die Aufnahme. Nie dasselbe Video 1:1 auf beiden Konten (Duplikat-Erkennung).
- **Drei Video-Typen:** `CRP` (nur DE), `SHOP` (beide, Produkte je Markt), `REICHWEITE` (Wachstumsvideos ohne
  Produktlink, z. B. fürs AT-Konto).
- **Daten getrennt:** `daten/produkte.csv` hat die Spalte `markt` → `python3 tools/produkte.py --markt AT`;
  `daten/video-kpis.csv` hat die Spalte `konto` → `python3 tools/analyse.py --konto AT`.
- **Pläne getrennt:** `content/plan-woche-<KW>-DE.md` und `content/plan-woche-<KW>-AT.md`.
- **Posting-Pakete** zeigen oben das Konto an.

---

## 6. Speicher, Kosten, Sicherheit

| Posten | Empfehlung |
|---|---|
| Claude | Abo mit Claude Code in der Cloud (Pro oder höher). Viele Render-Sessions → Max erwägen. |
| Dropbox | 2 GB gratis reichen nur mit 1080p und Aufräumen nach dem Posten („Räum Woche 1 auf“). Sonst Dropbox Plus (ca. 10–12 €/Monat). |
| GitHub | privat, kostenlos |
| KI-Stimme | Piper, kostenlos (optional) |
| Kalodata / FastMoss | Produktdaten, kostenpflichtig – erst ab Phase 3 sinnvoll |

**Sicherheit:**

- Claude braucht nie Passwörter für TikTok, Dropbox oder Bank.
- 2-Faktor-Anmeldung bei TikTok, Dropbox, GitHub und deinem E-Mail-Konto.
- Das Repo bleibt privat (geprüft ✅).
- Netzwerk nur mit den 5 Domains – „Full“ nur, wenn ich frei im Web lesen soll.
- Auf Screenshots keine Bank-, Ausweis- oder Adressdaten mitschicken.
- Pro TikTok-Konto genau ein Inhaber, Zugangsdaten nie teilen.

---

## 7. Git-Regeln

- Claude committet Routine-Änderungen (Skripte, Pläne, Berichte, Daten, Skills, Doku) direkt auf `master`
  und pusht sie (von dir am 30.10.2026 erlaubt, Regel steht in `CLAUDE.md`). Größere Umbauten an den
  Werkzeugen kündigt Claude vorher kurz an.
- Videos, Clips und Aufnahmen kommen nie ins Repo, nur Text (Skripte, Pläne, Posting-Pakete, Daten).

---

## 8. Geplante Aufgaben (optional – ich richte sie nach deinem Ja ein)

| Aufgabe | Wann | Was passiert |
|---|---|---|
| Wochenplanung | Montag 07:40 | Neue Session mit `tt-woche`: Plan, Skripte, Drehliste; Push-Nachricht aufs Handy |
| Posting-Erinnerung | täglich 11:40 | Liste der heutigen Posts mit Uhrzeit, Konto und Caption |
| Zahlen-Erinnerung | Sonntag 18:40 | Erinnerung, die Statistik-Screenshots der Woche zu schicken |

Geplante Aufgaben verbrauchen Nutzung deines Claude-Abos. Videos können sie nicht erneut schicken – die liegen
nach dem Speichern in deiner Mediathek.
