# beast_ph_01 — PH_Sprigdeer

> Status: **PROPOSED** (D-DES-008). Name is a placeholder until the client approves it. Card names below are
> **concepts**; real IDs, costs and numbers come from DES-006. Roster context: `documentation/design/vs1_roster.md`.
> Answers R-ART-001 for this Beast.

- **Element / rarity / habitat:** Flora / Common / Dense forest — **starter** (one of three, D-23)
- **Combat role:** Support (ally Guard, small heals).
- **Size class:** **S** (360 px battle height at 1080p, asset spec §3)
- **Body plan & silhouette:** arched back · long thin legs · leaf-fan crest and tail. Reaches a Tamer's knee when standing; the smallest Beast in VS-1. Must pass the 64 px solid-black test; make the three thumbnails differ clearly in overall shape and posture, not only in detail.
- **Rig part notes (for ART):** 7: head (tusk and muzzle detail painted in), ears, crest (twig-and-leaf), torso, front legs, hind legs, tail fan. Keep to 6–14 parts (asset spec §3).
- **Inspiration:** Balabac mouse-deer (*Tragulus nigricans*): delicate frame, arched back, tiny tusks. See `data/_sources.md` A.
- **Personality & presentation cues (static battler; attack, cast, hit, faint and capture are shared effects, D-ART-015):** Shy and curious; the first Beast many players meet. **idle** sniffs, ear flicks, shifts weight (2–3 s loop). **attack** quick hop with a head-butt (bone-local lunge, `impact` at contact). **cast** lifts the head, the crest sways and leaves spiral out of it (`release` at the crest). **hit** flinches, ears flat. **faint** folds its legs and lies down, leaves drooping. **capture** leaves unspin and the body dissolves into light.
- **Combat personality (director-approved, D-DES-045; presentation only):** agile. alert ears forward, light balanced stance, leaf crest lifted
- **Element read through (color accents, materials, VFX hooks):** Fresh greens and warm wood tones on the crest and tail only; the body stays neutral warm brown so the element reads as an accent. Leaf-swirl VFX spawns at `fx_cast` (crest). Hit VFX: small green leaf burst.
- **Must not resemble:** A round bulb or flower on the back of a four-legged reptile; a big-eyed cartoon fawn with a flower; any realistic deer or a copy of a real animal photograph; a mascot with a heart or leaf-shaped tail tip. Also: no name, shape language, capsule shape or UI from any existing creature-collection franchise (GDD §14.1). 'Must not resemble' means: avoid generic mascot styling and copies of existing creatures. It does not mean the Beast must look realistic. Charming, expressive faces are wanted; appeal comes from expression and posture, never from oversized eyes or baby proportions.
- **Cards and which clip each uses:**

| Card concept | Unlock | Effect | Clip |
|---|---|---|---|
| Leaf Dart | L1 | Flora attack, low cost, ranged | `cast` |
| Sprout Guard | L5 | Ally Guard | `cast` |
| Soft Bloom | L12 | Small heal on an ally | `cast` |

Basic Attack uses `attack`. **Defend** has no dedicated clip in the asset spec; PROPOSED: ENG shows a guard VFX over `idle` (ENG/ART to confirm; not a new clip). A failed capture uses `hit` + VFX (asset spec §3.2).
