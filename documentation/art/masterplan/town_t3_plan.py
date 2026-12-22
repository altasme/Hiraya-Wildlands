"""Production plan for the T3 blueprint: asset inventory, per-phase credits, sizes, load. ESTIMATES (method stated); writes TOWN_T3_PRODUCTION_PLAN_v1.md and v3/town_t3_production.csv|json."""
import os, sys, json, csv, math; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
T = 128
def px(w, h): return (round(w*T), round(h*T))
# (phase, id, asset, reference ids, W px, H px, count, reuse, load)
A = [
 ("A", "A1", "Tamer Center, whole painted mass (4 generated pieces: tower and facade, west wing, east wing, porch with glass door)", "R01", *px(13.7, 9.2), 1, "unique, hero", "first load"),
 ("B", "B1", "Balcony house family (2 variants)", "R11, R18", *px(5.5, 5.5), 2, "1 sheet, 2 variants", "R18 streamed, R11 streamed"),
 ("B", "B2", "Tall narrow house and flat small house", "R12, R13", *px(5.0, 5.0), 2, "unique", "streamed"),
 ("B", "B3", "Flat house with planter and modern wood-base house", "R19, R20", *px(6.0, 5.5), 2, "unique", "first load (R19, R20 visible from the plaza)"),
 ("B", "B4", "Market with awning and produce", "R14", *px(8.5, 5.8), 1, "unique", "streamed"),
 ("B", "B5", "Cafe building (terrace furniture in phase G)", "R15", *px(5.2, 5.0), 1, "unique", "streamed"),
 ("B", "B6", "Blue-awning stall and notice-board kiosk", "R16, R17", *px(4.2, 3.5), 2, "unique", "first load"),
 ("B", "B7", "Blue-roof waterside huts (2 variants)", "R09, R10", *px(3.3, 3.5), 2, "1 sheet, 2 variants", "streamed"),
 ("C", "C1", "South entrance arch with banners", "R03", *px(7.2, 4.3), 1, "unique landmark", "streamed"),
 ("C", "C2", "Crystal monument on its platform", "R04", *px(5.0, 5.0), 1, "unique landmark", "streamed"),
 ("C", "C3", "Cave entrance, rock arch with emblem (decorative)", "R05", *px(3.3, 3.3), 1, "unique landmark", "streamed"),
 ("D", "D1", "River water surface tile and shore autotile atlas", "R32", 1056, 792, 2, "reusable tileset", "streamed"),
 ("D", "D2", "Waterfalls (upper, lower, splash)", "R06, R07", *px(3.5, 3.7), 3, "unique", "streamed"),
 ("D", "D3", "Lily pads, ripples, rocks in water (decal sheets)", "R32", 1024, 1024, 2, "reusable decals", "streamed"),
 ("D", "D4", "Arched wooden footbridge", "R08", *px(6.7, 3.3), 1, "unique", "streamed"),
 ("D", "D5", "Wooden dock with barrel", "R10", *px(8.0, 2.2), 1, "unique", "streamed"),
 ("E", "E1", "Retaining-wall and terrace kit", "R29, R30", 2048, 1024, 1, "reusable kit", "streamed"),
 ("E", "E2", "Stairs kit (flights, side views)", "R29, R30", 1536, 1024, 1, "reusable kit", "streamed"),
 ("E", "E3", "Dirt path autotile atlas", "R31", 1056, 792, 1, "reusable tileset", "first load"),
 ("E", "E4", "Cobble terrace paving variant tile", "R29", 768, 576, 1, "reusable tile", "streamed"),
 ("F", "F1", "Broadleaf trees (2 variants)", "belt and clusters", *px(4.6, 4.9), 2, "reusable", "first load"),
 ("F", "F2", "Blossom trees (3 variants)", "left and top trees", *px(5.0, 4.8), 3, "reusable", "streamed"),
 ("F", "F3", "Canopy-belt modules", "frame belt", 1024, 1024, 2, "reusable modules", "first load"),
 ("F", "F4", "Shrubs, flower beds, hedges", "gardens", 1536, 1024, 1, "reusable atlas", "first load"),
 ("F", "F5", "Boulders and cliff rocks", "R07, R08 banks", 1024, 768, 1, "reusable atlas", "streamed"),
 ("G", "G1", "Lamps with banners", "R21-R26", 1024, 768, 1, "reusable atlas", "first load"),
 ("G", "G2", "Benches, notice boards, signposts", "R27, R28, R17", 1024, 1024, 1, "reusable atlas", "first load"),
 ("G", "G3", "Wooden fences, railings, low planter walls", "fences", 1536, 768, 1, "reusable atlas", "first load"),
 ("G", "G4", "Market and cafe props: crates, baskets, barrels, bicycle, tables, umbrellas, chairs", "R14, R15, R10", 2048, 1024, 1, "reusable atlas", "streamed"),
 ("G", "G5", "Planter boxes and hedge modules", "R19, R20", 1024, 1024, 1, "reusable atlas", "first load"),
]
PH = {"A": ("Tamer Center hero (the style gate)", 5, "4 pieces plus 1 lighting and glass pass; proves the Beast-matched front-facing building style before any other building is made"),
      "B": ("Buildings", 8, "3 house sheets, market, cafe, stall and kiosk, 2 huts, 1 signage and awning variant pass"),
      "C": ("Landmarks", 6, "arch 2, crystal monument 2, cave entrance 2"),
      "D": ("Water and bridge", 10, "water and shore atlases 4, waterfalls 3, bridge 2, dock 1"),
      "E": ("Terrain kits", 7, "walls and terraces 3, stairs 2, dirt path 1, cobble variant 1"),
      "F": ("Vegetation", 8, "trees 5, canopy belt 1, shrubs and flowers 2, rocks included in D and E"),
      "G": ("Street furniture and set dressing", 9, "lamps 2, benches and boards 2, fences 2, market and cafe props 3")}
phase = {}
for k, (n, base, why) in PH.items():
    exp = math.ceil(base*1.3); con = max(1, math.ceil(base*0.2)); phase[k] = dict(name=n, base=base, expected=exp, contingency=con, cap=exp+con, why=why)
tot = {k: sum(p[k] for p in phase.values()) for k in ("base", "expected", "contingency", "cap")}
RATIO = (0.25, 0.35, 0.45)
rows = []
for ph, id_, nm, ref, w, h, n, reuse, load in A:
    raw = w*h*4*n/1048576; rows.append(dict(phase=ph, id=id_, asset=nm, ref=ref, px=f"{w} x {h}", count=n, reuse=reuse, load=load, raw_mb=round(raw, 2), png_mb=[round(raw*r, 2) for r in RATIO]))
raw_t = sum(r["raw_mb"] for r in rows); png_t = [round(sum(r["png_mb"][i] for r in rows), 1) for i in range(3)]
first = [round(sum(r["png_mb"][i] for r in rows if r["load"].startswith("first")), 1) for i in range(3)]
byph = {k: [round(sum(r["png_mb"][i] for r in rows if r["phase"] == k), 1) for i in range(3)] for k in PH}
json.dump(dict(phases=phase, totals=tot, assets=rows), open(HERE+"/v3/town_t3_production.json", "w"), indent=1)
with open(HERE+"/v3/town_t3_production.csv", "w", newline="") as f:
    w_ = csv.writer(f); w_.writerow(["phase", "id", "asset", "reference", "pixels_128", "count", "reuse", "load", "raw_rgba_mb", "png_mb_low", "png_mb_mid", "png_mb_high"])
    for r in rows: w_.writerow([r["phase"], r["id"], r["asset"], r["ref"], r["px"], r["count"], r["reuse"], r["load"], r["raw_mb"], *r["png_mb"]])
at = "| ID | Asset | Reference | Pixels at 128 px/tile | Count | Reusable or unique | Raw RGBA MB | PNG MB (low / mid / high) | Load |\n|---|---|---|---|--:|---|--:|---|---|\n" + "".join(f"| {r['id']} | {r['asset']} | {r['ref']} | {r['px']} | {r['count']} | {r['reuse']} | {r['raw_mb']} | {r['png_mb'][0]} / {r['png_mb'][1]} / {r['png_mb'][2]} | {r['load']} |\n" for r in rows)
pt = "| Phase | Content | Base jobs | Expected (x1.3 retries) | Contingency (20%, min 1) | **Hard cap** | Credits | PNG MB mid | What the base covers |\n|---|---|--:|--:|--:|--:|--:|--:|---|\n" + "".join(f"| **{k}** | {p['name']} | {p['base']} | {p['expected']} | {p['contingency']} | **{p['cap']}** | up to {p['cap']} | {byph[k][1]} | {p['why']} |\n" for k, p in phase.items()) + f"| **Total** | | **{tot['base']}** | **{tot['expected']}** | **{tot['contingency']}** | **{tot['cap']}** | | {png_t[1]} | |\n"
rem = 116
doc = f'''# HIRAYA town T3: complete production plan and phased budget (ART, 2026-12-22, H-ART-0164)

**STATUS: PLAN for approval, ESTIMATES, 0 credits spent, nothing generated, no production authorised.** The director authorised developing the plan, not unlimited spend and not generation. Companion: `TOWN_T3_BLUEPRINT_PROPOSAL_v1.md` (layout). Supersedes the earlier 16 / 26 / 36-job estimate (8 invented buildings). Data: `masterplan/v3/town_t3_production.csv|json`; generated by `masterplan/town_t3_plan.py`.

## 1. Method and calibration (what the numbers rest on)
- Unit: one image-generation job = 1 credit (30 of 30 jobs so far), about $0.08 per credit (documented price). A job produces one sheet of 1 to 4 related assets, Beast-referenced, then ART processes it at zero credit.
- Per phase: base = jobs if every sheet passes first time; expected = base x 1.3 (retry factor from E1, where 9 credits covered a planned 7 sheets); contingency = 20 percent, at least 1; **hard cap = expected + contingency**. The cap is the most a phase may spend without a new approval.
- **Calibration risk, stated plainly:** every job so far produced ground or props. No Beast-matched building has ever been accepted (the earlier building tests were rejected). Phase A exists to measure the real first-pass rate for buildings; if it is worse than 1 in 1.3, the later estimates are raised before anything else is spent.
- Credits at the start of this plan: about {rem} (153 minus 37 spent: V1 9, Stage A 8, P0 5, P1a 3, direction test 3, E1 9).

## 2. Phased budget
{pt}
At $0.08 per credit: expected about ${tot['expected']*0.08:.2f}, hard cap about ${tot['cap']*0.08:.2f}. **After the full cap about {rem-tot['cap']} credits would remain** of the {rem}, so the whole town fits the current balance; no extra credits are needed unless the style gate fails repeatedly. Phases are authorised one at a time and each ends with stop, report, director review.
**Recommended first production phase: A (Tamer Center hero), 5 base, 7 expected, hard cap 8.** It is the proof for the building style, the dominant landmark, and the largest single sheet set. Nothing else starts until it is reviewed at gameplay scale.

## 3. Asset inventory (every sheet the reference needs; sizes at 128 px per tile, PNG ratio 0.25 / 0.35 / 0.45 of raw RGBA)
{at}
Total raw RGBA {raw_t:.1f} MB; PNG about {png_t[0]} / {png_t[1]} / {png_t[2]} MB (low / mid / high). **Already produced and reused at zero credit:** E1 grass, forest floor, paver and 47-case road autotile, decals, the medallion (9 credits spent), the earlier graded prop sprites (not approved). **Not in this budget (separate scope):** painted Tamer and ambient NPC characters, animation (waterfall and water loops are static in this plan, animation frames are extra), baked "TAMER CENTER" lettering (the sign is an in-engine label for localisation), audio.
**Reusable versus unique:** unique hero or landmark sheets: A1, B1 to B7, C1 to C3, D2, D4, D5 ({sum(1 for r in rows if r['reuse'].startswith('unique') or r['reuse'].startswith('1 sheet'))} of {len(rows)} lines); reusable tilesets, kits and atlases: the rest, reused across all later regions (forest, river, cave) which is where the credit saving is.

## 4. Resolution and file-size implications
- Authoring 128 px per tile matches the 1920 x 1080 camera (112.9 px per tile on screen), so no upscaling blur; a 64 px per tile runtime variant (a quarter of the memory) is the fallback for the phone.
- **PNG mid estimate {png_t[1]} MB for the whole town; first-load set about {first[0]} / {first[1]} / {first[2]} MB.** DES reports 24 of 30 MB of the browser first-load budget used (D-DES-073), so **the whole town cannot sit in the first load**; section 5 is mandatory.
- Texture memory: raw RGBA {raw_t:.0f} MB at 128 px per tile (about {raw_t/4:.0f} MB at 64 px). Redmi 14C measurements are ENG's (BQ-3); ART gives the formula, ENG the device numbers.
- Estimates only: the building sizes use the reference's painted sizes; the PNG ratio is the one measured on the 7 existing graded sprites (0.24 to 0.45).

## 5. Processing and integration requirements
ART (zero credits, per sheet): keying and alpha clean-up, grading to the Beast reference (saturation at or below the Beast mean), cast-shadow separation, anchor and sorting-origin measurement, autotile masks (water, dirt path, wall and stair kits), splitting tall buildings into base and roof layers where the Tamer must walk behind, footprint and collision json per asset, atlas packing, 64 px runtime variant, validators (placement standard R1-R9 plus the new T3 checks), an offline gameplay-scale review image per phase.
ENG (Godot): zone-chunk loading (first load = spawn view, plaza, Tamer Center and right houses; stream the left terraces, river side, north loop, south arch), y-sort by sorting origin, stepped occlusion for the Tamer Center, tilemap layers for ground and water, collision from DES data, texture compression choice (lossy WebP or KTX for ground and kits, to be tested), mobile texture budget. DES: map, zones, collision, pacing re-check.

## 6. Quality control and revision allowance
Each sheet passes: Beast-match review at gameplay scale next to a Beast on the same ground; silhouette and door-scale check (door about 1.1 Tamer heights, approved rule); light direction (warm upper left); no franchise or religious symbols; no baked text; seams for tilesets. Allowance is the 1.3 retry factor plus the contingency in the cap. A failed gate (phase A not accepted after its cap) stops production and returns to you with options; no silent overspend. Director's visual acceptance is final.

## 7. Phase gates and dependencies
A (style gate, needs your approval of this plan) then B and C (need A accepted) then D, E, F, G can run in any order (D and E depend on DES adopting the T3 map, F and G do not). DES adaptation of the T3 map (blueprint proposal section 5) is needed before ENG integrates anything beyond A. Asset generation never waits on DES for the Tamer Center, but the placement of every asset is provisional until DES validates.

## 8. Not done
Your approval of the plan and of phase A; any generation; DES adaptation; ENG sizing on device; the animation estimate; characters.
'''
open(HERE+"/../TOWN_T3_PRODUCTION_PLAN_v1.md", "w").write(doc); print(tot, png_t, first, raw_t)
