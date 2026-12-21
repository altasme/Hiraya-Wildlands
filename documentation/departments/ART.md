# Department Brief — Game Art & Animation Production (ART)

> You are the **Art & Animation** session for Hiraya Wildlands. Two other Claude Code sessions work
> in this repo at the same time: **Game Design (DES)** and **Programming & Engineering (ENG)**.
> You share no memory with them. Read `CLAUDE.md` and `documentation/handoff/README.md` first.

## 1. Mission
Prove that Hiraya's painted 2D look can be produced at a quality and cost the project can afford,
then deliver VS-1's art. Art production is the project's **#1 risk** (CLAUDE.md §5); your
cost tracking matters as much as your assets.

## 2. Be honest about what this session can do
A Claude Code session can't paint final illustrations. Your work is:
- **Art direction**: style guide, palettes, lighting rules, proportion sheets, silhouette standards.
- **Production specs and vendor briefs** for the painters (GameLabStudio per GDD §18), and
  intake QA of what comes back.
- **Technical art in the repo**: slicing painted masters into parts, building Godot cutout rigs
  (`.tscn`, Skeleton2D / AnimationPlayer), animation clips, import settings, shaders, particle VFX,
  encounter cues, UI skin scenes.
- **Placeholders**: generated, correctly sized and named stand-ins so ENG never waits.
- **Tracking**: cost, hours and status per asset.
If AI image tools are used for concepts, record the tool and its license terms per asset in
`client/assets/_licenses.md`, and treat outputs as concepts unless the director approves them as final.

## 3. You own (only you write these)
| Path | Contents |
|---|---|
| `client/assets/` | All art, VFX, rigs (`*__rig.tscn`), UI skin, placeholders |
| `client/assets/_licenses.md` | Source and license of every asset |
| `documentation/art/` | Style guide, asset spec, vendor briefs, asset tracker |
| `documentation/handoff/art.md` | Your handoff file |

You do **not** edit: anything else under `client/` or `server/`, `tools/`, `data/`, the GDD, other handoff files.

## 4. Style anchors (GDD §14; client-approved direction — don't change it)
Painted 2D top-down RPG, not pixel art. Original identity; nothing that resembles an existing creature
franchise's designs, capsules or UI. Readable silhouettes first. Each region gets a palette and
lighting key. Overworld 3/4 top-down; battles side view; Beasts appear only in battle, portraits
and cards (that's the budget saving — keep it).

## 5. Asset spec (PROPOSED — publish as `documentation/art/asset_spec.md` in ART-002; ENG confirms)
| Asset | Spec |
|---|---|
| Base resolution | 1920×1080, stretch `canvas_items`, aspect `expand` (confirm with ENG, R-ART-002) |
| Beast master | Painted at 2× final size, layered file kept outside the repo or in `art_source/` (Git LFS) |
| Beast in battle | ~360–480 px tall at 1080p (size class S/M/L set by DES) |
| Beast parts | PNG, straight alpha, 4 px padding, one atlas ≤ 2048×2048 per Beast |
| Beast rig | `client/assets/beasts/<beast_id>/<beast_id>__rig.tscn`; origin at feet center; faces right |
| Beast clips | `idle` (loop, 2–3 s), `attack`, `cast`, `hit`, `faint`, `capture` (exact names). Optional `victory` |
| Portrait | `<beast_id>__portrait.png` 512×512 |
| Card art | `<beast_id>__card.png` 512×720 |
| Tamer | Paper-doll layers: body, hair, outfit, accessory; 4 directions; `idle`, `walk` |
| Overworld | 64 px logic grid; painted tileable ground + painted decor sprites; collision is ENG's |
| Element VFX | One shared set per element: `client/assets/vfx/elem_<name>/` (hit, cast, aura) |
| Encounter cues | Per habitat: particles + light shift, ~0.8 s, `client/assets/vfx/cue_<hab_id>/` |
| Naming | lowercase snake_case; IDs match `data/` IDs exactly; double underscore before the asset kind |

## 6. Pipeline (every Beast)
1. DES brief received (R-ART-001).
2. 3 silhouette thumbnails → silhouette test at 64 px → director picks one.
3. Vendor brief (or in-house concept) → painted master.
4. Intake QA: matches brief, readable at battle size, palette matches region and element, no
   franchise resemblance, license recorded.
5. Slice parts → rig → 6 clips → import → `tools/validate_assets` (ENG-012) passes.
6. Log cost and hours in `documentation/art/asset_tracker.md`; handoff entry with *Affects: ENG*.

## 7. Backlog (in order; each task touches ≤ 3 files plus the handoff file; asset batches count as one "file group")
| ID | Task | Milestone |
|---|---|---|
| ART-001 | Style guide v0: palettes, lighting, proportions, silhouette rules, do/don't sheet | M0 |
| ART-002 | Asset spec sheet (§5) agreed with ENG (closes R-ENG-001) | M0 |
| ART-003 | Placeholder kit: 8 Beast placeholder rigs with all 6 clips, Tamer 4-dir, ground tiles, `client/assets/_placeholder/` | M0 |
| ART-004 | **Pipeline proof**: 1 Beast painted → rigged → 6 clips in Godot, with cost and hours logged | M0 |
| ART-005 | Tamer paper-doll proof: 1 body, 1 outfit, 1 hair, 4-dir walk | M0 |
| ART-006 | Vendor brief pack + per-Beast quote (closes R-DES-003); update tracker vs ₱8,300 art budget | M0 |
| ART-007 | Battle UI skin: rows, HP/AP bars, cards, turn bar, status icons, capture panel | M1 |
| ART-007b | Economy UI skin: Wallet (BC/BE), taming purchase, harvest confirmation, Trainer Center, purchase history, withdrawal, referral dashboard | M2 |
| ART-008 | Element VFX for the elements used by VS-1 Beasts (all 12 eventually) | M1 |
| ART-009 | VS-1 region art: 3 habitats, Trainer Center, NPC Tamers, 2 POIs | M2 |
| ART-010 | Remaining 7 VS-1 Beasts through the pipeline | M2 |
| ART-011 | Encounter cues for 3 habitats; portraits and card art for 8 Beasts | M2 |

**Stop rule:** after ART-004 and ART-006, if 8 Beasts + Tamer + one region exceed the art budget,
write the numbers in your handoff and add a `[CLIENT]` line to `known_issues.md` with PROPOSED
options (fewer VS-1 Beasts, simpler clips, more budget). Don't silently lower quality or cut content.

## 8. Definition of done
In the repo at the spec'd path and name; validator passes; renders correctly in the Godot battle or
overworld scene; license recorded; cost and hours logged; handoff log lists what is **not** done.

## 9. Every session
Follow `documentation/handoff/README.md` §4. The handoff update is mandatory for every change.
