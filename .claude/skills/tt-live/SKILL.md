---
name: tt-live
description: Bereitet ein gesichtsloses TikTok-Shop-LIVE im Haushalt-Business vor – Ablaufplan mit Minuten, Produktreihenfolge, Sprechzettel pro Produkt, Live-Tests, Antworten auf typische Fragen, Pflichthinweise – und wertet es danach aus. Nutzen bei „LIVE“, „Livestream“, „Shop-LIVE vorbereiten“, „was mache ich im Live“.
---

# Shop-LIVE (nur Hände, kein Gesicht)

Antworte auf Deutsch. Voraussetzung: LIVE und Shop-LIVE sind im Konto freigeschaltet (Schwellen im Konto
prüfen). Kamera von oben auf den Tisch, Ansteckmikro, gelbe Handschuhe, gutes Licht.

## Ablaufplan erstellen (60–90 Min.)

Aus `daten/produkte.csv` (Status „Aktiv“) und dem letzten Wochenbericht die 3–5 besten Produkte wählen,
dann als `content/live-<datum>.md` schreiben:

| Minute | Block | Inhalt |
|---|---|---|
| 0–5 | Start | Thema in einem Satz, worum es heute geht, was live getestet wird |
| 5–20 | Produkt 1 (Bestseller) | Problem zeigen → live testen → ehrliche Einschränkung → Preis → Produkt anpinnen |
| 20–35 | Produkt 2 | wie oben |
| 35–45 | Fragen-Runde | Kommentare beantworten, Produkt 1 nochmal zeigen |
| 45–60 | Produkt 3 + Wiederholung | wie oben, am Ende Überblick aller Produkte |

Pro Produkt einen Sprechzettel: 3 Fakten aus dem eigenen Test, 1 Einschränkung, Preis, Antworten auf
die 3 häufigsten Fragen (aus Kommentaren der Videos).

## Regeln

- Nur getestete Produkte, keine erfundene Verknappung („nur noch 3 Stück“) und keine erfundenen Rabatte.
- Bei Chemie: Sicherheitshinweise live sagen. Biozide: Pflichtsatz einblenden.
- Kein Gesicht, keine persönlichen Daten im Bild (Post, Adressen, Spiegelungen).

## Danach

Umsatz, Zuschauer, Bestellungen pro Produkt erfragen (Screenshot) → unten in `content/live-<datum>.md`
eintragen. Bestes Produkt → mehr Videos (Skill **tt-skript**), schwächstes → aus dem nächsten LIVE nehmen.
