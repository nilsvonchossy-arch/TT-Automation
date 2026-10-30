---
name: tt-setup
description: Prüft die Infrastruktur des TikTok-Business und sagt genau, was fehlt – Werkzeuge (ffmpeg, Pillow), Selbsttest der Schnitt-Pipeline, Dropbox-Verbindung und Rohmaterial-Ordner, Download-Weg, KI-Stimme, Git-Stand, Konten (DE/AT). Nutzen bei „prüf die Umgebung“, „Setup“, „funktioniert alles?“, nach Änderungen an den Umgebungs-Einstellungen oder wenn ein Schritt (Download, Rendern, Stimme) fehlschlägt.
---

# Infrastruktur prüfen

Antworte auf Deutsch. Ergebnis als kurze Liste mit ✅ / ⚠️ / ❌ und je einer konkreten Handlung.

## Prüfschritte

1. **Werkzeuge:** `ffmpeg -version | head -1`, `python3 -c "import PIL"`,
   `python3 -m py_compile tools/ttvideo/tt.py tools/produkte.py tools/analyse.py`.
2. **Pipeline:** `python3 tools/ttvideo/selbsttest.py` (ca. 1 Minute) → „Selbsttest bestanden“.
3. **Inhalte:** `python3 tools/ttvideo/tt.py status`, dazu `pruefen` für die Videos der aktuellen Woche.
4. **Dropbox:** Tools per ToolSearch laden. `who_am_i` → verbunden? `list_folder` auf
   `/TT-Automation/rohmaterial` (recursive=false) → Ordner für alle IDs der Woche da? Fehlende Ordner nur nach
   Zustimmung des Nutzers anlegen (`create_folder`, einzeln nacheinander wegen Rate-Limit).
5. **Download-Weg:** Nur mit einer echten Datei testen, die der Nutzer hochgeladen hat (`download_link` →
   `curl -L --fail -o …`). Fehler 403 → Netzwerk-Freigabe fehlt (Domains siehe `CLAUDE.md`, Abschnitt
   Umgebung). Keine Test-Anfragen an andere Hosts.
6. **KI-Stimme (optional):** Liegt `de_DE-thorsten-high.onnx` in `/opt/tt-stimmen/` oder
   `tools/ttvideo/stimmen/`? Sonst Hinweis auf das Setup-Skript `tools/cloud-setup.sh`.
7. **Git:** `git status -sb`, `git log --oneline -3`. Ist der Arbeitsstand aktuell mit `origin/master`?
8. **Konten:** Sind Land, Inhaber und Programme je Konto in `CLAUDE.md` (Abschnitt Konten) eingetragen?
   Wenn nicht: beim Nutzer erfragen, nichts annehmen.

## Nur der Nutzer kann (nie umgehen)

- Netzwerk-Freigaben und Setup-Skript: Pfeil neben dem Session-Titel → **Edit cloud environment**.
- TikTok-Konten, Shop- und CRP-Freischaltung, Samples, Posten: nur in der TikTok-App.
- Dropbox-Speicherplatz (kostenlos sind 2 GB): Rohmaterial nach dem Posten löschen oder Plan erweitern.
