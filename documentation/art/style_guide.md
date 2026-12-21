# Style Guide v0 — Hiraya Wildlands (ART-001)

| Field | Value |
|---|---|
| Owner | ART |
| Status | PROPOSED v0.1. Hex values and rules are proposals until the director approves them. Visual direction itself ("painted 2D, original identity, no pixel art") is CLIENT-APPROVED (GDD §14.1) |
| Companion | `documentation/art/prompts/style_refs.md` (prompt pack), `asset_spec.md` (sizes and files) |
| Evidence so far | One test image (T-001, 1 credit) showed the tool can produce a painterly, original creature with clean silhouette. Nothing else is verified: palettes below are **untested against the tool** until the style_refs set runs |

## 1. Identity in one paragraph
A warm, hand-painted Philippine-inspired wilderness: soft brush texture, visible but gentle painterly edges, readable
shapes first and detail second. Creatures are grounded in real wildlife (see each brief's Inspiration line) with one
element accent that reads at a glance. Light is warm and comes from the **upper left** on every painted asset
(asset_spec §6). Not pixel art, not glossy 3D, not flat vector, not photographic.

### 1b. Stylisation level — director direction 2026-12-21: "push simpler" (D-ART-006)
Run 1 (`prompts/style_refs_results.md`) came out detailed and semi-realistic. The direction is a **simpler, more stylised hand-painted look**.
This **adds to** the identity above; palettes, lighting, proportions and QA tests are unchanged. All numbers are PROPOSED and unproven until the re-test (style_refs §6).
| Aspect | Rule |
|---|---|
| Shapes | Large simplified masses; foliage as clumps of readable leaf shapes, not individual leaves; rocks as chunky facets |
| Detail | A small number of deliberate marks; texture in a few places only, never everywhere. One focal detail area per image |
| Colour | Fewer, more harmonious hues per object (about 3 values per material: light, mid, shadow) |
| Edges | Soft painterly, slightly more graphic and defined than Run 1; still no hard black outline |
| Light | Painted light and shadow shapes, a few clear value steps; no photographic bloom, haze gradients or micro-contrast |
| Ground | Muted, low contrast, sparse decals, mid value (also required by standards §3) |
| Characters | Clean readable forms, simple shading, minimal surface detail; this also cuts rig-part detail and edit cost |
| Reference feel | "Illustrated picture-book / storybook painting"; never a named franchise, studio or living artist |
Why it helps the budget: simpler images need fewer retries, separate into rig parts more cleanly, tile more easily and read better on a phone. Whether that holds is measured, not assumed.
Reviews now include a **simplicity check**: if an asset shows individual leaves, pores, fur strands or photo-like texture at 100%, it fails.

## 2. Global rules
1. **Silhouette first.** Every Beast must read as a solid black shape at 64 px tall. Make 3 thumbnail options per Beast
   that differ in overall shape and posture, not detail. The director picks one.
2. **Element as accent, not costume.** Body stays in the species' natural colors; the element color appears on 1–3 features
   (crest, hood, sail, plates) and in VFX. Exception: when the element is the material (Mecha plates, Flora leaves).
3. **Value structure:** dark outline-free shapes separated by value; midtones carry color, highlights are warm, shadows are cool.
4. **Edges:** soft painterly edges on organic forms; no hard black outline. A thin darker-hue edge is allowed on small UI icons only.
5. **Detail budget (cost rule):** details that must be cut into rig parts stay at 6–14 parts per Beast (asset_spec §3). Fur, scale and
   texture are painted *on* parts, not as separate parts.
6. **No text, runes, logos or watermarks** in any generated image.
7. **Transparent subjects:** generate with `transparent_bg=true`. T-001 showed a light halo after the tool's own background removal, so
   keep the chroma-key version (`#FF00FF`) as the master and remove the key in our own pass. **Never use magenta/pink-magenta in a
   subject** (conflicts with the key); if a subject needs magenta, key on `#00FFFF` instead and record it.

## 3. Proportions and scale (from asset_spec; PROPOSED)
| Item | Value |
|---|---|
| Beast battle height at 1080p | S 360 px · M 420 px · L 480 px (feet to top of silhouette) |
| Beast view | Side view, facing right; enemies mirrored by ENG |
| Beast master | ~720–960 px tall (2× final), canvas ≥ 1.25× body bounds |
| Tamer / NPC overworld | ~112 px tall at 1080p, 3/4 top-down, 64 px grid |
| Relative scale (for prompt text) | Tamer height = 1.0. Sprigdeer (S) knee-high, Mudhorn (M) waist-high, Hoodfang chest-high when reared, Glimmerbat (L) wingspan ~2 Tamers, Stinkbloom (L) ~1.5 Tamers |
| Tamer head-to-body | ~1:4.5 (PROPOSED), slightly stylized, not chibi |
| Battle backgrounds | 1920×1080, lower third kept calm for rows and UI |

## 4. Habitat palettes and lighting (VS-1)
All hex values PROPOSED. "Key" = main light; "Fill" = shadow tint.

### 4.1 Dense forest (Beasts 01, 02, 03, 08; starters live here)
| Role | Hex | Use |
|---|---|---|
| Deep canopy | `#1F3D2B` | shadow masses |
| Leaf mid | `#4C7A3A` | foliage |
| Sunlit leaf | `#A6C44A` | rim and highlight |
| Bark | `#5B4128` | trunks, roots |
| Soil | `#8A6A45` | ground |
| Accent | `#E7B94A` | dappled light, flowers |
- Key: warm morning sun `#FFE2A0`, upper left, filtered through canopy (dappled patches). Fill: cool green-teal `#2F5A55`.
- Mood: layered vegetation, humid haze, depth through value steps (3 layers: far/mid/near).

### 4.2 River / lake (Beasts 04, 05)
| Role | Hex | Use |
|---|---|---|
| Deep water | `#1B4A63` | depth |
| Shallow water | `#3F9AA6` | mid |
| Foam / sheen | `#D9F1EE` | highlights |
| Wet stone | `#6C7A80` | banks |
| Reeds | `#7E9A4A` | edge vegetation |
| Sand | `#CDB88A` | shore |
- Key: bright midday `#FFF1CC`, upper left, with specular streaks on water. Fill: sky blue `#6FA8C8`.
- Mood: open, airy, higher contrast than forest; reflections simple (a few painted streaks, no mirror reflection).

### 4.3 Cave (Beasts 02, 06, 07)
| Role | Hex | Use |
|---|---|---|
| Rock dark | `#2A2530` | shadow masses |
| Rock mid | `#5A5160` | walls |
| Rock warm | `#8A7A6A` | lit faces |
| Crystal glow | `#6FD6E6` | mineral accents (cyan) |
| Deep violet | `#4B3A78` | deep-cave haze, Arcane tie-in |
| Torch/ember | `#F0A04B` | small warm light |
- Key: not the sun. A warm small source upper left (`#F0A04B`) plus cool crystal fill (`#6FD6E6`). Keep overall value dark but mid-value
  readable for Beasts: the Beast must stay lighter than the wall behind it.
- Mood: mineral formations and crystals (GDD §14.4); no lava in VS-1.

### 4.4 Tamer and UI
Neutral-value body art (so the palette-map recolor works); skin and hair come from a shader (asset_spec §5). UI uses a warm dark panel
(`#2B2118`), cream text (`#F3E7CF`), and the element accents below as the only saturated colors.

## 5. Element accent colors (all 12; PROPOSED)
Used for VFX, `elem_<name>__icon`, card frames and Beast accents. Icon shapes must differ by silhouette as well as color
(colorblind safety: never color alone).
| Element | Accent | Hex | Icon silhouette idea | Material cue |
|---|---|---|---|---|
| Pyro (Fire) | warm orange-red | `#E4572E` | flame tongue | embers, heat shimmer |
| Aqua (Water) | teal | `#2FA3B8` | droplet | wet sheen, droplets |
| Terra (Earth) | umber | `#9A6B3F` | stone block / pebble | dust, clumps |
| Volt (Electric) | cold white-blue with pale gold | `#8FC8FF` / `#F2D77A` | zigzag arc | thin crackle lines (avoid saturated yellow) |
| Aero (Wind) | pale sky | `#BFE3E8` | swirl | streaks, leaves in motion |
| Cryo (Ice) | icy blue | `#A8D8F0` | six-point crystal | frost edges |
| Umbra (Shadow) | deep plum | `#4A2A5E` | crescent | smoke, dark wisps |
| Lux (Light) | soft gold | `#F6DC8A` | radiating star | warm glow, motes |
| Arcane (Magic) | indigo-violet with cyan glints | `#6A4FD0` / `#6FD6E6` | star cluster | motes; **no runes or readable text** |
| Venom (Toxic) | sickly green with deep purple | `#8BC34A` / `#5A2D82` | three-bubble cluster (not a droplet, Aqua owns it) | drips, faint haze (no skull, no gore) |
| Flora (Nature) | fresh green | `#5FA83A` | leaf fan | leaves, vines, pollen |
| Mecha (Metal) | brushed steel with bronze | `#8E98A3` / `#A8743A` | hex bolt / plate | sparks, rivets, no glowing visor |
Check: Venom green vs Flora green vs Lux gold must stay distinguishable in the 64 px icon test (Venom darker and bluer-green, Flora
yellower and lighter). Confirm during the style_refs run.

## 6. Silhouette and readability tests (QA, ART runs these)
1. **64 px black test:** fill the subject solid black at 64 px tall; the species must still be identifiable. Fail → redo thumbnails.
2. **Squint test:** blur heavily; the element accent and the main shape must remain.
3. **Row test:** place the Beast at Front / Mid / Back sizes beside a Tamer silhouette; the size class (S/M/L) must read.
4. **Mobile test:** view at 50% on a ~6" landscape phone preview; no important detail smaller than 4 px.
5. **Family test:** the 8 Beasts side by side must not look like the same creature in different colors; shapes differ by row:
   tall Front (02, 06), low Mid (01, 05, 08), wide/reared Back (03, 07) (DES roster §3.3).

## 7. Do / Don't
**Do**
- Start from each brief's Body plan and Inspiration; cite real wildlife; name colors and materials in prompts.
- Keep one consistent light direction (upper left) and a warm key / cool fill.
- Keep expressions simple (shy, calm, wary); personality comes from posture and motion, not big cartoon eyes.
- Record prompt, size, flags, job id and credits for every image (§8).

**Don't**
- No names, shapes, capsule/ball motifs, UI layouts or terms from existing creature-collection franchises (GDD §14.1; CLAUDE.md).
- No "in the style of" any franchise, studio or living artist in prompts. Describe the look in neutral words instead.
- Don't accept AI output that resembles a known mascot **even by accident**. AI-specific resemblance risks to check on every image:
  yellow rodent with a bolt tail; round blue/green-bulb quadruped; flame-tailed lizard; cute water-dragon starter; ball-shaped armored
  rolling creature; red-eyed demon bat; smiling flower with face; capsule or ball shapes anywhere (props, items, UI).
- No skull, gore, demon or horror reads (Venom, Arcane, bat). No real ethnic or indigenous group, costume or symbol as an enemy or
  decoration (DESIGN.md §4). Tamer outfits and POIs that draw on real culture need a cited source and a `[VERIFY]` flag.
- No text, letters, runes, logos, signatures, or watermarks.
- No photo-real animals or photo textures; no pixel art; no 3D render look; no hard black outlines.

## 8. Prompt conventions (summary; full text in `prompts/style_refs.md`)
1. Every prompt = **[SUBJECT]** + fixed **STYLE BLOCK** + fixed **AVOID BLOCK** (the API has no negative-prompt field, so avoids are written
   into the prompt as plain sentences; effect not yet measured).
2. Log per image in `documentation/art/asset_tracker.md` and the handoff: asset ID, prompt text or pack ID, width×height, flags
   (transparent_bg, chroma key hex, centered, 2d), job id, **credits_debited**, result (accept / retry / reject), reason.
3. The API returns no seed. Consistency across images comes from **reference images** (`images=` field) and identical style text. Pick an
   approved image per Beast and reuse it as the reference for all its other assets (portrait, card, poses).
4. **Attempt budgets (credits; API images cost 1 credit each, 250 per month):** style_refs 20 · per Beast ART-004 target ~33 ops, hard stop
   at 12 retries per Beast before asking the director. A failed job is not billed only if the API says so; always read `credits_debited`.
5. **Provenance:** keep the raw output and the prompt for every accepted image (storage per R-ART-002). Full commercial rights apply, but raw
   outputs may not be resold as asset packs (production_plan §2).

## 9. Open items
| ID | Item | Owner |
|---|---|---|
| S-1 | Director approval of the palettes, element accents and tests in this guide | DIR |
| S-2 | Run the style_refs set (20 credits) and revise palettes from what the tool can actually hit | ART |
| S-3 | Verify whether the tool follows written negative sentences; if not, rely on retries and manual review | ART |
| S-4 | Tamer art direction needs the client's cultural references; [VERIFY] before any outfit uses a real-culture motif | DES/DIR |
| S-5 | Confirm halo cleanup method for transparent outputs (T-001) | ART |

## Change log
| Date | Change |
|---|---|
| 2026-12-21 | ART-001: created v0.1 |
