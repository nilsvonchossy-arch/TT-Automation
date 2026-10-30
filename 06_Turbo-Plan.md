# 06 · Analyse & Turbo-Plan: so schnell wie möglich zu 1.000 € pro Tag

**Stand:** 30.10.2026 · Baut auf [05_Monetarisierung-und-Rechnung.md](05_Monetarisierung-und-Rechnung.md) auf.
Geldquellen weiterhin **nur** Creator Rewards Program (CRP) und TikTok Shop.

---

## Kurzfassung

1. **Der Engpass ist nicht die Idee**, sondern drei Dinge: die Zeit bis zur Shop-Freischaltung, die Menge an
   Videos, die du produzieren kannst, und der Wert pro 1.000 Shop-Views (Conversion).
2. **Claude übernimmt rund 60 % deiner Arbeitszeit:** Skripte, Produktbewertung, Drehlisten, Schnitt,
   Untertitel, Cover, Posting-Pakete, Kommentar-Antworten, LIVE-Ablauf und Analyse. Du filmst, sprichst ein,
   postest und gehst live.
3. **Damit schaffst du 5 Posts pro Tag mit gut 3 Stunden täglich** statt mit rund 8 Stunden.
4. **Der stärkste Hebel ist der Wert pro 1.000 Shop-Views:** von 3,00 € auf 6,50 € (höhere Provision,
   Bundles, bessere Conversion). Das senkt die nötige Reichweite für 1.000 €/Tag um rund 40 %.
5. **Turbo-Zeitplan:** erste Provisionen ab Woche 3, ca. 250 €/Tag im Januar, **ca. 1.000 €/Tag nach 5–7
   Monaten (März bis Mai 2027, Frühjahrsputz-Saison)** – wenn die KPI-Gates erreicht werden. Der Basisplan
   aus 05 brauchte 10–12 Monate. Garantieren kann das niemand; virale Treffer beschleunigen, planbar sind sie nicht.

---

## 1. Was heute schon fertig ist

| Baustein | Stand |
|---|---|
| 17 drehfertige Skripte (S01–S10, T01–T07) | `content/<ID>/video.json`, alle automatisch geprüft |
| Drehliste Woche 1, sortiert nach Ort | [content/drehliste-woche-1.md](content/drehliste-woche-1.md) |
| Schnitt-Pipeline: Clips + Aufnahme → fertiges Video | `tools/ttvideo/tt.py`, Selbsttest bestanden |
| Vorschau-Animatics (zeigen, was wie lange gedreht wird) | `tt.py vorschau <ID>` |
| Foto-Karussells für den Shop | `tt.py karussell <ID>`, Beispiel F01 |
| Produktbewertung mit „€ pro 1.000 Views“ | `tools/produkte.py`, 15 Kandidaten in `daten/produkte.csv` |
| Wochenanalyse mit Gewinnern, Diagnose, Hochrechnung | `tools/analyse.py` |
| 7 Skills, mit denen Claude die Schritte übernimmt | `.claude/skills/` |

---

## 2. Engpass-Analyse

Umsatz entsteht entlang einer Kette: **Videos pro Tag × Views pro Video × freigeschaltete Geldquelle ×
Wert pro 1.000 Views.** Die langsamste Stelle bestimmt das Tempo.

| # | Engpass | Warum er bremst | Lösung im Turbo-Plan |
|---|---|---|---|
| 1 | **Shop-Freischaltung** (laut Quellen 1.000–5.000 Follower) | Vorher bringen Shop-Views 0 €. Ein Shop-View ist ca. 10× so viel wert wie ein CRP-View. | Monat 1 komplett auf Follower optimieren: 3 Posts/Tag ab Tag 1, Serien, „Teil 2“, Kommentar-Antworten |
| 2 | **Produktionsmenge** | Ein Video kostet von Hand ca. 90 Minuten. Bei 5 Videos am Tag ist das nicht durchzuhalten. | Pipeline + Claude: für dich bleiben ca. 33 Minuten pro Video (Dreh, Stimme, Posten) |
| 3 | **Trefferquote** | Welches Video viral geht, ist Zufall mit Statistik. | Mehr Versuche, schneller lernen: tägliche Posts, wöchentliche Analyse, Gewinner-Remakes innerhalb von 7 Tagen |
| 4 | **Conversion** (€ pro 1.000 Shop-Views) | Bei gleicher Reichweite liegen zwischen schwach und stark 361 € bzw. 2.009 € pro Tag (siehe 05). | Produkte per Ranking wählen, ehrliche Tests, Produkt in Sek. 0–2, Preis nennen, Bundles, gezielte Kooperationen |
| 5 | **CRP-Freischaltung** (10.000 Follower, 100.000 Views) | CRP bringt nur ca. 0,30 € pro 1.000 Views. | Nebenmotor. Alle CRP-Videos sind ab Tag 1 über 65 Sek., es muss nichts umgestellt werden. |
| 6 | **Cashflow** | Provisionen kommen erst nach dem Rückgabefenster. | 1 Monat Puffer einplanen |
| 7 | **Deine Energie** | Ein ausgebranntes Konto wächst nicht. | Batching nach Ort, Sonntag frei, immer 5 Videos Vorrat |

---

## 3. Die Mathematik der Geschwindigkeit

Für 1.000 €/Tag müssen die Shop-Videos den Großteil liefern, ca. 750–800 €. Wie viel Reichweite das braucht,
hängt fast nur am **Wert pro 1.000 Shop-Views**:

| Wert pro 1.000 Shop-Views | Shop-Views pro Tag für 750 € |
|---|---|
| 3,00 € (Basis aus 05) | 250.000 |
| 4,50 € | 167.000 |
| **6,50 € (Turbo-Ziel)** | **115.000** |
| 10,00 € (alle Hebel ausgereizt) | 75.000 |

**So entstehen 6,50 €:** 34,90 € Bundle × 20 % Provision = 6,98 €, abzüglich 10 % Retouren = 6,28 € pro
Bestellung. 1,8 % Klickrate × 5,8 % Kaufrate = 1,04 Bestellungen pro 1.000 Views → ca. 6,50 €.

### Turbo-Zielbild (Monat 5–7)

| Säule | Volumen | Rechnung | €/Tag |
|---|---|---|---|
| CRP | 3 Langvideos/Tag → 300.000 Views/Tag | 300.000 × 60 % × 0,50 € ÷ 1.000 | 90 € |
| Shop-Videos + Karussells | 4 Videos/Tag + 3 Karussells/Woche → 125.000 Views/Tag | 125.000 × 6,50 € ÷ 1.000 | 813 € |
| Shop-LIVE | 4×/Woche, Ø 1.000 € Umsatz, 20 % Provision | 1.000 € × 20 % × 4 ÷ 7 | 114 € |
| **Summe** | **425.000 Views/Tag** | | **ca. 1.017 €** |

Der Basisplan brauchte 700.000 Views/Tag. Der Turbo-Plan braucht **39 % weniger Reichweite**, weil jeder
Shop-View mehr bringt.

---

## 4. Turbo-Zeitplan

| Phase | Zeitraum | Posts/Tag | Views/Tag (CRP + Shop) | € pro 1.000 Shop-Views | LIVE | €/Tag (realistisch) |
|---|---|---|---|---|---|---|
| 0 · Setup | 30.10.–01.11.2026 | – | – | – | – | 0 € |
| 1 · Follower-Sprint | 02.11.–15.11. | 3 | 10.000–40.000 | – | – | 0 € |
| 2 · Shop-Start + Black Week | 16.11.–01.12. | 3–4 + 2–3 Karussells/Woche | 40.000 (30.000 + 10.000) | 3,00 € | – | ca. 30 € |
| 3 · Weihnachten & Ausmisten | Dez. 2026–Jan. 2027 | 5 (3 + 2) | 150.000 (100.000 + 50.000) | 4,00 € | 2×/Woche, 600 €, 15 % | ca. 255 € |
| 4 · Skalierung | Feb. 2027 | 6 (3 + 3) | 250.000 (170.000 + 80.000) | 4,50 € | 3×/Woche, 700 €, 18 % | ca. 465 € |
| 5 · Frühjahrsputz-Peak | März–Mai 2027 | 7 (3 + 4) + 3 Karussells/Woche | 425.000 (300.000 + 125.000) | 6,50 € | 4×/Woche, 1.000 €, 20 % | ca. 1.017 € |

Rechenweg wie in 05 (CRP: 0,30 € pro 1.000 Views, ab Dezember). Phase 3: 30 € + 200 € + 26 € · Phase 4:
51 € + 360 € + 54 € · Phase 5: 90 € + 813 € + 114 €.

**Warum die Saison hilft:** November–Februar Schimmel und Kondenswasser, Dezember Black Week und
Weihnachtsputz, Januar Ausmisten und Ordnung, März–April Frühjahrsputz – der Höhepunkt des Jahres für
Putzthemen fällt genau in Phase 5.

### KPI-Gates: Erst skalieren, wenn das Gate erreicht ist

| Gate | Spätestens | Bedingung | Wenn nicht erreicht |
|---|---|---|---|
| G1 · Shop frei | 15.11.2026 | Follower-Schwelle für Shop-Affiliate erreicht | Sprint um 2 Wochen verlängern, mehr Serien und Kommentar-Antworten, Hooks laut Analyse tauschen |
| G2 · CRP frei | 01.12.2026 | 10.000 Follower + 100.000 Views in 30 Tagen | CRP später, Shop läuft weiter |
| G3 · Shop funktioniert | 31.12.2026 | Klickrate ≥ 1,5 %, Kaufrate ≥ 4 %, 3 Produkte mit Verkäufen | Produkte laut Ranking wechseln, Produkt früher zeigen |
| G4 · skalierbar | 31.01.2027 | 150.000 Views/Tag, ≥ 4,00 € pro 1.000 Shop-Views, LIVE ≥ 600 € | nicht mehr Posts, erst Conversion verbessern |
| G5 · Zielkurs | 28.02.2027 | 250.000 Views/Tag, ≥ 4,50 € pro 1.000 Shop-Views, erste 20-%-Kooperation | Plan um 1–2 Monate strecken |

Das Analyse-Tool prüft diese Werte jede Woche (Skill `tt-analyse`).

---

## 5. Arbeitsteilung: Was Claude übernimmt

| Schritt | Claude | Du |
|---|---|---|
| Wochenplan & Themen | komplett, aus Analyse + Saison | freigeben |
| Skripte, Hooks, Captions, Hashtags | komplett, automatisch geprüft | gegenlesen |
| Produktsuche | Recherche, Ranking, Shop-Skripte, Sample-Anfragen | Screenshots aus dem Marktplatz, Samples bestellen |
| Drehliste & Vorschau | komplett, nach Ort sortiert | ansehen |
| Dreh | – | Hände, Produkte, Vorher/Nachher |
| Voiceover | Text mit Pausen-Markierung; KI-Stimme optional | einsprechen (empfohlen) |
| Schnitt, Untertitel, Cover, Lautstärke | komplett | – |
| Qualitätskontrolle | automatisch + Sichtprüfung | kurz ansehen |
| Posten | Posting-Paket mit Checkliste | hochladen, Produkt verlinken |
| Kommentare | Antworten + Kommentar-Antwort-Videos | einfügen und posten |
| LIVE | Ablaufplan, Sprechzettel, Auswertung | live gehen |
| Analyse | Wochenbericht + Entscheidungen | Statistik-Screenshots schicken |

### Zeitbedarf bei 5 Videos pro Tag (35 pro Woche)

| | ohne Claude | mit Claude |
|---|---|---|
| pro Video | ca. 90 Min. (Skript 15, Dreh 20, Stimme 5, Schnitt 35, Cover/Caption 10, Posten 5) | ca. 33 Min. (Dreh 20, Stimme 5, Kontrolle 3, Posten 5) |
| plus Kommentare, Produkte, Analyse | ca. 4,5 Std./Woche | ca. 3 Std./Woche |
| **pro Woche** | **ca. 57 Std.** | **ca. 22 Std. (gut 3 Std./Tag)** |

---

## 6. So arbeiten wir zusammen

```
Montag      Statistik-Screenshots  →  Analyse + Wochenplan + Skripte + Drehliste + Vorschau
Dienstag    Marktplatz-Screenshots →  Produkt-Ranking + Shop-Skripte + Sample-Anfragen
Mi + Sa     Dreh nach Drehliste     →  Upload in Dropbox  →  fertige Videos + Posting-Pakete aufs Handy
Täglich     posten nach Paket       →  Kommentare einfügen →  Antworten + Kommentar-Antwort-Videos
Ab Januar   „Bereite mein LIVE vor“ →  Ablaufplan + Sprechzettel
```

**Sätze, die du einfach in den Chat schreiben kannst:**

| Du schreibst | Claude macht (Skill) |
|---|---|
| „Plane Woche 2“ | Analyse, Plan, Skripte, Drehliste, Vorschau (`tt-woche`) |
| „Schneide S01 bis S06“ | Rohmaterial holen, Stimme teilen, rendern, prüfen, schicken (`tt-video`) |
| „Hier sind Produkte aus dem Marktplatz“ + Screenshots | Ranking, Empfehlung, Shop-Skripte (`tt-produktsuche`) |
| „Was poste ich heute?“ | Posting-Pakete mit Uhrzeit und Checkliste (`tt-posting`) |
| „Hier sind Kommentare“ | Antworten + neue Kommentar-Antwort-Videos (`tt-posting`, `tt-skript`) |
| „Hier sind meine Zahlen“ + Screenshots | Wochenbericht, Gewinner, Remakes, Gate-Check (`tt-analyse`) |
| „Bereite mein LIVE am Freitag vor“ | Ablaufplan und Sprechzettel (`tt-live`) |

### Wochenrhythmus

| Tag | Du | Claude |
|---|---|---|
| Montag | Statistik-Screenshots (10 Min.), Videos posten | Analyse, Plan, Skripte, Drehliste, Vorschau |
| Dienstag | Marktplatz-Screenshots (15 Min.), Samples bestellen, posten | Ranking, Shop-Skripte, Sample-Anfragen |
| Mittwoch | kurzer Drehtag (2 Std.) + einsprechen, posten | Schnitt nach dem Upload |
| Donnerstag–Freitag | posten, Kommentare | Posting-Pakete, Antworten, Kommentar-Antwort-Videos |
| Samstag | großer Drehtag (4 Std.) + einsprechen, posten | Schnitt nach dem Upload |
| Sonntag | frei – die Videos sind vorproduziert und eingeplant | – |

---

## 7. Die 10 Turbo-Hebel (nach Wirkung)

1. **3 Posts pro Tag ab Tag 1** statt 2: mehr Versuche, Shop-Freischaltung früher.
2. **Serien statt Einzelvideos** (Teil 1/2/3, 7-Tage-Challenge, Adventskalender): bringen Follower, nicht nur Views.
3. **Kommentar-Antwort-Videos:** Claude schreibt sie in Minuten, sie bauen Community und liefern Themen.
4. **Gewinner innerhalb von 7 Tagen neu schneiden** (neuer Hook, neue Reihenfolge) – die schnellste Art, Reichweite zu wiederholen.
5. **Ein Gewinnerprodukt = 5–10 Videos + 2 Karussells + LIVE**, statt ständig neue Produkte.
6. **Foto-Karussells:** 10 Minuten Aufwand, nur Fotos – 2–3 pro Woche zusätzlich (Shop).
7. **Gezielte Kooperationen:** nach ca. 20 Verkäufen höhere Provision verhandeln (Vorlage im Skill `tt-produktsuche`).
8. **Bundles und Sets** statt Einzelteile: höherer Warenkorb, gleiche Arbeit.
9. **Saison vorproduzieren:** Themen 2–3 Wochen vor dem Peak drehen (Frühjahrsputz ab Mitte Februar).
10. **LIVE ab Januar:** zuerst 2×/Woche 60 Minuten, nur Hände.

---

## 8. Sofort-Checkliste (die nächsten 72 Stunden)

1. **Heute, Fr 30.10. (30 Min.):** Persönliches TikTok-Konto anlegen (kein Business-Konto), Name, Bio und Logo aus
   [01_Nischen-Analyse.md](01_Nischen-Analyse.md). Zwei Tage je 30 Minuten Putz-Videos ansehen und kommentieren.
2. **Heute:** Dropbox-Ordner `TT-Automation/rohmaterial/` anlegen, darin ein Unterordner pro Video-ID.
3. **Sa 31.10. vormittags:** Material für Woche 1 besorgen (Liste in der Drehliste) + gelbe Handschuhe, Stativ, Licht, Ansteckmikro.
4. **Sa 31.10. nachmittags + So 01.11.:** Drehtag nach [content/drehliste-woche-1.md](content/drehliste-woche-1.md) – Ort für
   Ort (Bad, Fenster, Küche, Wäsche, Wohnung, Tisch).
5. **Pro Video:** Sprechertext in einem Durchgang aufnehmen, **2 Sekunden Pause zwischen den Abschnitten**.
6. **Upload** in den Dropbox-Ordner, dann im Chat: **„Schneide S01 bis S06“**.
7. **Mo 02.11., 18:00:** erster Post (S01), nach dem Posting-Paket.

---

## 9. Was Claude nicht übernehmen kann

| Schritt | Warum |
|---|---|
| Filmen | Claude hat keinen Zugang zu deiner Wohnung und deinen Produkten. |
| Posten, Produktlinks, Kommentare im Konto | Geht nur in der TikTok-App. Automatisierte Konten verstoßen gegen die Regeln und gefährden alles. |
| LIVE gehen, Samples bestellen | Nur über dein Konto. |
| Einsprechen | Möglich mit KI-Stimme, aber deine Stimme wirkt glaubwürdiger und verkauft besser. Die KI-Stimme muss gekennzeichnet werden. In dieser Cloud-Umgebung blockiert die Netzwerk-Richtlinie den Download der Stimme (huggingface.co); lokal oder nach Freigabe funktioniert sie. |
| Gewerbe, Steuern, Verträge | Gewerbeanmeldung und Steuerberatung machst du. |

---

## 10. Risiken beim Tempo und Gegenmaßnahmen

| Risiko | Gegenmaßnahme |
|---|---|
| Qualität sinkt bei Masse | feste Vorlagen, automatische Prüfung, KPI-Gates statt blind mehr posten |
| Ähnliche Videos werden als Duplikat gewertet | Remakes immer mit neuem Hook, neuer Reihenfolge, neuem Einstieg |
| Ausbrennen | Drehtage nach Ort bündeln, Sonntag frei, 5 Videos Vorrat |
| Kontosperre | keine Bots, keine gekauften Follower, keine Automatisierung im Konto |
| Produkt oder Seller fällt aus | immer mindestens 5 aktive Produkte, Seller-Bewertung prüfen |
| Provisionen kommen verzögert | 1 Monat Puffer |
| Regeln bei CRP oder Shop ändern sich | zwei Motoren, Zahlen monatlich prüfen |

---

## 11. Turbo-Optionen für später (nur wenn die Gates erreicht sind)

1. **Zweiter Account** in einer Schwester-Nische (z. B. Küche & Ordnung) ab Phase 4 – vorher die Regeln für
   mehrere Konten bei CRP und Shop prüfen. Die Pipeline und die Skills funktionieren für beide Konten.
2. **Eigenes Produkt als TikTok-Shop-Seller** (ab ca. Monat 6, bleibt im TikTok Shop): Die Marge pro
   Verkauf ist meist 2–4× höher als die Provision, und andere Creator können dein Produkt verkaufen.
   Voraussetzungen: Gewerbe, Seller-Verifizierung, Produktsicherheit nach EU-Verordnung (GPSR),
   Verpackungsregister (LUCID). Bei Elektronik zusätzlich CE, Elektro- und Batterieregistrierung, bei
   Reinigungsmitteln Gefahrstoffkennzeichnung und Detergenzienverordnung. Deshalb mit einem einfachen
   Produkt ohne Chemie und ohne Elektronik starten, z. B. einem Fugenbürsten-Set.

---

## Quellen (Websuche 29.10.2026)

Mehrere Seiten waren in dieser Cloud-Umgebung nicht direkt abrufbar (Netzwerk-Richtlinie). Die folgenden
Angaben stammen aus Suchergebnissen und sind Schätzungen von Drittanbietern – vor Entscheidungen prüfen.

- Haushalt (inkl. Haushaltsgeräte) war laut Lengow/Kalodata-Schätzung die umsatzstärkste Kategorie im deutschen
  TikTok Shop (ca. 17 % des Umsatzes, 90 Tage bis 09.07.2026); Haushalt hatte auch die meisten Shop-Karussells
  in Deutschland. Gefunden über: [onlinemarktplatz.de](https://onlinemarktplatz.de/292790/tiktok-haushaltsprodukte/),
  [FastMoss Blog](https://www.fastmoss.com/blog/tiktok-shop-europe-top-products-april-2026/)
- Provisionen meist 10–20 %, Berechnung auf Umsatz abzüglich Erstattungen:
  [ecom-tools.de](https://ecom-tools.de/tiktok-shop-deutschland/),
  [valueyournetwork.com](https://www.valueyournetwork.com/de/tiktok-shop-europa-creator/),
  [socialk.it](https://socialk.it/de/blog/tiktok-affiliate-program-guide)
- Analyse-Tools für Produktdaten (kostenpflichtig, mit Deutschland-Filter):
  [Kalodata vs. FastMoss](https://entreresource.com/fastmoss-vs-kalodata/)
- CRP-Voraussetzungen und RPM: siehe Quellen in [05_Monetarisierung-und-Rechnung.md](05_Monetarisierung-und-Rechnung.md)
