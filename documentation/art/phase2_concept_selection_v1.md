# Phase 2 concept selections (H-ART-0099): director's selections applied, revised eight-Beast comparison

0 credits spent. **153 of 185 left** (spent 32: Scalewall 5, Phase 2 27). These are concept-direction selections, not production approval. Approved production files, Scalewall v2 reference and Mudhorn are unchanged; nothing imported, integrated, reviewed in the build or device-verified; no VFX; B-3 OPEN; handoff drafts uncommitted.

## Selections (files in `concepts/beast_direction/phase2/selected/`)
| Beast | Selection | File | Notes |
|---|---|---|---|
| 01 Sprigdeer | Variant A, no expression pass | `beast_ph_01__concept_selected_a.png` | halo: see below |
| 02 Mudhorn | Variant A, calm horned bison (no snarl) | `beast_ph_02__concept_selected_a.png` | the approved Mudhorn file is untouched |
| 03 Hoodfang | Variant A + expression pass | `..._03__concept_selected_expr.png` | hood, eye-spots, fangs kept |
| 04 Sailback | **Variant A restored** (giant sail; as reviewed: A + expression pass) | `..._04__concept_selected_expr.png` | Variant B was selected in H-ART-0099 and reversed in H-ART-0100; its file is kept in `selected/superseded/`. Plain A without the expression pass is `phase2/beast_ph_04/cut_a.png` if wanted (no credits) |
| 05 Sparkeel | Variant A + expression pass | `..._05__concept_selected_expr.png` | angular zig-zag kept |
| 06 Scalewall | Candidate A + Face 2, class M by silhouette height | `..._06__concept_selected_candidateA_face2.png` | approved Scalewall file untouched |
| 07 Glimmerbat | Variant A + expression pass | `..._07__concept_selected_expr.png` | crystal wings kept |
| 08 Stinkbloom | Variant A, faceless | `..._08__concept_selected_a.png` | |

## Status per Beast (kept separate)
| Level | 01 | 02 | 03 | 04 | 05 | 06 | 07 | 08 |
|---|---|---|---|---|---|---|---|---|
| Concept generated | yes | yes | yes | yes | yes | yes | yes | yes |
| Concept direction selected (director) | yes | yes | yes | yes | yes | yes | yes | yes |
| Production-ready | no | no | no | no | no | no | no | no |
| Imported | no | no | no | no | no | no | no | no |
| Integrated | no | no | no | no | no | no | no | no |
| Device-verified | no | no | no | no | no | no | no | no |

## Sprigdeer edge halo
The pink halo belonged to the expression-pass render (the generator painted a pink glow into the image itself, not a keying artefact). Variant A has none: 33 faintly pink semi-transparent edge pixels of 17,892 (0.2 %), 0 pink pixels in the opaque 4 px band. The cleaner cut-out is `cut_a.png`; the expression-pass files are kept as history, not used. Pink edge counts for the others are mostly legitimate colours (Hoodfang tongue, Glimmerbat purple wings, Sparkeel glow) except small residual glow on Sparkeel; production edge passes still needed.

## UPDATE (H-ART-0100): Sailback is back to Variant A
The director restored A: the prominent sail is part of Sailback's identity, so B's lower sail makes it less distinctive, especially at 64 px. The section below is kept as the record of the B check. **Known visual consideration (not a rejection):** Sailback A overlaps Scalewall 0.558 at 64 px (B 0.472), the highest pair in the selected set; also Mudhorn 0.479, Glimmerbat 0.423, Stinkbloom 0.366, Sprigdeer 0.328, Sparkeel 0.281, Hoodfang 0.239. Sailback's smallest value-pattern gap is to Stinkbloom (20.2 of 255). Sailback A is included in the independent readability review (see `readability/r027_reader_test/README.md`); no new generation or credits.

## Sailback B against the roster at 64 px (`phase2_metrics_v1.json`, now historical)
Overlap of Sailback B with each other selected Beast: Scalewall **0.472**, Glimmerbat 0.444, Mudhorn 0.409, Sprigdeer 0.306, Stinkbloom 0.304, Sparkeel 0.224, Hoodfang 0.157. Sailback A had 0.558 with Scalewall, so B removes that pair from the top of the list.
Honest caveats (the sail is part of your brief): B's sail is a lower fin ridge from head to tail tip, **not the "prominent" tall sail of A**; at 64 px and below Sailback B is the plainest silhouette in the set (a long low reptile with a curled tail; see `phase2_selected_silhouettes_small_sizes_v1.png`). Its value-pattern difference to Stinkbloom is the smallest in the set (18.0 of 255). It still carries the teal sail pattern and frilled neck in colour. If the prominent sail matters more than the Scalewall pair, the choice is B versus A (0.558); no new generation is needed to decide that.

## Revised eight-Beast set at 64 px
Most similar pairs (Sailback A restored): Sailback-Scalewall 0.558, Mudhorn-Scalewall 0.524, Hoodfang-Stinkbloom 0.517, Mudhorn-Sailback 0.479, Mudhorn-Sparkeel 0.429, Scalewall-Glimmerbat 0.426 (with Sailback B the list led with Mudhorn-Scalewall 0.524). Baseline (approved set) top pair was Mudhorn-Scalewall 0.515. So the redesigned set does not worsen the worst pair (0.524 vs 0.515, essentially unchanged) and does not fix it; Mudhorn vs Scalewall is a reader-test question and B-3 stays open until independent readers have tested it and DES and you have reviewed it. No threshold is adopted (DES ruling).
Small sizes: at 48 and 32 px all eight silhouettes still differ; Glimmerbat reads as a winged shape, but its thin crystal spears are gone below 48 px, the body and wings carry the shape. Sparkeel's thin tips and Sprigdeer's legs thin out first.

## Sizing
Unchanged and preserved: size class = silhouette height feet-to-top (S 360, M 420, L 480), the rule all eight approved files use. Scalewall stays M. No body-only sizing is introduced; the body-height measurements stay as information (`body_height_measure_v1.json`). A body-only rule, or L for Scalewall, needs a DES ruling.

## Files
`readability/phase2_eight_beasts_redesign_fullsize_v1.png`, `phase2_eight_beasts_redesign_64px_v1.png` (selections), `phase2_selected_silhouettes_small_sizes_v1.png`, per-Beast sheets `phase2_beast_ph_0X_concepts_v1.png` (selection marked), `phase2_metrics_v1.json`.

## Remaining visual issues
- Sailback A: highest 64 px overlap with Scalewall (0.558), a known consideration. Mudhorn: calm bison still the closest to Scalewall; Hoodfang and Stinkbloom share a tall narrow silhouette (0.517).
- Sparkeel: spark fringes; thin points vanish at small sizes. Cut-outs everywhere are procedural concept quality; each needs a production edge pass, class sizing and anchors.
- Pending separate decisions: DES body-height ruling; DES brief note for Scalewall direction; reader test testers (B-3); production build authorisation and credits for it (none requested).
