"""ADAPTATION REGISTER for Town Design Package v2: the single list of every place where the approved composition must change, move, resize or be reinterpreted to meet game requirements. Status values: BASELINE (as designed), ADAPT-REQUESTED (sent to DES/ENG), ADAPTED (finding received and package revised), REJECTED-BY-DIRECTOR. Rows are appended; nothing is deleted."""
import csv, os
H = ["id", "area", "approved baseline (package v2)", "why adaptation may be needed", "owner of decision", "status", "finding / response", "package change (version, files)"]
R = [
("AD-01", "Map size", "96 x 70 region, town frame x17-72, y37-68", "DES verifier asserts 64 rows; region json is 96 x 64", "DES", "ADAPT-REQUESTED", "", ""),
("AD-02", "Tamer Center footprint", "mass x39-51, y41-49 (13.7 x 9.2 painted); entrance (46,50) unchanged", "old footprint 4 x 3 at x44-47, y47-49", "DES", "ADAPT-REQUESTED", "", ""),
("AD-03", "Forest habitat", "[10,24,30,13] + [10,37,7,32], 71.7 percent walkable", "x17-39 below y37 becomes town", "DES", "ADAPT-REQUESTED", "", ""),
("AD-04", "River habitat", "re-cut to the reference river, 62.3 percent walkable", "rule >= 60 percent", "DES", "ADAPT-REQUESTED", "", ""),
("AD-05", "Bridge and npc_ph_02", "bridge x62-66, y54-56; npc_ph_02 about (68,55); east link x73-75", "bridge was x66-72, y44-46", "DES", "ADAPT-REQUESTED", "", ""),
("AD-06", "West road", "west entry y44-46 plus terraced paths", "old diagonal road to (13,43)", "DES", "ADAPT-REQUESTED", "", ""),
("AD-07", "Spine and gate pacing", "spine ends at north loop y40; gate approach 53 steps", "DES limit is 40 steps; options: raise to about 55, or add an east lane (design change)", "DES + director", "ADAPT-REQUESTED", "", ""),
("AD-08", "Collision cover", "160 rectangles derived from footprints (data/collision_cover_town_v2_proposed.json)", "DES owns walkability; heuristic footprints need review at every building, wall, fence and planter", "DES + ENG", "ADAPT-REQUESTED", "", ""),
("AD-09", "Ambient NPC tiles", "9 placeholder characters, blocked tiles, no function", "roles and blocking are DES decisions", "DES", "ADAPT-REQUESTED", "", ""),
("AD-10", "Cave entrance", "reference cave drawn as a sealed rock arch at about (65.5-68.8, 37.5-40.8); real Cave Gate unchanged", "option: make it the real gate", "DES + director", "ADAPT-REQUESTED", "", ""),
("AD-11", "Elevation", "terraces and stairs painted, gameplay single elevation", "N12 no stairs-only routes; monument and north loop reached by stairs", "DES", "ADAPT-REQUESTED", "", ""),
("AD-12", "Fence, planter, hedge collision", "base row only (1 tile)", "reference fence lines are thinner than a tile", "DES + ART", "ADAPT-REQUESTED", "", ""),
("AD-13", "Overhead pass", "0.5-tile roof band; whole painted mass blocked", "needs ENG overhead layer (G3)", "ENG", "ADAPT-REQUESTED", "", ""),
("AD-14", "Texel density and streaming", "authored 128 px per tile; zone packs; first load about 27 MB PNG mid", "browser budget BR-31, phone texture memory unmeasured", "ENG + director", "ADAPT-REQUESTED", "", ""),
("AD-15", "Manifest format", "data/town_manifest_v2.json (ART format)", "ENG owns the world package schema (tools/validate_world/world_package.schema.json)", "ENG", "ADAPT-REQUESTED", "", ""),
("AD-16", "Scale reading", "30 px per tile (+-5, ESTIMATE from Tamer height)", "if ENG or DES fix a different tile scale, every coordinate rescales", "ART", "BASELINE", "", ""),
("AD-17", "Unseen faces and House C door", "estimates (door at ref px (490,515); rear and side faces TBD)", "not visible in the reference", "ART", "BASELINE", "", ""),
("AD-18", "Logged geometry repairs", "20 repairs (door gaps, sealed pockets, links) listed in 06", "should be replaced by hand-checked tiles once DES owns the map", "DES + ART", "ADAPT-REQUESTED", "", ""),
]
with open("data/adaptation_register.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(H); w.writerows(R)
md = "# Adaptation register: Town Design Package v2\n\nOwner: ART. Opened 2026-12-22 (H-ART-0166). The director approved package v2 as the visual and composition baseline; DES and ENG adapt it to game requirements. **This register is the single list of everything that must move, change size or be reinterpreted.** Rows are appended, never deleted. The registry (`ref_registry.py`, `data/reference_registry.csv`) stays the source of truth for the *intended* composition; when a finding is accepted ART revises registry, manifest, docs and assets, bumps the package version (v2.1, v2.2...) and records the change here with before and after coordinates.\n\nProtocol: DES/ENG post findings in their handoff files or on the request rows R-ART-060 (DES) and R-ART-061 (ENG); ART answers within the same session by (1) accepting, (2) proposing an alternative that keeps composition, or (3) escalating to the director if a landmark would be removed or redesigned (never done silently). Machine-readable copy: `data/adaptation_register.csv`.\n\n| "+" | ".join(H)+" |\n|"+"|".join("---" for _ in H)+"|\n"+"\n".join("| "+" | ".join(r)+" |" for r in R)+"\n"
open("ADAPTATION_REGISTER.md", "w").write(md)
