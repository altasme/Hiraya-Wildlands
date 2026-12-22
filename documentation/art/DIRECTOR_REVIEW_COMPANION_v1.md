# Director review companion: Design-System Spec v1 and Painted-World Style Guide v1

| Field | Value |
|---|---|
| Owner | ART |
| Date | 2026-12-22 (H-ART-0134) |
| Purpose | Help the director review `DESIGN_SYSTEM_SPEC_v1.md` and `PAINTED_WORLD_STYLE_GUIDE_v1.md` **exactly as they stand**. This file is a reading aid; the two documents were **not edited** (verified by diff at publication) and still carry their original PROPOSED status. |
| Status | Documentation only. Nothing here is approval, authorisation or a recorded decision. No image or asset was made; no credits were spent (153 remain); O1-O5 not started. |
| Method | The classification below is **ART's reading** of where each statement comes from. It may contain mistakes; the director is the judge. Where ART was unsure it says so. |

**The five categories used**
- **A. Existing approved requirement**: something an earlier approval or the client's GDD fixes.
- **B. Existing proposed direction**: already written in an earlier ART/DES document as PROPOSED (never approved), or a director direction whose visuals were never formally approved.
- **C. New ART recommendation**: added by these two documents, PROPOSED.
- **D. DES-owned question**: design content, rules, wording or UX flow; ART decides none of it.
- **E. Technical requirement needing ENG confirmation**: ENG owns the answer; ART requests no new work.

---

## 1. Director clarification recorded for this review (not applied to either document)
Recorded from the director's message of 2026-12-22, **as director guidance for review only**; it is **not** a decision row, **no approval status was changed**, and **neither document was revised**.
1. HIRAYA WILDLANDS should pursue a **globally competitive fantasy identity**.
2. **Philippine-vernacular architecture is not adopted as a defining visual direction.**
3. Architecture should be **original fantasy architecture** suited to the world's setting, geography, materials and atmosphere.
4. The Tamer Center, settlements and environmental landmarks should appeal to an **international fantasy RPG audience** while staying distinctive to HIRAYA WILDLANDS.
5. **Player-facing terminology, UI and environmental signage are English-first.**
6. **Filipino inspiration may be explored selectively** where it naturally strengthens the world, but it must not constrain the architecture or the overall visual identity.

### 1.1 Where the current documents conflict with that guidance (flagged only; nothing was changed)
| Location | What it says now | Conflict |
|---|---|---|
| `PAINTED_WORLD_STYLE_GUIDE_v1.md` §1 | "Philippine-inspired wilderness" (quoted from `style_guide.md` §1 identity, category B) | identity wording leans on Filipino inspiration as the base; the guidance makes it selective |
| §5.5 Tamer Center bullet | "should be **Philippine-vernacular in feel** (steep hipped roof, woven or bamboo materials, shell-pane windows)" | **direct conflict** with item 2 and 3 |
| §4 "Distinct silhouettes per tree type" | native species named as a design source, sources to be cited | partial: still possible as a *selective* inspiration, but it reads as a requirement |
| §10 PW-D1 and PW-D9; PW-X1 | ask DES whether a Philippine-vernacular language is wanted, and which native species and landforms may inform designs; PW-X1 lists "vernacular architecture" in the direction to approve | the premise is now answered for architecture (not adopted); PW-D9 remains useful for selective use |
| §5.4 limestone karst | neutral to the guidance (a landform, not architecture) | none, but still PROPOSED |
| `DESIGN_SYSTEM_SPEC_v1.md` §3 and `[VERIFY]` | font coverage "Filipino diacritics" | not a conflict (English-first does not forbid glyph coverage); ART flags it so the director can keep or drop the check |
| `DESIGN_SYSTEM_SPEC_v1.md` §2.5 | currency text `₱` (PHP) | not a conflict (real-money display, DES/ENG-owned) |
| Other ART files not edited here | `style_guide.md`, `world_art_bible.md` and the placeholder-world review notes carry Philippine-inspired wording | would be addressed in the consolidated revision the director will request; **not** touched now |
| English-first signage | neither document states a signage or terminology rule | gap, not a conflict; the director guidance would be added in a later revision |
After the director's consolidated feedback ART can revise; until then both documents stay as published.

---

## 2. `DESIGN_SYSTEM_SPEC_v1.md`: classification by section
| Section | Content | Category | Note |
|---|---|---|---|
| §1 principle 1 (clean modern layer over a painted world) | Naturebound Futurism | **B** | director directive D-ART-021 (2026-12-21); visuals never formally approved |
| §1 principles 2-4 | gold / teal / red meaning; shape twins; no UI tint on Beasts | **B** | in `ui_style_guide.md` v0.2 |
| §1 principle 5 | UI invents no mechanics, currencies, wording or prices | **A** | D-ART-020 addendum, CLIENT-APPROVED scope |
| §1 principle 6 | browser first, no hover-only, no required drag | **B/D** | DES browser requirements BR-51, BR-52 (DES-owned, PROPOSED) |
| §2.1 core palette | first 11 values are the director's | **B** | director-supplied values inside a never-approved direction (D-ART-021) |
| §2.2 derived tokens | contrast and state tokens | **B** | ART-derived, PROPOSED in v0.2; logo glow tokens pending (D-ART-022) |
| §2.3 semantic role map | role names | **C** | organisation of existing values |
| §2.4 contrast figures | measurements | measured facts | from the v0.2 token sheet; need a phone check (E) |
| §2.5 domain colours | 12 element accents, rarity, BC/BE | **A/B** | the 12 elements and rarity names and BC/BE separation come from the GDD (A, CLIENT-APPROVED); the **colours, shapes and icons** are PROPOSED (B) |
| §3 typography | Marcellus + Noto Sans, sizes | **B** | `[VERIFY]`; DES sets the >= 16 sp phone floor (D-owned requirement) |
| §4.1 spacing scale | 8 px base | **C** | derived from existing sizes |
| §4.2 sizes | component sizes | **B** | from `ui_component_spec.md` v0.2 |
| §4.3, §4.4 radii, shadows | existing values plus tier names | **B + C** | |
| §5 buttons and states | existing types | **B**; state matrix, loading state, icon button | **C** |
| §6 panels, cards, tabs, nav, modals | existing components | **B**; empty state, navigation depth rule | **C** (navigation depth touches UX, see D) |
| §7 icons, badges, tooltips, toasts | existing components | **B**; UI glyph rules, banners | **C**; toast behaviour is **D** |
| §8 desktop and mobile | design canvas, Android landscape values | **B**; DES browser rules | **D-owned requirements**; behaviour **E** |
| §9 component rules | consistency rules | **C** | |
| §10 asset and technical notes | font import, 9-patch, glow cost, contrast on real panels | **E** | ENG `[VERIFY]` list, no request |
| §11 question tables | DS-D1..D7 (DES), DS-X1..X4 (director), ENG `[VERIFY]` | **D / director / E** | **preserved unchanged** |

## 3. `PAINTED_WORLD_STYLE_GUIDE_v1.md`: classification by section
| Section | Content | Category | Note |
|---|---|---|---|
| §1 identity | painted 2D, not pixel art, light from the upper left, "push simpler" | **A/B** | "painted 2D top-down, not pixel art" is CLIENT-APPROVED (GDD §14.1) (A); the rest is `style_guide.md` PROPOSED; D-ART-006 "push simpler" is a director direction (B); the "Philippine-inspired" wording is flagged in 1.1 |
| §2.1 habitat palettes | forest, river, cave hexes | **B** | `style_guide.md` §4, PROPOSED |
| §2.2 relationships between habitats | shared neutrals, saturation budget, rationed accents | **C** | |
| §2.3 gaps and corrections | hub palette missing; water, green, crystal re-key | **C** | from an **advisory subagent review**, not an approval |
| §3.1 readability rules | walkable/blocked visual contract | **B** | `environment_art_standards.md` v0.1, PROPOSED; ENG items there remain unconfirmed (E) |
| §3.2 measured luma | values on the placeholder | measured facts | luma is not linearised: a guide only |
| §3.3 value targets | luma bands | **C** | |
| §4 shape language | families, scale ladder, tree variety | **B + C** | scale ladder is B; the rest **C**; native-species sourcing flagged in 1.1 |
| §5 terrain, vegetation, water, rocks, structures | what the painted set contains | **B + C** | structures **C**; Tamer Center and Glimmer Hollow wording flagged in 1.1; cave karst **C** and needs **D** |
| §6 lighting and atmosphere | warm key, cool fill; shadow, depth, no parallax | **B + C** | time of day and weather are **D** |
| §7 habitat consistency table | one table | **C** | |
| §8.1 asset requirements | tile 64, gutter, naming, painted kit plan | **B**; replacement rule **C** | stages O1-O5 remain **unauthorised** |
| §8.2 browser performance | budgets, atlases, draw model, filtering | **B + E** | the ~3 MB art budget and texture/import behaviour need **ENG confirmation** |
| §9 approved layout | PS-3 invariants | **A** | PS-3 is **DIRECTOR-APPROVED, conditional on ENG confirmation** (D-DES-064); the invariants are DES-owned |
| §10 question tables | PW-D1..D10 (DES), PW-X1..X3 (director), ENG `[VERIFY]` | **D / director / E** | **preserved unchanged** (PW-D1 and PW-X1 are partly answered by 1; see 1.1) |

---

## 4. Technical requirements needing ENG confirmation (collected; ART requests no new work)
| # | Item | In | Why it matters |
|---|---|---|---|
| E1 | 30 MB first-load budget (BR-31) and ART's proposed world-art share of about 3 MB | World §8.2 | decides how much painted detail fits |
| E2 | Mipmaps and filtering on painted tiles (current ENG import uses mipmaps; linear with a 2 px gutter) | World §5.1, §8.2 | shimmer, blur or bleed on painted art |
| E3 | VRAM compression and browser texture format support, no block compression on feathered overlays | World §8.2 | memory vs visible artefacts |
| E4 | Atlas pitch, gutter and tile-origin conventions in the art-layer JSON | World §5.1 | stable ids and anchors for replacement |
| E5 | Draw model: ground tile layer, overlay layers, decal batching, y-sort scope, animated water tile | World §8.2 | frame rate on a low-end phone |
| E6 | Camera: integer-pixel snapping, fixed scale, zoom | World §8.2 | seams and shimmer |
| E7 | Device pixel ratio cap of 2.0 and the canvas stretch behaviour | Design §8 | sharpness vs battery |
| E8 | Font import, glyph coverage (`₱`, `▲ ▼`, Filipino diacritics if kept), licences | Design §3, §10 | text must render everywhere |
| E9 | 9-patch scaling, baked glow-line textures, performance of UI glow | Design §4.4, §10 | UI cost on a phone |
| E10 | Real-device checks: touch target sizes, contrast on real panels, safe areas, memory ceiling on a low-end Android | both | nothing here is device-verified |
| E11 | Walk-behind canopy occlusion implementation if DES wants it | World §10 | affects art layering |

## 5. Visual decisions that would affect gameplay readability, mobile performance or future production
| Decision (document) | Gameplay readability | Mobile performance | Future asset production |
|---|---|---|---|
| Path vs ground value gap (World §3.3; placeholder road 66 vs forest 60) | **high**: players must see where to walk | none | repaint if the painted set misses the band |
| Water vs forest value and hue (World §2.3, §3.3) | **high**, also colour-blind | none | affects tile and overlay painting |
| Hub brightness lowered (World §3.3) | **high**: Tamer and hall must stand out | none | hub kit palette |
| Obstacle contrast and base shadows (World §3.1) | **high**: blocked must look blocked | small | every blocking prop |
| Tamer legibility at about 112 px (design gate, chunky proportions) | **high** | none | the whole Tamer sheet set |
| Distinct tree and landmark silhouettes (World §4) | medium: navigation by landmark | none | more prop variants (cost) |
| Two crystal colours and cave value (World §2.3, §5.4) | medium: Beast must stay lighter than the wall | none | cave kit |
| State colours with shape twins; status chips max three (Design §2.3, §7) | **high**: battle clarity | none | icon set |
| Disabled controls at low contrast (Design §6) | medium (needs DES wording) | none | none |
| Touch targets >= 126 px Android, text >= 16 sp, nothing required in the top centre (Design §8) | **high** on phones | none | separate Android layout |
| No parallax, no full-screen filters, one glow type per component (World §6, Design §4.4) | none | **high**: protects frame rate | limits effects |
| Single props atlas, three atlases, baked glow lines (World §8.2, Design §4.4) | none | **high** | atlas repack on any size change |
| Beast cards loaded on demand (World §8.2) | none | **high** (memory) | file organisation |
| 64 px tile, stable ids, anchors and sort points (World §8.1, §9) | **high** (collision alignment) | none | **replacement is one-for-one; changing a size forces rework** |
| Painted kit of 30 images (O1-O5) and the "push simpler" level (World §8.1) | indirect | indirect | **drives credit cost and retries** (still unauthorised) |
| Original fantasy architecture and English-first signage (director guidance, §1) | medium: landmark readability | none | determines the Tamer Center, gate and bridge designs; the current placeholder hall is not final |

## 6. Not done
Neither document was revised. No approval status changed and no proposed direction was treated as approved. No image generated, no asset produced, no O1-O5, no credit spent, no ENG request, `decisions.md` untouched, the three handoff drafts left uncommitted and untouched.
