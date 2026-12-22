"""P1a finish calibration (director-authorised 2026-12-22: 3 prompt variants of the R2 / Option B home, expected 3 credits, HARD CAP 5; stop and report; no P1b/c/d).
Never prints credentials; the proxy injects the key. usage: python3 gen_p1a.py V1 V2 V3 ; ledger.json holds job ids/debits."""
import subprocess, sys, json, os
CAP = 5
CAM = ("Camera: the building is front-facing: the viewer sees the FRONT FACADE straight on, entrance, windows and balcony facing the viewer squarely, and NO side walls are visible at all. "
       "Above the facade the FLAT ROOF is seen from above at a steep angle as a visible roof surface band across the top, about one fifth of the building height, with a low parapet rim along the front edge and a few solar panels. "
       "Horizontal edges are parallel to the bottom of the image. Not isometric, not a corner view, no diagonal walls. ")
LIGHT = "Light: soft warm sunlight from the upper left, gentle soft shadows to the lower right, bright cheerful midday. "
PAL = "Palette: fresh grass greens, soft warm white and light grey walls, warm timber cladding, dark slate roof, warm gold glow in the windows, small teal accents, colourful flower accents. "
SUBJ = ("Subject: one modern-day box-style family home, low and wide, one and a half storeys: a wide ground-floor box with a large front door about 38 percent of the whole building height, with a small flat canopy over it, "
        "two large windows, and a smaller offset upper box with a timber-clad wall, one window and a small balcony with a thin railing; the whole building is about 6 units wide and 5.5 units tall including the roof; "
        "planter boxes, shrubs and colourful flowers along the base and window boxes. One building only. ")
END = ("Isolated on a plain flat pure magenta (#FF00FF) background with wide empty margins, no ground plane, no scenery, a small soft contact shadow. No text, no people, no creatures, no crosses or religious symbols. Original design, not resembling any existing game or franchise.")
MED = {
 "V1": ("Medium: an opaque GOUACHE painting made by hand with a flat brush. Visible directional brush strokes on every surface, strokes following the form (vertical on walls, horizontal on the roof, short dabs for leaves), "
        "dry-brush edges, slightly uneven painted outlines, visible paper grain showing through the paint, matte chalky colour, flat colour shapes, brushwork you can see at a glance. Looks hand-painted on paper, not digitally rendered, no smooth gradients, no gloss, no glass reflections. "),
 "V2": ("Medium: a thick OIL PAINTING with chunky visible bristle brush strokes and palette-knife texture on the walls, impasto paint ridges catching the light, canvas weave texture, rough painterly edges, "
        "strong hand-painted brushwork across the whole picture, colours mixed on the canvas, matte finish, no smooth gradients, no gloss, no glass reflections, not digitally rendered. "),
 "V3": ("Medium: a hand-painted STORYBOOK illustration in gouache with coloured-pencil hatching: visible loose brush marks, pencil hatching for shadows, textured watercolour paper, soft wobbly hand-drawn edges, "
        "slightly imperfect hand-painted shapes, layered translucent washes and opaque highlights, matte, no smooth gradients, no gloss, no glass reflections, not digitally rendered. "),
}
SIZE = (1536, 1152)
led = json.load(open("ledger.json")) if os.path.exists("ledger.json") else {"cap": CAP, "jobs": []}
spent = sum(j.get("credits_debited", 0) for j in led["jobs"])
for k in sys.argv[1:]:
    if spent + 1 > CAP: print("CAP REACHED"); break
    p = MED[k] + CAM + LIGHT + PAL + SUBJ + END
    cmd = ["curl", "-s", "-m", "90", "https://api.gamelabstudio.co/v1/generate/image", "--form-string", f"prompt={p}", "-F", f"width={SIZE[0]}", "-F", f"height={SIZE[1]}", "-F", "2d=true", "-F", "transparent_bg=true", "-F", "chroma_key_hex=#FF00FF"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    try: d = json.loads(r.stdout)
    except Exception: print(k, "BAD", r.stdout[:200]); break
    cd = d.get("credits_debited", 0); spent += cd
    led["jobs"].append({"key": "P1A_" + k, "job_id": d.get("job_id"), "w": SIZE[0], "h": SIZE[1], "credits_debited": cd, "status": d.get("status"), "prompt": p}); json.dump(led, open("ledger.json", "w"), indent=1)
    print(k, d.get("job_id"), d.get("status"), "debited", cd, "total", spent)
    if cd > 1: print("STOP: >1 credit"); break
