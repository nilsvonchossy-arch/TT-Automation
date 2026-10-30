#!/bin/bash
# Setup-Skript für die Claude-Cloud-Umgebung (Umgebung bearbeiten → Setup script → Inhalt einfügen).
# Installiert die KI-Stimme (Piper, deutsche Stimme „Thorsten“). Dank Umgebungs-Cache läuft das nur
# einmal und steht dann in jeder neuen Session bereit.
# Braucht Netzwerkzugriff „Custom“ mit huggingface.co, *.huggingface.co und *.hf.co.
set -e
pip install --break-system-packages --quiet piper-tts
mkdir -p /opt/tt-stimmen
python3 -m piper.download_voices --download-dir /opt/tt-stimmen de_DE-thorsten-high
