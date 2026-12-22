"""Landmark thumbnails and the Tamer Center envelope study (0 credits). Flat-colour construction sketches, NOT painted art.
Sizes marked 'ART proposal' are not in any DES document."""
import json
from PIL import Image, ImageDraw, ImageFont

def font(sz):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/dejavu/DejaVuSans.ttf"):
        try: return ImageFont.truetype(p, sz)
        except Exception: pass
    return ImageFont.load_default()
OL = (22, 22, 26)

# ---------------- Tamer Center envelope study ----------------
T = 64
HUB = (40, 46, 55, 58); FOOT = (44, 47, 47, 49); ENTR = (46, 50)
NORTH_LANES = (47, 48, 49)   # 3-tile north road centred on x=48 at the hub top (rows y 44-46 belong to the north corridor)
rows = []
for L in range(0, 5):
    R = 4 - L
    x0, x1 = FOOT[0] - L, FOOT[2] + R           # painted envelope, tiles inclusive; 8 wide
    top = FOOT[3] + 1 - 6                         # bottom aligned to the footprint's south edge; 6 tiles (384 px) tall
    free_left = x0 - HUB[0]; free_right = HUB[2] - x1
    lanes_hidden = [x for x in NORTH_LANES if x0 <= x <= x1]
    rows.append({"left_extension_tiles": L, "right_extension_tiles": R, "envelope_tiles_x": [x0, x1], "envelope_tiles_y": [top, FOOT[3]],
                 "free_plaza_tiles_left_in_hub": free_left, "free_plaza_tiles_right_in_hub": free_right,
                 "roof_band_rows_above_hub_top": HUB[1] - top, "north_road_lanes_under_roof_band": lanes_hidden,
                 "meets_DES_3_free_tiles_each_side": free_left >= 3 and free_right >= 3})
json.dump(rows, open("tamer_center_envelope_options_v1.json", "w"), indent=1)

def envelope_sheet():
    x0t, y0t, x1t, y1t = 38, 42, 58, 60
    W, H = (x1t - x0t + 1) * T, (y1t - y0t + 1) * T
    im = Image.new("RGB", (W, H + 70), (226, 222, 212)); d = ImageDraw.Draw(im)
    def px(tx, ty): return ((tx - x0t) * T, (ty - y0t) * T + 70)
    for ty in range(y0t, y1t + 1):
        for tx in range(x0t, x1t + 1):
            inhub = HUB[0] <= tx <= HUB[2] and HUB[1] <= ty <= HUB[3]
            c = (206, 186, 144) if inhub else (150, 172, 120)
            a = px(tx, ty); d.rectangle([a, (a[0] + T - 1, a[1] + T - 1)], fill=c)
    # north road lanes (rows 42-46) and west/east road starts
    for ty in range(y0t, HUB[1]):
        for tx in NORTH_LANES:
            a = px(tx, ty); d.rectangle([a, (a[0] + T - 1, a[1] + T - 1)], fill=(222, 196, 140))
    for tx in range(x0t, x1t + 1):
        for ty in range(y0t, y1t + 1):
            a = px(tx, ty); d.rectangle([a, (a[0] + T, a[1] + T)], outline=(255, 255, 255, 40))
    a, b = px(HUB[0], HUB[1]), px(HUB[2] + 1, HUB[3] + 1); d.rectangle([a, b], outline=(255, 255, 255), width=3)
    colours = {0: (214, 80, 60), 1: (60, 120, 200), 4: (140, 90, 190)}
    for r in rows:
        L = r["left_extension_tiles"]
        if L not in colours: continue
        a = px(r["envelope_tiles_x"][0], r["envelope_tiles_y"][0]); b = px(r["envelope_tiles_x"][1] + 1, r["envelope_tiles_y"][1] + 1)
        d.rectangle([a, b], outline=colours[L], width=4)
        d.text((a[0] + 6, a[1] + 6 + {0: 0, 1: 20, 4: 40}[L]), f"envelope L{L}/R{r['right_extension_tiles']}", fill=colours[L], font=font(15))
    a, b = px(FOOT[0], FOOT[1]), px(FOOT[2] + 1, FOOT[3] + 1); d.rectangle([a, b], fill=(176, 80, 60), outline=OL, width=3)
    d.text((a[0] + 10, a[1] + 70), "footprint 256x192\n(blocked ground)", fill=(255, 255, 255), font=font(15))
    e = px(ENTR[0], ENTR[1]); d.rectangle([e, (e[0] + T, e[1] + T)], outline=(255, 235, 60), width=3); d.text((e[0] + 4, e[1] + 24), "entrance", fill=(255, 235, 60), font=font(13))
    # Tamer 56x112 for scale at the spawn tile (48,51)
    s = px(48, 51); fx, fy = s[0] + 32, s[1] + 64; d.rectangle([fx - 28, fy - 112, fx + 28, fy], fill=(94, 154, 75), outline=OL, width=2); d.text((fx + 34, fy - 60), "Tamer 56x112", fill=OL, font=font(14))
    d.text((8, 8), "Tamer Center painted-envelope study at 64 px/tile. Hub rect white; north road lanes x 47-49 (tan, rows above the hub).", fill=OL, font=font(18))
    d.text((8, 34), "Envelope = 8x6 tiles (512x384), bottom on the footprint's south edge, so the top band (3 tile rows) lies at y 44-46, on the north road start.", fill=OL, font=font(18))
    im.save("tamer_center_envelope_study_v1.png", optimize=True)
envelope_sheet()

# ---------------- landmark thumbnails ----------------
def sheet():
    S = 2
    im = Image.new("RGB", (1500, 980), (226, 222, 212)); d = ImageDraw.Draw(im)
    def box(x, y, w, h, c, o=True): d.rectangle([x, y, x + w, y + h], fill=c, outline=OL if o else None, width=2)
    def label(x, y, t, sz=16): d.text((x, y), t, fill=OL, font=font(sz))
    d.text((12, 8), "Landmark concept thumbnails v1 - flat-colour construction sketches with proposed dimensions (NOT painted art). 'ART proposal' = not in any DES file.", fill=OL, font=font(18))
    # Tamer Center: front view, painted envelope 512x384, footprint 256x192 shown
    x, y = 30, 60; sc = 0.6   # px per art px
    label(x, y, "Tamer Center: envelope 512x384, footprint 256x192", 15)
    ex, ey = x + 20, y + 40; w, h = int(512 * sc), int(384 * sc)
    box(ex + int(120 * sc), ey + int(150 * sc), int(272 * sc), int(234 * sc), (222, 206, 170))                 # walls
    d.polygon([(ex + int(90 * sc), ey + int(160 * sc)), (ex + int(256 * sc), ey + int(20 * sc)), (ex + int(422 * sc), ey + int(160 * sc))], fill=(176, 80, 60), outline=OL)  # roof
    box(ex + int(226 * sc), ey + int(290 * sc), int(60 * sc), int(94 * sc), (110, 78, 52))                    # door
    box(ex + int(150 * sc), ey + int(220 * sc), int(40 * sc), int(40 * sc), (130, 180, 196)); box(ex + int(322 * sc), ey + int(220 * sc), int(40 * sc), int(40 * sc), (130, 180, 196))
    d.rectangle([ex + int(128 * sc), ey + int(192 * sc) + 120, ex + int(384 * sc), ey + int(192 * sc) + 120], outline=(255, 235, 60))
    box(ex + int(480 * sc), ey + int(272 * sc), int(56 * sc), int(112 * sc), (94, 154, 75)); label(ex + int(430 * sc), ey + int(386 * sc), "Tamer 56x112", 13)
    label(x, y + 290, "Healer/shop building, reads as 'recover here' by a lamp/sign motif (no emblem); concept only", 13)
    # Cave Gate closed/open, 384 px wide
    x, y = 560, 60; sc = 0.55
    for i, state in enumerate(("closed", "open")):
        ox = x + i * 440; label(ox, y, f"Cave Gate ({state}): 384 wide, h 256 (ART)", 15)
        gx, gy = ox, y + 40; gw, gh = int(384 * sc), int(256 * sc)
        box(gx - 50, gy + 20, gw + 100, gh, (70, 66, 64))                                                         # rock face
        box(gx + 20, gy + 50, gw - 40, gh - 30, (30, 28, 30) if state == "open" else (150, 110, 64))               # passage
        if state == "closed":
            for k in range(1, 7): d.line([(gx + 20 + k * (gw - 40) // 7, gy + 50), (gx + 20 + k * (gw - 40) // 7, gy + gh + 20)], fill=OL, width=3)
        else:
            box(gx + 20, gy + gh - 6, 36, 26, (150, 110, 64)); box(gx + gw - 56, gy + gh - 6, 36, 26, (150, 110, 64))
        label(gx, gy + gh + 30, "no emblem; the Warden stands in front", 12)
    # Footbridge 448x192 top-down
    x, y = 30, 520; sc = 0.9
    label(x, y, "Footbridge: 7x3 tiles = 448x192", 15)
    bx, by = x + 10, y + 40; box(bx - 70, by, 70, int(192 * sc) + 30, (56, 128, 176), False); box(bx + int(448 * sc), by, 70, int(192 * sc) + 30, (56, 128, 176), False)
    box(bx, by + 14, int(448 * sc), int(192 * sc), (150, 108, 64))
    for k in range(0, int(448 * sc), 24): d.line([(bx + k, by + 14), (bx + k, by + 14 + int(192 * sc))], fill=(110, 78, 52), width=2)
    box(bx, by + 14, int(448 * sc), 8, (96, 70, 44)); box(bx, by + 14 + int(192 * sc) - 8, int(448 * sc), 8, (96, 70, 44))
    d.ellipse([bx + int(224 * sc) - 14, by + 14 + int(96 * sc) - 14, bx + int(224 * sc) + 14, by + 14 + int(96 * sc) + 14], fill=(63, 127, 147), outline=OL, width=2); label(bx + int(224 * sc) - 20, by + int(192 * sc) + 20, "Angler", 12)
    label(bx, by + int(192 * sc) + 40, "railings leave at least one row each side of the Angler (DES)", 12)
    # Eel Pool and Glimmer Hollow
    x, y = 580, 520
    label(x, y, "Eel Pool (86,40): about 192x160 (ART)", 15)
    d.ellipse([x + 10, y + 40, x + 250, y + 190], fill=(74, 150, 190), outline=OL, width=2); d.ellipse([x + 60, y + 70, x + 200, y + 160], fill=(40, 100, 150))
    for k in range(5): d.ellipse([x + 20 + k * 48, y + 150 - (k % 2) * 6, x + 50 + k * 48, y + 190], fill=(120, 118, 114), outline=OL)
    label(x + 10, y + 200, "plain pool, stones, reeds; no shrine or sacred cue", 12)
    x = 1000; label(x, y, "Glimmer Hollow (48,3): about 256x192 (ART)", 15)
    d.polygon([(x + 10, y + 190), (x + 40, y + 70), (x + 130, y + 40), (x + 220, y + 70), (x + 250, y + 190)], fill=(70, 66, 64), outline=OL)
    d.ellipse([x + 70, y + 110, x + 190, y + 190], fill=(34, 30, 44))
    for k, (cx, cy) in enumerate([(100, 130), (130, 150), (160, 125), (118, 170)]): d.polygon([(x + cx, y + cy), (x + cx + 8, y + cy + 22), (x + cx - 8, y + cy + 22)], fill=(150, 130, 210), outline=OL)
    label(x + 10, y + 200, "natural hollow with crystals (Arcane cue), no symbols", 12)
    # tiles
    x, y = 30, 800
    label(x, y, "Ground/path tile families (512x512 tileable ground; paths 192 px = 3 tiles wide):", 15)
    for i, (nm, c) in enumerate([("forest floor", (96, 156, 84)), ("river bank", (174, 196, 150)), ("shallows", (150, 200, 196)), ("cave floor", (84, 76, 74)), ("hub plaza", (206, 186, 144)), ("road", (222, 196, 140))]):
        box(x + i * 140, y + 30, 120, 120, c); label(x + i * 140, y + 156, nm, 13)
    im.save("landmark_concept_thumbnails_v1.png", optimize=True)
sheet()
print(json.dumps(rows, indent=1))
