---
name: tt-produktsuche
description: Findet, bewertet und priorisiert TikTok-Shop-Produkte für Affiliate-Videos im Haushalt-Business – liest Screenshots aus dem Affiliate-Marktplatz aus, pflegt daten/produkte.csv, erstellt das Ranking (€ pro 1.000 Views), schreibt Sample-Anfragen und Provisions-Verhandlungen. Nutzen bei Produktsuche, Samples, Provision, „welches Produkt“, „lohnt sich das“, Screenshots von Produkten oder Shop-Statistiken.
---

# Produktsuche & Bewertung

Antworte auf Deutsch. Nur der Nutzer hat Zugriff auf den Affiliate-Marktplatz in der TikTok-App – du
bewertest, recherchierst und schreibst.

## Ablauf

1. **Daten holen**
   - Bitte um Screenshots der Produktkarten aus dem Marktplatz (Preis, Provision %, Bewertung, verkauft,
     Sample verfügbar, Lieferzeit) oder um kopierte Werte. Screenshots selbst auslesen.
   - Ideen-Quellen: Kommentare unter eigenen Videos („Womit hast du das gemacht?“), offene Zeilen in
     `daten/produkte.csv`, Saison (siehe `tt-woche`), WebSearch „TikTok Shop Deutschland <Kategorie>“.
   - Optional, falls der Nutzer Zugang hat: Kalodata oder FastMoss (kostenpflichtig, Filter Deutschland).
2. **Eintragen** in `daten/produkte.csv` (Spalten siehe Kopf von `tools/produkte.py`). Neue Artikel-ID
   `A##`. `markt` = DE, AT oder DE+AT – je nachdem, in welchem Marktplatz (welchem Konto) das Produkt verfügbar
   ist. `demo_3s` (1–5) selbst einschätzen: Sieht man die Wirkung in 3 Sekunden?
3. **Bewerten:** `python3 tools/produkte.py` → `daten/produkt-ranking.md`; pro Markt
   `python3 tools/produkte.py --markt AT` → `daten/produkt-ranking-at.md`.
   Pflicht: Bewertung ≥ 4,5 · Provision ≥ 12 % · Preis 10–40 € · Demo ≥ 3/5.
4. **Entscheiden:** Top 3 → Samples anfragen. Getestet und gut → Status „Aktiv“, dann Skill **tt-skript**
   (Shop-Video P## + Foto-Karussell F##). Fällt im Test durch → Status „Raus“, Grund in `notizen`.
5. **Gewinnerprodukt** (≥ 20 Verkäufe): 5–10 weitere Videos mit anderen Hooks, 2 Karussells, im LIVE
   zeigen, Provision verhandeln.

## Vorlagen (Platzhalter ausfüllen, Nutzer schickt selbst)

**Sample-Anfrage**
> Hallo [Seller], ich bin Creator im Bereich Haushalt (@[Konto], [Follower] Follower, im Schnitt [Views]
> Views pro Video). Ich teste Produkte ehrlich mit Vorher/Nachher. Ich würde [Produkt] gern in 2–3 Videos
> testen, geplant ist [Video-Idee]. Über ein Sample würde ich mich freuen. Viele Grüße, [Name]

**Provision verhandeln (nach ersten Verkäufen)**
> Hallo [Seller], mit [Produkt] habe ich in [Tage] Tagen [Anzahl] Verkäufe erzielt ([Umsatz] € Umsatz).
> Ich plane [Anzahl] weitere Videos und ein LIVE. Wäre eine gezielte Kooperation mit [20] % Provision möglich?
> Viele Grüße, [Name]

## Regeln

- Nur Produkte verlinken, die der Nutzer selbst getestet hat. Keine Gesundheits- oder Wunderversprechen.
- Elektronik: CE-Kennzeichnung und deutsche Anleitung. Reinigungsmittel: deutsches Etikett mit
  Gefahrenhinweisen. Biozide nur mit Pflichtsatz (siehe `CLAUDE.md`).
- Seller mit Lager in DE/EU bevorzugen (Lieferzeit = Retourenrisiko).
- Zahlen im Ranking sind Annahmen (Klickrate 1,5 %, Kaufrate 5 %). Sobald eigene Werte im Wochenbericht
  stehen, mit `--klickrate` und `--kaufrate` neu rechnen.
