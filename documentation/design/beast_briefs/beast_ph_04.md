# beast_ph_04 — PH_Sailback

> Status: **PROPOSED** (D-DES-008). Name is a placeholder until the client approves it. Card names below are
> **concepts**; real IDs, costs and numbers come from DES-006. Roster context: `documentation/design/vs1_roster.md`.
> Answers R-ART-001 for this Beast.

- **Element / rarity / habitat:** Aqua / Common / River/lake
- **Combat role:** Striker, fast, low cost attacks.
- **Size class:** **S** (360 px battle height at 1080p, asset spec §3)
- **Body plan & silhouette:** tall dorsal sail · long tail · low crouching body. Reaches a Tamer's knee; long tail makes it wider than tall. Must pass the 64 px solid-black test; make the three thumbnails differ clearly in overall shape and posture, not only in detail.
- **Rig part notes (for ART):** 8: head, jaw, sail (fan), torso, front legs, hind legs, tail base, tail tip. Keep to 6–14 parts (asset spec §3).
- **Inspiration:** Philippine sailfin lizard (*Hydrosaurus pustulatus*): tall back sail, riverbank dweller. See `data/_sources.md` A.
- **Personality & presentation cues (static battler; attack, cast, hit, faint and capture are shared effects, D-ART-015):** Skittish and quick. **idle** head bobs, the sail ripples. **attack** sprint-and-snap bite (bone-local lunge), `impact` at the bite. **cast** raises the sail and flicks water off it (`release` at the sail). **hit** flattens and skitters back. **faint** drops flat, the sail collapses. **capture** the sail folds and the body dissolves into light.
- **Combat personality (director-approved, D-DES-045; presentation only):** agile. forward lean, sail stiffened, ready to sprint
- **Element read through (color accents, materials, VFX hooks):** Teal and deep-blue sail with a wet sheen; droplet trail. `fx_cast` at the sail crest. Water VFX shared with other Aqua Beasts.
- **Must not resemble:** A cartoon water-dragon or sea-serpent starter; a seahorse; a lizard with a flame tail turned blue; a generic frilled lizard from any mascot. Also: no name, shape language, capsule shape or UI from any existing creature-collection franchise (GDD §14.1). 'Must not resemble' means: avoid generic mascot styling and copies of existing creatures. It does not mean the Beast must look realistic. Charming, expressive faces are wanted; appeal comes from expression and posture, never from oversized eyes or baby proportions.
- **Cards and which clip each uses:**

| Card concept | Unlock | Effect | Clip |
|---|---|---|---|
| Tail Lash | L1 | Aqua attack | `attack` |
| Splash Dash | L5 | Low-cost fast Aqua attack | `attack` |
| Murk Spray | L12 | Slow on one target | `cast` |

Basic Attack uses `attack`. **Defend** has no dedicated clip in the asset spec; PROPOSED: ENG shows a guard VFX over `idle` (ENG/ART to confirm; not a new clip). A failed capture uses `hit` + VFX (asset spec §3.2).
