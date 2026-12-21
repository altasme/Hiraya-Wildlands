# Style guide change proposal 02 — Battle presence and personality (PROPOSED, UNAPPLIED)

Source: director clarification, 2026-12-21 (recorded in `handoff/art.md` H-ART-0034). `style_guide.md` and ART-001 are **not changed**; this file
proposes the text. It refines, and does not replace, proposal 01 (appeal and expression), which is also still unapplied. Where the two overlap,
this one is more specific on **battle** presentation and should win once approved.

## 1. Direction (CLIENT/DIRECTOR direction, wording PROPOSED)
Beasts are charming **and battle-ready**. "Cute" means appealing, collectible and well drawn; it does NOT mean friendly, harmless or cuddly.
- Do: confident or aggressive species-appropriate poses; alert, focused, determined or intimidating expressions; convincing anatomy and weight;
  visible combat features (claws, fangs, horns, armour, powerful limbs, wings, elemental features); silhouettes that state a combat identity;
  the established warm hand-painted 2D rendering.
- Avoid: pet-like or smiling default expressions; timid or passive battle poses; oversized baby eyes and childish proportions; generic mascot styling.
- Balance: not every Beast is angry or monstrous. Each species gets one **combat personality**: aggressive, defensive, agile, cunning, territorial,
  mysterious or powerful. The Sprigdeer master is a reference for rendering, not a template for faces.

## 2. Proposed text changes
| ID | Where | Change |
|---|---|---|
| B-1 | `style_guide.md` §1 identity | Add the sentence "Charming but battle-ready: appealing and collectible, with the alert, capable presence of a creature that can fight." |
| B-2 | §7 Do | Add the three bullets of "Do" above (poses, expressions, combat features) |
| B-3 | §7 Don't | Add: no pet-like or default-smiling battle faces; no passive/timid default battle pose |
| B-4 | prompt conventions | Add a **personality line** per Beast to the subject line, e.g. "alert, determined, defensive stance" and a negative "no smile, not a pet, not cuddly"; keep "not a baby mascot" |
| B-5 | `asset_spec.md` §3.2 (ENG/DES review) | `idle` must hold the battle-ready pose, not a relaxed one; `hit`/`faint` can still show vulnerability |
| B-6 | DES Beast briefs | Request that each brief states one combat personality (DES-owned; ART does not edit briefs). See handoff request R-ART-009 |

## 3. Effect on approved items (nothing is redone without authorisation)
- **Sprigdeer (M3, approved):** silhouette unchanged. The face is gentle and the idle is relaxed, so battle presentation is below the new target. Options,
  each needing director approval: (a) keep M3 and add battle-ready motion and an alert idle/attack pose via rig only (0 credits); (b) one face-only revision
  of M3 (about 2 credits) keeping the eyes' size and the silhouette. ART recommends (a) first, review in engine, then (b) only if needed.
- **Mudhorn T1, Glimmerbat T1, Sailback T3 (silhouettes approved):** all three show smiling, friendly faces. The silhouette approval stands; the face must be
  redirected at the master stage (Mudhorn: stubborn, planted; Glimmerbat: mysterious, calm focus; Sailback: agile, alert). No change to the approved shapes.
- **Credits:** none spent for this proposal (45 of 250 by our ledger).
