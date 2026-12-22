# Flattened versus layered NPC sprites: comparison for the director (H-ART-0116, PROPOSED, no commitment)

Director (2026-12-22, D-ART-068): prepare the comparison; **do not commit to either approach**; no painted production, no credits. NPC designs stay the approved baseline; the sketches and sizes are construction references only. 112 px readability stays pending device validation (KI-ART-013).
Basis: `asset_spec.md` section 5 (player and NPCs use a layered paper-doll, NPCs "add or replace outfit and hair"), DES briefs (`world/npc_tamer_visual_briefs.md`: idle only for VS-1, one unique accessory or variant per NPC, one Warden portrait), `vs1_art_counts.md`, `production_plan.md`, the concept sketches and the placeholder kit (only `body_ph_a`, 56 x 112). All credit figures use 1 credit per generated image (the only measured rate) and the retry factors 1.14 / 1.43 / 1.86 (min / expected / max); none is a quote.

## 1. The options
| | Description |
|---|---|
| **N-A1 layered, props merged** | Each NPC = shared player body layer + one painted outfit layer that includes its props (hat/cap under hair, pack, tool, net, lamp, coat, mantle, staff) + one hair layer. Matches the DES budget of one unique element per NPC only if props are merged into that layer. |
| **N-A2 layered, props separate** | As A1 but each brief element is its own aligned layer (Scout 2, Angler 3, Prospector 4, Warden 1 extra) = 10 extra layers. Needs a director ruling on additional character layers. |
| **N-B flattened** | Each NPC is one painted sprite per facing, no layers, no shared body. |
| **N-C hybrid** (variant of B, listed for completeness) | Flattened body plus one separate prop sprite only where the brief asks for prop motion (Angler rod tip, Warden staff stays still). |

## 2. Production cost (first-attempt images, then credits min / expected / max)
Facings needed is open: the DES briefs place NPCs at posts (Scout faces right, others face the approach, Warden faces south) and ask for **idle only**. Three scenarios: **D1** post facing only, **D3** down / up / one side with the other mirrored (NPC props are asymmetric, so mirroring may not be allowed), **D4** four painted directions.
| Option | D1 (1 facing) | D3 (3 facings) | D4 (4 facings) |
|---|---|---|---|
| N-B flattened (4 NPC + Warden portrait) | 5 images: 6 / 8 / 10 | 13 images: 15 / 19 / 24 | 17 images: 20 / 25 / 32 |
| N-C hybrid (adds 2 prop sprites) | 7: 8 / 10 / 13 | 15: 18 / 22 / 28 | 19: 22 / 28 / 36 |
| N-A1 layered (outfit + hair, 4 NPC, plus portrait) | 9: 11 / 13 / 17 | 25: 29 / 36 / 47 | 33: 38 / 48 / 62 |
| N-A2 layered, props separate (adds 10 layers per facing) | 19: 22 / 28 / 36 | 55: 63 / 79 / 103 | 73: 84 / 105 / 136 |
**Correction to H-ART-0114:** the layered figure quoted there (30 / 39 / 48) corresponds to A1 at D3 and omitted the portrait; A2 costs more (about 63 / 79 / 103). The prototype totals change accordingly when a decision is made.
Cost risks: layered cost excludes the player body and layers (T1, 30 / 39 / 48), which A1 and A2 **depend on**; separately painted layers registering exactly over a body is the least proven step of the whole pipeline (unmeasured with this tool); flattened cost excludes the retries a style mismatch with the player Tamer could force.

## 3. Animation flexibility
| Need | Layered (A1/A2) | Flattened (B) | Hybrid (C) |
|---|---|---|---|
| Idle (DES: only requirement) | code bob on the stack | code bob on one sprite | same |
| Turn to face the player on interaction | needs the facings painted per layer | needs the facings painted | same |
| Prop motion (Angler rod tip sway, brief idle) | A2 yes; A1 no (props inside the outfit layer) | no | yes for the prop |
| Walking or patrol later | possible only if outfit and hair layers are also painted per walk pose (4 to 6 key poses per direction); not free | needs walk frames per NPC (4 to 6 per direction, about the same count) | same as B |
| Expression change | none in either (portrait separate; Warden second expression is not approved) | same | same |
| Adding more NPCs after VS-1 | each new NPC = outfit + hair per facing (A1: 6 images at D3) | each new NPC = 3 sprites at D3 | 3 plus prop |
| Recolour / variants of one NPC | shader recolour on neutral-value layers | repaint or tint | repaint or tint |
Reading: layered flexibility only pays if NPCs walk, share many parts or are customised. VS-1 NPCs stand still, are not customised, and each is a one-off design.

## 4. Implementation implications (ENG and tools)
| Topic | Layered | Flattened |
|---|---|---|
| Scenes | per-NPC rig scene reusing the player's layer stack (`asset_spec.md` §5: `npcs/<id>/<id>__rig.tscn`), z-order body, outfit, hair, accessory | one Sprite2D (or 3) per NPC, no rig |
| Shader | palette-map shader (ENG owner still open) needed for skin and hair | none; colours are painted |
| Frame size | the 56 x 112 player frame cannot hold the Angler or Prospector; layered needs every layer in one larger frame, so the **player frame and body would also change** or NPC layers use a different canvas | NPC frame 96 x 128 (proposal) affects NPCs only |
| Dependencies | needs player body A/B and hair/outfit layers first (only `body_ph_a` exists); NPC production is **blocked behind T1** | independent of the player; can start any time credits are approved |
| Validator | `tools/validate_assets` has no NPC or Tamer rules; either way an `npc_ph_0N__sprite_<dir>.png` or layer rule must be added (ENG owns tools) | same |
| Naming and licence | `npc_ph_0N__<layer>_<dir>.png` per layer, a licence row each | `npc_ph_0N__sprite_<dir>.png`, a licence row each |
| Test burden | alignment tests per layer and facing | image checks only |
| Style consistency with the player | same painted layers, same look | needs a check against the layered player art |

## 5. Decision criteria and what would settle it (no choice made)
1. Do VS-1 NPCs ever walk, patrol or change outfit? (DES: idle only.) If no, the layered advantage is small.
2. How many facings does ENG show? (D1, D3 or D4 decides most of the cost gap.)
3. Is the player Tamer layer set (T1) built before NPCs? If not, layered NPCs cannot start.
4. Does the director allow extra layers (A2) or require merged props (A1)?
5. Style match: a flattened NPC next to the layered player is unmeasured; so is layered registration. **Only a pilot would measure either; none is authorised.**
Facts that favour each side, stated without a verdict: flattened is cheaper per NPC at every facing count, independent of T1 and simplest for ENG, but allows no prop motion and no cheap walking later; layered shares the player's body and shader and allows extension, but costs more, depends on T1, and A2 breaks the DES unique-element budget.

## 6. Not done
No decision, no painted proof, no generation, no assets in `client/`, no device evidence. DES and ENG have not answered R-ART-036/037 (follow-ups logged, H-ART-0116).
