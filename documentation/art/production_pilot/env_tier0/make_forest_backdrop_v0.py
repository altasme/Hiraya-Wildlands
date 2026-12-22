#!/usr/bin/env python3
"""Tier 0 stand-in forest battle backdrop (0 credits): concept A (1280x720, direction approved) -> 1920x1080, lightly sharpened.
It is a STAND-IN for integration testing, not a final backdrop (soft at 1.5x). Never writes to client/."""
import os
from PIL import Image, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(os.path.join(H, "..", "..", "..", ".."))
im = Image.open(f"{R}/documentation/art/concepts/battle_bg/battle_bg_concept_a.png").convert("RGB")
up = im.resize((1920, 1080), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=1.2, percent=60, threshold=2))
up.convert("RGBA").save(f"{H}/battle_bg__hab_forest_v0.png", optimize=True); print(up.size, os.path.getsize(f"{H}/battle_bg__hab_forest_v0.png"))
