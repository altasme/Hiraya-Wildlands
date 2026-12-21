# Art Production Plan — GameLabStudio Pro (ART-006, part 1)

| Field | Value |
|---|---|
| Owner | ART |
| Status | DRAFT — Pro Plan figures **UNVERIFIED** (§2); capacity gap raised as KI-ART-003 `[CLIENT]` |
| Client direction | 2026-12-21: GameLabStudio Pro Plan is the art production tool; available subscription budget **$20**; scope unchanged (8 Beasts); no silent quality or content cuts (D-ART-001) |
| Related | `asset_tracker.md` (per-asset numbers) · `asset_spec.md` (sizes, names, rigs) · ART brief §7 stop rule |

Labels follow GDD §0.1. Everything in this plan that isn't the client direction above is **PROPOSED**.

---

## 1. Summary
1. **The Pro Plan figures are unverified.** This session couldn't open the vendor site: `gamelabstudio.co` doesn't resolve from the cloud
   session. The only figures come from third-party listings: **Pro = $20/month, about 250 credits/month**. The
   credit cost of one generation, the output resolution, transparency, editing tools and the license text are
   all unknown. The director, as the account holder, has to confirm them (§2.3).
2. **The full scope needs about 610–650 generation operations** (§4), before a 25% contingency. Even at 1 credit per
   operation, that is about 2.5 months of Pro credits. **One $20 month is likely to cover about 40% of the scope**,
   less if an image costs more than 1 credit.
3. **The tool alone doesn't produce Godot-ready assets.** Cutout rigs need separated parts with the hidden areas
   filled in. Tilesets need seamless edges. UI needs 9-slice-clean frames. All three take editing operations and manual
   hours, which are tracked separately (§5).
4. **Recommendation (PROPOSED):** spend the first $20 month on the **pipeline proof**: 1 Beast fully
   through the pipeline (ART-004), the Tamer proof (ART-005) and the style tests. Measure the real credits and hours per asset, then
   re-quote the remaining scope from those measurements. The options are in §6. Fewer Beasts and lower quality aren't among them (client direction).

## 2. GameLabStudio Pro — what is known

### 2.1 Reported by third parties (unverified)
| Item | Reported value | Source |
|---|---|---|
| Plans | Indie $10/mo · **Pro $20/mo** · Studio $50/mo; one-time credit bundles also listed | topai.tools listing; Slashdot listing |
| Pro credits | ~250 credits/month (Indie ~120, Studio ~650) | Slashdot listing |
| Free trial | 10 or 20 credits (sources disagree) | Product Hunt, AlternativeTo |
| Commercial use | "Full commercial rights, no attribution required" | AlternativeTo (directory summary, **not the license text**) |
| Vendor site | `gamelabstudio.co` (per Slashdot) | not reachable from this session |

Sources: https://slashdot.org/software/p/Gamelabs-Studio/ · https://topai.tools/t/gamelabstudio-co ·
https://alternativeto.net/software/gamelabs-studio/about/ · https://www.producthunt.com/posts/gamelabs-studio
(searched 2026-12-21). The listings call the product "Gamelabs Studio".

### 2.2 Not known (each one changes this plan)
- Credits per operation: image generation, image edit or inpaint, background removal, upscale, sprite sheet or animation, tileset.
- Maximum output resolution. A Beast master is ~960 px tall (asset_spec §3); card art is 512×720.
- Transparent PNG output, or a background-removal tool.
- **Style reference or consistent-character features**, which 8 Beasts in one cohesive style depend on.
- Image-to-image editing, inpainting and outpainting, which separating rig parts depends on.
- Layered output (PSD), which is unlikely; parts are then separated by editing (§5).
- License text: commercial use, output ownership, whether rights survive cancelling the plan, whether
  uploaded references are used for training, and whether credits roll over.

### 2.3 Director verification checklist (request R-ART-003)
Please check in the GameLabStudio account and its Terms, then paste the answers into the ART handoff or this file:
1. Pro credits per month, and whether unused credits roll over.
2. Credit cost of each operation in §2.2, and the max resolution per tool.
3. Transparent output or background removal: yes/no.
4. Style reference or consistent-character tool: yes/no, and how many references it accepts.
5. Inpaint or edit-region tool: yes/no.
6. License: commercial use; ownership; rights after cancellation; training on uploads; any attribution.
7. Is the $20 **one month**, or a monthly amount? Does it come out of the ₱8,300 art budget (GDD §18.1, CA)?
   GDD §18.1 already lists "GameLabStudio art ₱1,700" under feasibility.
8. Who runs the generations (§3)?

## 3. Workflow and roles (PROPOSED, D-ART-003)
This session has no GameLabStudio account and can't reach the site, so it can't run generations.
| Step | Who | Output |
|---|---|---|
| 1. Brief → prompt pack (prompt, negative prompt, references, settings, target size, attempts budget) | ART session | `documentation/art/prompts/<asset_id>.md` |
| 2. Generate in GameLabStudio | **Operator** (director or a person he names) | raw outputs + the prompt actually used |
| 3. Upload raw outputs | Operator | `art_source/<asset_id>/` (Git LFS, after ENG-001) or a shared folder |
| 4. Intake QA (brief match, silhouette at 64 px, palette, **franchise resemblance**, license) | ART session | pass/fail + edit list |
| 5. Edit pass (part separation, fills, seams) | Operator in the tool, plus manual work where the tool can't | edited outputs |
| 6. Slice, atlas, rig, 6 clips, import, validate | ART session | `client/assets/...` |
| 7. Log credits, operator hours, ART hours, license | ART session | `asset_tracker.md`, `client/assets/_licenses.md` |

API or automation access wasn't checked. If the account offers it, steps 2 and 3 could be scripted, which would
need the director's approval and a credential.

## 4. Scope and generation estimate (PROPOSED planning numbers)
An **operation** is one tool action that produces one output: generate, edit, background-remove or upscale. Counts include
rejected attempts. These are planning guesses until ART-004 measures them.

| Group | Contents (VS-1, GDD §2.2) | Ops estimate |
|---|---|---:|
| Beasts ×8 | per Beast: 3 silhouette thumbnails (6), master (10), part separation and hidden-area fills (8), cleanup and upscale (2), portrait (3), card art (4) = **33** | 264 |
| Tamer paper-doll | 4 layers (body, hair, outfit, accessory) × 3 painted directions (4th mirrored) × 3 attempts = 36, plus walk-rig part fills 12. Plus extra creation options if VS-1 needs them (2 bodies / 3 hairs / 2 outfits: +36) | 48–84 |
| NPC Tamers ×4 | reuse body layers; new outfit + hair × 3 directions × 2 attempts | 48 |
| Region (3 habitats) | ground textures + transitions (30), decor sprites (54), water and cliff edges (10), Trainer Center exterior (6), 2 POIs (10), **3 battle backgrounds** (15) | 125 |
| VFX | particle and decal textures for 7 elements × hit/cast/aura (32), neutral hit (3), capture (4), 3 encounter cues (6). Motion is built in Godot (ART hours, not credits) | 45 |
| UI battle (ART-007) | panels, HP/AP bars, card frame, 12 element icons, 6 status icons, turn bar, capture panel, buttons, row markers | 54 |
| UI economy (ART-007b) | reuses the battle kit; BC/BE icons, capsule, Healing Potion and Beast Candy icons, 7 screen-specific pieces | 29 |
| **Total** | | **613–649** |
| With 25% contingency | | **766–811** |

**Capacity at Pro ≈ 250 credits/month (unverified):**
| Credits per op | Ops one $20 month covers | Share of scope (613–649) | Months of Pro for full scope, no contingency |
|---:|---:|---:|---:|
| 1 | 250 | 39–41% | 2.5–2.6 |
| 2 | 125 | 19–20% | 4.9–5.2 |
| 4 | 62 | 10% | 9.8–10.4 |

The Beasts alone (264 ops) exceed one month at 1 credit per op.

**Scope items the listed scope doesn't mention but VS-1 needs:**
- **Battle backgrounds per habitat.** Battles are side view, so a background is needed for each habitat.
- **Item icons:** Essence Capsule, Healing Potion, Beast Candy.
- **Element icons** for the effectiveness hints (GDD §14.5).

All three are included in the estimate above. Two items are still open: the Trainer Center interior (if any) and NPC dialogue portraits. Neither is counted; a question has gone to DES.

## 5. Work the subscription doesn't cover (tracked separately)
| Work | Why | Who | Tracked as |
|---|---|---|---|
| Part separation and hidden-area fill for cutout rigs | AI output is one flat image; rigs need limbs, head and tail as parts, with the hidden areas painted in | Operator (tool inpaint) or a paint-over artist if the tool can't | ops + operator hours; paint-over in ₱ |
| Seamless tiling fixes | generated textures rarely tile cleanly | ART (offset and blend), operator for repaint | ART hours |
| Consistency passes (palette, lighting, line weight) | 8 Beasts and 3 habitats must read as one game | ART QA + operator regenerations | ops |
| Rigging, 6 clips × 8 Beasts, Tamer walk, VFX motion, shaders, import | not an image-generation task | ART session (Claude Code budget line) | ART hours |
| Prompt authoring and intake QA | | ART session | ART hours |
| Operator time | someone has to run the tool | director or a named operator | operator hours |
| Paint-over artist (only if needed) | fixes the tool can't make | external, **not budgeted** | ₱, needs director approval first |
| Git LFS storage for `art_source/` | raw masters are large | ENG decision | — |

## 6. Options for the gap (`[CLIENT]` decision, KI-ART-003). All PROPOSED
These options assume the third-party figures. They get re-costed with real numbers after ART-004.
| Option | What | Cost (Pro at $20/mo, unverified) | Effect |
|---|---|---|---|
| **A (recommended first step)** | Spend the $20 month on the proof: style tests, 1 Beast end to end (ART-004), Tamer proof (ART-005); measure the real ops and hours per asset; then choose B, C or D | $20 | Real numbers; no commitment before data |
| B | Subscribe to Pro for the months the full scope needs | about 3–4 months at 1 credit/op ≈ $60–80 | Full scope; spread over M0–M2 |
| C | Studio plan for the heavy production month(s) (~650 credits listed) | $50/month | Fewer months; check the per-credit price |
| D | Pro plus one-time credit bundles for peaks | unknown | Flexible |
| E | Budget a paint-over artist for the rig-part fills, if the tool's editing can't do them | unknown; quote after ART-004 | Protects rig quality |

All money spent on art counts against the ₱8,300 art budget (CA) unless the director says otherwise. Charges are recorded
in the PHP amount actually billed; this plan doesn't assume an exchange rate.
**Not offered:** fewer Beasts, simpler clips or lower quality. The client direction of 2026-12-21 rules these out.

## 7. Production priorities (PROPOSED)
1. Reusable first: one shared style reference set, one UI kit, one VFX texture set per element, and paper-doll layers reused by NPCs.
2. Build each asset once at final spec (asset_spec.md), so nothing gets regenerated for size or naming.
3. Ask the tool only for what needs painting. Motion, particles, tints (skin tone, hair color, element accents) and
   bars are done in Godot.
4. The order follows the milestones: style tests → ART-004 Beast → ART-005 Tamer → ART-007 battle UI → ART-008 VFX
   → ART-009 region → ART-010 remaining 7 Beasts → ART-011 cues, portraits, cards → ART-007b economy UI.

## 8. AI-specific risks
| Risk | Mitigation |
|---|---|
| Output resembles an existing creature franchise (models are trained on them) | Prompts exclude franchise names and styles; intake QA checks for resemblance; director signs off on each Beast |
| Style drift across 8 Beasts | Style reference set from ART-001; the same seed and settings recorded per asset; consistency pass |
| Ownership and protection of AI output is legally uncertain | Record tool, plan, date, prompt and license per asset in `client/assets/_licenses.md`. **[VERIFY with counsel]** before treating any output as an owned final asset |
| Plan terms change, or rights end on cancellation | Save a dated copy of the Terms when verifying (§2.3 item 6) |
