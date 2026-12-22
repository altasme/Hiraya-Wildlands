"""P0 style lock (director-authorised 2026-12-22: 3 style samples, MAX 5 credits, no P1/P2/P3, no full map). Never prints credentials; the proxy injects the key.
usage: python3 gen_p0.py KEY...   (P0_HOME, P0_VEG, P0_PROPS); ledger.json holds job ids and debits; stops at CAP or if a job debits more than 1."""
import subprocess, sys, json, os
CAP = 5
STYLE = ("Smooth, rich, premium hand-painted 2D game art: soft painterly shading with a gentle visible brush texture, clean confident shapes, saturated cheerful colours, polished professional finish, "
         "a warm welcoming adventure-world mood. Not pixel art, not isometric, not a 3D render, not photorealistic, no hard black outlines. ")
CAM = ("Camera: three-quarter top-down game view, elevated about 50 degrees looking down. The ground is seen from above, roofs and tops are clearly visible and the front faces of objects are also visible; "
       "no vanishing points or perspective convergence, vertical edges stay vertical, one consistent angle for every item, as in classic top-down village role-playing games. ")
LIGHT = "Light: soft warm sunlight from the upper left, gentle soft shadows falling to the lower right, bright cheerful midday. "
PAL = "Palette: fresh grass green, warm sandy path tones, soft white and light grey walls with warm timber accents, calm dark slate roofs, warm gold window light, small teal accents, small colourful flower accents. "
SCALE = "Scale reference: a person would be about 1 unit wide and 2 units tall. "
END = ("Isolated on a plain flat pure magenta (#FF00FF) background with wide empty magenta margins, no ground plane, no scenery, each item complete and not cropped, a small soft contact shadow under each item. "
       "No text or letters, no people, no creatures, no crosses or religious symbols. Original design, not resembling any existing game, anime or franchise.")
P = {
 "P0_HOME": ("Subject: one modern-day two-storey box-style family home, original contemporary design: cubic white and light-grey rendered walls with a warm timber cladding panel, a flat roof with a dark slate surface and a few solar panels, "
             "a small glass-railed balcony on the upper floor, large windows with warm gold light, a front door about 1 unit wide and 2.2 units tall with a small canopy, planter boxes with colourful flowers and green shrubs along the base, a low landscaped garden strip. "
             "The home is about 5 units wide and 6 units tall including the roof. One building only. "),
 "P0_VEG": ("Subject: a vegetation sample sheet of five separate items: one large cheerful broad-leaf tree about 3 units wide and 4.5 units tall with a sturdy trunk and rich layered leaves in several greens, "
            "one round flowering shrub with pink and white blossoms, one low green bush with red berries, one clump of tall fresh grass, one clump of colourful wildflowers. "),
 "P0_PROPS": ("Subject: a street-prop sample sheet of four separate items: one modern lamp post about 2.4 units tall with a warm glowing lantern and a hanging teal fabric banner with a simple white leaf shape, "
              "one wooden park bench about 1.5 units wide, one rectangular planter box overflowing with colourful flowers, one wooden notice board on two posts with a blank pinboard (no writing). "),
}
P["P0_HOME_R1"] = ("RETRY emphasis: the building is seen straight from the front, NOT from a corner and NOT rotated: its front wall faces the camera squarely, the left and right walls are not visible (or only a thin sliver of the side), "
                   "all horizontal wall and roof edges are parallel to the image's bottom edge, the flat roof top is seen from above as a flat rectangle, like a front-facing building in a classic side-on village game view tilted slightly down; this is NOT isometric and NOT a diagonal corner view. "
                   + P["P0_HOME"])
P["P0_HOME_R2"] = ("CAMERA CONVENTION (strict): the building is front-facing. The viewer sees the FRONT FACADE straight on: entrance, windows and balcony all face the viewer squarely, and NO side walls are visible at all. "
                   "Above the facade the FLAT ROOF is seen from above at a steep angle as a clearly visible roof surface band across the top, about one quarter of the whole building height, with a low parapet rim along the front edge, a few solar panels and a rooftop unit lying on that surface. "
                   "Horizontal edges are parallel to the image bottom, not diagonal. Not isometric, not a corner view. Rendering: matte hand-painted gouache-and-watercolour look with visible soft brush strokes and subtle paper-like texture, soft painted shading, "
                   "NO glossy reflections, NO specular highlights, NO shiny glass, NO 3D render look, windows painted as simple soft warm glow with muted blue-grey frames. "
                   + P["P0_HOME"])
SIZE = {"P0_HOME_R2": (1536, 1152), "P0_HOME_R1": (1536, 1152), "P0_HOME": (1536, 1152), "P0_VEG": (1536, 1024), "P0_PROPS": (1536, 1024)}
led = json.load(open("ledger.json")) if os.path.exists("ledger.json") else {"cap": CAP, "jobs": []}
spent = sum(j.get("credits_debited", 0) for j in led["jobs"])
for k in sys.argv[1:]:
    if spent + 1 > CAP: print("CAP REACHED"); break
    w, h = SIZE[k]; p = STYLE + CAM + LIGHT + PAL + SCALE + P[k] + END
    cmd = ["curl", "-s", "-m", "90", "https://api.gamelabstudio.co/v1/generate/image", "--form-string", f"prompt={p}", "-F", f"width={w}", "-F", f"height={h}", "-F", "2d=true", "-F", "transparent_bg=true", "-F", "chroma_key_hex=#FF00FF"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    try: d = json.loads(r.stdout)
    except Exception: print(k, "BAD", r.stdout[:200]); break
    cd = d.get("credits_debited", 0); spent += cd
    led["jobs"].append({"key": k, "job_id": d.get("job_id"), "w": w, "h": h, "credits_debited": cd, "status": d.get("status"), "prompt": p}); json.dump(led, open("ledger.json", "w"), indent=1)
    print(k, d.get("job_id"), d.get("status"), "debited", cd, "total", spent)
    if cd > 1: print("STOP: >1 credit"); break
