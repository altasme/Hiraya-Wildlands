# beast_ph_03 — PH_Hoodfang

> Status: **PROPOSED** (D-DES-008). Name is a placeholder until the client approves it. Card names below are
> **concepts**; real IDs, costs and numbers come from DES-006. Roster context: `documentation/design/vs1_roster.md`.
> Answers R-ART-001 for this Beast.

- **Element / rarity / habitat:** Venom / Common / Dense forest — **starter** (one of three, D-23)
- **Combat role:** Striker, damage over time (Poison).
- **Size class:** **M** (420 px battle height at 1080p, asset spec §3)
- **Body plan & silhouette:** reared S-curve · flared hood · tapering tail coil. Reared head at a Tamer's chest height. Must pass the 64 px solid-black test; make the three thumbnails differ clearly in overall shape and posture, not only in detail.
- **Rig part notes (for ART):** 7: head, jaw, hood, neck, mid body, lower body, tail tip (a limbless chain of bone-linked segments). Keep to 6–14 parts (asset spec §3).
- **Inspiration:** Philippine cobra (*Naja philippinensis*): upright hood display and venom-spitting. See `data/_sources.md` A.
- **Personality & presentation cues (static battler; attack, cast, hit, faint and capture are shared effects, D-ART-015):** Wary and proud. **idle** slow sway, tongue flick, hood slightly relaxed. **attack** fast lunge and bite (bone-local), `impact` at the bite. **cast** hood flares wide and it spits (`release` at the mouth). **hit** recoils and the hood snaps shut. **faint** the hood drops, the body slumps in loose coils. **capture** coils unwind and the body dissolves into light.
- **Combat personality (director-approved, D-DES-045; presentation only):** aggressive. hood flared, coiled lunge posture, fangs bared with droplets
- **Element read through (color accents, materials, VFX hooks):** Sickly green and deep purple accents at the hood edge and mouth; dripping droplets. VFX spawns at `fx_cast` (mouth). Poison status uses the same palette.
- **Must not resemble:** A cute purple snake with a round belly pattern; a snake with a skull or face painted on the hood; a copy of any cartoon snake mascot; anything coded to a real culture or community. Also: no name, shape language, capsule shape or UI from any existing creature-collection franchise (GDD §14.1). 'Must not resemble' means: avoid generic mascot styling and copies of existing creatures. It does not mean the Beast must look realistic. Charming, expressive faces are wanted; appeal comes from expression and posture, never from oversized eyes or baby proportions.
- **Cards and which clip each uses:**

| Card concept | Unlock | Effect | Clip |
|---|---|---|---|
| Venom Spit | L1 | Venom attack, `row_back` | `cast` |
| Fang Strike | L5 | Venom attack, applies Poison | `attack` |
| Rile Up | L12 | Self Empower | `cast` |

Basic Attack uses `attack`. **Defend** has no dedicated clip in the asset spec; PROPOSED: ENG shows a guard VFX over `idle` (ENG/ART to confirm; not a new clip). A failed capture uses `hit` + VFX (asset spec §3.2).
