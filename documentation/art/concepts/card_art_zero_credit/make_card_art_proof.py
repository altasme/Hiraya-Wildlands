"""Zero-credit combat-card art proof (browser plan, H-ART-0118): approved Beast portraits + element colour wash + existing VFX textures.
Reads client/assets read-only; writes only into this folder. Art window 512x288 is a PROPOSAL (not an approved size)."""
import json, glob, os, itertools
import numpy as np
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
BE = ROOT + "/client/assets/beasts/"; VX = ROOT + "/client/assets/vfx/textures/"
EL = {"elem_flora": "#5FA83A", "elem_terra": "#9A6B3F", "elem_venom": "#8BC34A", "elem_aqua": "#2FA3B8", "elem_volt": "#8FC8FF", "elem_mecha": "#8E98A3", "elem_arcane": "#6A4FD0", "none": "#9AA79E"}
def rgb(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
W, H = 512, 288
def font(sz):
    try: return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", sz)
    except Exception: return ImageFont.load_default()
def vfx(n, col, size, k):
    t = Image.open(VX + f"vfx_{n}.png").convert("RGBA").resize((size, size), Image.LANCZOS); a = np.array(t); o = np.zeros_like(a)
    o[..., :3] = rgb(col); o[..., 3] = np.clip(a[..., 3].astype(float) * k, 0, 255); return Image.fromarray(o.astype(np.uint8), "RGBA")
MOTIF = {"elemental": "slash", "defensive": "shield", "support": "glow", "bypass": "streak", "other": "burst", "standard": "burst"}
ELM = {"elem_flora": "leaf", "elem_volt": "spark", "elem_aqua": "ring", "elem_terra": "dust", "elem_arcane": "glow", "elem_mecha": "slash", "elem_venom": "speck"}
# crop offsets (portrait scaled to 512 wide), chosen by eye from the approved portraits: head region, body region, mid region
Y0 = {"beast_ph_01": (0, 220, 110), "beast_ph_02": (90, 230, 150), "beast_ph_03": (0, 220, 110), "beast_ph_04": (50, 112, 80),
      "beast_ph_05": (54, 10, 36), "beast_ph_06": (60, 220, 130), "beast_ph_07": (200, 0, 100)}
def window(card, beast, slot):
    c = np.array(rgb(EL[card["element"]]), float); yy, xx = np.mgrid[0:H, 0:W]
    cx = (.62, .38, .5)[slot]; dist = np.sqrt(((xx - W * cx) / W) ** 2 + ((yy - H * .5) / H) ** 2); mix = np.clip(1 - dist * 1.6, 0, 1)[..., None]
    base = np.array(rgb("#E7EDE5"), float); a = base * (1 - mix * .8) + c * mix * .8
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGB").convert("RGBA"); d = ImageDraw.Draw(img)
    for i in range(0, W + H, 26): d.line((i, 0, i - H, H), fill=(255, 255, 255, 30), width=1)
    m1 = MOTIF[card["category"]]; m2 = ELM.get(card["element"], "burst")
    tint = "#FFFFFF" if card["element"] in ("elem_volt",) else EL[card["element"]]
    img.alpha_composite(vfx(m2, tint, int(H * 1.3), .45), (int(W * (.55, .05, .3)[slot]), int(H * -.12)))
    img.alpha_composite(vfx(m1, tint, int(H * 1.1), .6), (int(W * (.1, .5, .05)[slot]), int(H * .0)))
    if beast:
        p = Image.open(f"{BE}{beast}/{beast}__portrait.png").convert("RGBA"); p = p.crop(p.getbbox())
        if beast == "beast_ph_08":                                   # faceless flower: contain, move and flip per slot
            s = H * 1.0 / p.height; p = p.resize((int(p.width * s), int(p.height * s)), Image.LANCZOS)
            if slot == 2: p = p.transpose(Image.FLIP_LEFT_RIGHT)
            img.alpha_composite(p, ({0: int(W * .55), 1: int(W * .1), 2: (W - p.width) // 2}[slot], 0))
        else:                                                         # cover: a 512x288 region at about native scale, so no cut edge shows inside the window
            s = W / p.width; p = p.resize((W, int(p.height * s)), Image.LANCZOS)
            y0 = Y0[beast][slot]; y0 = max(0, min(p.height - H, y0))
            p = p.crop((0, y0, W, y0 + H))
            if slot == 2: p = p.transpose(Image.FLIP_LEFT_RIGHT)
            img.alpha_composite(p, (0, 0))
    return img
cards = {os.path.basename(f)[:-5]: json.load(open(f)) for f in glob.glob(ROOT + "/data/cards/*.json")}
beasts = [json.load(open(ROOT + f"/data/beasts/beast_ph_0{i}.json")) for i in range(1, 9)]
wins = {}
for b in beasts:
    for slot, cref in enumerate(b["cards"]): wins[cref["id"]] = (window(cards[cref["id"]], b["id"], slot), b["id"], slot)
wins["card_basic_attack"] = (window(cards["card_basic_attack"], None, 0), None, 0)
os.makedirs("windows_proof", exist_ok=True)
# representative full-size sheet: all three cards of Sprigdeer and Scalewall plus one per remaining element
REP = ["card_leaf_dart", "card_sprout_guard", "card_soft_bloom", "card_plate_bash", "card_iron_guard", "card_echo_plate", "card_horn_ram", "card_venom_spit", "card_tail_lash", "card_shock_coil", "card_star_mote", "card_basic_attack"]
cols = 3; pad = 24; lab = 34; rows = len(REP) // cols
sh = Image.new("RGB", (pad + cols * (W + pad), 90 + rows * (H + lab + pad)), (246, 244, 238)); d = ImageDraw.Draw(sh)
d.text((pad, 14), "Zero-credit card art proof v1: approved Beast portrait + element wash + existing VFX motif (art window 512 x 288 = PROPOSED size)", fill=(30, 30, 36), font=font(22))
d.text((pad, 46), "Representative subset at full size; the card frame, name, cost, glyphs and text are drawn by the UI, not here. Not final, not approved.", fill=(30, 30, 36), font=font(17))
for i, cid in enumerate(REP):
    r, c = divmod(i, cols); x = pad + c * (W + pad); y = 90 + r * (H + lab + pad)
    im, bid, slot = wins[cid]; sh.paste(im.convert("RGB"), (x, y)); d.rectangle([x, y, x + W, y + H], outline=(30, 30, 36), width=2)
    d.text((x, y + H + 6), f"{cards[cid]['name']}  [{cards[cid]['element'].replace('elem_', '')}, {cards[cid]['category']}]  {bid or 'no Beast'} slot {slot + 1}", fill=(30, 30, 36), font=font(16))
sh.save("card_art_proof_representative_v1.png", optimize=True)
# contact sheet of all 24 + Basic Attack
tw, th = 256, 144; cols = 5; ids = [c["id"] for b in beasts for c in b["cards"]] + ["card_basic_attack"]
cs = Image.new("RGB", (pad + cols * (tw + pad), 70 + 5 * (th + 30 + 10)), (246, 244, 238)); d = ImageDraw.Draw(cs)
d.text((pad, 16), "All 24 cards + Basic Attack, contact sheet (proof only, 0 credits, nothing in client/)", fill=(30, 30, 36), font=font(22))
for i, cid in enumerate(ids):
    r, c = divmod(i, cols); x = pad + c * (tw + pad); y = 60 + r * (th + 40)
    cs.paste(wins[cid][0].convert("RGB").resize((tw, th), Image.LANCZOS), (x, y)); d.text((x, y + th + 6), cards[cid]["name"].replace("PH_", ""), fill=(30, 30, 36), font=font(15))
cs.save("card_art_contact_sheet_24_v1.png", optimize=True)
# distinctness: mean abs difference between the three windows of each Beast (0-255 grey)
def g(im, s=128): return np.array(im.convert("L").resize((s, int(s * H / W))), float)
res = {}
for b in beasts:
    ws = [g(wins[c["id"]][0]) for c in b["cards"]]
    res[b["id"]] = {f"{i}-{j}": round(float(np.abs(ws[i] - ws[j]).mean()), 1) for i, j in itertools.combinations(range(3), 2)}
allm = [v for r in res.values() for v in r.values()]
out = {"window_size_px_PROPOSED": [W, H], "pairwise_mean_abs_diff_within_beast": res, "min": min(allm), "max": max(allm),
       "note": "No threshold is adopted. 0 would be identical art; the Option A reference cards use the same method (portrait + wash + motif)."}
json.dump(out, open("card_art_proof_metrics_v1.json", "w"), indent=1); print(json.dumps({k: out[k] for k in ("min", "max")}), len(ids))
