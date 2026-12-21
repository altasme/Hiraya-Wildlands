# VS-1 formation: art and presentation direction (ART, H-ART-0073)

Status: implements the **director-approved VS-1 formation decision** (2026-12-21). Layout numbers (scale, spacing, dimensions) are **unchanged and unrevised**; new layouts wait for DES requirements and ENG's Godot viewport measurements on the Xiaomi Redmi 14C to be reconciled. Everything below is a PROPOSED art direction; no image was generated (0 credits).

## 1. Approved rule (CLIENT-APPROVED, restated)
- 3 active Beasts per side; 3 positions per side (Front, Mid, Back); 1 Beast per position.
- Formation is chosen **before** combat and **locked** when combat starts. No mid-battle repositioning or row swapping.
- The three-position formation is the **approved VS-1 production target**. The 3x3 grid is a future stress test only.

## 2. Status of the existing mockups
| Mockup | Status now | Condition |
|---|---|---|
| P1 (VS-1, 3 active, base 290 Android / 300 desktop) | **Retained as the primary three-active-Beast visual reference** | subject to scale and readability validation; not a final layout |
| P2 (3x3 stress) | **Future 3x3 visual stress test only** | not a VS-1 target, not approved mechanics |
| P3 (base 420) and P4 (base 525) | **Not production layouts.** They were diagnostics of what size would be needed, not proposals | enlarged art and the overlapping arrangements they show are not approved |
`scale_compare_v6.png` keeps its panel names; this file is the authority on their status. No Beast proportion, size class, row factor (0.8 / 0.64 / 0.52), column spacing, base scale or battlefield dimension is changed.

## 3. Art requirements and how each is handled
| # | Requirement | ART direction (PROPOSED) | Status |
|---|---|---|---|
| 1 | Three-position formation is the production target | Battlefield production plan, UI mockups and VFX placement use 3 slots per side. Any 3x3 asset or mockup is labelled stress test | applied in docs |
| 2 | Front / Mid / Back distinguishable | Use **redundant** cues, none depending on size alone: row scale (existing 0.8/0.64/0.52), ground-contact shadow size, a slight value/haze step toward the back (atmospheric fade, within the readability floor), staggered depth offsets, and an optional subtle ground-plate/row marker. Row scale stays a depth cue only (no role implied). Cue strength to be tested; none is final | TBD, needs layout proposal |
| 3 | Silhouettes readable at actual size, esp. Redmi 14C | Floors come from DES (`design/battlefield_scale.md` A1/R2: Back/Mid/Front hard 1.2/1.5/1.85 cm), judged on the physical phone. Nominal results (not measured): at current mockup scale VS-1 Back is 0.84-1.12 cm, below the DES floor; at native scale 1.22-1.62 cm. ART does **not** resize now. The refined Sprigdeer and Sparkeel stay subject to art review | BLOCKED on measurement |
| 4 | Space for HP, status, remaining turns, default-target highlight | Reserve per Beast, around the body and not covering it: (a) HP plate and name under the feet, (b) a status-icon strip with a turn digit per icon, (c) a target highlight (ground ring plus plate outline) that works on busy backgrounds and does not rely on colour alone, (d) damage/effect numbers in the open centre (DES asks at least 280 game px). Plate and tap areas stay uncovered by neighbouring Beasts (DES A3, silhouette overlap at most 25 %). Real sizes depend on ENG's UiScale and the measured density | PROPOSED; layout TBD |
| 5 | Fainted Beast stays visible in its original position | Presentation: desaturated and darkened sprite (value drop plus a cool grey cast), lowered/settled pose offset a few px (no rig needed), a **"Fainted" badge** and a greyed, struck HP plate, no status icons, and no target highlight. It must read as fainted in greyscale and for colour-blind players (badge text, shape and value, not hue). It does **not** fade out or leave the slot. Mismatch: `combat_vfx_spec.md` row "Faint" says desaturate, sink, **fade to 0**, and C6/C7 let wild/NPC Beasts fade; that conflicts with this requirement and needs a spec update (R-ART-019) | spec change pending DES/ENG confirmation |
| 6 | Pre-battle formation selection UI | Needed art, concept only (see section 4) | new screen, not yet in `ui_screen_inventory.md`; ART will add it once DES supplies the flow |
| 7 | No affordance suggesting mid-battle repositioning | Battle scene: no drag handles, grab cursors, swap arrows, slot-change buttons or hover "move" states on Beasts. Slots are not drawn as empty selectable tiles during combat. After lock, the formation reads as fixed: a one-time "Formation locked" cue at battle start. Drag-and-drop styling lives **only** on the pre-battle screen | applied as a rule |

## 4. Pre-battle formation selection: visual direction (PROPOSED, no art produced)
- Same three-position layout as the battlefield (Front / Mid / Back), shown as a **preview board** with three clearly drawn slots per side's own team only; labelled with text and a row icon, not colour alone.
- A **party roster** (6 party capacity per D-DES-031 stage 0) beside the board; each Beast card shows portrait, name, element and class.
- Assignment by tap-to-select then tap-slot (works on a phone) and optional drag-and-drop; **rearrange before confirmation** by tapping a filled slot (swap or clear); clear states for empty, selected, hovered and invalid slot (for example the same Beast in two slots, not enough Beasts).
- A **Confirm** button that is disabled until the formation is valid, and a visible note "Locked when battle starts". A reset control.
- Reuse the existing UI kit (`ui_style_guide.md`, `ui_component_spec.md`); the Redmi 14C touch targets follow DES' physical-size requirements (tap target at least 7.6 mm).
- Deliverable order: DES flow and rules, ENG feasibility, then an ART wireframe and a mockup (a 0-credit local composition from existing portraits and cards).

## 5. Coordination and sequence
DES: define readability requirements (done in `battlefield_scale.md`) and the formation-selection flow, locking rules and edge cases (R-ART-018). ENG: measure the Redmi 14C viewport, density and rendered sizes (R-ART-017) and confirm that faint stays in-slot with no fade (R-ART-019). ART: after those reconcile, propose 2-3 revised VS-1 production layouts (base scale, spacing, row cues, plate and status reserves) plus the formation-selection wireframe.

## 6. NOT done
No layout, scale, spacing or art changed; no formation-selection mockup; no fainted-state art or VFX test; no measurement on the device; no DES or ENG reply to the requests above; 3x3 assets untouched.

## 7. Director clarifications (H-ART-0074, 2026-12-21)
- **Wait:** no revised production layouts until DES and ENG respond. No credits, no change to Beast scale, proportions, spacing or battlefield dimensions.
- **Formation screen:** tap-to-assign and optional drag-and-drop are accepted directions; rearranging before confirmation is allowed; no repositioning or swapping controls during combat.
- **Fainted state (supersedes the stronger wording in section 3, row 5):** the fainted Beast stays visible and dimmed in the **party panel**. On the battlefield, fade-out behaviour is a DES/ENG matter: ART must **not** create a new, contradictory fainted-state treatment. The grey/settle/badge/no-fade ideas in section 3 are suggestions to DES only, not a spec; `combat_vfx_spec.md` stays as is until DES and ENG decide.
- **Back-row readability:** the nominal 0.84-1.12 cm Back row is below DES's proposed 1.2 cm minimum; **the current layout is not validated**. Scale changes are not proposed until actual Redmi 14C measurements and ENG's Godot viewport results exist.
- **Sequence:** (1) DES formation and fainted-state specs; (2) ENG viewport and Android measurements; (3) reconcile the 1.2 cm minimum with battlefield width and spacing; (4) ART prepares 2-3 VS-1 layout proposals.
- **Proposal scope (when unblocked):** enlarging Beasts is not assumed to be the only fix. Explore layout, column spacing, staggering, UI plate/status placement and open-centre width as well, while keeping silhouettes readable and un-overlapped.
