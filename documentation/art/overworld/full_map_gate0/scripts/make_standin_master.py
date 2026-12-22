#!/usr/bin/env python3
"""Zero-credit STAND-IN master: the current tile-renderer slice (Stage A look, rendered earlier through WorldArt) upscaled 2x to 128 px/tile.
It is NOT production art and NOT a preview of a painted look. Only purpose: give the checker, slicer and loader a realistic 5248x1664 input. Two render-window artefact patches are filled by copying pixels."""
import sys; from PIL import Image
src, dst = sys.argv[1], sys.argv[2]; im = Image.open(src).convert("RGB")
for ox in (0, 768): im.paste(im.crop((ox + 128, 0, ox + 128 + 110, 106)), (ox, 0))
im.resize((im.width * 2, im.height * 2), Image.LANCZOS).save(dst); print("stand-in", im.width * 2, im.height * 2)
