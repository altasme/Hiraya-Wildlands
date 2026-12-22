"""E1 Ground and Road production (director-authorised 2026-12-22: HARD CAP 15 credits incl. contingency; no E2/E3; no ENG integration).
Every job uses the approved Beast composite as a direct image reference (images=). Never prints credentials; the proxy injects the key.
usage: python3 gen_e1.py KEY... ; ledger.json holds job ids/debits; stops at CAP or when a job does not debit exactly 1."""
import subprocess, sys, json, os
CAP = 15
BEAST = ("Use the reference image ONLY as the target painting technique and finish: its brushwork, level of detail, layered material texture, colour richness and saturation, warm key light with thin warm highlights, cool fill shadows, soft edge treatment and fantasy-adventure personality. "
         "Do NOT copy its animals, fur, creature shapes or colours. The result must look as if the same artist painted it for the same game. ")
S = ("Premium hand-painted 2D game illustration, polished professional game art, richly layered texture appropriate to each material, soft form shading, warm key light from the upper left with a gentle warm highlight on the lit edges of stones and blade tips and cool fill shadows in the hollows, "
     "depth and volume, rich but not oversaturated natural colour, refined fine painted detail and edge treatment, a cheerful fantasy-adventure personality. ")
GROUND = ("Viewed STRAIGHT DOWN from above: flat orthogonal top-down, no perspective, no horizon, no vignette, no cast shadows of large objects, EVEN lighting and EVEN detail density over the whole picture with no large bright or dark areas, "
          "calm and low contrast so characters and creatures stay readable on top, completely seamless and tileable: the left edge continues into the right edge and the top edge into the bottom edge. ")
AG = "Not pixel art, not a 3D render, not photograph, no smooth glossy surfaces, no plastic look, no noisy mottling, no artificial speckle. No text or letters, no people, no creatures, no crosses or religious symbols. Original design, not resembling any existing game."
AS = (" Isolated on a plain flat pure magenta (#FF00FF) background with wide empty magenta gaps between objects, each object complete and separate, no ground plane, a very small soft contact shadow.")
P = {
 "GRASS_A": GROUND + "Subject: calm meadow grass ground, soft layered grass in the fresh leaf greens of the creature leaves in the reference (yellow-green highlights, deep teal-green shadows), fine blades and soft broad clump variation across the whole picture. NO flowers, NO clover, NO stones, NO bare soil, NO single standout plants or objects. Muted, not neon, not olive. ",
 "GRASS_B": GROUND + "Subject: calm meadow grass ground, a slightly warmer and softer variant: layered grass in the same leaf greens with a little more yellow-green in the lit areas, slightly larger soft clumps, fine blades. NO flowers, NO clover, NO stones, NO bare soil, NO single standout plants or objects. Muted, not neon, not olive. ",
 "FOREST": GROUND + "Subject: calm forest floor under trees: darker green moss and leaf litter, small fallen leaves in muted brown and green, a few fine twigs and thin roots, soft dappled value variation, no large objects, no standout items. ",
 "EARTH": GROUND + "Subject: a packed-earth footpath surface in muted warm brown with fine soil grain and a few small embedded pebbles, soft value variation, no large stones, no grass. Muted, not orange. ",
 "PAVER_A": GROUND + "Subject: a town road surface made of small rectangular stone pavers laid in a perfect running-bond pattern: every paver is a similar small rectangle about twice as long as it is wide, about 30 pavers across the width of the picture, in rows with every second row offset by half a paver; warm pale beige and cream stone with subtle individual tint variation (a few slightly pinker, greyer or browner pavers), narrow darker joints with cool grey-brown fill, tiny chips and fine grain on each paver, a very thin warm highlight on the upper-left edge of each paver, a few very small moss specks in joints. Neat and intentionally designed, welcoming fantasy town. ",
 "KERB": ("Game asset sheet of separate stone kerb and landscaping edge pieces seen from straight above (top-down): (1) twelve separate rounded-rectangle kerb stones of different lengths (short, medium, long) in warm pale grey-beige stone with softly rounded ends, a thin warm highlight on the upper-left edge and a cool shadow on the lower-right edge; "
          "(2) four separate curved kerb arc pieces, each a quarter circle of kerb stone; (3) six separate small clumps of short green grass tufts with a few blades that overlap a stone edge. All pieces are flat, small and clean. " ),
 "DECALS_A": ("Game asset sheet of separate small ground decals seen from straight above (top-down), each individual and complete: five different small groups of tiny white, pale yellow and pale pink wildflowers with green leaves; four different clover clusters; five different short grass tufts of varied shape; three small flowering weeds. All small, soft and natural, in the same painted finish. " ),
 "DECALS_B": ("Game asset sheet of separate small ground decals seen from straight above (top-down), each individual and complete: eight different small stones and pebble groups in warm grey and brown; six different fallen leaves (green, golden, brown); four different short twigs; three small moss patches; two small mushroom clusters in muted brown. All small and natural, in the same painted finish. " ),
 "MEDALLION": ("A single round inlaid paving medallion seen from straight above: an outer ring of warm gold-bronze inlay, a rim of pale stone, and an inner dark slate-blue disc with a stylised sprouting leaf emblem in warm gold and teal, flat and decorative, set as if cut into stone pavers, with a thin warm highlight on the upper-left of the ring. Symmetric, about 5 units across. " ),
}
KIND = {"KERB": "sprite", "DECALS_A": "sprite", "DECALS_B": "sprite", "MEDALLION": "sprite"}
def prompt(k): return P[k] + BEAST + S + AG + (AS if KIND.get(k) == "sprite" else "")
led = json.load(open("ledger.json")) if os.path.exists("ledger.json") else {"cap": CAP, "jobs": []}
spent = sum(j.get("credits_debited", 0) for j in led["jobs"])
for k in sys.argv[1:]:
    if spent + 1 > CAP: print("CAP REACHED"); break
    kk = k.split("__")[0]; p = prompt(kk)
    cmd = ["curl", "-s", "-m", "120", "https://api.gamelabstudio.co/v1/generate/image", "--form-string", f"prompt={p}", "-F", "images=@beast_style_ref_v2.png", "-F", "width=1536", "-F", "height=1152", "-F", "2d=true"] + (["-F", "transparent_bg=true", "-F", "chroma_key_hex=#FF00FF"] if KIND.get(kk) == "sprite" else [])
    r = subprocess.run(cmd, capture_output=True, text=True)
    try: d = json.loads(r.stdout)
    except Exception: print(k, "BAD", r.stdout[:300]); break
    cd = d.get("credits_debited", 0); spent += cd
    led["jobs"].append({"key": "E1_" + k, "job_id": d.get("job_id"), "w": 1536, "h": 1152, "credits_debited": cd, "status": d.get("status"), "prompt": p}); json.dump(led, open("ledger.json", "w"), indent=1)
    print(k, d.get("job_id"), d.get("status"), "debited", cd, "total", spent, d.get("error", ""))
    if cd != 1: print("STOP: debit not 1"); break
