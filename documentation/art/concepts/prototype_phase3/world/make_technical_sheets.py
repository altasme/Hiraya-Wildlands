"""Clean technical sheets (0 credits): Tamer Center envelope options and landmark dimensions.
Colour code: APPROVED/DES values in solid dark blue, ART PROPOSALS in orange. Nothing here is a final specification."""
import json
from PIL import Image, ImageDraw, ImageFont
def font(sz, bold=False):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",):
        try: return ImageFont.truetype(p, sz)
        except Exception: pass
    return ImageFont.load_default()
INK = (30, 30, 36); APP = (24, 70, 140); PRO = (214, 110, 20); PAPER = (246, 244, 238)
HUB = (40, 46, 55, 58); FOOT = (44, 47, 47, 49); LANES = (47, 48, 49)

def dim_h(d, x0, x1, y, text, col, f):   # horizontal dimension line with label centred above
    d.line([(x0, y), (x1, y)], fill=col, width=2); d.line([(x0, y - 6), (x0, y + 6)], fill=col, width=2); d.line([(x1, y - 6), (x1, y + 6)], fill=col, width=2)
    w = d.textlength(text, font=f); d.rectangle([(x0 + x1) / 2 - w / 2 - 4, y - 24, (x0 + x1) / 2 + w / 2 + 4, y - 4], fill=PAPER); d.text(((x0 + x1) / 2 - w / 2, y - 22), text, fill=col, font=f)
def dim_v(d, x, y0, y1, text, col, f):
    d.line([(x, y0), (x, y1)], fill=col, width=2); d.line([(x - 6, y0), (x + 6, y0)], fill=col, width=2); d.line([(x - 6, y1), (x + 6, y1)], fill=col, width=2)
    w = d.textlength(text, font=f); d.rectangle([x + 6, (y0 + y1) / 2 - 11, x + 14 + w, (y0 + y1) / 2 + 9], fill=PAPER); d.text((x + 10, (y0 + y1) / 2 - 10), text, fill=col, font=f)

def tamer_center_sheet():
    T = 28; fs = font(15); fb = font(17, True)
    x0t, y0t, x1t, y1t = 38, 42, 57, 59          # view window in tiles (20 x 18)
    pw, ph = (x1t - x0t + 1) * T, (y1t - y0t + 1) * T
    cols, gap = 3, 40; pad = 40
    opts = json.load(open("tamer_center_envelope_options_v1.json"))
    chosen = [0, 1, 2, 3, 4]
    W = pad * 2 + cols * pw + (cols - 1) * gap; rows = 2
    capH = 150
    H = 130 + rows * (ph + capH) + 480
    im = Image.new("RGB", (W, H), PAPER); d = ImageDraw.Draw(im)
    d.text((pad, 20), "Tamer Center: footprint and painted-envelope options (technical sheet v2)", fill=INK, font=font(26, True))
    d.text((pad, 60), "Plan view, 1 tile = 64 px (drawn at 28 px). Blue = approved / DES value. Orange = ART option under study. Nothing is final; placement waits for DES and ENG.", fill=INK, font=fs)
    d.text((pad, 84), "Each panel: 8x6-tile (512x384) painted envelope, bottom on the footprint's south edge, so its top 3 rows fall at y 44-46.", fill=INK, font=fs)
    for n, oi in enumerate(chosen):
        o = opts[oi]; cx, cy = n % cols, n // cols
        ox = pad + cx * (pw + gap); oy = 130 + cy * (ph + capH)
        def P(tx, ty): return (ox + (tx - x0t) * T, oy + (ty - y0t) * T)
        for ty in range(y0t, y1t + 1):
            for tx in range(x0t, x1t + 1):
                inhub = HUB[0] <= tx <= HUB[2] and HUB[1] <= ty <= HUB[3]
                road = (tx in LANES and ty < HUB[1])
                c = (222, 196, 140) if road else (206, 186, 144) if inhub else (168, 184, 140)
                a = P(tx, ty); d.rectangle([a, (a[0] + T - 1, a[1] + T - 1)], fill=c)
        a, b = P(HUB[0], HUB[1]), P(HUB[2] + 1, HUB[3] + 1); d.rectangle([a, b], outline=APP, width=3)
        a, b = P(FOOT[0], FOOT[1]), P(FOOT[2] + 1, FOOT[3] + 1); d.rectangle([a, b], fill=(176, 100, 80), outline=INK, width=2)
        a, b = P(o["envelope_tiles_x"][0], o["envelope_tiles_y"][0]), P(o["envelope_tiles_x"][1] + 1, o["envelope_tiles_y"][1] + 1); d.rectangle([a, b], outline=PRO, width=4)
        e = P(46, 50); d.rectangle([e, (e[0] + T, e[1] + T)], outline=(250, 220, 40), width=3)
        d.rectangle([ox, oy, ox + pw, oy + ph], outline=INK, width=1)
        L, R = o["left_extension_tiles"], o["right_extension_tiles"]
        yb = oy + ph + 14
        d.text((ox, yb), f"Option {n + 1}: extends {L} left, {R} right", fill=INK, font=fb)
        d.text((ox, yb + 28), f"Plaza tiles free inside the hub: left {o['free_plaza_tiles_left_in_hub']}, right {o['free_plaza_tiles_right_in_hub']}", fill=INK, font=fs)
        d.text((ox, yb + 50), f"North-road lanes under the roof band: {len(o['north_road_lanes_under_roof_band'])} of 3 (x {', '.join(map(str, o['north_road_lanes_under_roof_band'])) or 'none'})", fill=INK, font=fs)
        ok = o["meets_DES_3_free_tiles_each_side"]
        d.text((ox, yb + 72), "DES check (>= 3 free plaza tiles each side): " + ("holds" if ok else "FAILS"), fill=(30, 120, 50) if ok else (180, 40, 40), font=fs)
    # legend / spec table in the 6th cell
    lx = pad + 2 * (pw + gap); ly = 130 + (ph + capH)
    d.text((lx, ly), "Legend", fill=INK, font=fb)
    items = [(APP, "blue outline: hub rect x 40-55, y 46-58 (approved)"), ((176, 100, 80), "red block: footprint 256x192, tiles x 44-47, y 47-49 (approved)"), (PRO, "orange outline: painted envelope option (proposal)"), ((250, 220, 40), "yellow: entrance tile (46, 50) (approved)"), ((222, 196, 140), "tan: north road lanes x 47-49 (3 tiles, approved)")]
    for i, (c, t) in enumerate(items):
        d.rectangle([lx, ly + 34 + i * 30, lx + 22, ly + 52 + i * 30], outline=c, width=3); d.text((lx + 32, ly + 34 + i * 30), t, fill=INK, font=fs)
    # specification table
    ty = 130 + rows * (ph + capH) + 10
    d.text((pad, ty), "Dimension table: approved versus proposed (kept separate)", fill=INK, font=font(22, True))
    tab = [("Approved / DES", "Value", "Source"),
           ("Ground footprint (blocked)", "256 x 192 px = 4 x 3 tiles, x 44-47, y 47-49", "D-DES-058"),
           ("Entrance tile", "(46, 50), fully visible and unblocked", "region_art_answers 3"),
           ("Hub rectangle / plaza rule", "x 40-55, y 46-58; at least 3 free tiles each side (DES fit check)", "DES"),
           ("Painted size ceiling for concepts", "up to 512 x 384 px; larger needs justification and revised layout", "D-DES-058"),
           ("ART proposal (not approved)", "Value", "Status"),
           ("Painted envelope", "512 x 384 px maximum, roof as a non-blocking top layer", "PROPOSED"),
           ("Roof band over the north road", "taper the roof so the part above the footprint stays west of x 47, or lower the height", "PROPOSED, needs DES/ENG"),
           ("ART request for a wider building", "none (700-900 px not requested)", "withdrawn")]
    y = ty + 40
    for i, r in enumerate(tab):
        head = i in (0, 5)
        if head: d.rectangle([pad, y - 2, W - pad, y + 24], fill=(220, 224, 236) if i == 0 else (248, 224, 196))
        d.text((pad + 8, y), r[0], fill=INK, font=fb if head else fs); d.text((pad + 520, y), r[1], fill=INK, font=fb if head else fs); d.text((W - pad - 360, y), r[2], fill=INK, font=fb if head else fs)
        y += 32
    im.crop((0, 0, W, y + 20)).save("tamer_center_technical_sheet_v2.png", optimize=True)

def landmark_sheet():
    fs = font(15); fb = font(17, True)
    im = Image.new("RGB", (1500, 980), PAPER); d = ImageDraw.Draw(im)
    d.text((40, 20), "Landmark dimension sheet v2 (technical, not painted art)", fill=INK, font=font(26, True))
    d.text((40, 60), "Blue = approved or DES value. Orange = ART proposal (not in any DES file). Scale 0.5 px per art px unless noted.", fill=INK, font=fs)
    s = 0.5
    def block(x, y, title, w_px, h_px, fill, rows):
        d.text((x, y), title, fill=INK, font=fb)
        a = (x + 50, y + 70); b = (a[0] + w_px * s, a[1] + h_px * s)
        d.rectangle([a, b], fill=fill, outline=INK, width=2)
        return a, b
    # Footbridge 448x192 (approved 7x3 tiles)
    a, b = block(40, 110, "Footbridge (approved 7 x 3 tiles)", 448, 192, (150, 108, 64), [])
    dim_h(d, a[0], b[0], a[1] - 8, "448 px = 7 tiles (approved)", APP, fs); dim_v(d, b[0] + 12, a[1], b[1], "192 px = 3 tiles (approved)", APP, fs)
    d.text((a[0], b[1] + 10), "Tiles x 66-72, y 44-46. Angler at (70, 45).", fill=INK, font=fs)
    d.text((a[0], b[1] + 32), "One walkable row each side of the Angler (DES).", fill=INK, font=fs); d.text((a[0], b[1] + 54), "Deck, rails, approach flares: proposal.", fill=PRO, font=fs)
    # Cave Gate 384 x 256
    a, b = block(640, 110, "Cave Gate (two states)", 384, 256, (84, 78, 76), [])
    dim_h(d, a[0], b[0], a[1] - 8, "384 px = 6 tiles (approved passage)", APP, fs); dim_v(d, b[0] + 12, a[1], b[1], "256 px height (proposal)", PRO, fs)
    d.text((a[0], b[1] + 10), "Passage x 45-50 at y 24; walls x 33-44 and 51-62 are solid rock (approved).", fill=INK, font=fs)
    d.text((a[0], b[1] + 32), "Closed and open painted separately; no emblem on gate or key (DES).", fill=INK, font=fs)
    # Eel Pool 192x160
    a, b = block(40, 440, "Eel Pool prop (86, 40)", 192, 160, (74, 150, 190), [])
    dim_h(d, a[0], b[0], a[1] - 8, "192 px (proposal)", PRO, fs); dim_v(d, b[0] + 12, a[1], b[1], "160 px (proposal)", PRO, fs)
    d.text((a[0], b[1] + 10), "Position (86, 40) approved; size proposed. Plain pool and stones.", fill=INK, font=fs)
    d.text((a[0], b[1] + 32), "No shrine, religious imagery or symbols.", fill=INK, font=fs)
    # Glimmer Hollow 256x192
    a, b = block(640, 440, "Glimmer Hollow prop (48, 3)", 256, 192, (70, 66, 64), [])
    dim_h(d, a[0], b[0], a[1] - 8, "256 px (proposal)", PRO, fs); dim_v(d, b[0] + 12, a[1], b[1], "192 px (proposal)", PRO, fs)
    d.text((a[0], b[1] + 10), "Position (48, 3) approved; size proposed. Natural, restrained;", fill=INK, font=fs)
    d.text((a[0], b[1] + 32), "crystals are an Arcane cue only. No symbols (director).", fill=INK, font=fs)
    # Overworld Tamer frames
    d.text((40, 760), "Overworld figure frames (proposal for NPCs; player frame is the placeholder kit)", fill=INK, font=fb)
    for i, (n, w, h, col) in enumerate([("Player frame", 56, 112, APP), ("NPC frame", 96, 128, PRO)]):
        x = 60 + i * 260; y = 805
        d.rectangle([x, y, x + w * 1.0, y + h * 1.0], outline=col, width=3)
        d.text((x, y + h + 8), f"{n}: {w} x {h} px", fill=col, font=fs)
    d.text((600, 805), "Measured on the sketches at 1 px per unit:", fill=INK, font=fs)
    for i, t in enumerate(["Scout 42 x 112", "Angler 86 x 118 (hat, rod)", "Prospector 67 x 104 (pack, tool)", "Warden 57 x 122 (staff, drawn 122, not scaled)"]):
        d.text((600, 832 + i * 26), t, fill=INK, font=fs)
    im.save("landmark_dimension_sheet_v2.png", optimize=True)
tamer_center_sheet(); landmark_sheet()
