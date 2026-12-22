# beast_ph_05 — PH_Sparkeel

> Status: **PROPOSED** (D-DES-008). Name is a placeholder until the client approves it. Card names below are
> **concepts**; real IDs, costs and numbers come from DES-006. Roster context: `documentation/design/vs1_roster.md`.
> Answers R-ART-001 for this Beast.

- **Element / rarity / habitat:** Volt / Rare / River/lake — **depends on Q-W1**; else Discovery POI only
- **Combat role:** Controller (Stun, Slow).
- **Size class:** **M** (420 px battle height at 1080p, asset spec §3)
- **Body plan & silhouette:** open arc ring · long dorsal ridge · small head. Floats in an arch whose top reaches a Tamer's waist. Must pass the 64 px solid-black test; make the three thumbnails differ clearly in overall shape and posture, not only in detail.
- **Rig part notes (for ART):** 9: head, jaw, four body segments (bone chain), tail, dorsal fin, pectoral fins. Keep to 6–14 parts (asset spec §3).
- **Inspiration:** Giant mottled eel (*Anguilla marmorata*) for the long body and a single dorsal fin running along the back. The electricity is the Volt element, not a real trait. See `data/_sources.md` A.
- **Personality & presentation cues (static battler; attack, cast, hit, faint and capture are shared effects, D-ART-015):** Restless and curious. **idle** slow undulation, sparks crawl along the back. **attack** whip-coil strike (bone-local), `impact` at the tail. **cast** coils tight, crackles, then snaps open (`release` at the head). **hit** kinks sideways, sparks scatter. **faint** uncoils and sags to the ground. **capture** arcs of light peel off the body and merge into a single beam.
- **Combat personality (director-approved, D-DES-045; presentation only):** cunning. coiled body, narrowed eyes, sparks gathering along the back
- **Element read through (color accents, materials, VFX hooks):** Cold white-blue arcs with pale gold; avoid saturated yellow. Thin crackle lines along the dorsal ridge. `fx_cast` at the mouth.
- **Must not resemble:** A yellow rodent or a lightning-bolt-tailed mascot; a glowing sphere; a cute eel with heart-shaped markings; an electric-eel photograph. Also: no name, shape language, capsule shape or UI from any existing creature-collection franchise (GDD §14.1). 'Must not resemble' means: avoid generic mascot styling and copies of existing creatures. It does not mean the Beast must look realistic. Charming, expressive faces are wanted; appeal comes from expression and posture, never from oversized eyes or baby proportions.
- **Cards and which clip each uses:**

| Card concept | Unlock | Effect | Clip |
|---|---|---|---|
| Static Bite | L1 | Volt attack | `attack` |
| Shock Coil | L5 | Stun one target | `cast` |
| Murk Charge | L12 | Slow one target | `cast` |

Basic Attack uses `attack`. **Defend** has no dedicated clip in the asset spec; PROPOSED: ENG shows a guard VFX over `idle` (ENG/ART to confirm; not a new clip). A failed capture uses `hit` + VFX (asset spec §3.2).
