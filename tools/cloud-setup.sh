#!/bin/bash
# Setup-Skript für die Claude-Cloud-Umgebung: diesen INHALT in „Setup-Skript“ einfügen (nicht den Dateipfad).
# Installiert die KI-Stimme (Piper, deutsche Stimme „Thorsten“) nach /opt/tt-stimmen. Dank Umgebungs-Cache
# läuft das nur einmal. Jeder Befehl endet mit „|| true“: Ein Setup-Skript, das mit Fehler endet, verhindert
# den Start neuer Sessions – auch in anderen Projekten derselben Umgebung.
# Braucht Netzwerkzugriff auf huggingface.co, *.huggingface.co und *.hf.co.
pip install --break-system-packages --quiet piper-tts || true
mkdir -p /opt/tt-stimmen || true
python3 -m piper.download_voices --download-dir /opt/tt-stimmen de_DE-thorsten-high || true
exit 0
