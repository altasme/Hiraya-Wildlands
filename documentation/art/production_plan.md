# Art Production Plan — GameLabStudio Pro (ART-006, part 1)

| Field | Value |
|---|---|
| Owner | ART |
| Status | DRAFT v2 — Pro Plan pricing, credit costs, API and license terms **read from the vendor site on 2026-12-21** (§2); some limits still unknown (§2.2); capacity gap narrowed, still `[CLIENT]` (KI-ART-003) |
| Client direction | 2026-12-21: GameLabStudio Pro Plan is the art production tool; available subscription budget **$20**; scope unchanged (8 Beasts); no silent quality or content cuts (D-ART-001) |
| Related | `asset_tracker.md` (per-asset numbers) · `asset_spec.md` (sizes, names, rigs) · ART brief §7 stop rule |

Labels follow GDD §0.1. Everything in this plan that isn't the client direction above is **PROPOSED**.

---

## 1. Summary
1. **Pro Plan facts are now verified from the vendor's own pages** (§2): $20/month, 250 credits/month, credits never expire,
   API + MCP included, full commercial rights. Artwork costs **0.5 credit (low quality) to 1 credit (standard)** per image,
   not the flat 1 credit assumed earlier. Resolutions up to 1920×1080 cost the same.
2. **The full scope needs about 613–649 generation operations** (§4), before a 25% contingency. At 0.5–1 credit each that is
   **about 307–649 credits (383–811 with contingency), or roughly $25–52 ($31–65) at the Pro rate of $0.08/credit**.
   One $20 month (250 credits) covers roughly 40–80% of the scope. Credits don't expire, so the rest can be bought over M0–M2.
3. **Still unknown:** the credit cost of Studio **generative fill** (the only documented way to repair or separate rig parts;
   the REST API documents no edit endpoint), credit-bundle prices, and whether uploaded references are used for training (§2.2).
   Rig-part separation (KI-ART-004) is the biggest quality risk, not credits.
4. **Style risk:** the tool's own examples and free tools lean toward pixel art. Hiraya is painted 2D, not pixel art (GDD §14.1, CA).
   The first spend is a style test (ART-001) to prove a painted look is reachable before any Beast is committed.
5. **Recommendation (PROPOSED):** Option A, spend the first Pro month on the style tests, the pipeline proof (ART-004) and the Tamer proof
   (ART-005); measure real credits and hours; then buy the rest. Fewer Beasts and lower quality aren't options (client direction).

## 2. GameLabStudio Pro — verified facts (read 2026-12-21)
Sources (vendor): https://gamelabstudio.co/pricing · https://gamelabstudio.co/terms (last updated 2026-05-06) ·
https://gamelabstudio.co/faq · https://gamelabstudio.co/docs/api · https://gamelabstudio.co/docs/developers/* · https://gamelabstudio.co/docs/account/credits-and-job-costs
(The vendor writes "Gamelabs Studio".) Prices and terms can change (Terms §11): re-check before each purchase.

### 2.1 Plans and credits
| Item | Value |
|---|---|
| Plans | Free trial 20 credits · Indie $10/mo, 120 credits · **Pro $20/mo, 250 credits ($0.080/credit)** · Studio $50/mo, 650 credits ($0.077/credit) |
| Credit rollover | **Credits never expire**, including after cancelling |
| Included in all plans | Studio + MCP + API access, full commercial rights, human tech support |
| Artwork | 0.5 credit (low quality); 1 credit (standard). High quality: price not stated |
| Spritesheet | 1 credit regardless of frames |
| Animation (video) | 4 s low = 1 credit; standard 4; high 6; 8 s costs twice (the API example shows 6) |
| Resolutions | 128², 256², 512², 1024², 1280×720, 1920×1080 and other ratios; **same credit cost at higher resolution** |
| Bundles | One-time credit bundles exist; prices not retrieved |
| Failed jobs | Documented as retryable; refund behaviour not stated |

### 2.2 Capabilities relevant to Hiraya
| Capability | Finding |
|---|---|
| Transparent output | Yes: `transparent_bg` + `chroma_key_hex`; color-to-alpha and despill controls; check halos on light and dark backgrounds |
| Reference images | Yes: upload references to keep style and views consistent; palettes per project/asset |
| Tileable textures | Yes ("Texture" preset; tileable and horizontally tileable). Not combinable with isometric/3/4 top-down projection modes, so ground textures are generated flat and checked |
| Camera/subject orientation | Yes: `camera_orientation`, `subject_orientation_in_frame` (needed for 4-direction Tamer) |
| Editing | Studio Image Editor with layers, selections and **generative fill**. **No edit endpoint is documented in the REST API**, so fills are done by an operator in Studio (or MCP, unchecked) |
| Layered/PSD output | Not stated; assume none |
| Animation and spritesheets | Exist (video → spritesheet). **Not used for Beasts**: our clips are Godot cutout animation (D-18). May serve VFX frames later |
| Style | Docs and examples emphasise pixel art. A painted look has to be proven (ART-001 style test) |
| API | `https://api.gamelabstudio.co/v1/...`, header `X-API-Key`. `POST /generate/image` (multipart: prompt, images, transparent_bg, chroma_key_hex, width, height, centered, 2d, isometric, orientation), `/generate/video`, `/generate/spritesheet`, `GET /jobs/{id}`, `GET /assets/{id}/download`. Errors 401, 402 (no credits), 403. Artifact URLs may be temporary: download promptly |
| Unknown | Credit cost of generative fill; high-quality artwork price; bundle prices; whether prompts or uploaded references train models (Terms §3 says usage data is used "to improve reliability"); refund on failed jobs; rate limits |

### 2.3 License (Terms §7–§8, 2026-05-06). Plain reading, **not legal advice [VERIFY with counsel]**
- You retain rights to the outputs you generate, subject to the terms and third-party rights. Commercial use in games is explicitly allowed; no fee, no royalty, no attribution.
- **Not allowed:** reselling or sublicensing raw generated assets as standalone asset packs or stock; claiming outputs are entirely human-made where disclosure is required by law; infringing uses.
- **No warranty** that outputs are free from infringement (§14). The client carries the originality risk, so intake QA and the director's sign-off per Beast stay mandatory.
- Practical effect: a game that includes the assets is fine. The `art_source/` raw generations must not be redistributed as packs.
- Legal protection (copyright) of AI-generated output varies by country; unresolved here. Also check whether stores or platforms require AI disclosure.
- Save a dated copy of the Terms with each purchase (they can change).

### 2.4 Director checklist (R-ART-003), what is left
1. **API key access for this session.** The credential form wasn't available here. The director adds the key in the environment settings (Network secrets for host `api.gamelabstudio.co`, header `X-API-Key`), then starts a new session. Never paste it in chat. A key was uploaded as a file in chat on 2026-12-21: **rotate it and use the new one.**
2. Is $20 one month or per month, and is it inside the ₱8,300 art budget (GDD §18.1)?
3. Generative fill credit cost (shown in the Studio dialog) and bundle prices.
4. Who operates Studio for editing steps (§3).

## 3. Workflow and roles (PROPOSED, D-ART-003)
The REST API (§2.2) lets this ART session submit image jobs and download results itself, **once the API key is available to it** (§2.4 item 1). Studio-only steps (generative fill, the Image Editor) still need an operator.
| Step | Who | Output |
|---|---|---|
| 1. Brief → prompt pack (prompt, negative prompt, references, settings, target size, attempts budget) | ART session | `documentation/art/prompts/<asset_id>.md` |
| 2. Generate | **ART session via API** when the key is available; otherwise the operator in Studio | raw outputs + the prompt, seed and credits actually used |
| 3. Store raw outputs | ART session (API downloads; artifact URLs are temporary) or operator upload | `art_source/<asset_id>/` (Git LFS, ENG decision) |
| 4. Intake QA (brief match, silhouette at 64 px, palette, **franchise resemblance**, license) | ART session | pass/fail + edit list |
| 5. Edit pass (part separation, fills, seams) | **Operator in Studio** (generative fill has no documented API), plus manual work where the tool can't | edited outputs |
| 6. Slice, atlas, rig, 6 clips, import, validate | ART session | `client/assets/...` |
| 7. Log credits, operator hours, ART hours, license | ART session | `asset_tracker.md`, `client/assets/_licenses.md` |

Rules for API use: a spend cap per session set by the director (the first call checks `credits_debited`; every job's credits are logged in the
tracker); prefer low quality (0.5 credit) to explore and standard (1 credit) for approved finals; never put the key in the repo, logs or prompts;
poll queued jobs slowly; retry only transient errors.

## 4. Scope and generation estimate (PROPOSED planning numbers)
An **operation** is one tool action that produces one output: generate, edit, background-remove or upscale. Counts include
rejected attempts. These are planning guesses until ART-004 measures them.

| Group | Contents (VS-1, GDD §2.2) | Ops estimate |
|---|---|---:|
| Beasts ×8 | per Beast: 3 silhouette thumbnails (6), master (10), part separation and hidden-area fills (8), cleanup and upscale (2), portrait (3), card art (4) = **33** | 264 |
| Tamer paper-doll | 4 layers (body, hair, outfit, accessory) × 3 painted directions (4th mirrored) × 3 attempts = 36, plus walk-rig part fills 12. Plus extra creation options if VS-1 needs them (2 bodies / 3 hairs / 2 outfits: +36) | 48–84 |
| NPC Tamers ×4 | reuse body layers; new outfit + hair × 3 directions × 2 attempts | 48 |
| Region (3 habitats) | ground textures + transitions (30), decor sprites (54), water and cliff edges (10), Trainer Center exterior (6), 2 POIs (10), **3 battle backgrounds** (15) | 125 |
| VFX | particle and decal textures for 7 elements × hit/cast/aura (32), neutral hit (3), capture (4), 3 encounter cues (6). Motion is built in Godot (ART hours, not credits) | 45 |
| UI battle (ART-007) | panels, HP/AP bars, card frame, 12 element icons, 6 status icons, turn bar, capture panel, buttons, row markers | 54 |
| UI economy (ART-007b) | reuses the battle kit; BC/BE icons, capsule, Healing Potion and Beast Candy icons, 7 screen-specific pieces | 29 |
| **Total** | | **613–649** |
| With 25% contingency | | **766–811** |

**Capacity at Pro (250 credits/month, $20; credits never expire), using verified credit costs:**
| Case | Credits for 613–649 ops | With 25% contingency | Pro months | Money at $0.08/credit |
|---|---:|---:|---:|---:|
| All low quality (0.5 credit/op) | 307–325 | 383–406 | 1.2–1.6 | $25–26 ($31–33) |
| Mixed: half exploring at 0.5, half finals at 1 | 460–487 | 575–609 | 1.8–2.4 | $37–39 ($46–49) |
| All standard (1 credit/op) | 613–649 | 766–811 | 2.5–3.2 | $49–52 ($61–65) |

Planning figure: the **mixed case, about 460–610 credits ≈ $37–49**. Generative-fill cost isn't known; the table counts each edit as an image op.
One $20 month covers roughly 40–80% of the scope. The Beasts alone (264 ops, 132–264 credits) fit in one month.

**Scope items the listed scope doesn't mention but VS-1 needs:**
- **Battle backgrounds per habitat.** Battles are side view, so a background is needed for each habitat.
- **Item icons:** Essence Capsule, Healing Potion, Beast Candy.
- **Element icons** for the effectiveness hints (GDD §14.5).

All three are included in the estimate above. Two items are still open: the Trainer Center interior (if any) and NPC dialogue portraits. Neither is counted; a question has gone to DES.

## 5. Work the subscription doesn't cover (tracked separately)
| Work | Why | Who | Tracked as |
|---|---|---|---|
| Part separation and hidden-area fill for cutout rigs | AI output is one flat image; rigs need limbs, head and tail as parts, with the hidden areas painted in | Operator (tool inpaint) or a paint-over artist if the tool can't | ops + operator hours; paint-over in ₱ |
| Seamless tiling fixes | generated textures rarely tile cleanly | ART (offset and blend), operator for repaint | ART hours |
| Consistency passes (palette, lighting, line weight) | 8 Beasts and 3 habitats must read as one game | ART QA + operator regenerations | ops |
| Rigging, 6 clips × 8 Beasts, Tamer walk, VFX motion, shaders, import | not an image-generation task | ART session (Claude Code budget line) | ART hours |
| Prompt authoring and intake QA | | ART session | ART hours |
| Operator time | someone has to run the tool | director or a named operator | operator hours |
| Paint-over artist (only if needed) | fixes the tool can't make | external, **not budgeted** | ₱, needs director approval first |
| Git LFS storage for `art_source/` | raw masters are large | ENG decision | — |

## 6. Options for the remaining gap (`[CLIENT]` decision, KI-ART-003). All PROPOSED
Figures use the verified Pro prices (§2.1) and the planning case in §4. They get re-costed after ART-004.
| Option | What | Cost | Effect |
|---|---|---|---|
| **A (recommended first step)** | Spend the first Pro month ($20, 250 credits) on style tests (ART-001), 1 Beast end to end (ART-004) and the Tamer proof (ART-005); measure real credits and hours; then choose B, C or D | $20 | Real numbers; proves a painted look before committing |
| B | Stay on Pro for about 2–3 months across M0–M2 | about $40–60 | Full scope, spread out; credits carry over |
| C | One Studio month (650 credits) for the heavy production month | $50 | Covers most of the scope at once |
| D | Pro plus a one-time credit bundle for peaks | bundle prices unknown | Flexible |
| E | A paint-over artist for rig-part fills, only if generative fill can't separate parts cleanly | unknown; quote after ART-004 | Protects rig quality (KI-ART-004) |

All money spent on art counts against the ₱8,300 art budget (CA) unless the director says otherwise. Charges are recorded
in the PHP amount actually billed; this plan doesn't assume an exchange rate.
**Not offered:** fewer Beasts, simpler clips or lower quality. The client direction of 2026-12-21 rules these out.

## 7. Production priorities (PROPOSED)
1. Reusable first: one shared style reference set, one UI kit, one VFX texture set per element, and paper-doll layers reused by NPCs.
2. Build each asset once at final spec (asset_spec.md), so nothing gets regenerated for size or naming.
3. Ask the tool only for what needs painting. Motion, particles, tints (skin tone, hair color, element accents) and
   bars are done in Godot.
4. The order follows the milestones: style tests → ART-004 Beast → ART-005 Tamer → ART-007 battle UI → ART-008 VFX
   → ART-009 region → ART-010 remaining 7 Beasts → ART-011 cues, portraits, cards → ART-007b economy UI.

## 8. AI-specific risks
| Risk | Mitigation |
|---|---|
| Output resembles an existing creature franchise (models are trained on them) | Prompts exclude franchise names and styles; intake QA checks for resemblance; director signs off on each Beast |
| Style drift across 8 Beasts | Style reference set from ART-001; the same seed and settings recorded per asset; consistency pass |
| Ownership and protection of AI output is legally uncertain; the vendor gives no non-infringement warranty (Terms §14) | Record tool, plan, date, prompt and license per asset in `client/assets/_licenses.md`. **[VERIFY with counsel]** before treating any output as an owned final asset. Don't resell raw outputs as packs (Terms §8) |
| Plan terms change, or rights end on cancellation | Save a dated copy of the Terms when verifying (§2.3 item 6) |
