# VS-1 Art Counts Not Fixed by the GDD — answer to R-ART-004

Owner: Game Design (DES). Task: DES-005b. Everything here is **PROPOSED** (GDD §2.2 gives no counts for
these). Sized to Art's estimate in `documentation/art/production_plan.md` so the tool-credit budget
(KI-ART-003) is not widened. The client may change any item; none is a CLIENT-APPROVED value.

## 1. Tamer creation options (GDD §3.2: body type, skin tone, hair style + color, starting outfit, name)
| Option | VS-1 count | Production note |
|---|---:|---|
| Body types | **2** | Separate painted layers (ART-005 proof uses 1) |
| Skin tones | **6** | Palette-map recolor of one neutral-value body (asset spec §5), no new paintings |
| Hair styles | **3** | Separate painted layers |
| Hair colors | **6** | Recolor, no new paintings |
| Starting outfits | **2** | Separate painted layers |
| Cosmetic accessories | **0** in VS-1 | Cosmetic layers are not part of the static battler in VS-1. Premium cosmetics are a CA monetization stream (GDD §11) to be added after VS-1 |
| Name | 3–16 characters, unique, profanity-filtered | TR, GDD §3.2 |
This matches the "2 bodies / 3 hairs / 2 outfits" extra-options scenario in Art's plan (+36 operations).
Appearance is cosmetic only: no option changes any stat (Tamers have no stats or levels, CA).

## 2. NPC Tamers
Count **4** (GDD §2.2: 3–4 incl. 1 regional challenger), each reusing the Tamer body layers with their own
outfit and hair. Names and teams come in DES-009.

## 3. NPC dialogue portraits
**Yes for the regional challenger only** (1 portrait; the story beat). The other 3 NPC Tamers use their overworld
sprite and a name box. Reason: portraits cost generation operations; a portrait for every NPC can be added after the
cost is measured (ART-004/005). If Art's measured cost is low, DES can extend to all 4.

## 4. Tamer Center
**Exterior only.** Recovery is a UI screen opened by interacting with the building (GDD §9; TECH ARCH §3.2
`TrainerCenter`: interact → recovery screen). No interior map. The screen uses the shared UI skin (ART-007b).

## 5. Already counted by Art (unchanged)
3 habitats (ground, decor, battle background each) · 2 Discovery POIs · Tamer Center exterior ·
8 Beasts (static battler, portrait, card) · 12 element VFX sets in production order of the roster elements
(Flora, Terra, Venom, Aqua, Volt, Mecha, Arcane first).

## Change log
| Date | Change |
|---|---|
| 2026-12-21 | DES-005b: created |
