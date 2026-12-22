# Playable demo: status, blockers and the shortest route (ENG, D-ENG-078, H-ENG-0100)

Owner: ENG. 2026-12-22. Reorders ENG work around the director's **Playable Demo Priority**. Evidence is from builds and tests run this session; "unverified" = not run. The current hub build (ZIP `6103d37`, journey 13/13 on the extracted package, Linux only) is the working baseline and stays so.

## 1. The eight demo steps today

| # | Demo step | State | Evidence / gap |
|--:|---|---|---|
| 1 | Enter and load into the world | **Works** | guest entry, free starter, kit message, world loads; ZIP journey |
| 2 | Explore town and surroundings | **Partly**: hub is a placeholder map, full-window view, held-key walking; no painted town | the approved town is art-gated (below) |
| 3 | Terrain, paths, bridges, entrances | **Server yes, visuals placeholder**: collision cover (99 rectangles) is live; bridge and entrance exist as placeholder art | town v2 data not landed |
| 4 | Interact with the Tamer Center and approved NPCs | **NPCs yes; Tamer Center no.** NPC challenge works (server + client); the Tamer Center has no function or screen | **BLOCKER: no DES functional spec for it (roadmap M5 "not started by design")** |
| 5 | Habitats and encounters | **Works** (forest 3-step encounter in the extracted ZIP; river and cave reachable by route, not browser-tested) | journey covers forest only |
| 6 | Battle, capture, tame | **Battle and capture work. Taming does not**: it is a PHP purchase and payments are off, so a captured Beast is "captured", cannot battle and shows a price that cannot be paid (PT-02) | **BLOCKER: director decision on a demo taming path (R-ENG-023; options A/B/C in the roadmap section 0c)** |
| 7 | Collection and party | **Collection works**; formation appears before each fight; there is no party screen and no add-to-party for a captured Beast | depends on 6; client half of "add to party" not built (server done) |
| 8 | Warden challenge and VS-1 progression | **Server and flag logic tested; not demonstrated in the browser.** A fresh starter is level 2 and the Warden fields three level-7 Beasts (Prospector three level-8): there is no leveling or party path in the build that makes this fair | **UNVERIFIED and likely a balance blocker: needs DES (progression and fairness) and a scripted playthrough that proves a player can win** |

## 2. Blockers that stop the demo (mandatory)
1. **Taming/party path (steps 6-7):** director decision. ENG recommendation: option **B**, a clearly labelled demo-build-only server switch that marks a captured Beast tamed without a purchase, with no ledger, commission or reward, off by default and off in any production flag set; plus the missing party screen and add-to-party. Nothing is built until you choose.
2. **Tamer Center (step 4):** DES must say what the demo Tamer Center does (for example heal the party and open the Collection and party screen). Minimum ENG cost once specified: an interaction at the entrance tile (46,50) and one panel.
3. **Warden reachability (step 8):** a scripted full-loop playthrough (start, capture, party, level, beat the Prospector, beat the Warden, gate opens, Hollow) must pass. If the numbers do not allow it, DES owns the fix (levels, Beast stats, rewards); ENG will not change them. I will build the playthrough as a test (server-level, no art needed) once item 1 is decided.
4. **Healing and recovery:** the Healing Potion has no use UI, and a damaged starter has no way to recover; the Tamer Center heal (item 2) would also solve this.
5. **Town:** DES has published a minimal demo package (`documentation/design/world/town_v2/DEMO_MINIMUM_CHANGES.md`: size 96x70, 153-rectangle cover, zone re-cuts, a west lane, Angler and Scout tile edits). It is **PROPOSED, not approved.** Painted art is the long pole: no building or ground asset exists and the first art phase needs separately approved credits.

## 3. Mandatory versus optional
**Mandatory for the demo:** taming path; party screen and add-to-party; Tamer Center interaction; post-battle result panel (PT-10) and a one-line objective (PT-01, DES wording); a Warden/Prospector fair-fight proof; the town map landed in data and drawn with the existing placeholder art layer (gameplay-complete first, painted later); a packaged ZIP for each increment; browser journey extended through NPC, gate and Hollow.
**Optional polish (do not start):** G3-G11 generalised systems, the validator extensions for manifests, streaming/zone packs, texture compression, spatial index, performance HUD beyond what a measured problem requires, ambient NPC rendering, painted assets, audio, Android/Windows device passes (still separate gates).

## 4. Shortest reliable route (each step ends in a runnable ZIP; hub baseline keeps passing)
| Step | Work | Needs from you or DES | ENG size |
|---|---|---|---|
| D1 | Full-loop playthrough test (capture, party, level, Prospector, Warden, gate, Hollow) to find the real progression gaps | none for the test; taming choice for the capture-to-party leg | 1 session |
| D2 | Taming path per your decision + party screen + add-to-party + post-battle panel | decision (blocker 1); DES wording | 2 sessions |
| D3 | Tamer Center entrance interaction (heal, Collection/party) | DES spec (blocker 2) | 1 session |
| D4 | Land DES's town v2 data (after your approval) and run the full suite and journey; draw it with the existing placeholder art layer; fix any test lanes | approval of DES's demo package; the Tamer-position relocation rule (KI-ENG-072) | 1-2 sessions |
| D5 | Extend the browser journey to the NPC fight, gate and Hollow; ZIP; re-verify extraction | none | 1 session |
| D6 | Swap in painted town assets as ART delivers them (this is where the earlier readiness work, overhead pass and loading, is actually needed, and only as far as the real assets require) | ART credits and assets | per phase |
Estimate to a playable demo on placeholder art: about 6-8 ENG sessions once the two decisions and DES's spec arrive; a painted town adds ART time and the loading work from D6. Estimates are not promises.

## 5. What changes in my plan
The preparation items N1-N11 and G3-G11 are **paused**; the world validator (done, in CI) stays because it protects D4. N1 (collision overlay) and a perf check come back only if D4 or D6 needs them.

## 6. Not done
No new feature built in this step; Warden, Tamer Center and taming are not demonstrated; nothing is claimed for Windows or Android.
