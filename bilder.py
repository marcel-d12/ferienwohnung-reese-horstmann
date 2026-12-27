#!/usr/bin/env python3
"""Erzeugt kleine WebP-Fassungen aller Fotos in fotos/klein/ (braucht Pillow).

    python3 bilder.py

Nach jedem neuen oder geänderten Foto ausführen, danach python3 build.py.
Die Originale in fotos/ bleiben unverändert und dienen der Großansicht.
"""
import glob
import os

from PIL import Image, ImageOps

BREITEN = (480, 960)

root = os.path.dirname(os.path.abspath(__file__))
ziel = os.path.join(root, "fotos", "klein")
os.makedirs(ziel, exist_ok=True)
for pfad in sorted(glob.glob(os.path.join(root, "fotos", "*.jpg"))):
    name = os.path.splitext(os.path.basename(pfad))[0]
    bild = ImageOps.exif_transpose(Image.open(pfad)).convert("RGB")
    for b in BREITEN:
        breite = min(b, bild.width)  # nie größer als das Original
        klein = bild.resize((breite, round(bild.height * breite / bild.width)), Image.LANCZOS)
        klein.save(os.path.join(ziel, f"{name}-{b}.webp"), quality=78, method=6)
