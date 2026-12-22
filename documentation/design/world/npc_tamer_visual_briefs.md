# VS-1 NPC Tamer visual briefs (answers R-ART-034 item 2 and R-ART-035 item 1)

Owner: DES (content and identity). ART owns visual execution, concept development and every rendering decision. Status: **DIRECTOR-APPROVED for concept design only (D-DES-058, 2026-12-22)**; authoritative design direction for ART's concept sketches. Not approved: production, credits, extra expressions, accessories, outfits or character layers (separate approval). Originally PROPOSED in D-DES-057. Template: `documentation/art/first_region_art_requirements_v1.md` section 3. Names are placeholders (`PH_`). Nothing here authorises credits, assets or a change to the region layout.
**What DES does not do:** no prescription of technique, line quality, shading, resolution or palette values. "Palette direction" below names a mood tied to the place, so the four read apart; ART chooses colours.
**Constraints in force (`world/vs1_art_counts.md`, D-8):** NPCs reuse the Tamer layers (2 body types, 6 skin tones, 3 hair styles, 6 hair colours, 2 outfits) plus **at most one unique accessory or outfit variant each**. Overworld Tamer about 112 px tall (ART arithmetic). One dialogue portrait, **Warden only**; the other three use the overworld sprite and a name box. Interaction hint above an NPC: the name only.
**Cultural care (DESIGN.md §4), applied to all four:** generic regional-wildlands clothing for work and weather; no garment, pattern, tattoo, headdress, weapon or emblem drawn from a real ethnic, indigenous or religious group; no sacred-site cue; no villain coding by skin tone, body or origin. No NPC is a stereotype of an occupation's nationality. Body A and B, skin and hair are assigned for variety across the four, not as signals of role.
Pronouns are not specified; the dialogue lines use none and none should be added.

## 0. At a glance
| | Trail Scout (`npc_ph_01`) | River Angler (`npc_ph_02`) | Cave Prospector (`npc_ph_03`) | Gate Warden (`npc_ph_04`) |
|---|---|---|---|---|
| Role cue | path and trail | water and patience | rock and digging | gate and authority |
| Age impression | young adult (about 18–25) | older adult (about 45–60) | older adult (about 55–70) | adult (about 35–50) |
| Build | lean, light, forward lean | broad and settled, relaxed shoulders | compact, slightly stooped, strong forearms | tallest and most upright, broad shoulders |
| Silhouette hook | small neckerchief and trailing satchel strap; narrow, mobile | wide-brimmed hat plus a long rod on a diagonal: the only wide-and-slanted shape | rounded back-pack hump plus a tool handle past the shoulder | tall vertical staff plus a long coat and shoulder mantle: the only fully vertical, symmetric shape |
| Unique accessory (the one allowed) | rolled route-map tube on the satchel | folded landing net at the belt | small hooded hand lamp at the belt | the gate staff with a plain key-shaped head (a key is a generic gate-keeper object; no emblem) |
| Palette direction | fresh forest greens, warm ochre | cool blue-teal, sand | earth brown, warm amber | slate and charcoal with one pale accent |
| Mood | open, quick, a little cocky | calm, unhurried | careful, dry | firm, composed, fair |
Distinction rule (acceptance for DES review): at overworld size, with colours removed, the four silhouettes must be told apart by the hook in the row "Silhouette hook"; with silhouettes removed, by the palette direction.

## 1. PH_Trail Scout (`npc_ph_01`), forest road
| Field | Brief (PROPOSED) |
|---|---|
| Identity and personality | A young local who walks the forest road and tests newcomers before they go deeper. Confident, direct, friendly rivalry; the first Tamer a new player meets, so approachable. Lines: "Hold on! Let me see how you battle." / "Nice work. The forest road is yours." / "Good try. Come back when you are ready." |
| Age, physical appearance | About 18–25; lean, athletic, light-footed. Body type: whichever of the two bodies reads lighter (ART assigns A or B). Skin tone: mid range, warm. Hair: the shortest or most practical of the three styles, with a loose lock allowed; colour a dark natural tone |
| Clothing, outfit | Practical walking outfit for forest weather: short sleeves or rolled sleeves, light trousers, soft boots, a neckerchief. Uses outfit layer 1 plus the unique accessory |
| Distinctive features, silhouette | Neckerchief tail and a satchel strap give a small asymmetric outline; the rolled route-map tube is the one unique accessory |
| Demeanor, expression | Bright, alert eyes; quick half-smile; weight forward as if about to move. Idle posture: shifts weight, glances up the road. Faces the road (data: faces right at (28, 51)) |
| Location, occupation, regional role | Trail guide on the west road inside the forest; sees newcomers first; optional fight, easy by design; challenges on sight inside a 5-tile cone |
| Distinct from the others | Youngest, lightest, only short hair and neckerchief; no hat, no tool, no staff |
| Portrait | None (overworld sprite and name box) |

## 2. PH_River Angler (`npc_ph_02`), footbridge
| Field | Brief (PROPOSED) |
|---|---|
| Identity and personality | A patient fisher who spends the day on the bridge over the river. Calm, wry, unhurried; judges a Tamer by temperament. Lines: "The river is calm. Let's see if you are." / "Well fought. Fish bite better when you are patient." / "Patience wins. Try again." |
| Age, physical appearance | About 45–60; broad, settled build, relaxed shoulders. Body type: whichever reads broader. Skin tone: deep, weathered by sun. Hair: the longest style, tied back or worn under the hat; colour greying or a muted natural tone |
| Clothing, outfit | Loose long-sleeved work shirt, rolled trousers, waterproof boots or bare-foot wading look at ART's choice; layered vest allowed. Uses outfit layer 2 plus the unique accessory |
| Distinctive features, silhouette | **Wide-brimmed hat** and a **long rod held on a diagonal** make the widest and most slanted shape of the four; folded landing net at the belt is the one unique accessory (the rod is a held prop of the pose, listed here so ART counts it) |
| Demeanor, expression | Half-closed, patient eyes; slight knowing smile. Idle posture: stationary, rod tip swaying gently. Stands on the bridge facing the approach |
| Location, occupation, regional role | Occupies the footbridge at (70, 45), the gateway to the east bank and Eel Pool; optional fight; interact to challenge (no sight trigger) |
| Distinct from the others | Only hat plus diagonal rod; cool palette; the only one standing in a water setting |
| Portrait | None |

## 3. PH_Cave Prospector (`npc_ph_03`), cave road
| Field | Brief (PROPOSED) |
|---|---|
| Identity and personality | A surveyor who tests the rock along the road to the gate and checks whether travellers can "take a knock". Cautious, dry humour, practical. Lines: "Careful in there. Prove your Beasts can take a knock." / "Solid team. The cave will not surprise you." / "Not yet. The rocks are hard." |
| Age, physical appearance | About 55–70; compact, slightly stooped, strong forearms and hands. Body type: whichever reads sturdier. Skin tone: light to medium, dust-tanned. Hair: medium-length style, often under the cap; colour grey or white-streaked |
| Clothing, outfit | Heavy work clothing: thick jacket or apron, sturdy gloves, a close cap (not a helmet shape of any real uniform), heavy boots. Uses outfit layer 2 or layer 1 recoloured, ART chooses, plus the unique accessory |
| Distinctive features, silhouette | A **rounded pack hump** on the back and a **tool handle** past one shoulder; the **small hooded hand lamp** at the belt is the one unique accessory (unlit in daylight, readable as "cave" at a glance) |
| Demeanor, expression | Squinting, careful look; flat mouth with a hint of humour. Idle posture: leaning on the tool, taps the rock. Faces the road toward the gate |
| Location, occupation, regional role | On the cave road at (52, 30), just south of the Warden and the gate; optional fight; interact to challenge; foreshadows the cave |
| Distinct from the others | Only pack hump, tool handle and lamp; earth palette; the only stooped posture |
| Portrait | None |

## 4. PH_Gate Warden (`npc_ph_04`), the regional challenger (major NPC)
Regional role: the one NPC the story and progression stand on. The Warden decides who may pass the Cave Gate; defeating the Warden opens it for that account (the only required Tamer fight). The Warden is the **regional authority** in presentation: calmer, taller and better kept than the other three, never cruel, always fair.
| Field | Brief (PROPOSED) |
|---|---|
| Identity and personality | The keeper of the Cave Gate, appointed for the region (generic title; no named office, order or faith). Firm, composed, fair; speaks briefly, respects effort over bravado. Lines: "I guard this gate. Show me your team." / "You have earned the way. The gate is open." / "Not today. Train and return." Defeat is never mocked; the loss line is encouragement |
| Age, physical appearance | About 35–50; tallest of the four, upright, broad-shouldered, calm bearing. Body type: whichever reads taller or stronger. Skin tone: medium-deep, even; no scars or markings that read as "villain". Hair: a neat, controlled style (tied back or short); colour dark with at most a touch of grey |
| Clothing, outfit | A **long, plain-cut coat** to the knee or below with a high collar and a **short shoulder mantle**, in slate and charcoal; clean belts and boots; one pale accent (a trim line or sash) so the figure reads at distance. No uniform, rank insignia or emblem from any real organisation, clan, order or religion. Uses an outfit layer plus the one unique variant (the coat and mantle count as that variant) |
| Distinctive features, silhouette | The **tall vertical staff with a plain key-shaped head** is the unique accessory; staff, long coat and mantle give a vertical, symmetric, taller-than-others silhouette. The key is a generic gate-keeper object; **no emblem or symbol is painted on it or on the gate** unless a later brief adds one |
| Demeanor, expression | Level gaze, neutral-to-stern but not hostile; a slight softening is allowed in the win-line portrait only if the director approves a second expression. Idle posture: stands square on guard, staff grounded; almost no movement. Faces south toward travellers approaching from the hub |
| Location, occupation, regional role | Stands in front of the Cave Gate at (47, 26), north of the Prospector. Required fight to open the gate and reach Glimmer Hollow. After the win the Warden stays at the gate and uses the existing win line on interaction; no new text, no second sprite is required |
| Distinct from the others | Tallest; only vertical staff; only long coat and mantle; slate palette; the only one with a portrait |
| Portrait (1, VS-1 count unchanged) | A bust or half-length portrait for the challenge dialogue, three-quarter or front view, neutral stern-fair expression, consistent with the overworld sprite (same coat, staff head visible, same hair). No second expression is requested; a "defeated" or "respect" variant would be extra production and needs separate approval. The portrait is the Warden's only dialogue art; the other three use their overworld sprite |
| In-game presentation | Overworld sprite at the same scale as other Tamers (the height difference comes from the character, not from scaling); the staff stays inside the sprite's bounds so it does not clip the gate art; name box "PH_Gate Warden" on interaction |
The four briefs fit the existing layer budget: each is one body, one hair style and colour, one outfit layer and one unique variant.

## 5. Presentation requirements common to all four
1. Each NPC has the **overworld sprite** in the directions the data needs (Scout faces right at its post; others face the approach). ART decides the pose and frame count within the existing counts; no animation beyond idle is required for VS-1.
2. Name only above the NPC on interaction; sight-cone feedback for the Scout is a UI mark, not character art.
3. Readability at the real play size: silhouette hooks readable at about 112 px height on the phone (the Redmi 14C A1 floor applies to Beasts, not Tamers; the Tamer minimum is ART's to propose).
4. Original designs only: no design from an existing creature-collection or character franchise.

## 6. What DES asks ART to return
(1) Which body (A or B), hair styles and outfit layers map to the descriptions; (2) one concept sketch per NPC for DES and director review before production (credit use is a separate director decision); (3) a silhouette test at the overworld size confirming the distinction rule in section 0; (4) any brief line that cannot be expressed within the layer budget (flag, do not drop).

## Change log
| Date | Change |
|---|---|
| 2026-12-22 | Created (D-DES-057), PROPOSED, nothing produced |
