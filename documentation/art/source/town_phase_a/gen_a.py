"""Town Phase A (director-authorised 2026-12-22): Tamer Center hero asset only. HARD CAP 8 credits. Never prints credentials; the proxy injects the key.
usage: python3 gen_a.py KEY...  ; ledger.json holds job ids and debits; stops at CAP or when a job does not debit exactly 1.
Every job uses the approved Beast composite as a direct style image reference. The town reference image is NOT sent: composition is described in words, so its pixel style cannot leak."""
import subprocess, sys, json, os
CAP = 8
BEAST = ("Use the reference image ONLY as the target painting technique and finish: its brushwork, level of detail, layered material texture, colour richness and saturation, warm key light with thin warm highlights, cool fill shadows, soft edge treatment and fantasy-adventure personality. "
         "Do NOT copy its animals, fur, creature shapes or colours. The result must look as if the same artist painted it for the same game. ")
S = ("Premium hand-painted 2D game illustration, polished professional game art, richly layered texture appropriate to each material, soft form shading, warm key light from the upper left with a gentle warm highlight on the lit edges and cool fill shadows in the hollows, "
     "depth and volume, rich but not oversaturated natural colour, refined fine painted detail and edge treatment, a cheerful fantasy-adventure personality. ")
CAM = ("Camera: the building is FRONT-FACING: the viewer sees the front facade straight on, entrance, windows and glass all face the viewer squarely, and no side walls are visible. The flat roofs are seen from above at a steep angle as visible roof surfaces with low parapet rims; "
       "horizontal edges are parallel to the image bottom edge, vertical edges stay vertical, not isometric, not a corner view, no perspective convergence, like a classic top-down village role-playing game building. ")
AG = ("Not pixel art, not a 3D render, not a photograph, no glossy plastic look, no hard black outlines. No text or letters anywhere (the sign band stays blank), no people, no creatures, no crosses or religious symbols. Original design, not resembling any existing game, anime or franchise. ")
END = "Isolated on a plain flat pure magenta (#FF00FF) background with wide empty magenta margins, no ground plane and no scenery, the whole building complete and not cropped, a small soft contact shadow only directly under the walls. "
TC = ("Subject: one large modern civic building, a creature-tamer guild hall, wide and low with a taller central tower, about 13.7 units wide and 9.2 units tall including roofs. "
      "CENTRE: a taller rectangular tower clad in a large teal glass curtain wall with three tall vertical panes and thin mullions, framed by a thick pale warm-grey stone border, with a large hexagonal teal badge in the middle of the glass showing a simple stylised sprouting leaf in soft gold; the tower has a flat roof with a stone parapet and dark slate solar panels. "
      "LEFT WING: lower, warm timber-panel columns and tall lit windows with warm gold interior glow, a stepped flat roof with a pale stone parapet and dark solar panels. "
      "RIGHT WING: lower, a pale glass curtain wall with a light stone frame, a flat roof with solar panels, and a floating pale stone canopy slab at its upper right. "
      "ENTRANCE: at the centre foot of the tower a covered porch with two sturdy timber posts under a wide blank white stone sign band (no text), double glass doors with brass handles and warm light behind them, a few shallow steps. "
      "FOOT: long wooden planter boxes full of orange and yellow flowers and green shrubs along the base on both sides of the door, a low rail fence section on each side. "
      "Palette: warm grey stone, teal glass, warm timber, slate roofs, gold window light, small flower accents. Scale reference: the double glass doors are about 2.1 units tall. ")
V = {
 "TC_A": TC,
 "TC_B": ("MATERIAL EMPHASIS: matte hand-painted gouache-and-watercolour look with visible soft brush strokes, NO glossy reflections, NO specular glare on the glass (paint the glass as soft teal planes with gentle lighter streaks), stone and timber with painted grain. " + TC),
 "TC_C": ("PROPORTIONS (strict): the whole building including roofs is only 1.5 times wider than it is tall, so it is a TALL compact building, not a long low one. The central tower rises to the full height; the two wings are tall, their roof lines at about 62 percent of the full height, so their windows are tall and generous; "
          "the sign band and porch sit at about 40 percent of the height. Keep the same elements, materials and warm glowing, richly saturated finish as a premium painted game building. " + TC),
 "EMB": ("Game asset sheet of separate flat decorative pieces on one sheet, each complete and individual, front view: (1) four copies of a hexagonal teal badge with a soft gold stylised sprouting-leaf emblem and a thin gold rim, in sizes small, medium, large and a plaque version on a pale stone slab; "
         "(2) four tall hanging fabric banners in teal with the same pale gold leaf emblem and gold trim, on a short dark wooden crossbar, shown at rest; (3) one wide blank pale stone sign band with a thin warm timber frame and no text; "
         "(4) two small brass lantern heads with warm glowing glass. Clean painted edges, matching materials. "),
}
SIZE = {"TC_C": (1536, 1024), "TC_A": (1536, 1024), "TC_B": (1536, 1024), "EMB": (1536, 1024)}
led = json.load(open("ledger.json")) if os.path.exists("ledger.json") else {"cap": CAP, "jobs": []}
spent = sum(j.get("credits_debited", 0) for j in led["jobs"])
for k in sys.argv[1:]:
    if spent + 1 > CAP: print("CAP REACHED"); break
    kk = k.split("__")[0]; w, h = SIZE[kk]
    p = (V[k] if k in V else V[kk]) if kk == "EMB" else S + CAM + (V[k] if k in V else V[kk]) + AG + END
    p = BEAST + p if kk != "EMB" else S + V["EMB"] + BEAST + AG + END
    cmd = ["curl", "-s", "-m", "150", "https://api.gamelabstudio.co/v1/generate/image", "--form-string", f"prompt={p}", "-F", "images=@beast_style_ref_v2.png", "-F", f"width={w}", "-F", f"height={h}", "-F", "2d=true", "-F", "transparent_bg=true", "-F", "chroma_key_hex=#FF00FF"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    try: d = json.loads(r.stdout)
    except Exception: print(k, "BAD", r.stdout[:300]); break
    cd = d.get("credits_debited", 0); spent += cd
    led["jobs"].append({"key": "A_" + k, "job_id": d.get("job_id"), "w": w, "h": h, "credits_debited": cd, "status": d.get("status"), "prompt": p}); json.dump(led, open("ledger.json", "w"), indent=1)
    print(k, d.get("job_id"), d.get("status"), "debited", cd, "total", spent, d.get("error", ""))
    if cd != 1: print("STOP: debit not 1"); break
