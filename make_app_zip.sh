#!/bin/bash
# Paczka z aplikacją do wysłania (bez danych, artykułów i części ML): dist/dg_app_<data>.zip
set -e
cd "$(dirname "$0")"
D=dist/dg_app; rm -rf "$D"; mkdir -p "$D/experiments/dg_core"
cp interactive_dg.py slice_mode.py dg_params.py "$D/"
cp experiments/dg_core/*.py "$D/experiments/dg_core/"
grep -viE '^python-pptx' requirements.txt > "$D/requirements.txt"
cat > "$D/CZYTAJ.txt" <<'T'
Model zakrętu zębatego - aplikacja interaktywna

Potrzebny jest Python 3.11 lub nowszy. W folderze z tym plikiem:

  python -m venv venv
  venv\Scripts\activate            (Windows)
  source venv/bin/activate         (Linux, macOS)
  pip install -r requirements.txt
  streamlit run interactive_dg.py

Aplikacja otworzy się w przeglądarce. Tryby wybiera się na górze panelu bocznego:
  1. Pojedynczy neuron (LIF)
  2. Populacja DG: suwaki wszystkich połączeń, także FS->FS i FS->HMC
  3. Skrawek, gabazyna: protokół w stylu Madara, te same komórki przed gabazyną i po niej,
     R_w, R_b i separacja. Trzeba nacisnąć "Uruchom protokół"; liczy się 1-2 minuty.
T
Z="dist/dg_app_$(date +%F).zip"; rm -f "$Z"
python3 - "$D" "$Z" <<'P'
import os, sys, zipfile
d, z = sys.argv[1:]
with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as f:
    for r, _, fs in os.walk(d):
        for x in sorted(fs):
            p = os.path.join(r, x); f.write(p, os.path.relpath(p, os.path.dirname(d)))
P
rm -rf "$D"; echo "$Z"
