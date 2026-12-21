# Style Reference Prompt Pack — ART-001

Status: PROPOSED v0.1. Budget: **20 operations ≈ 20 credits** (API images cost 1 credit each; see `style_guide.md` §8). The director
approved credits for T-001 only; **running this pack needs the director's go-ahead** (Option A, `production_plan.md` §6). Nothing here
has been generated yet except T-001.

## 1. How to run
- API: `POST https://api.gamelabstudio.co/v1/generate/image` (multipart). Common flags: `transparent_bg=true`, `chroma_key_hex=#FF00FF`
  for subjects; omit transparency for backgrounds and textures.
- Final prompt = **subject line** + **STYLE BLOCK** + **AVOID BLOCK**.
- Log every job (id, size, credits_debited, accept/retry/reject) in the tracker. Stop and report if any single job debits more than 1 credit.

## 2. Fixed blocks
**STYLE BLOCK (S)**
> Hand-painted 2D game illustration, painterly brush texture with soft edges, no hard black outline, warm key light from the upper left with
> cool fill shadows, readable bold silhouette, grounded in real wildlife and natural materials, cohesive earthy palette, original design.

**STYLE BLOCK v2 (S2) — simpler stylised look (director direction 2026-12-21, D-ART-006; PROPOSED, untested).** Use instead of S for all new runs:
> Stylised hand-painted 2D game illustration in a simple storybook painting style, large simplified shapes, limited harmonious palette,
> soft painterly edges with a clean readable outline of shape, flat-ish painted light and shadow in a few clear value steps, minimal fine
> detail and no individual leaves or fur strands, warm key light from the upper left with cool fill shadows, bold silhouette, original design.

**AVOID BLOCK v2 (A2):** A + "No realistic photographic detail, no micro texture, no fine noise, no busy details, no bloom or lens effects."

**Ground-texture addition (G):** "Muted low-contrast mid-value surface, sparse small marks, even lighting, no large focal object, seamless repeating pattern."

**AVOID BLOCK (A)**
> Not pixel art, not 3D render, not photograph, not flat vector. No text, letters, runes, logos or watermark. No skull, gore or horror.
> No ball or capsule shapes. Not resembling any existing game mascot or franchise creature.

**Background suffix for scenes (B):** "Calm lower third, no characters, no text."

## 3. Set (20 ops)
| # | ID | Purpose | Size | Flags | Subject line (then S + A) |
|---|---|---|---|---|---|
| 1 | SR-01 | Forest palette and light | 1024×576 | none | Dense tropical forest clearing, layered vegetation in three depth planes, dappled morning light, humid haze. Palette: deep green `#1F3D2B`, leaf `#4C7A3A`, sunlit `#A6C44A`, bark `#5B4128`. (B) |
| 2 | SR-02 | River/lake palette and light | 1024×576 | none | Calm river bend with shallow teal water, wet stones, reeds and sand shore, bright midday light, simple painted streak highlights. Palette `#1B4A63`, `#3F9AA6`, `#D9F1EE`, `#7E9A4A`. (B) |
| 3 | SR-03 | Cave palette and light | 1024×576 | none | Cave chamber with layered rock, cyan crystal clusters, a small warm torch glow at upper left, readable mid-values. Palette `#2A2530`, `#5A5160`, `#6FD6E6`, `#F0A04B`. (B) |
| 4 | SR-04 | Forest ground texture | 512×512 | tileable look, top-down | Top-down seamless forest floor: soil, moss, fallen leaves, roots, no large focal object. |
| 5 | SR-05 | River bank / shore texture | 512×512 | top-down | Top-down seamless shallow water edge: wet sand and pebbles with gentle ripples. |
| 6 | SR-06 | Cave floor texture | 512×512 | top-down | Top-down seamless cave floor: dark mineral stone with small crystal flecks. |
| 7 | SR-07 | Forest decor sample | 512×512 | transparent_bg | A single tropical tree with exposed roots and hanging vines, 3/4 top-down view, base at the bottom. |
| 8 | SR-08 | Beast sample, S (01 Sprigdeer) | 512×512 | transparent_bg, 2d | Side view facing right, small delicate mouse-deer-like creature, arched back, long thin legs, tiny tusks, neutral warm brown body, leaf-fan crest and tail in fresh green. |
| 9 | SR-09 | Beast sample, M (02 Mudhorn) | 512×512 | transparent_bg, 2d | Side view facing right, low wide heavy buffalo-like creature, shoulder hump, short V-shaped horns, clay and umber body, small stones and mud clumps on the shoulders. |
| 10 | SR-10 | Beast sample, M back row (03 Hoodfang) | 512×512 | transparent_bg, 2d | Side view facing right, reared snake with flared hood and tapering tail coil, dark body with sickly green and deep purple accents at hood edge, no skull markings. |
| 11 | SR-11 | Beast sample, S (04 Sailback) | 512×512 | transparent_bg, 2d | Side view facing right, low crouching lizard with tall dorsal sail and long tail, teal and deep-blue sail with wet sheen. |
| 12 | SR-12 | Beast sample, L (07 Glimmerbat) | 768×768 | transparent_bg, 2d | Side view facing right, wide-winged cave bat hovering, crystal crest, deep indigo and violet with cool cyan glints, gentle calm face, no red eyes, no fangs. |
| 13 | SR-13 | Tamer silhouette and costume mood | 512×768 | transparent_bg | 3/4 top-down view of an adult explorer-tamer standing, practical travel clothing, neutral mid-grey skin and hair for recoloring, simple readable shape. |
| 14 | SR-14 | UI panel material | 512×512 | none | Warm dark wood-and-leather UI panel texture with a thin cream border, empty center, no text. |
| 15 | SR-15 | Element icons sheet A (Flora, Aqua, Terra, Venom) | 1024×256 | transparent_bg | Four distinct game icons in a row, equal size, each a different silhouette: leaf fan, droplet, stone block, three-bubble cluster, in colors `#5FA83A`, `#2FA3B8`, `#9A6B3F`, `#8BC34A` with `#5A2D82`. |
| 16 | SR-16 | Element icons sheet B (Volt, Mecha, Arcane, Pyro) | 1024×256 | transparent_bg | Four distinct game icons in a row: zigzag arc, hex bolt plate, star cluster, flame tongue, in `#8FC8FF`, `#8E98A3`, `#6A4FD0`, `#E4572E`. |
| 17 | SR-17 | VFX texture, Flora cast | 256×256 | transparent_bg | Swirl of leaves and pollen, painted, soft glow, fresh green and yellow-green. |
| 18 | SR-18 | VFX texture, Volt hit | 256×256 | transparent_bg | Thin branching electric arcs, cold white-blue with pale gold, painted, restrained glow. |
| 19 | SR-19 | Battle background test | 1920×1080 | none | Forest battle arena, two flat clearings left and right for creatures, calm lower third, dappled light from upper left. (B) |
| 20 | SR-20 | Retry / correction slot | — | — | Reserved for the one image the director wants redone. Unused credits stay unspent. |

## 4. Review checklist (per image, ART)
1. Light from upper left? Palette within ±15% of the guide hex values? 2. Any franchise resemblance (guide §7)? 3. 64 px silhouette test for SR-08…12.
4. Text, runes, logos present? 5. Transparent edge halo (T-001 issue): note severity. 6. Cost: `credits_debited`.
Verdict per image: accept / retry / reject, then update `style_guide.md` §4–5 with what the tool actually achieved.

## Change log
| Date | Change |
|---|---|
| 2026-12-21 | ART-001: created v0.1 (20 ops, none run) |

## 5. World-art additions (ART-012d)
The 20-op set in §3 is unchanged and still not run. For environment categories, reference sources, evidence labels, per-category prompt conventions, avoid-lists and the licence ledger see
**`prompts/reference_log.md`** (the world-art reference system; no external references obtained yet). The world suffix (W) and conventions are in `reference_log.md` §4. Credits for the ART-013 forest proof are **separate from the 20-op set** and capped at 45 including retries (director, 2026-12-21).

## 6. Re-test of the simpler look (needs director credit approval; not run)
Purpose: check whether S2/A2 give a simpler look and better ground. 4 credits (1 each), results compared with Run 1 in `style_refs_results.md`.
| ID | Replaces | Size | Flags | Subject line (then S2 + A2; ground also G) |
|---|---|---|---|---|
| SR-R1 | SR-01 | 1024×576 | none | same forest subject and palette as SR-01 (B suffix) |
| SR-R2 | SR-03 | 1024×576 | none | same cave subject as SR-03 (B suffix), to check consistency across habitats |
| SR-R3 | SR-04 | 512×512 | none | forest floor, top-down, with G; judged for tileability and quietness |
| SR-R4 | SR-07 | 512×512 | transparent_bg, `#FF00FF` | same tree subject as SR-07 |
Pass criteria: simplicity check (style_guide §1b) passes at 100%; ground edge difference ≤ 2× the inner difference or fixable by our seam blend; luminance std ≲ 15; palette within ±15%; light from upper left. If it fails, adjust the blocks once more (≤ 4 credits) and report.
