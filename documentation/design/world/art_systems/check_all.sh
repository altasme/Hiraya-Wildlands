#!/usr/bin/env bash
# Runs the DES world design checks for the VS-1 region. Usage (repo root): bash documentation/design/world/art_systems/check_all.sh
# 1. current layout v2 against data/ (region, NPCs, POIs), registry and exact collision cover; 2. the superseded v1 layout (map-level checks only).
set -e; D=documentation/design/world/art_systems
python3 -B -I $D/registry/build_registry.py >/dev/null
python3 -B -I $D/des_world_check.py --composition $D/composition/region_ph_01.composition.json --registry $D/registry/world_asset_registry.json --region data/regions/region_ph_01.json | tail -1
python3 -B -I $D/des_world_check.py --composition $D/composition/region_ph_01_v1_superseded.composition.json | tail -1
