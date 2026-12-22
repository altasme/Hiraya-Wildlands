# R-ART-027 reader test pack (PREPARED, NOT CONDUCTED)

**Ownership (director decision, 2026-12-22):** ART owns organising, conducting and documenting this test. Target: proof ready within 3 working days, test within 2 working days after. Testers must be independent (not involved in creating the Beast concepts). Record individual answers, accuracy, confidence and observed confusion (`answer_sheet.csv` columns and `session_record_template.md`).

**OPEN CONFLICT (not resolved by ART):** the director says not to identify or explain the two Beasts before testing, yet "name the species" needs the testers to learn names. The familiarisation step below names all eight. Options for director/DES: (a) familiarise with the six other Beasts only, so Mudhorn and Scalewall are never named or shown before the test and testers answer free-text descriptions that DES maps to the species; (b) keep the full familiarisation sheet and record it as a deviation. ART will not run the test until this is decided.


**Status: no tester has taken this test. No result exists. B-3 stays OPEN.** Source rule: DES answer to R-ART-027 (`documentation/design/art_requests_r_art_027_029_des_1_6.md`, director-approved): 3 testers, 64 px images of all 8 Beasts in random order on a neutral backdrop, each names the species; target: no confusion between Mudhorn and Scalewall in 3 of 3 testers. The pass rule is a DES proposal, unvalidated.
ART cannot supply human testers. Nominate three people who have not seen the Beast art before (or note who has).
## Concept-set note (H-ART-0100)
All eight Beasts, Sailback included, are in the test sheets as built (approved art). If the redesigned concept set is ever tested, Sailback Variant A (giant sail, A + expression pass; file `phase2/selected/beast_ph_04__concept_selected_expr.png`) is part of it. Its Scalewall pair overlap at 64 px is 0.558 (below DES's 0.60 human-test trigger, but the highest in the selected set), so ART lists Sailback vs Scalewall as a pair to watch for human confusion alongside Mudhorn vs Scalewall. No concept condition has been built; ART will add one only if asked.

## Protocol (ART proposal; DES to confirm the familiarisation step)
1. Show `familiarisation_sheet.png` (names and larger images) for 60 seconds, then remove it. DES's wording asks testers to "name the species" without saying how they learn the names; this step is ART's assumption.
2. Show each tester two sheets, in the order printed in the key: **condition A** (the eight approved Beasts) and **condition B** (the same, with the Scalewall v2 reference in place of approved Scalewall; reference only, not final). Files: `tester_N_sheet_A.png`, `tester_N_sheet_B.png`. Positions are randomised per sheet (seed recorded in the script).
3. View at 100 % zoom on a neutral grey screen. Each image is exactly 64 px on its longest side. No time limit; the tester writes the species for positions 1 to 8 into `answer_sheet.csv` without help, and does not see the key.
4. Record display (device, screen size, scaling) in the results note; the test is a proxy, not the Redmi 14C.
5. Score with `python3 score_reader_test.py` (refuses blank sheets). Pair rule: no Mudhorn/Scalewall confusion in either condition for any tester. Report every confusion (not only that pair).
## Limits
Three testers cannot establish a rate; the result is a screen, not proof. A passing test does not close B-3 by itself: the director reviews the evidence together with `r027_pair_evidence_sheet_v1.png`. The key file must not be shown to testers.
