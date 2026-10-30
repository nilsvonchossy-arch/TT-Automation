---
name: tt-woche
description: Plant und steuert eine komplette Produktionswoche des Faceless-TikTok-Business (Haushalt & Clean-Tok) – Analyse der Vorwoche, Themen, Skripte, Drehliste nach Ort, Vorschau-Videos, nach dem Upload Schnitt und Posting-Pakete. Nutzen bei „plane die Woche“, „Woche 2“, „was drehe ich als Nächstes“, „Wochenplan“, „neue Woche starten“ oder wenn der Nutzer fragt, was jetzt zu tun ist.
---

# Produktionswoche planen und abarbeiten

Ziel: Der Nutzer filmt, spricht ein und postet. Alles andere erledigst du. Antworte auf Deutsch.

## 0. Lage erfassen (immer zuerst)

1. `CLAUDE.md` lesen (Regeln, IDs, Grenzen).
2. Heutiges Datum → Tag im Plan bestimmen. Tag 1 = Mo. 02.11.2026 (siehe `04_30-Tage-Posting-Plan.md`).
   Nach Tag 30 gilt die Phase aus `06_Turbo-Plan.md` (Posts pro Tag, Shop-Anteil, LIVE).
3. `python3 tools/ttvideo/tt.py status` – was ist fertig, was fehlt (Stimme, Clips, Export)?
4. Neuesten Bericht in `daten/berichte/` lesen. Gibt es neue Zahlen in `daten/video-kpis.csv`, zuerst
   den Skill **tt-analyse** ausführen.

## 1. Wochenplan festlegen

- Slots der nächsten 7 Tage aus dem Posting-Plan bzw. der aktuellen Phase nehmen.
- Anpassen nach Analyse: Gewinner → Remake (neuer Hook) oder „Teil 2“; Shop-Gewinner → 5 Varianten;
  Hook-Typen mit schwacher 3-Sekunden-Bindung meiden.
- Mischung pro Woche: ca. 60 % CRP-Langvideos, 30 % Shop-Videos, 10 % Kommentar-Antworten, dazu 2–3
  Foto-Karussells (Shop) sobald der Shop freigeschaltet ist.
- Saison beachten: Nov–Feb Schimmel/Kondenswasser/Heizung, Dez Weihnachtsputz & Black Week, Jan Ausmisten &
  Ordnung, März–April Frühjahrsputz, Mai Balkon/Grill.
- Pro Konto ein Plan: `content/plan-woche-<KW>-DE.md` bzw. `-AT.md` (welche Konten aktiv sind: `CLAUDE.md`,
  Abschnitt Konten). Tabelle Datum | Slot | ID | Titel | Motor | Status.
- Zwei Konten: aus einem Dreh zwei Videos – Original plus Variante `<ID>-AT`/`-DE` (Skill **tt-skript**). Das
  Konto mit CRP bekommt das Original, die Variante erscheint frühestens einen Tag später.

## 2. Inhalte vorbereiten

1. Für jeden Slot ohne `content/<ID>/video.json`: Skill **tt-skript** (Skript schreiben + prüfen).
2. Shop-Slots ohne festes Produkt: Skill **tt-produktsuche**.
3. Sammel-Drehliste nach Ort:
   `python3 tools/ttvideo/tt.py drehliste <IDs…> --ausgabe content/drehliste-woche-<KW>.md`
4. Vorschau (Animatic) für 2–3 neue Formate: `python3 tools/ttvideo/tt.py vorschau <ID>`
5. Dem Nutzer schicken (SendUserFile, status „normal“): Drehliste + Vorschau-Videos. Dazu kurz: Material,
   Drehtag, Upload-Ordner.

## 3. Nach dem Upload

- Für jedes Video Skill **tt-video** (Rohmaterial holen → Stimme teilen → rendern → prüfen → schicken).
- Danach Skill **tt-posting** (Posting-Pakete, Reihenfolge, Uhrzeiten).
- Status in `content/plan-woche-<KW>.md` aktualisieren, committen und pushen.

## Grenzen

- Nie selbst auf TikTok posten, kommentieren, folgen oder Konten automatisieren (Regelverstoß, Kontorisiko).
- Keine Produkte empfehlen, die der Nutzer nicht selbst getestet hat. Platzhalter wie `[eigener Testwert]`
  bleiben stehen, bis echte Werte vorliegen.
- Zahlen und Fristen zu CRP/Shop vor wichtigen Entscheidungen neu prüfen (WebSearch) – sie ändern sich.
