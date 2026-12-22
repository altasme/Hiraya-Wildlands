# Scalewall-only controlled redesign: proof requirements and credit estimate (ART, H-ART-0087, PROPOSED)

**No generation is authorised and no credit is spent.** Director ruling on R-ART-028 (D-ART-043): investigate a Scalewall-only redesign; approved production assets are never overwritten; no redesign credits until the exact requirements and estimate below are submitted and approved.

## 1. What the redesign must show (director's ruling)
| Keep | Improve |
|---|---|
| mechanical construction; brass and dark-steel plates; gears and pistons; segmented mechanical tail; restrained orange accents (selected components, energy details, restrained illumination); grey and metallic steel dominant | Mecha-specific silhouette; stepped, angular armour plates; more upright, visible pistons; angular mechanical head; clear separation from Mudhorn |
Not allowed to be its identity: a generic humanoid robot or a single glowing visor. Defensive, heavy, low Beast silhouette retained (DES personality: defensive, plates tightened, tail curled in). Size class M (420 px body height, file about 436 px high), right-facing, same painted style as the approved set, no baked text, no cultural reference. Mudhorn is **not** changed (horns and organic rocky anatomy stay). Orange is Scalewall's accent only; the Mecha element colour in UI and icons stays grey.

## 2. Stages and gates (nothing in stage 2 starts without the director's approval)
| Stage | Work | Credits | Gate |
|---|---|---:|---|
| 0 | The director supplies the **individual full-size Scalewall study image** (and, if wanted, the other seven) from his source. ART measures it against Mudhorn with `make_scalewall_mudhorn_comparison.py <path>` | 0 | director supplies; this settles "controlled comparison" for the study as drawn |
| 1 | Concept silhouettes: three variants of the improvements in §1, 1 image each, chosen on a silhouette sheet at 64 px | 3 (expected 4, max 6) | director approves credits; pick one by the acceptance test |
| 2 | One master at full size from the chosen variant (transparent background), then cut-out, size-class resize and padding (procedural, 0 credits) | 1 (expected 3, max 6) | pass in §3 |
| 3 | If accepted: battler, portrait and card built from the master with the existing static-beast pipeline (procedural), saved as **new versioned files** (`..._v2`), not over the approved ones; ENG import and in-build review follow | 0 (to confirm: the portrait and card were derived from the battler master in the approved pass) | director approves replacement |
| | **Total (stages 1 and 2)** | **min 4, expected 7, max 12** | |
Basis: 1 credit per generated image is the only measured rate; yield per redesign image is unmeasured, so the expected and maximum values include re-rolls (assumption, not measured). This replaces the earlier all-eight assumption for Scalewall only (3 to 6); the figures are higher because they include a three-variant concept round.

## 3. Acceptance test (proposed; the director sets the line)
Measured on **individual images** with `make_scalewall_mudhorn_comparison.py`, three ways: 64 px normalised, true relative scale ground-aligned centred, and best horizontal shift. Baseline today (approved Mudhorn vs approved Scalewall): **0.60, 0.62, 0.63**. The candidate must be clearly below that. Proposed line: at most 0.45 on all three (the approved eight average 0.35), plus: reads as a machine in colour at 64 px, silhouette passes the single-shape test, orange limited to accents, greyscale reads, and still reads as a defensive tank Beast.
Also reported for the candidate: overlap with the **approved Scalewall** (how far the identity moved), fill, fragmentation at 64 px, element-colour chip. It is not integrated or device-verified at any stage.

## 4. Effect on the P0 budget (185 left)
| | Min | Expected | Max |
|---|---:|---:|---:|
| P0 (`vs1_credit_estimate_v2.md`) | 140 | 193 | 246 |
| plus Scalewall redesign | 4 | 7 | 12 |
| Total | 144 | 200 | 258 |
| Against 185 | +41 spare | **gap 15** | **gap 73** |
The 7-credit minimum environment proof set and the P0 budget stay separate decisions. No scope is cut.

## 5. Dependencies and decisions
1. Director: supply the individual study images (stage 0, no credit); decide whether to approve stage 1 and 2 credits (4 / 7 / 12).
2. DES: edit its own `beast_ph_06.md` per the director's wording (R-ART-028); ART does not edit it.
3. ENG: nothing until a new Scalewall exists; any replacement keeps scale, anchors and spacing (file size may differ and must be re-checked).
## 6. Not done
No candidate Scalewall exists; the comparison sheet `readability/scalewall_mudhorn_comparison_v1.png` currently shows only the approved baseline.
