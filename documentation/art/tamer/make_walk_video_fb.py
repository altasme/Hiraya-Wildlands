"""Front/back walk preview videos (v5 knees), Pillow + ffmpeg, NOT Godot. One MP4 per view: quarter speed, half speed (2 tiles/s), game speed (4 tiles/s), each looped; phase driven by distance."""
import os, shutil, subprocess
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sheet = Image.open(HERE + "/walk_v5/tamer_sheet_v5_knees.png").convert("RGBA")
FW, FH, NI, SC, FPS = 96, 144, 6, 4, 60; GP = 40.0; V = ["down", "up"]; NAME = {"down": "FRONT", "up": "BACK"}
f1 = ImageFont.truetype("DejaVuSans-Bold.ttf", 22); f2 = ImageFont.truetype("DejaVuSans.ttf", 16)
def bg(w, h, oy):
    im = Image.new("RGBA", (w, h), (196, 160, 112, 255)); d = ImageDraw.Draw(im)
    for yy in range(-96, h + 96, 48):
        for xx in range(-96, w + 96, 96):
            x0 = xx + (48 if (yy // 48) % 2 else 0); y0 = yy - int(oy) % 96 + (0 if True else 0)
            d.rectangle([x0, y0, x0 + 92, y0 + 44], outline=(160, 124, 86, 255), fill=(204, 168, 120, 255))
    return im
for v in V:
    r = V.index(v); tmp = HERE + "/walk_v5/_f_" + v; shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp); k = 0
    for label, speed, secs in (("QUARTER SPEED (1 tile/s)", 64.0, 6), ("HALF SPEED (2 tiles/s)", 128.0, 4), ("GAME SPEED (4 tiles/s)", 256.0, 3)):
        for n in range(int(secs * FPS)):
            dist = speed * n / FPS; col = NI + int(dist / GP * 8) % 8; sgn = 1 if v == "down" else -1
            W, H = 640, 760; im = Image.new("RGB", (W, H), (30, 30, 36)); d = ImageDraw.Draw(im)
            d.text((14, 8), f"Tamer v5 {NAME[v]} walk | {label}", font=f1, fill=(255, 255, 255)); d.text((14, 36), f"walk frame {col - NI}   |   Pillow preview, not Godot", font=f2, fill=(200, 200, 200))
            p = bg(W, H - 70, sgn * dist * 3).convert("RGBA")
            fr = sheet.crop((col * FW, r * FH, (col + 1) * FW, (r + 1) * FH)).resize((FW * SC, FH * SC), Image.NEAREST); p.alpha_composite(fr, ((W - fr.width) // 2, 120)); im.paste(p.convert("RGB"), (0, 70)); im.save(f"{tmp}/f{k:05d}.png"); k += 1
    out = HERE + f"/walk_v5/tamer_walk_v5_{'front' if v == 'down' else 'back'}_preview.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", tmp + "/f%05d.png", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", out], check=True); shutil.rmtree(tmp); print(out, k)
