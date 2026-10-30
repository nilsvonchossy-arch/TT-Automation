---
name: tt-posting
description: Bereitet das tägliche Posten im Haushalt-TikTok-Business vor – welche Videos heute zu welcher Uhrzeit, Posting-Paket mit Caption, Hashtags, Werbekennzeichnung, Produktlink, KI-Label und erstem Kommentar – und beantwortet Kommentare (Antwortvorschläge, Ideen für Kommentar-Antwort-Videos). Nutzen bei „was poste ich heute“, „Caption“, „Posting-Paket“, „Kommentare beantworten“ oder wenn der Nutzer Kommentare einfügt.
---

# Posten vorbereiten & Kommentare

Antworte auf Deutsch. Du postest nie selbst – du lieferst alles fertig, der Nutzer postet in der App.

## Heute posten

1. Slots für heute aus `content/plan-woche-<KW>-<KONTO>.md` (ein Plan pro Konto) bzw.
   `04_30-Tage-Posting-Plan.md` lesen (A 12:30 · B 18:00 · C 20:30; nach 14 Tagen an die Follower-Aktivität
   anpassen). Bei zwei Konten pro Video das Konto nennen – der Nutzer muss in der App das richtige öffnen.
2. Fehlt ein Posting-Paket: `python3 tools/ttvideo/tt.py render <ID>` (Skill **tt-video**).
3. Dem Nutzer pro Video schicken: Video, Cover, `export/<ID>_posting.md`.

## Pflicht-Checkliste (steht auch im Posting-Paket)

| Fall | Pflicht |
|---|---|
| Shop-Video / Karussell | Produkt verlinken (orangener Warenkorb) · Schalter „Kommerzielle Inhalte offenlegen“ · Caption beginnt mit „Werbung“ |
| CRP-Video | kein Produktlink, keine Werbung, Länge über 60 Sek. |
| KI-Stimme benutzt | Label „KI-generiert“ setzen |
| Musik | nur aus der kommerziellen Musikbibliothek von TikTok |
| Immer | Suchbegriff in der Caption, ersten Kommentar setzen und anpinnen, 30 Min. aktiv bleiben |

## Kommentare

Der Nutzer fügt Kommentare ein (Text oder Screenshot). Du lieferst:
1. Kurze, freundliche Antworten auf Deutsch (max. 2 Sätze, keine Gesundheits- oder Heilversprechen,
   bei Chemie-Fragen Sicherheitshinweis).
2. Die 1–2 besten Fragen als Kommentar-Antwort-Video (K##) → Skill **tt-skript**.
3. Produktfragen („Wo gibt's das?“) → Produkt für Skill **tt-produktsuche** notieren.
Kritik oder Hass: sachlich antworten oder ignorieren, nie streiten.

## Nach 7 Tagen

Um Screenshots der Video-Analysen bitten (Aufrufe, Ø Wiedergabe, Zuschauerbindung, Follower, Produktklicks,
Bestellungen) → Skill **tt-analyse**.
