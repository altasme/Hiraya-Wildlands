# Prototype string keys (dependency D-6, D-DES-060)

Owner: DES. Date: 2026-12-22. Scope: the first playable region and the four prototype capabilities only. Status: every text is **PROPOSED** (DES wording, not approved, the director may edit any line) or **DERIVED** (copied from a data file or a CLIENT-APPROVED name). English only; **no localisation work**. **Director review (D-DES-061): the architecture is accepted as the implementation direction; the 56 PROPOSED entries are NOT finally approved and stay marked PROPOSED until final wording review, which DES submits after ENG resolves OPEN-5 and OPEN-6 and the strings are visible in the connected client.** Data file: `prototype_strings_v1.json` (67 keys). No gameplay rule, NPC visual brief, layout or data file was changed.

## 1. Why this is not under `data/`
`npm run validate:data` rejects any unregistered `.json` under `data/`. DES does not edit `data/_schema/`. ENG decides: (a) add a schema and move the file to `data/text/strings_en.json` (DES keeps editing it there), or (b) load it from this folder. Either way keys and fields below are stable.

## 2. Format (`hiraya_strings_v1`)
```json
{ "format": "hiraya_strings_v1", "locale": "en", "strings": [
  { "key": "npc.npc_ph_01.challenge", "text": "Hold on! Let me see how you battle.",
    "surface": "dialogue bubble before the battle", "trigger": "player interacts, or Scout sight trigger",
    "status": "PROPOSED", "source": "`vs1_first_session.md` §4" } ] }
```
| Field | Meaning |
|---|---|
| `key` | stable id, lowercase `[a-z0-9_]`, dot-separated; never renamed, never reused for another meaning |
| `text` | displayed English text; `{name}` marks a parameter |
| `params` | list of parameter names; the set in `text` must equal the list (checked) |
| `surface` | the screen, UI component or world interaction that shows it |
| `trigger` | what makes it appear |
| `status` | `PROPOSED` or `DERIVED` |
| `source` | where the wording comes from |
| `alias_of` | the text is empty here and the client uses the target key's text (no duplicate wording) |
| `config` | only shown when that configuration applies (for example `starter_free_grant ON`) |
| `optional` | true when the element (a signpost, a bridge label) may be omitted by ENG |
| `note` | open point for ENG or the director |
## 3. Key naming
`npc.<npc_id>.<part>` (name, role, challenge, win, lose, rematch_ok, rematch_wait, after_defeat) · `world.region.name` · `world.hub.name` · `world.habitat.<hab_id>.name` · `world.signpost.<dir>` · `world.landmark.<id>.<part>` · `world.poi.<poi_id>.<part>` · `ui.starter.*` · `ui.beast.*` · `ui.prompt.*` · `ui.reason.<server_code>` · `ui.hint.<h-number>`. Keys that name data (npc, habitat, poi) embed the data id, so a loader can look text up from data without a table.
## 4. Integration notes for ENG
1. Load the file once at start; look up by key; `{param}` replacement is plain substitution (no plural logic; quantities come from data, never from text).
2. A missing key must fail loudly in development (show `[key]` and log) and must never show an internal id to a player.
3. `alias_of` keys resolve to the target's text; the target must exist (checked).
4. Names above NPCs show **`npc.<id>.name` only** (the brief says the interaction hint is the name only); `role` is optional second line in the dialogue name box.
5. Texts with `config: starter_free_grant ON` belong to the prototype switch (D-DES-056 X-1). The commercial ₱300 pick screen texts stay in the client as they are and are untouched.
6. Hints (`ui.hint.*`) keep the approved rules: shown once, two lines, dismissible, never block input, replayable from Help (`vs1_first_session.md` §1). "Seen" storage is ENG's call (device or server).
7. Reason texts already applied by ENG (24 DES texts, R-ENG-016) are **not** repeated here; only the new reason code `starter_not_harvestable` is added.
8. Do not edit wording in code: send a change to DES (or the director) so one file stays the source.
## 5. Coverage against the director's scope
| Scope item | Keys |
|---|---|
| NPC dialogue and interaction text | `npc.*.challenge / win / lose / rematch_ok / rematch_wait / after_defeat` |
| NPC names and short descriptions | `npc.*.name` (data names), `npc.*.role` (one line, no lore) |
| Region and location names, POI text | `world.region.name`, `world.hub.name`, `world.habitat.*`, `world.poi.*` |
| Tamer Center, Cave Gate, habitat and signpost labels | `world.landmark.*`, `world.signpost.*`, `world.habitat.*` |
| Interaction and encounter prompts, feedback | `ui.prompt.interact`, `ui.hint.h2`, `ui.hint.npc_challenge_party`, `ui.reason.starter_not_harvestable` |
| First-session text for the four capabilities | starter screen (`ui.starter.*`, `ui.beast.starter_badge`), hints H1–H8, H10 |
## 6. Deliberately not included
| Item | Why |
|---|---|
| Hints H11 (card unlock) and H12 (harvest) | not one of the four capabilities |
| First-visit BC discovery bonus line | no amount or rule exists (D-DES-014, DD-1 on HOLD); inventing it would create a reward |
| Win and loss reward text for NPC battles (BC) | BC rewards are TBD and out of the prototype |
| Commercial ₱300 pick, payment and taming-purchase texts | existing and unchanged (X-1, X-3); payments stay disabled |
| Battle result, formation and reason-code texts | already applied by ENG (`vs1_first_session.md` §5) |
| Tamer creation texts, login texts | outside this scope |
| Localisation (Filipino) | not authorised |
## 7. Open points
| ID | Point | Owner |
|---|---|---|
| OPEN-5 | What the taming button and `ui.hint.h6` say while payments are disabled (X-3). The simulated-payments sentence was dropped | ENG and director |
| OPEN-6 | Whether the optional labels (footbridge, hub banner, signposts) are shown at all | ENG |
| OPEN-7 | Director edits of any `PROPOSED` line; none is a rule | director |
## 8. Acceptance (ENG)
1. Every key in the file loads; a test fails if a `{param}` is left unsubstituted or a key is missing.
2. The four NPCs show their name, challenge, win, loss and rematch texts; the Warden's repeat interaction after the win shows the win text.
3. Habitat banners, the Cave Gate open and closed texts and both POI texts appear at the events in `trigger`.
4. With the free-starter switch on, the pick screen shows no price and the not-harvestable line; with it off, nothing from `ui.starter.*` is shown.
5. No player-visible string comes from code outside this file for the covered surfaces.
## Change log
| Date | Change |
|---|---|
| 2026-12-22 | Created (D-DES-060), 67 keys, PROPOSED |
| 2026-12-22 | Architecture accepted, wording not approved (D-DES-061); no text changed |
