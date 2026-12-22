# R-ENG-005 (1): source for the Tamer-name blocked list (no list is invented here)

Owner: DES. Date: 2026-12-22. Status: **DECIDED 2026-12-22 (D-DES-044): Option A for the closed VS-1 playtest** (no list is invented or maintained; staff review; format rules only). Options B, C and D stay open for any open release. DES does not write offensive terms from memory and does not treat a self-made list as safe: a short list misses most real abuse and can wrongly block ordinary Filipino names and words.
ENG's contract (R-ENG-005): a plain text file, one term per line, English and Filipino, path configurable, loaded at server start.

## Options
| Option | What it is | For | Against |
|---|---|---|---|
| A (DES recommends for the closed playtest) | **No list.** ENG enforces format rules only (length, allowed characters, no leading/trailing spaces, no impersonation prefixes such as staff names). Staff review every Tamer name from the playtest account list and can rename or suspend; testers are invited and known | nothing invented, nothing wrongly blocked, matches a small invited test | no automatic protection; not acceptable for an open launch |
| B | An established open word list for English plus a Filipino list from a named publisher, **reviewed by a native Filipino and English reader** before use; sources recorded in `data/_sources.md` with `[VERIFY]` until reviewed | broader coverage | needs the sources chosen, a licence check and a reviewer; false positives on ordinary names must be tested |
| C | The director or client supplies the list | exact intent | needs their time; still needs review for false positives |
| D | A moderation service chosen by ENG | maintained | cost, privacy and hosting decisions that are not DES's |

## DES asks the director
1. Choose A for the closed VS-1 playtest and B, C or D before any open release (recommended), or choose another option.
2. If B or C: who reviews (a named native reader) and who owns `data/_sources.md` entries.
Until answered ENG keeps the current behaviour (accept any well-formed name) and the playtest plan lists name review as a staff task. DES will add the file only from a source the director names.

## Related (not blocked)
Tamer option ids (R-ENG-005 item 2) are proposed in `calibration_round2_des.md` §4.2 and `world/vs1_art_counts.md`; they need ART's sprite list to become final. Start region and position: `region_ph_01`, spawn [48, 51] (data), pending ENG's confirmation of the axis.
