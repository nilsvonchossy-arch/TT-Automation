---
name: tt-skript
description: Schreibt drehfertige TikTok-Skripte für das Haushalt-Business als content/<ID>/video.json – CRP-Langvideos (über 60 Sek.), Shop-Produktvideos, Remakes mit neuem Hook, „Teil 2“-Folgen und Kommentar-Antwort-Videos – und prüft sie automatisch. Nutzen, wenn ein neues Video, Skript, Remake, Hook-Tausch, eine Serie oder eine Antwort auf einen Kommentar gebraucht wird.
---

# Skript schreiben

Antworte auf Deutsch. Lies vorher `CLAUDE.md`, `02_30-Hooks.md` (Hooks + Baukasten) und ein fertiges Beispiel,
z. B. `content/S01/video.json`.

## IDs

S## Original-Skripte · T## CRP-Themen · P## Shop-Videos · R## Remakes · K## Kommentar-Antworten ·
F## Foto-Karussells (`karussell.json`). Neue Nummer = höchste vorhandene + 1.

**Zweites Konto (DE/AT):** Variante als `<ID>-AT` bzw. `<ID>-DE` anlegen – Kopie des Originals mit neuem Hook
(Abschnitt 1), anderer Reihenfolge oder neuem Einstieg, dazu `"konto": "AT"` und `"rohmaterial_von": "<ID>"`
(gleiche Clips, eigene Sprachaufnahme). Für Konten ohne CRP: `"motor": "REICHWEITE"`, `"min_dauer": null`.
Welche Programme ein Konto hat, steht in `CLAUDE.md` (Abschnitt Konten).

## Format (`content/<ID>/video.json`)

```json
{
  "id": "T08", "titel": "Ceranfeld richtig putzen", "motor": "CRP", "hook": 7,
  "suchbegriff": "Ceranfeld reinigen", "ort": "Küche", "min_dauer": 65.0,
  "material": ["Ceranfeldschaber", "Spülmittel", "Mikrofasertuch"],
  "produkt": null, "link": null, "posten": null,
  "caption": "Ceranfeld reinigen ohne Kratzer 🍳 …", "hashtags": ["#ceranfeld", "#putzhacks"],
  "hinweise": ["Quelle/Annahmen …"],
  "segmente": [
    {"nr": 1, "bild": "Was man sieht", "voiceover": "Was gesprochen wird.", "text": "TEXT IM BILD",
     "originalton": 0.35, "ausrichtung": "start", "tempo": 1.0, "zoom": true}
  ]
}
```

Segment-Felder: `ausrichtung` start/mitte/ende (welcher Teil eines zu langen Clips genutzt wird, Nachher =
„ende“), `tempo` 2–4 für Zeitraffer, `originalton` 0–1 (Schrubbgeräusche), `zoom` nur beim Hook,
optional `clip` (Dateiname) und `start` (Sekunde im Clip).

## Regeln

**CRP-Video:** 7–8 Abschnitte, 170–200 gesprochene Wörter (≈ 70–80 Sek.), kein Produktlink, keine Werbung.
**Reichweiten-Video:** wie CRP, aber Länge frei (meist 35–60 Sek.), `motor` „REICHWEITE“, kein Produktlink.
**Shop-Video:** 5–7 Abschnitte, 80–120 Wörter (30–50 Sek.), `motor` „SHOP“, Caption beginnt mit „Werbung |“,
`produkt` gesetzt, Produkt in Abschnitt 1 im Bild, eine ehrliche Einschränkung, CTA „orangener Warenkorb“.

Für jedes Skript:
1. Hook aus `02_30-Hooks.md` oder Baukasten; Problem oder Ergebnis in Sekunde 0–1, nie „Hallo“.
2. Suchbegriff im ersten Satz, im Bildschirmtext von Abschnitt 1 und in der Caption.
3. Bildschirmtext max. 8 Wörter, Emojis nur in der Caption.
4. Schluss: Grund zum Folgen (Teil 2, Serie, Frage) + Signatur „Sauber getestet.“
5. Sicherheit: bei Säure, Chlor, Schimmel immer Handschuhe/lüften/„nie mischen“. Biozide im Shop: Pflichtsatz
   „Biozidprodukte vorsichtig verwenden. Vor Gebrauch stets Etikett und Produktinformationen lesen.“
6. Fakten: Chemie-, Gesundheits- und Zahlenaussagen vorher per WebSearch prüfen, Quelle in `hinweise`.
   Nichts behaupten, was der Nutzer nicht selbst getestet hat → `[eigener Testwert]` als Platzhalter.
7. Keine Marken schlechtmachen; Flops nur als Produktart nennen. Keine erfundenen Rabatte.

**Remake (R##):** gleiches Thema wie der Gewinner, aber neuer Hook, andere Reihenfolge, neuer Einstieg –
nie 1:1. Im Feld `hinweise` das Original nennen.
**Kommentar-Antwort (K##):** Hook H30 („@[Name] fragt: …“), Frage anonymisiert zitieren, dann Test/Antwort.

## Prüfen

```
python3 tools/ttvideo/tt.py pruefen <ID>
```

FEHLER beheben, HINWEISE abwägen. Danach Drehliste: `python3 tools/ttvideo/tt.py drehliste <ID>`.
