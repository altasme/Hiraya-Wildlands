#!/usr/bin/env python3
"""Builds world_asset_registry.json (WAD-4): one centralized list of world entities with stable IDs.
Sources (read-only): ART town manifest v2 (visual elements, PROPOSED), DES data files (NPCs, POIs, gate, habitats, region).
Run: python3 -B -I build_registry.py   (from anywhere)   -> registry/world_asset_registry.json"""
import json, glob, os
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.abspath(os.path.join(here, "../../../../.."))
rel = lambda p: os.path.relpath(p, root)
MOD = {"BLD":"mod_building","LMK":"mod_landmark","WAL":"mod_wall","FEN":"mod_fence","PLT":"mod_planter_hedge","ROK":"mod_rock","ISL":"mod_planted_island","BEN":"mod_bench","PRP":"mod_table_set","LMP":"mod_lamp","BAN":"mod_banner","EMB":"mod_emblem","STR":"mod_stairs","TRE":"mod_tree","SHR":"mod_shrub","FLW":"mod_flower_patch","WTR":"mod_water_feature","PTH":"mod_path","PAV":"mod_paving","NPC":"mod_ambient_npc"}
KIND = {"BLD":"building","NPC":"ambient_npc","WTR":"water","PTH":"ground","PAV":"ground","TRE":"vegetation","SHR":"vegetation","FLW":"vegetation"}
E = []
mp = os.path.join(root, "documentation/art/town/data/town_manifest_v2.json"); M = json.load(open(mp))
LAY = "town_v2_proposed"
for sec in ("buildings","props","vegetation","ambient_npcs","water","ground_zones"):
    for e in M[sec]:
        c = e["category"]; r = {"id": e["id"], "kind": KIND.get(c, "prop"), "name": e["name"], "layout": LAY, "region": "region_ph_01", "module": MOD[c], "owner": "ART", "status": "PROPOSED",
             "tile_box": e["tile_box"], "sort_origin": e["sort_origin_tile"], "layer": {"BLD":"object+overhead","TRE":"object+overhead","NPC":"object","WTR":"ground","PTH":"ground","PAV":"ground","FLW":"ground-decal"}.get(c, "object"),
             "source": rel(mp)+"#"+e["id"]}
        if c == "BLD": r["footprint"] = e["footprint_tiles"]; r["door"] = e["door"]; r["role"] = e.get("role")
        if "blocked" in e and e["blocked"]: r["blocked_tiles"] = e["blocked"] if c != "BLD" else None
        if c == "NPC": r["tile"] = e["blocked_tile"]; r["function"] = e["function"]
        E.append({k: v for k, v in r.items() if v is not None})
for kind, pat in (("npc", "npcs"), ("poi", "pois")):
    for f in sorted(glob.glob(os.path.join(root, "data", pat, "*.json"))):
        d = json.load(open(f)); E.append({"id": d["id"], "kind": "gameplay_"+kind, "name": d["name"], "layout": "any", "region": d["region"], "tile": d["pos"], "owner": "DES", "status": "PROPOSED" if "PH_" in d["name"] else "APPROVED", "source": rel(f), **({"requires_flag": d["requires_flag"]} if "requires_flag" in d else {}), **({"facing": d["facing"]} if "facing" in d else {})})
R = json.load(open(os.path.join(root, "data/regions/region_ph_01.json")))
E.append({"id": R["id"], "kind": "region", "name": R["name"], "layout": "any", "region": R["id"], "size": R["size"], "owner": "DES", "status": "APPROVED (96x64 data on main)", "source": rel(os.path.join(root, "data/regions/region_ph_01.json"))})
for g in R["gates"]: E.append({"id": g["id"], "kind": "gate", "name": "Cave Gate", "layout": "any", "region": R["id"], "tile_box": [g["rect"][0], g["rect"][1], g["rect"][0]+g["rect"][2], g["rect"][1]+g["rect"][3]], "requires_flag": g["requires_flag"], "owner": "DES", "status": "APPROVED", "source": "data/regions/region_ph_01.json"})
for h in R["habitat_zones"]: E.append({"id": h["habitat"], "kind": "habitat_zone", "name": h["habitat"], "layout": "any", "region": R["id"], "rects": h["rects"], "biome": {"hab_dense_forest":"bio_forest","hab_river_lake":"bio_river_lake","hab_cave":"bio_cave"}[h["habitat"]], "owner": "DES", "status": "APPROVED (rects of the 96x64 data; town_v2 re-cut PROPOSED)", "source": "data/regions/region_ph_01.json"})
out = {"schema": "des_world_asset_registry_v1", "generated_by": "registry/build_registry.py", "counts": {}, "entries": E}
for e in E: out["counts"][e["kind"]] = out["counts"].get(e["kind"], 0) + 1
json.dump(out, open(os.path.join(here, "world_asset_registry.json"), "w"), indent=1)
print(len(E), "entries", out["counts"])
