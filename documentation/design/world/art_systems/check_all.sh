#!/usr/bin/env bash
# Runs the DES world design checks for the VS-1 region: approved layout (with region data) and the proposed town v2 layout (with the draft cover).
# Usage: bash documentation/design/world/art_systems/check_all.sh   (from the repo root)
set -e; D=documentation/design/world/art_systems
python3 -B -I $D/registry/build_registry.py >/dev/null
python3 -B -I $D/des_world_check.py --composition $D/composition/region_ph_01.composition.json --registry $D/registry/world_asset_registry.json --region data/regions/region_ph_01.json | tail -1
python3 -B -I $D/des_world_check.py --composition $D/composition/region_ph_01_town_v2.composition.json --registry $D/registry/world_asset_registry.json --cover documentation/design/world/town_v2/collision_cover_town_v2_des_draft.json | tail -1
