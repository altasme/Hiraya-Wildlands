# Beast readability check B-3 (ART review, H-ART-0085)

Answers DES acceptance row B-3 ("each Beast reads at 64 px (silhouette) and by element colour", owner ART). Method: `make_beast_readability_check.py` (0 credits, existing battlers only); sheet `beast_readability_b3_sheet_v1.png`; numbers `beast_readability_b3_v1.json`. **ART review, not yet DES-signed, not device-verified, not seen in Godot.** All sizes are image pixels (64 px on the longest side), not physical sizes.

## 1. Silhouette at 64 px: PASS (ART review)
All 8 silhouettes are a single connected shape (no stray fragments); fill 0.24 to 0.46 of the 64x64 box; thin-detail loss after a 1 px opening 0.1 to 3.8 %. Most similar pair by overlap (IoU at 64 px, centred): Mudhorn and Scalewall 0.60 (both bulky M-class quadrupeds, still distinguishable by the shell ridge and head), then Sprigdeer and Glimmerbat 0.52, Scalewall and Glimmerbat 0.52, Mudhorn and Glimmerbat 0.48, Hoodfang and Stinkbloom 0.47. No pair is near-identical. Each also reads in greyscale (row 3 of the sheet). Weak spots to watch in the build: Sailback is the widest and flattest (fill 0.24, 718 px wide at S height); Sparkeel's thin body relies on its contrast with the ground; Stinkbloom's stalk is thin.
## 2. Element colour: NOT a clean pass; the criterion needs DES
Dominant body hue against the element accent (`ui_style_guide` element hexes):
| Beast | Element | Body reading | Hue match to accent |
|---|---|---|---|
| 02 Mudhorn | Terra | brown | match (14 degrees, 99 % of coloured pixels) |
| 05 Sparkeel | Volt | blue-grey with pale accents | near match (15 degrees) |
| 07 Glimmerbat | Arcane | violet | match (2 degrees) |
| 01 Sprigdeer | Flora | tan body, green leaves | body does not match; leaves do (31 % near accent hue) |
| 08 Stinkbloom | Flora | orange flower, green stalk | partly (18 %) |
| 04 Sailback | Aqua | tan body, teal fin stripes | body does not match; fin stripes do (29 %) |
| 03 Hoodfang | Venom | grey-purple body, green rim | does not match (10 %) |
| 06 Scalewall | Mecha | brown shell, grey-blue plates | Mecha accent is grey, so hue is not a usable test |
**Reading:** by body colour alone, 3 Beasts match their element, 2 partly, 3 do not. The approved identities (director-approved; DES briefs) deliberately use accent colours, so this is **not a defect to fix**, and ART does not recolour (no change to identity). It means element is carried by the **UI element medallion and frame**, not by the Beast's body hue. **Question for DES (R-ART-027): is B-3's "reads by element colour" satisfied by the UI element cue (medallion, frame, plate colour), or must the Beast art itself carry the element hue?** Until DES answers, B-3 stays OPEN for the colour half; the silhouette half is ART-PASS.
## 3. What this does not cover
Not shown in Godot (03-08 are gated), not on any backdrop, no ruler or device test, no colour-vision simulation of the Beasts (ENG's simulation covered VFX), Redmi 14C readability is a separate requirement (`scale_audit_v6.md`).
