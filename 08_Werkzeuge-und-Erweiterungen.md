# 08 · Werkzeuge und Erweiterungen: was wirklich hilft

**Stand:** 30.10.2026 · Recherche zu Plugins, Connectoren, Open-Source-Werkzeugen, Seitenzugriffen und Skills

## Kurzantwort

| Frage | Antwort |
|---|---|
| Fehlt etwas Wichtiges? | Nein. Pipeline, 8 Skills und Dropbox decken den Ablauf ab. 4 Bausteine sparen dir aber Zeit oder machen die Videos besser (Nr. 1–4 unten). |
| Größter Zeitgewinn | **Beiträge in TikTok Studio am Computer vorplanen:** einmal pro Woche hochladen, statt dreimal täglich zur festen Uhrzeit am Handy zu posten. |
| Größter Qualitätsgewinn | **faster-whisper** in der Pipeline: Untertitel sitzen genau auf deiner echten Stimme, und vergessene Sätze fallen vor dem Rendern auf. |
| Plugins? | Keins. Die passenden sind entweder generisch oder posten selbst im Konto. |
| Kosten | Alles Empfohlene ist kostenlos. |

---

## 1. Empfehlungen nach Priorität

| # | Baustein | Was es bringt | Du | Ich | Wann |
|---|---|---|---|---|---|
| 1 | TikTok Studio am Computer: **Planen** | Wochen-Upload an einem Abend | prüfen, ob „Planen“ angeboten wird | Posting-Pakete in Upload-Reihenfolge | sobald das Konto steht |
| 2 | **faster-whisper** (Open Source, MIT) | wortgenaue Untertitel, Abgleich Aufnahme ↔ Skript | „Go“ geben | einbauen und testen | vor dem ersten Schnitt |
| 3 | **Google Kalender** (Connector) | Dreh-, Posting- und Zahlen-Termine als Erinnerung, Caption gleich im Termin | verbinden | Termine eintragen | jetzt |
| 4 | **TikTok-Studio-Export** (Daten herunterladen) | Zahlen als Datei statt Screenshots | Datei schicken | Import nach `daten/video-kpis.csv` bauen | ab Woche 2 |
| 5 | **TikTok Creative Center** | Trend-Hashtags, -Songs und -Videos nach Land | 1× pro Woche 2–3 Screenshots | Themen und Hooks der Woche ableiten | ab Woche 1 |
| 6 | **Metricool** (Connector) | Video-Zahlen beider Konten direkt abrufen | verbinden, Veröffentlichen-Werkzeuge ausschalten | nur lesen | ab Woche 2, testen |
| 7 | Netzwerk: **`*.tiktok.com`** | TikTok-Regeln direkt an der Quelle lesen statt in Blogs | 1 Zeile in der Freigabe ergänzen | Fakten vor Entscheidungen prüfen | vor der DE/AT-Entscheidung |

Connectoren verbindest du unter [claude.ai/customize/connectors](https://claude.ai/customize/connectors). Danach eine
neue Session starten, denn Connectoren werden beim Start einer Session geladen.

### 1 · Beiträge in TikTok Studio vorplanen

- Am Computer: [tiktok.com/tiktokstudio](https://www.tiktok.com/tiktokstudio) → Hochladen → Zeitpunkt planen.
- Laut TikTok-Hilfe gibt es die Studio-Werkzeuge für persönliche und Business-Konten. Einige Anleitungen behaupten
  das Gegenteil, deshalb im Konto prüfen.
- **Nie dafür auf ein Business-Konto umstellen**, denn CRP braucht das persönliche Konto.
- Zeitfenster laut TikTok-Ankündigung: 15 Minuten bis 10 Tage im Voraus. Neuere Berichte nennen bis zu 30 Tage.
- Beim Hochladen dieselben Schalter wie in der App setzen: Caption, „Kommerzielle Inhalte offenlegen“ (Shop) und
  die KI-Kennzeichnung (bei KI-Stimme). Prüfen, ob alle Schalter angeboten werden.
- **Shop-Videos mit Produktlink:** Prüfen, ob sich der Link am Computer setzen lässt. Sonst diese Videos weiter in
  der App posten.
- Ein geplanter Beitrag lässt sich laut Nutzerberichten nicht bearbeiten, nur löschen und neu planen. Deshalb das
  Paket vor dem Planen prüfen.
- Die Videos lädst du am Computer aus der Claude-Session herunter (Web oder Desktop-App).
- Die Regel bleibt: Du planst und postest selbst, Claude postet nie.

### 2 · faster-whisper: Untertitel und Kontrolle aus deiner echten Aufnahme

- **Heute:** Die Pipeline teilt deine Aufnahme an den Pausen und verteilt die Wortzeiten anhand der Satzzeichen.
  Bei der KI-Stimme passt das. Bei echter Stimme mit Atempausen und Versprechern wird es ungenauer.
- **Neu:**
  1. Wortzeiten kommen aus der Spracherkennung, damit jeder Untertitel auf dem gesprochenen Wort sitzt.
  2. Ein Abgleich mit dem Skript meldet Fehler vor dem Rendern, z. B. „Abschnitt 4: Satz 2 fehlt“.
  3. Die Abschnittsgrenzen kommen aus den erkannten Sätzen statt nur aus den Pausen.
  4. Ziel: Bei doppelt gesprochenen Sätzen nimmt die Pipeline automatisch den letzten Versuch, du musst nicht
     schneiden.
- **Technik:** [SYSTRAN/faster-whisper](https://github.com/SYSTRAN/faster-whisper) läuft auf der CPU. Das Modell
  ist 0,5–1,6 GB groß und kommt über Hugging Face, das schon freigegeben ist. Ins Setup-Skript kommt es mit
  `|| true`. Wenn du das Skript nicht neu einfügen willst, installiere ich es pro Session nach (ca. 1 Minute).
- **Haken:** Es gibt Berichte über ungenaue deutsche Wortzeiten
  ([Issue #294](https://github.com/SYSTRAN/faster-whisper/issues/294)). Deshalb teste ich mit deiner ersten echten
  Aufnahme.
  - Plan B: das deutsche Feintuning
    [faster-whisper-large-v3-turbo-german](https://huggingface.co/aseifert/faster-whisper-large-v3-turbo-german).
  - Plan C: WhisperX mit deutscher Wort-Ausrichtung.
- Das ist ein größerer Umbau an `tools/ttvideo/tt.py` und kommt deshalb erst nach deinem „Go“. Die bisherige
  Pausen-Methode bleibt als Rückfall erhalten.

### 3 · Google Kalender statt geplanter Aufgaben

- Ich trage ein:
  - Drehtage
  - Posting-Slots je Konto (oder nur einen Termin „Woche hochladen“, wenn das Planen in TikTok Studio klappt)
  - montags „Zahlen schicken“
  - ab Januar freitags LIVE
- In der Beschreibung jedes Posting-Termins stehen Caption, Hashtags und Checkliste. So kopierst du sie direkt
  aus der Erinnerung.
- Nichts läuft automatisch, es sind nur Kalendertermine. Das passt zu deinem Nein zu geplanten Aufgaben.

### 4 · TikTok-Studio-Export statt Screenshots

- Am Computer: TikTok Studio → Analysen → „Daten herunterladen“ (Zeitraum bis 60 Tage).
- Welche Spalten die Datei hat, sehe ich erst an deiner ersten Datei. Für genau diese Datei baue ich den Import
  (`tools/analyse.py` bleibt gleich).
- Werte wie Bindung nach 3 Sekunden oder Ø Wiedergabezeit gibt es eventuell nur pro Video in der Studio-Ansicht.
  Dann bleiben dafür Screenshots der besten und schwächsten Videos.

### 5 · TikTok Creative Center (kostenlos, im Browser)

- [ads.tiktok.com/business/creativecenter](https://ads.tiktok.com/business/creativecenter) → Trends → Hashtags,
  Songs, Videos. Land: Deutschland (Österreich, falls angeboten), Zeitraum: 7 Tage. Für manches braucht es einen
  kostenlosen Login. Dieser Login ändert dein TikTok-Konto nicht.
- Falls „Top Products“ für Deutschland angeboten wird, geht das direkt in `tt-produktsuche`
  ([Hilfe](https://ads.tiktok.com/help/article/top-products?lang=en)).
- Screenshots statt Automatisierung: Automatisches Auslesen (Scraping) von TikTok widerspricht den
  Nutzungsbedingungen.

### 6 · Metricool (nur zum Lesen)

- Laut Metricool funktioniert die Claude-Verbindung (MCP) in allen Tarifen, auch im kostenlosen
  ([Tarif-Hinweise](https://help.metricool.com/mcp-limits-and-plan-requirements-h72jg)). Ein älterer Artikel nannte
  noch den Tarif „Advanced“.
- Persönliche Konten liefern weniger Werte als Business-Konten, z. B. keine täglichen Follower-Gewinne und keine
  Demografie ([Metriken](https://help.metricool.com/en/article/tiktok-metrics-1hnbc9r)). Erst testen, ob Views,
  Wiedergabezeit, Shares und Saves pro Video ankommen. Die Daten kommen 24–48 Stunden verzögert.
- **Metricool kann auch posten.** Deshalb beim Connector unter
  [claude.ai/customize/connectors](https://claude.ai/customize/connectors) alle Werkzeuge zum Planen und
  Veröffentlichen auf „nicht erlauben“ stellen.
- Reicht der Export (Nr. 4), ist Metricool überflüssig.

### 7 · Seitenzugriff (Netzwerk-Freigabe)

- Ergänzen: **`*.tiktok.com`**. Das umfasst Hilfe-Center, Creator- und Shop-Academy. Damit lese ich die Regeln
  zu CRP, Shop und Kennzeichnung direkt bei TikTok, bevor wir entscheiden (z. B. DE/AT).
- Optional für Rechtsfragen (Biozid-Werbung, Werbekennzeichnung): `eur-lex.europa.eu`, `www.gesetze-im-internet.de`,
  `www.ris.bka.gv.at`.
- Die Websuche funktioniert schon jetzt. Nur ganze Seiten lesen braucht die Freigabe. Ob TikTok-Seiten ohne Browser
  lesbar sind, teste ich nach der Freigabe.

---

## 2. Später – nur bei Bedarf

| Baustein | Wann sinnvoll | Haken |
|---|---|---|
| [Chatterbox Multilingual](https://huggingface.co/ResembleAI/chatterbox) (Open Source, MIT) | Wenn du nicht selbst sprechen willst: KI-Stimme als Klon deiner eigenen Stimme, auf Deutsch | Kennzeichnung als KI bleibt Pflicht, mit eingebautem Wasserzeichen; braucht PyTorch, auf der CPU langsam → vorher testen |
| Bildstabilisierung (ffmpeg `vidstab`, schon installiert) | wenn Handaufnahmen wackeln | schneidet etwas Rand ab → nur pro Clip einschalten |
| [DeepFilterNet](https://libraries.io/pypi/deepfilternet) (Rauschentfernung) | wenn Aufnahmen im Bad hallen oder rauschen | Die bisherigen Filter (Hochpass, Rauschfilter, Kompressor) reichen meist; braucht PyTorch |
| Kalodata / FastMoss | Produktdaten ab Phase 3 (siehe 07) | kostenpflichtig |
| AfterShip TikTok Shop (Connector) | nur mit eigenem Produkt als Verkäufer (Phase 5) | für Affiliates nutzlos |
| KPI-Dashboard als private Webseite | ab ca. 4 Wochen Daten: Fortschritt zum Ziel aufs Handy | nur Ansicht, die Zahlen kommen weiter aus der CSV |

---

## 3. Bewusst nicht

| Was | Warum nicht |
|---|---|
| Posting- und Planungsdienste (Posty, Hyper, „Social media studio“ u. a.) | posten über eine Schnittstelle im Konto – widerspricht der Regel „Claude postet nie“. TikTok Studio plant kostenlos selbst. |
| Werbe-Tools (TikTok for Business/Ads, Windsor, AdWhispr, Trackian) | nur für bezahlte Anzeigen; Ziel ist ausschließlich CRP + Shop |
| vidIQ | Der MCP deckt laut vidIQ nur YouTube und Instagram ab, und nur im teuersten Tarif ([vidIQ MCP](https://vidiq.com/mcp/)) |
| TikTok-Scraper-Connectoren (z. B. [Apify](https://apify.com/mcp/tiktok-mcp-server)) | Daten per Scraping → Risiko mit TikToks Nutzungsbedingungen; Creative Center und eigene Zahlen reichen |
| TikTok Display API (eigene Entwickler-App) | viel Einrichtung; liefert nur Views, Likes, Kommentare, Shares – keine Bindung, keine Wiedergabezeit ([API](https://developers.tiktok.com/doc/tiktok-api-v1-video-list/)) |
| Plugins „Social Media Skills“ (106 englische Skills) und „Marketing“ | generisch; würden mit den 8 tt-Skills um die Auslösung konkurrieren. Die passenden Ideen (Vorher/Nachher, Batch-Planung) stecken schon drin. |
| Canva | Cover und Karussells baut die Pipeline automatisch im Marken-Look |
| ElevenLabs-Connector | für Sprach-Agenten, nicht für Voiceover |

---

## 4. Skills

- **Kein neuer Skill nötig.** Nach deinen Entscheidungen passe ich bestehende an:

  | Skill | Anpassung |
  |---|---|
  | `tt-posting` | Wochen-Upload in TikTok Studio |
  | `tt-analyse` | Export-Import oder Metricool |
  | `tt-woche` | Trend-Check mit Creative-Center-Screenshots |
  | `tt-setup` | prüft faster-whisper |

- Vorhandene Standard-Skills, die ich bei Bedarf nutze:
  - `skill-creator`: tt-Skills testen, falls einer nicht zuverlässig anspringt
  - `xlsx`: Zahlen als Excel
  - `dataviz`: Diagramme im Wochenbericht
  - `deep-research`: große Recherchen wie DE/AT
  - `fewer-permission-prompts`: weniger Rückfragen

---

## 5. Quellen

- TikTok-Hilfe, Creator-Werkzeuge: [support.tiktok.com](https://support.tiktok.com/en/using-tiktok/creating-videos/creator-tools-on-tiktok?lang=en)
- TikTok Video Scheduler (15 Min. bis 10 Tage): [ads.tiktok.com](https://ads.tiktok.com/business/en/blog/introducing-video-scheduler-now-you-can-plan-tiktoks-in-advance)
- Gegenmeinung „nur Business“: [hopperhq.com](https://www.hopperhq.com/blog/how-to-schedule-tiktok-posts-desktop-mobile/)
- Export von TikTok-Daten: [coupler.io](https://blog.coupler.io/how-to-export-data-from-tiktok/), [sozee.ai](https://www.sozee.ai/resources/export-tiktok-analytics-data/)
- Metricool MCP und TikTok-Metriken: [Tarife](https://help.metricool.com/mcp-limits-and-plan-requirements-h72jg), [Metriken](https://help.metricool.com/en/article/tiktok-metrics-1hnbc9r)
- vidIQ MCP: [vidiq.com/mcp](https://vidiq.com/mcp/), [Support](https://support.vidiq.com/en/articles/15082430-vidiq-mcp)
- faster-whisper: [Repo](https://github.com/SYSTRAN/faster-whisper), [Issue #294](https://github.com/SYSTRAN/faster-whisper/issues/294), [deutsches Modell](https://huggingface.co/aseifert/faster-whisper-large-v3-turbo-german)
- Chatterbox: [Modellkarte](https://huggingface.co/ResembleAI/chatterbox) · DeepFilterNet: [libraries.io](https://libraries.io/pypi/deepfilternet)
- Creative Center Top Products: [Hilfe](https://ads.tiktok.com/help/article/top-products?lang=en)
