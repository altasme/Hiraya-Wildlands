"""Revised direction test (director-authorised 2026-12-22: up to 3 additional credits, front-facing everything, match the approved Beast artwork; stop and report).
Reference images via the documented project mechanism (images= field, used in the Beast enhancement passes). Never prints credentials; the proxy injects the key.
usage: python3 gen_direction_test.py HOME SHEET [RETRY_*]  ; ledger.json holds job ids/debits; stops at CAP=3 or if a job debits more than 1."""
import subprocess, sys, json, os
CAP = 3
S = ("Premium hand-painted 2D game illustration, polished professional game art, richly layered texture appropriate to each material, soft form shading, warm key light from the upper left with a gentle warm rim light along the lit edges and cool fill shadows, "
     "depth and volume, rich saturated natural colour, clean readable silhouette, refined fine painted detail and edge treatment, a cheerful fantasy-adventure personality. ")
BEAST = ("Use the SECOND reference image ONLY as the target painting technique and finish: its brushwork, level of detail, layered material texture, colour richness and saturation, warm key light with thin warm rim light, cool fill shadows, soft edge treatment and fantasy-adventure personality. "
         "Do NOT copy its animals, fur, creature shapes or colours. The result must look as if the same artist painted it for the same game. ")
A = ("Not pixel art, not a 3D render, not photograph, no smooth glossy surfaces, no plastic look, no noisy mottling, no artificial speckle. No text or letters unless stated, no people, no creatures, no crosses or religious symbols. "
     "Isolated on a plain flat pure magenta (#FF00FF) background with wide empty margins, no ground plane, no scenery, a small soft contact shadow under each object. Original design, not resembling any existing game or franchise.")
FRONT = ("VIEW RULE (strict): every object is shown FRONT-FACING, straight on, perfectly symmetrical about its vertical axis, nothing rotated or turned, no side faces visible, no three-quarter angle, no isometric angle, vertical edges stay vertical; "
         "the camera is only slightly above so that top surfaces show as a thin sliver at most. ")
P = {
 "HOME": ("Paint the modern box home in the FIRST reference image as a final painted game asset. Keep its architecture language: a wide white stucco ground-floor box, a smaller offset timber-clad upper box with a balcony, flat roof with a parapet and solar panels, large warm gold windows, teal pots and window boxes of colourful flowers, front-facing facade. "
          "CHANGE the proportions: a more compact and taller building, only about 1.1 times as wide as it is tall (about 6 units wide and 5.5 units tall including the roof), with a larger front door about 38 percent of the whole building height. " + FRONT
          + "The flat roof is seen from above as a band about one fifth of the building height. " + BEAST + S + A),
 "SHEET": ("Game asset sheet of seven separate objects with wide empty magenta gaps, all the same painted finish and lighting: (1) one large leafy tree seen straight from the front: a perfectly symmetrical rounded canopy of layered leaf clusters and a sturdy trunk centred below it with visible roots, about 3 units wide and 4.5 units tall; "
           "(2) one round flowering shrub with pink and white blossoms, seen straight from the front, about 1.2 units wide; (3) a modern lamp post about 2.4 units tall with a warm glowing lantern and a hanging teal banner with a simple white leaf shape, flat and facing the viewer; "
           "(4) a wooden park bench about 1.5 units wide seen straight from the front with its slatted seat and back; (5) a rectangular wooden flower planter box overflowing with colourful flowers, front face toward the viewer; "
           "(6) a wooden notice board on two posts with a small symmetrical gable roof and a blank cork pinboard, facing the viewer squarely; (7) a wooden direction sign on one post with two blank plates, facing the viewer squarely. " + FRONT + BEAST + S + A),
}
P["RETRY_SHEET"] = P["SHEET"]; P["RETRY_HOME"] = P["HOME"]
REFS = {"HOME": ["home_arch_ref.png", "beast_style_ref.png"], "SHEET": ["beast_style_ref.png"], "RETRY_SHEET": ["beast_style_ref.png"], "RETRY_HOME": ["home_arch_ref.png", "beast_style_ref.png"]}
led = json.load(open("ledger.json")) if os.path.exists("ledger.json") else {"cap": CAP, "jobs": []}
spent = sum(j.get("credits_debited", 0) for j in led["jobs"])
for k in sys.argv[1:]:
    if spent + 1 > CAP: print("CAP REACHED"); break
    cmd = ["curl", "-s", "-m", "120", "https://api.gamelabstudio.co/v1/generate/image", "--form-string", f"prompt={P[k]}"] + sum([["-F", f"images=@{r}"] for r in REFS[k]], []) + ["-F", "width=1536", "-F", "height=1152", "-F", "2d=true", "-F", "transparent_bg=true", "-F", "chroma_key_hex=#FF00FF"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    try: d = json.loads(r.stdout)
    except Exception: print(k, "BAD", r.stdout[:300]); break
    cd = d.get("credits_debited", 0); spent += cd
    led["jobs"].append({"key": "DT_" + k, "job_id": d.get("job_id"), "w": 1536, "h": 1152, "credits_debited": cd, "status": d.get("status"), "refs": REFS[k], "prompt": P[k]}); json.dump(led, open("ledger.json", "w"), indent=1)
    print(k, d.get("job_id"), d.get("status"), "debited", cd, "total", spent, d.get("error", ""))
    if cd != 1: print("STOP: debit not 1"); break
