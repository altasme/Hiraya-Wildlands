# beast_ph_02 — PH_Mudhorn

> Status: **PROPOSED** (D-DES-008). Name is a placeholder until the client approves it. Card names below are
> **concepts**; real IDs, costs and numbers come from DES-006. Roster context: `documentation/design/vs1_roster.md`.
> Answers R-ART-001 for this Beast.

- **Element / rarity / habitat:** Terra / Common / Dense forest, Cave — **starter** (one of three, D-23)
- **Combat role and preferred row:** Tank (high HP and DEF, slow). Preferred row: **Front**
- **Size class:** **M** (420 px battle height at 1080p, asset spec §3)
- **Body plan & silhouette:** low wide block · heavy shoulder hump · short V-shaped horns. Waist height to a Tamer; broad and heavy. Must pass the 64 px solid-black test; make the three thumbnails differ clearly in overall shape and posture, not only in detail.
- **Rig part notes (for ART):** 8: head, horns, torso, shoulder hump with mud clumps, front legs, hind legs, tail, ears. Keep to 6–14 parts (asset spec §3).
- **Inspiration:** Tamaraw (*Bubalus mindorensis*), the Mindoro dwarf buffalo: stocky body, short V horns. Shown as a young, friendly animal. See `data/_sources.md` A.
- **Personality & motion (clips are exactly `idle`, `attack`, `cast`, `hit`, `faint`, `capture`):** Stubborn and calm, steady. **idle** slow breathing, one hoof stamps. **attack** head down, short charge (bone-local lunge), `impact` at the horn strike. **cast** stomps; dust ring rises (`release` on the stomp). **hit** shudders, shakes mud off. **faint** kneels, then tips onto its side and stays. **capture** body crumbles to dust, dust turns to light.
- **Element read through (color accents, materials, VFX hooks):** Clay, umber and pebble greys; mud clumps and small stones on the shoulders. Dust puffs at the feet (`fx_hit` at the shoulder). The earth read comes from texture, not glowing crystals.
- **Must not resemble:** A rock golem or armoured quadruped with crystals; a cartoon bull with a nose ring or a flaming mane; a realistic photo of a tamaraw. Also: no name, shape language, capsule shape or UI from any existing creature-collection franchise (GDD §14.1).
- **Cards and which clip each uses:**

| Card concept | Unlock | Effect | Clip |
|---|---|---|---|
| Horn Ram | L1 | Terra attack | `attack` |
| Mud Guard | L5 | Self Guard | `cast` |
| Ground Stomp | L12 | Terra attack on all enemies, low power | `cast` |

Basic Attack uses `attack`. **Defend** has no dedicated clip in the asset spec; PROPOSED: ENG shows a guard VFX over `idle` (ENG/ART to confirm; not a new clip). A failed capture uses `hit` + VFX (asset spec §3.2).
