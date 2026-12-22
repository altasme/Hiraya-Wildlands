#!/usr/bin/env python3
"""TAMER placeholder review + 0-credit MOTION STUDY (H-ART-0124). Not final art, not for the game.
The existing ART placeholder Tamer (client/assets/_pipeline/placeholder_kit/tamer, 56x112 mannequin: grey skin, blue outfit, dark hair, outline 2px)
is re-built as an ARTICULATED figure in the same colours and proportions, so timing, pivots, frame layout and foot contact can be fixed BEFORE painted art is bought.
Walk = 8 frames (contact, down, passing, up, x2), idle = 6 frames, 4 directions (right = mirror of left). Frame 96x144, pivot (48,128) PROPOSED."""
import os, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
FW, FH = 96, 144; PX, PY = 48, 128; K = 4
SKIN = (170, 170, 170, 255); CLOTH = (90, 130, 170, 255); CLOTH_D = (66, 100, 138, 255); HAIR = (60, 60, 60, 255); OUT = (20, 20, 20, 255); PACK = (140, 100, 60, 255); PACK_D = (104, 72, 42, 255)
def font(sz):
    try: return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", sz)
    except Exception: return ImageFont.load_default()
class Cv:
    def __init__(s): s.im = Image.new("RGBA", (FW * K, FH * K), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im)
    def P(s, pts): return [(x * K, y * K) for x, y in pts]
    def cap(s, a, b, w, fill, ow=1.1):
        for col, ww in ((OUT, w + 2 * ow), (fill, w)):
            s.d.line(s.P([a, b]), fill=col, width=int(ww * K)); r = ww / 2
            for p in (a, b): s.d.ellipse([(p[0] - r) * K, (p[1] - r) * K, (p[0] + r) * K, (p[1] + r) * K], fill=col)
    def ell(s, cx, cy, rx, ry, fill, ow=1.1):
        s.d.ellipse([(cx - rx - ow) * K, (cy - ry - ow) * K, (cx + rx + ow) * K, (cy + ry + ow) * K], fill=OUT); s.d.ellipse([(cx - rx) * K, (cy - ry) * K, (cx + rx) * K, (cy + ry) * K], fill=fill)
    def poly(s, pts, fill, ow=1.1):
        s.d.polygon(s.P(pts), fill=fill, outline=OUT)
        n = len(pts)
        for i in range(n): s.d.line(s.P([pts[i], pts[(i + 1) % n]]), fill=OUT, width=int(ow * 2 * K))
        s.d.polygon(s.P(pts), fill=fill)
    def out(s): return s.im.resize((FW, FH), Image.LANCZOS)
def ik(h, f, L1, L2, bend):
    dx, dy = f[0] - h[0], f[1] - h[1]; d = math.hypot(dx, dy); reach = L1 + L2
    if d > reach: f = (h[0] + dx * reach / d, h[1] + dy * reach / d); dx, dy = f[0] - h[0], f[1] - h[1]; d = reach
    d = max(d, 1e-3); a = (L1 * L1 - L2 * L2 + d * d) / (2 * d); hh = math.sqrt(max(L1 * L1 - a * a, 0)); ux, uy = dx / d, dy / d
    return (h[0] + ux * a + bend * -uy * hh, h[1] + uy * a + bend * ux * hh), f
def ease(t): return .5 - .5 * math.cos(math.pi * t)
# ---------------- motion model (continuous in phi) ----------------
HEAD_S = 1.45; HIP_H = 39.0; TORSO_H = 27.0; LEG = 22.5; LEG_V = 26.5   # CHUNKY variant (PROPOSED proportion test, not approved): head about a third of the figure, short legs
BETA = 0.60                         # duty factor: each foot is on the ground 60 % of the cycle (reference walk: 5 of 8 frames), so both feet touch for 10 % twice per cycle
GPC = {"left": 64.0, "down": 32.0, "up": 32.0}       # ground px per 8-frame cycle (body speed = GPC / 8 per frame)
S_SIDE, S_VERT = BETA * GPC["left"], BETA * GPC["down"]   # foot travel on the ground during stance = BETA * ground px per cycle, so the planted foot is locked to the ground
LIFT = 6.0; L1 = L2 = LEG; HIP_BASE = 84.0
def leg_f(p, S):   # forward offset of the foot relative to the hip, p in [0,1): stance first BETA of the cycle (linear = locked to the ground), then swing
    p %= 1.0
    if p < BETA: return S / 2 - (S / BETA) * p, 0.0          # speed S/BETA = ground px per cycle: exactly the body speed
    t = (p - BETA) / (1.0 - BETA); return -S / 2 + S * ease(t), LIFT * math.sin(math.pi * t) ** .8
def hip_h(phi, bobamp=1.75): return HIP_H - bobamp * math.cos(4 * math.pi * (phi - .06))
def pose(view, phi):
    """returns joint dict for one instant; view in down/up/left (right = mirror of left)"""
    S = S_SIDE if view == "left" else S_VERT; hh = hip_h(phi); hy = PY - hh
    nearp, farp = phi, phi + .5
    P = {"hip_y": hy, "bob": hh - HIP_H}
    # weight transfer: torso shifts toward the stance leg (front/back), counter-rotation of shoulders against hips
    stance_side = math.sin(2 * math.pi * phi)           # +1 near leg stance (peaks mid-stance of near leg)
    P["sway"] = (1.4 * math.sin(2 * math.pi * phi + 0.0)) if view != "left" else 0.0
    P["hip_tilt"] = (3.0 * math.sin(2 * math.pi * phi)) if view != "left" else 0.0
    P["sh_tilt"] = -1.3 * P["hip_tilt"] if view != "left" else 0.0
    P["lean"] = 2.0 if view == "left" else 0.0            # slight forward lean in profile
    feet = {}
    for name, p in (("near", nearp), ("far", farp)):
        f, lift = leg_f(p, S); feet[name] = (f, lift)
    P["feet_raw"] = feet; P["phi"] = phi; P["S"] = S
    return P
def build(view, P, extra):
    c = Cv(); d = -1 if view == "left" else 1; cx = PX + P["sway"]; hy = P["hip_y"]; sy = hy - TORSO_H - 0.4 * P["bob"]
    sw = P["sh_tilt"]; hw = P["hip_tilt"]
    # feet / legs
    def foot_xy(name, side):
        f, lift = P["feet_raw"][name]
        if view == "left": return (PX + d * f - 0.0, PY - lift)
        sgn = 1 if view == "down" else -1
        return (PX + side * 7.5 + P["sway"] * .3, PY + sgn * f * (1.0) - lift)
    legs = {}
    for name, side in (("near", 1), ("far", -1)):
        sd = side if view != "left" else 0
        hip = (cx + sd * 6.0 + (hw * .0), hy + (hw * sd * 0.25)) if view != "left" else (cx + d * -0.5, hy)
        foot = foot_xy(name, side); bend = (-d if view == "left" else 0.0)
        if view != "left": bend = 1 if side > 0 else -1                # knees bow slightly outward in front/back
        LL = LEG if view == "left" else LEG_V     # front/back views: the forward foot also drops on screen (foreshortening), so the leg must reach further or the IK clamp lifts the planted foot
        if view == "left": knee, foot = ik(hip, foot, LL, LL, bend)
        else:
            # front/back: the legs are seen almost end-on, so they stay straight; the knee sits on the hip-foot line, nudged 0.6 px outward and a little toward the lifted foot (no sideways IK bend, which crossed the legs)
            knee = ((hip[0] + foot[0]) / 2 + side * 0.6, (hip[1] + foot[1]) / 2 - 0.25 * P["feet_raw"][name][1] * (1 if view == "down" else -1) * 0)
        if view == "left": knee, foot = ik(hip, foot_xy(name, side), L1, L2, -d * 1.0)
        legs[name] = (hip, knee, foot)
    def draw_leg(name, col=SKIN):
        hip, knee, foot = legs[name]; c.cap(hip, knee, 9.5, col); c.cap(knee, foot, 8.5, col)
        fx = foot[0] + (d * 3.5 if view == "left" else 0); c.cap((foot[0], foot[1] - 1.0), (fx, foot[1] - 0.2), 7.0, SKIN)
    # arms
    def arm(name, side):
        phase = (P["phi"] + (.5 if name == "near" else 0.0)) % 1.0          # arm swings opposite to the same-side leg
        ang = 30 * math.sin(2 * math.pi * (P["phi"] + (0.5 if name == "near" else 0.0)) + 0.0) * (1 if view == "left" else .12)
        if view == "left":
            sh = (cx + 0.5 * d, sy + 4); a1 = math.radians(ang * -d * -1)
            el = (sh[0] + math.sin(a1) * 17 * d * -1 * -1 * 1, sh[1] + math.cos(a1) * 17); a2 = a1 + math.radians(18 + 16 * max(0, math.sin(a1 * d * -1)))
            ha = (el[0] + math.sin(a2) * 15 * 1, el[1] + math.cos(a2) * 15)
            return sh, el, ha
        sh = (cx + side * (15 + 0) , sy + 3 + sw * side * -0.35); dv = (1 if view == "down" else -1)
        # end-on arm swing (from the 3/4 top-down walk reference: in the front/back views the swing shows as the hand moving down/up the body and the forearm shortening, not as sideways motion)
        swing = math.sin(2 * math.pi * (P["phi"] + (0.5 if name == "near" else 0.0)))      # +1 = arm forward (opposite the same-side leg)
        el = (sh[0] + side * (2.5 + 0.8 * abs(swing)), sh[1] + 17 + dv * swing * 3.2); ha = (el[0] + side * (.8 + 1.2 * swing * swing), el[1] + 15 - 2.2 * abs(swing) + dv * swing * 4.5)
        return sh, el, ha
    def draw_arm(name, side, col=CLOTH_D):
        sh, el, ha = arm(name, side); c.cap(sh, el, 8.0, CLOTH if True else col); c.cap(el, ha, 7.0, SKIN); c.ell(ha[0], ha[1] + 1.5, 3.8, 3.8, SKIN)
    # torso
    def torso(front=True):
        if view == "left":
            tl = cx + d * P["lean"] * .5
            pts = [(tl - 9, sy), (tl + 9, sy + .0), (tl + 8.5, hy + 4), (tl - 8.5, hy + 4)]; c.poly(pts, CLOTH)
            c.poly([(tl - 8.5, hy - 2), (tl + 8.5, hy - 2), (tl + 8.5, hy + 4), (tl - 8.5, hy + 4)], CLOTH_D)
        else:
            pts = [(cx - 15, sy + sw * -.45), (cx + 15, sy + sw * .45), (cx + 12.5, hy + 4 + hw * .2), (cx - 12.5, hy + 4 - hw * .2)]; c.poly(pts, CLOTH)
            c.poly([(cx - 12.5, hy - 3 - hw * .2), (cx + 12.5, hy - 3 + hw * .2), (cx + 12.5, hy + 4 + hw * .2), (cx - 12.5, hy + 4 - hw * .2)], CLOTH_D)
            if front: c.d.line(c.P([(cx, sy + 5), (cx, hy - 3)]), fill=(66, 100, 138, 255), width=int(1.2 * K))
    # head (+ secondary hair tail)
    hx0 = cx + (d * P["lean"] if view == "left" else 0); hy0 = sy - 15 + 0.35 * P["bob"]
    def head():
        c.cap((hx0, sy + 1), (hx0, sy - 5), 6.0, SKIN)
        c.ell(hx0, hy0, 12.5, 13.0, SKIN)
        if view == "down": c.d.pieslice([(hx0 - 12.8) * K, (hy0 - 13.2) * K, (hx0 + 12.8) * K, (hy0 + 12.6) * K], 180, 360, fill=HAIR); c.d.arc([(hx0 - 13.4) * K, (hy0 - 13.8) * K, (hx0 + 13.4) * K, (hy0 + 13.2) * K], 180, 360, fill=OUT, width=int(2.2 * K))
        elif view == "up": c.ell(hx0, hy0 - .4, 13, 13.4, HAIR)
        else:
            c.d.pieslice([(hx0 - 12.8) * K, (hy0 - 13.2) * K, (hx0 + 12.8) * K, (hy0 + 12.6) * K], 180, 360, fill=HAIR); c.d.pieslice([(hx0 - 12.8) * K, (hy0 - 13.2) * K, (hx0 + 12.8) * K, (hy0 + 12.6) * K], 270 if d < 0 else 90, 450 if d < 0 else 270, fill=HAIR)
            c.d.arc([(hx0 - 13.4) * K, (hy0 - 13.8) * K, (hx0 + 13.4) * K, (hy0 + 13.2) * K], 180, 360, fill=OUT, width=int(2.2 * K))
        # ponytail (motion-study accessory): spring offset (dx, dy) relative to its rest anchor
        ox, oy = extra["tail"]
        if view == "left": anchor = (hx0 - d * 11.5, hy0 - 2)
        elif view == "up": anchor = (hx0, hy0 + 1)
        else: anchor = (hx0 + 10, hy0 - 6)
        if view != "down" or True:
            tip = (anchor[0] + ox + (4 * (-d) if view == "left" else 0), anchor[1] + 13 + oy)
            c.cap(anchor, (anchor[0] + ox * .45, anchor[1] + 7 + oy * .45), 6.0, HAIR); c.cap((anchor[0] + ox * .45, anchor[1] + 7 + oy * .45), tip, 4.6, HAIR)
    def pack():
        ox, oy = extra["pack"]
        if view == "left": px = cx + d * -1 * -1 * 0 - d * -9 - 0; c.poly([(cx + (-d) * -1 * -1 * 0 + (-d) * -0 + (9 if d < 0 else -9) - 0 + 0, sy + 6 + oy), (cx + (9 if d < 0 else -9) + (7 if d < 0 else -7) + ox, sy + 8 + oy), (cx + (9 if d < 0 else -9) + (7 if d < 0 else -7) + ox, sy + 30 + oy), (cx + (9 if d < 0 else -9), sy + 30 + oy)], PACK)
        elif view == "up": c.poly([(cx - 11 + ox, sy + 6 + oy), (cx + 11 + ox, sy + 6 + oy), (cx + 10 + ox, sy + 31 + oy), (cx - 10 + ox, sy + 31 + oy)], PACK); c.d.line(c.P([(cx - 8 + ox, sy + 14 + oy), (cx + 8 + ox, sy + 14 + oy)]), fill=PACK_D, width=int(1.6 * K))
        else: c.d.line(c.P([(cx - 9, sy + 1), (cx - 8, hy - 4)]), fill=PACK_D, width=int(2.0 * K)); c.d.line(c.P([(cx + 9, sy + 1), (cx + 8, hy - 4)]), fill=PACK_D, width=int(2.0 * K))
    # draw order
    def big_head():
        nonlocal c
        body = c; c = Cv(); head(); hc = c; c = body
        # scale the head layer about the neck so the head reads as about a third of the figure (chunky proportion test)
        ax, ay = hx0 * K, (sy + 1) * K; hs = HEAD_S
        hc.im = hc.im.transform(hc.im.size, Image.AFFINE, (1 / hs, 0, ax - ax / hs, 0, 1 / hs, ay - ay / hs), resample=Image.BICUBIC)
        c.im.alpha_composite(hc.im)
    if view == "left": draw_leg("far"); arm("far", -1) and draw_arm("far", -1); pack(); torso(); draw_leg("near"); big_head(); draw_arm("near", 1)
    elif view == "down": draw_leg("far"); draw_leg("near"); pack(); torso(); draw_arm("far", -1); draw_arm("near", 1); big_head()
    else: draw_leg("far"); draw_leg("near"); torso(False); pack(); draw_arm("far", -1); draw_arm("near", 1); big_head()
    return c.out(), legs
# ---------------- secondary motion: damped springs run to steady state, sampled on the last cycle ----------------
def springs(view, nf, cycles=8, sub=10, idle=False):
    k, cdamp = (60.0, 7.0); dt = 1.0 / (nf * sub); st = {"tail": [0.0, 0.0, 0.0, 0.0], "pack": [0.0, 0.0, 0.0, 0.0]}; out = []
    def head_pos(t):
        phi = t % 1.0
        if idle: return (1.2 * math.sin(2 * math.pi * phi), -0.7 * math.sin(2 * math.pi * phi + .5))
        P = pose(view, phi); return (P["sway"], -P["bob"])
    prev = head_pos(0); pv = (0, 0)
    for step in range(cycles * nf * sub):
        t = step * dt; hp = head_pos(t); v = ((hp[0] - prev[0]) / dt, (hp[1] - prev[1]) / dt); a = ((v[0] - pv[0]) / dt, (v[1] - pv[1]) / dt); prev, pv = hp, v
        for key, gain in (("tail", 1.0), ("pack", .55)):
            x, y, vx, vy = st[key]; ax = -k * x - cdamp * vx - gain * a[0] * .02; ay = -k * y - cdamp * vy - gain * a[1] * .02 - (0.0)
            vx += ax * dt; vy += ay * dt; x += vx * dt; y += vy * dt; st[key] = [max(-5, min(5, x)), max(-4, min(4, y)), vx, vy]
        if step >= (cycles - 1) * nf * sub and (step - (cycles - 1) * nf * sub) % sub == 0: out.append({k2: (st[k2][0], st[k2][1]) for k2 in st})
    return out
def frames(view, kind):
    nf = 8 if kind == "walk" else 6; sp = springs(view, nf, idle=(kind == "idle")); res = []; meta = []
    for f in range(nf):
        phi = f / nf
        if kind == "walk": P = pose(view, phi)
        else:
            br = math.sin(2 * math.pi * phi); P = {"hip_y": PY - HIP_H - 0.0, "bob": -0.9 * br, "sway": 1.0 * math.sin(2 * math.pi * phi + 0.6) if view != "left" else 0.0, "hip_tilt": 0.8 * math.sin(2 * math.pi * phi) if view != "left" else 0.0,
                                                  "sh_tilt": -0.5 * math.sin(2 * math.pi * phi) if view != "left" else 0.0, "lean": 1.0, "phi": 0.0, "S": 0.0, "feet_raw": {"near": (3.0 if view == "left" else 0.0, 0.0), "far": (-3.0 if view == "left" else 0.0, 0.0)}}
            P["hip_y"] = PY - HIP_H + 0.4 * P["bob"]
        im, legs = build(view, P, sp[f]); res.append(im); meta.append({"foot_near": legs["near"][2], "foot_far": legs["far"][2], "bob": P["bob"]})
    return res, meta
VIEWS = ["down", "up", "left", "right"]; NW, NI = 8, 6
sheet = Image.new("RGBA", (FW * (NI + NW), FH * 4)); allmeta = {}
for r, v in enumerate(VIEWS):
    src = "left" if v == "right" else v
    w_, wm = frames(src, "walk"); i_, im_ = frames(src, "idle")
    seq = i_ + w_
    for c_, im in enumerate(seq):
        if v == "right": im = im.transpose(Image.FLIP_LEFT_RIGHT)
        sheet.alpha_composite(im, (c_ * FW, r * FH))
    allmeta[v] = {"walk": wm, "idle": im_}
sheet.save(HERE + "/tamer_motion_study_sheet_v3_chunky.png", optimize=True)
# ---------------- foot-slide metric: stance foot position in ground space over its stance frames ----------------
GP = {"down": 32.0, "up": 32.0, "left": 64.0, "right": 64.0}     # ground px travelled per 8-frame cycle (so body speed = GP/8 px per frame)
metrics = {}
for v in VIEWS:
    src = "left" if v == "right" else v; vel = GP[v] / 8.0; worst = 0.0; per = []
    # direction of travel in sprite space: down -> +y, up -> -y, left -> -x, right -> +x (right is mirrored: x flips)
    for leg in ("foot_near", "foot_far"):
        pts = [allmeta[v]["walk"][f][leg] for f in range(8)]
        # stance frames for this leg: near stance at f 0..3, far stance at f 4..7 (phi in [0,.5) / [.5,1))
        idx = [0, 1, 2, 3, 4] if leg == "foot_near" else [4, 5, 6, 7, 0]
        gx = []
        for n, f in enumerate(idx):
            x, y = pts[f]
            if v == "right": x = FW - x
            trav = {"down": (0, 1), "up": (0, -1), "left": (-1, 0), "right": (-1 if False else 1, 0)}[v]
            if v == "right": x = FW - x; trav = (-1, 0)   # un-mirror: right view is the mirrored left view, so measure in left space
            pos = (x, y); along = pos[0] * trav[0] + pos[1] * trav[1]; gx.append(along - 0 + n * vel * (1 if True else 1))
        spread = max(gx) - min(gx); per.append(round(spread, 2)); worst = max(worst, spread)
    metrics[v] = {"ground_px_per_cycle": GP[v], "stance_foot_drift_px_per_leg": per, "worst_px_over_stance": round(worst, 2)}
json.dump({"frame": [FW, FH], "pivot_px": [PX, PY], "layout": "rows = down, up, left, right; columns = idle x6 then walk x8", "idle": {"frames": NI, "fps_proposed": 6, "loop": True}, "walk": {"frames": NW, "fps_rule": "fps = 8 * body_speed_px_per_s / ground_px_per_cycle", "ground_px_per_cycle": GP, "contact_frames": [0, 4], "passing_frames": [2, 6], "loop": True},
           "right_is": "horizontal mirror of left (no asymmetric accessory in this study)", "foot_slide_metric": metrics,
           "note": "0-credit MOTION STUDY on the placeholder mannequin. Ponytail and backpack are motion-study accessories to prove secondary motion, NOT design decisions."}, open(HERE + "/tamer_motion_study_v3_chunky.json", "w"), indent=1)
print(json.dumps(metrics))
# ---------------- preview GIFs: four directions walking on a scrolling 64 px grid at real body speed ----------------
def gif(v, path, fps=10):
    src = sheet.crop((NI * FW, VIEWS.index(v) * FH, (NI + NW) * FW, (VIEWS.index(v) + 1) * FH)); frs = []; vel = GP[v] / 8.0
    for n in range(24):
        f = n % 8; bg = Image.new("RGBA", (FW * 2, FH + 24), (104, 168, 74, 255)); d = ImageDraw.Draw(bg)
        off = (n * vel) % 64; dirv = {"down": (0, -1), "up": (0, 1), "left": (1, 0), "right": (-1, 0)}[v]
        for k in range(-2, 5):
            for j in range(-2, 5):
                x = k * 64 + dirv[0] * off; y = j * 64 + dirv[1] * off
                d.rectangle([x, y, x + 63, y + 63], outline=(86, 146, 60, 255)); d.ellipse([x + 28, y + 28, x + 36, y + 36], fill=(120, 190, 90, 255))
        fr = src.crop((f * FW, 0, (f + 1) * FW, FH)); bg.alpha_composite(fr, (FW // 2, 0)); frs.append(bg.convert("P", palette=Image.ADAPTIVE))
    frs[0].save(path, save_all=True, append_images=frs[1:], duration=int(1000 / fps), loop=0, disposal=2)
for v in VIEWS: gif(v, HERE + f"/tamer_walk_preview_{v}_v3_chunky.gif")
print("ok")
