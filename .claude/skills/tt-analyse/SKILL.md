---
name: tt-analyse
description: Wertet die TikTok-Kennzahlen des Haushalt-Business aus – liest Screenshots oder Zahlen aus TikTok Studio aus, pflegt daten/video-kpis.csv, erstellt den Wochenbericht (Gewinner, Remakes, Diagnose schwacher Videos, Shop-Trichter, Hochrechnung bis 1.000 €/Tag) und prüft die KPI-Gates für die nächste Phase. Nutzen bei „Analyse“, „wie lief die Woche“, „Zahlen“, „Statistiken“ oder Screenshots aus TikTok Studio.
---

# Wochenanalyse

Antworte auf Deutsch.

## 1. Daten eintragen → `daten/video-kpis.csv`

Je Video eine Zeile, Stand ca. 7 Tage nach dem Posten (Spalten siehe Kopf von `tools/analyse.py`).
Aus Screenshots selbst auslesen; fehlende Werte erfragen, nie erfinden. `konto` = DE oder AT, `hook` = Nummer
aus `02_30-Hooks.md` (steht in `content/<ID>/video.json`), `typ` = CRP, SHOP oder REICHWEITE.

## 2. Bericht erstellen

```
python3 tools/analyse.py            # letzte 7 Tage → daten/berichte/wochenbericht-<datum>.md
python3 tools/analyse.py --tage 14
python3 tools/analyse.py --konto AT # ein Bericht pro Konto, wenn zwei Konten laufen
```

## 3. Entscheidungen (dem Nutzer kurz zusammenfassen)

- **Gewinner** → nächste Woche: Remake mit neuem Hook (R##) oder „Teil 2“; Shop-Gewinner → 5 Varianten.
- **Schwache Videos** → Diagnose aus dem Bericht umsetzen (Hook, Mitte, Produkt früher zeigen …).
- **Hook-Typen** mit hoher Bindung häufiger einsetzen, schwache seltener.
- **Shop-Trichter:** Klickrate < 1 % → Produkt in Sek. 0–2 zeigen; Kaufrate < 3 % → Produkt/Preis prüfen.
  Eigene Werte an `tools/produkte.py --klickrate … --kaufrate …` weitergeben.
- **Hochrechnung:** „Bei diesem Wert brauchst du X Views pro Tag“ mit dem Plan in `06_Turbo-Plan.md`
  vergleichen und sagen, ob der Zeitplan hält.

## 4. KPI-Gates (aus `06_Turbo-Plan.md`) prüfen

Erst zur nächsten Phase (mehr Posts, LIVE, Editor, zweiter Account), wenn das Gate erreicht ist. Nicht
erreicht → Ursache benennen und eine Woche gezielt daran arbeiten.

Bericht und CSV committen und pushen. Danach Skill **tt-woche** für den nächsten Wochenplan.
