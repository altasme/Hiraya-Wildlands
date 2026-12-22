# ENG reconciliation report — Calibration Round 2 (DRAFT, not committed)

Baseline: `main` `91eaa98`; Actions run 337 (server, client, handoff) success; run 333 on `d62001d` was cancelled by a newer push (concurrency), not a failure. Local: server 439 + 1 todo, GdUnit4 167, validate_data 0 errors, validate_assets 0 errors / 8 warnings.

## 1. implementation_status.md vs reality (ENG owns the file)
| # | Finding | Evidence |
|---|---|---|
| 1 | "Overworld + encounters: BUILT (server only)" and "POIs + NPC Tamers: NOT STARTED" are both wrong: server, rules and a client `WorldScene` exist and are tested; NPC/POI interaction works | `world_scene.gd`, D-ENG-043 |
| 2 | "Progression + harvest" and "Recovery + wallet" each appear twice (NOT STARTED and BUILT) | `implementation_status.md` rows |
| 3 | "Art pipeline proof (1 Beast): NOT STARTED" is obsolete; direction is static battlers + VFX (D-ART-015) | `decisions.md` |
| 4 | Closing paragraph "everything except the ENG-001 skeleton is not done" is stale | same file |
| 5 | "Battle scene… NOT done: entry from the game flow" is now done (WorldScene hosts it) | `world_scene.gd:218-231` |
| 6 | "Capture + taming: server only, no Godot screens" still true | no client call to `/starters`, `/purchases`, `/sandbox/pay` |
| 7 | Rows use mixed vocabulary (BUILT/DONE/VERIFIED/EMULATED); the new status file separates Built / Tested / Integrated / Device | `handoff/eng/status.md` draft |
| 8 | `ENGINEERING.md` §4 still describes per-Beast rigs and AnimationPlayer clips; §5 has duplicate ENG-019 and task names that differ from status/handoff usage; ENG-023 reused for the capture pack | `departments/ENGINEERING.md` |
| 9 | `handoff/engineering.md` §1 is a pre-VFX-correction snapshot; R-ENG-001/002/004/005/006 are likely answered (data and schemas exist) and need checking one by one | `handoff/engineering.md` |
Note: ENGINEERING.md is a department brief owned by the director/DES process, not an ENG-owned file in the table; changes need director approval.

## 2. Client player journey (code audit, not a device run)
Reachable today: login/register → Tamer creation → `WorldScene` (move, NPC, POI, wild encounter) → pre-battle formation/confirm → battle → "Battle over." → world.
A fresh account has no Beast and no starter flow: first encounter fails with `no_beasts` (`server/packages/world/src/service.ts:160,184`). Not verified by a run from a clean account; the e2e uses a seeded account.

| Step (GDD §2.2) | Server | Client screen / interaction | Gap |
|---|---|---|---|
| 1 Tamer creation | done | placeholder screens | real option ids/art (R-ENG-005) |
| 2 Exploration | done | placeholder map | no art, no collision/zone feedback; unmapped error text (R-ENG-016) |
| 3 Habitat encounters | done | start + confirm works | ok |
| 4 Capture | done | Use Capsule in battle | no capture result/new-Beast presentation; capsule look TBD (Q-V1) |
| 5 Taming (sandbox purchase) | done | none | starter pick, price display, purchase + status, taming confirmation |
| 6 Progression | done (EXP, levels, unlocks, equip) | none | result screen with EXP/level-up/new cards; card equip screen |
| 7 Battle | done | done (placeholder art for 6 of 8) | battle end → result flow; Beasts 03–08 art integration |
| 8 Harvest | done (no feature flag) | `HarvestScreen` exists, never opened | entry point from collection; flag |
| 9 BC/BE accounting | done | `WalletScreen` exists, never opened | wallet entry |
| Collection | `GET /beasts` | none | list, detail, party/reserve management |
| Tamer Center | done (`/recovery`) | none | screen, timers, potion/candy use |
New screens needed (DES UX flows in `documentation/design/ux/`): starter pick, taming purchase, battle result, collection + Beast detail, equip cards, harvest entry, Tamer Center, wallet entry, main menu/navigation. This is the largest remaining VS-1 scope item and needs director confirmation (decision 1 below).

## 3. Eight battlers
Dimensions: 01 369×376, 02 582×436, 03 321×436, 04 718×376, 05 509×436, 06 668×436, 07 693×496, 08 337×496. Integrated: 01 and 02 only (`BATTLER_SPECIES`, `battle_screen.gd:18`, D-ENG-034 limit). 03–08 PNGs are in the repo but not imported (no `.import`) or wired; they render as coloured boxes. Lifting the limit needs director approval; the A3.3 overlap (R-ENG-015) and Android readability should be settled first.

## 4. Static-battler schema, asset-validation and validator correction plan (not implemented)
1. `data/_schema/beast.schema.json` `art`: make `rig` optional, add optional `battler` (`<id>__battler`); keep `portrait`, `card` required. Announce *Affects: DES* (DES owns `data/beasts/*.json` and must add the field) and ART.
2. `tools/validate_assets/validate.ts` `BEAST_FILES` (line 18): required = `portrait.png`, `card.png`, and `battler.png` OR `rig.tscn`+`parts.png`; remove the 8 warnings; add a size rule for battlers (ART spec) and check the `art.battler` id resolves.
3. Add validator tests (static-only Beast passes; missing battler warns; rig-only legacy passes).
4. Decide CI: add `npm run validate:assets` (see 7).
Resolves R-ART-011. Three files + tests + handoff; DES touches `data/beasts` separately.

## 5. Tamer Center terminology (conflict, standardization not yet applied)
D-16 (CLIENT-APPROVED): keep "Trainer Center". D-ART-038 (director, 2026-12-21): rename to "Tamer Center"; identifiers stay. KI-ART-005 (open) says the client's approved name is still "Trainer Center". GDD §9/§19 still say "Trainer Center".
ENG-owned occurrences to change once the director confirms the rename is final (display text and comments only; identifiers such as `last_trainer_center`, `trainer_center`, `TrainerCenter` and migration file names stay): `server/packages/collection/src/recovery.ts:1,2,127`; `server/db/migrations/0011_recovery.sql:1`; `data/_schema/economy.schema.json:211`; `client/src/net/api_client.gd:86`; `documentation/implementation_status.md`; `documentation/known_issues.md` KI-ENG-028; `documentation/departments/ENGINEERING.md` ENG-017; decision text in `decisions.md` is historical and stays (IDs preserved). No player-facing client string contains either name yet. Needs: director confirms D-ART-038 overrides D-16, and DES updates the GDD (D-16 is CA).

## 6. Redmi 14C physical validation plan (nothing run)
Prerequisites: device (Redmi 14C, 8 GB, 1640×720), USB debugging, `adb`, the capture APK (`1577371`, SHA-256 in `BUILD_RECORD.md`), runbook `documentation/runbooks/android_capture_pack.md`.
1. Verify APK checksum, install, record device model/Android version/screen density from the device.
2. Run the hub scenes: layout + ruler (measure Back-row control and HP bar with a physical ruler, photo), formation, battle.
3. Capture: screenshots via `tools/android_capture.sh`, frame-time and memory from the VFX benchmark report; note thermal state.
4. Record results per item (pass/fail/not run) with photos in a NEW review directory; never overwrite existing evidence.
5. DES/ART review of the evidence; only then may Android approval be claimed. Acceptance numbers (1.2 cm, 48 dp, frame budget) are PROPOSED and need director confirmation before they gate anything (decision 5).

## 7. Asset-validation CI change (proposed diff, NOT applied: `.github/` change needs your approval)
In the `server` job, after "Validate /data against schemas": 
```
      - name: Validate client assets
        run: npm run validate:assets
```
Prerequisite: step 4 above, otherwise 8 warnings stay (warnings do not fail, errors do). Cost: seconds. Risk: a future ART asset with a wrong size fails CI for the whole team; that is the intent.

## 8. Fixtures
Frozen `vfx_sequence.json` preserved (hash-tested, generator refuses, `vfx_demo` cannot overwrite; D-ENG-048..050). Living fixture waits for DES scenarios (R-ENG-017). Positional assertions in the three historical tests are untouched; their review needs DES input on intended behaviour and is listed, not started.

## 9. Coordination status
- DES: R-ENG-016 (25 reason codes), R-ENG-017 (fixture scenarios), R-ENG-015 (pitch/stagger), VS-1 screen list, rename. No DES reply seen as of `91eaa98`.
- ART: R-ART-011 (validator), R-ART-012 items, R-ENG-015, battler size classes. No new ART answer to ENG seen.

## 10. Director decisions required
1. Is a playable VS-1 loop in the client (starter, taming, collection, result, harvest, Tamer Center, wallet) in scope for the next ENG phase, and in what order? (Largest item.)
2. May ENG lift the two-battler limit (D-ENG-034) and import 03–08 after R-ENG-015 is settled?
3. Approve the validator/schema correction (section 4) and the CI line (section 7).
4. Confirm "Tamer Center" supersedes "Trainer Center" (D-16 vs D-ART-038) so ENG-owned text can change.
5. Confirm the proposed device acceptance numbers and give the device-test date.
6. Approve the three-folder handoff migration and what happens to the existing handoff logs (about 2,200 lines): archive in place or split.
7. Approve ENG correcting the contradictory rows in `implementation_status.md` (section 1) as a docs-only commit.
