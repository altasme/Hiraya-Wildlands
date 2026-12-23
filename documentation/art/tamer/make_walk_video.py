"""Pillow+ffmpeg preview video of the v4 Tamer walk (zero credits, NOT Godot): 4 directions side by side; part 1 half speed, part 2 game speed (4 tiles/s), part 3 idle -> start -> walk -> stop -> idle at half speed."""
import os, math, subprocess, shutil
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sheet = Image.open(HERE + "/walk_v4/tamer_sheet_v4_relaxed.png").convert("RGBA")
FW, FH = 96, 144; NI = 6; V = ["down", "up", "left", "right"]; GP = {"down": 48.0, "up": 48.0, "left": 64.0, "right": 64.0}; D = {"down": (0, 1), "up": (0, -1), "left": (-1, 0), "right": (1, 0)}
PW, PH, SC = 320, 600, 3; FPS = 30
font = ImageFont.truetype("DejaVuSans-Bold.ttf", 22); small = ImageFont.truetype("DejaVuSans.ttf", 16)
def cell(v, col): r = V.index(v); return sheet.crop((col * FW, r * FH, (col + 1) * FW, (r + 1) * FH)).resize((FW * SC, FH * SC), Image.NEAREST)
def bg(w, h, ox, oy):
    im = Image.new("RGBA", (w, h), (196, 160, 112, 255)); d = ImageDraw.Draw(im)
    for yy in range(-96, h + 96, 48):
        for xx in range(-96, w + 96, 96):
            x0 = xx + (48 if (yy // 48) % 2 else 0) - int(ox) % 96; y0 = yy - int(oy) % 48
            d.rectangle([x0, y0, x0 + 92, y0 + 44], outline=(160, 124, 86, 255), fill=(204, 168, 120, 255))
    return im
def seg_walk(speed, secs):          # constant walk
    out = []
    for n in range(int(secs * FPS)):
        t = n / FPS; row = []
        for v in V:
            dist = speed * t; col = NI + int(dist / GP[v] * 8) % 8; row.append((v, col, dist))
        out.append(row)
    return out
def seg_trans(speed):
    # idle 1.0 s, start pose 0.12 s, walk 3 cycles of distance, contact hold 0.1 s, stop pose 0.2 s, idle 1.0 s
    out = []; 
    for n in range(int(1.0 * FPS)): out.append([(v, (n // 5) % 6, 0.0) for v in V])
    for n in range(int(0.12 * FPS) or 1): out.append([(v, NI + 9, 0.0) for v in V])
    dist = 0.0
    for n in range(int(3 * 64 / speed * FPS)):
        dist = speed * (n + 1) / FPS; out.append([(v, NI + int(dist / GP[v] * 8) % 8, dist) for v in V])
    last = dist
    for n in range(3): out.append([(v, NI + (0 if int(last / GP[v] * 8) % 8 < 4 else 4), last) for v in V])
    for n in range(int(0.25 * FPS)): out.append([(v, NI + 8, last) for v in V])
    for n in range(int(1.0 * FPS)): out.append([(v, (n // 5) % 6, last) for v in V])
    return out
parts = [("HALF SPEED (2 tiles/s)", seg_walk(128.0, 6)), ("GAME SPEED (4 tiles/s)", seg_walk(256.0, 4)), ("IDLE > START > WALK > STOP > IDLE (half speed)", seg_trans(128.0))]
tmp = HERE + "/walk_v4/_vf"; shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp); k = 0
for title, frames in parts:
    for row in frames:
        W, H = PW * 4, PH + 70; im = Image.new("RGB", (W, H), (30, 30, 36)); d = ImageDraw.Draw(im)
        d.text((16, 10), "Tamer walk v4 (relaxed gait): " + title + "  |  Pillow preview, NOT Godot", font=font, fill=(255, 255, 255))
        for i, (v, col, dist) in enumerate(row):
            p = bg(PW, PH, -D[v][0] * dist * 1.5, -D[v][1] * dist * 1.5).convert("RGBA"); c = cell(v, col); p.alpha_composite(c, ((PW - c.width) // 2, 120)); im.paste(p.convert("RGB"), (i * PW, 50))
            d.text((i * PW + 8, 52), v, font=small, fill=(30, 30, 30))
        im.save(f"{tmp}/f{k:05d}.png"); k += 1
subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", tmp + "/f%05d.png", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", HERE + "/walk_v4/tamer_walk_v4_preview.mp4"], check=True)
shutil.rmtree(tmp); print(k, "frames")
