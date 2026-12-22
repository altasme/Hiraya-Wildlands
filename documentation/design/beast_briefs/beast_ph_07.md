# beast_ph_07 — PH_Glimmerbat

> Status: **PROPOSED** (D-DES-008). Name is a placeholder until the client approves it. Card names below are
> **concepts**; real IDs, costs and numbers come from DES-006. Roster context: `documentation/design/vs1_roster.md`.
> Answers R-ART-001 for this Beast.

- **Element / rarity / habitat:** Arcane / Epic / Cave (deep) + Discovery POI — **habitat depends on Q-W1**
- **Combat role:** Caster (high ATK and SPD, fragile, formation bypass).
- **Size class:** **L** (480 px battle height at 1080p, asset spec §3)
- **Body plan & silhouette:** wide spread wings · crystal crest · hooked thumbs. Wingspan about two Tamers across; hovers at head height. Must pass the 64 px solid-black test; make the three thumbnails differ clearly in overall shape and posture, not only in detail.
- **Rig part notes (for ART):** 10: head, ears, crystal crest, torso, upper wing L, lower wing L, upper wing R, lower wing R, feet, tail membrane. Keep to 6–14 parts (asset spec §3).
- **Inspiration:** Cave-roosting fruit bats (*Rousettus* spp.): wing membrane shape and folded-wing silhouette. The glowing crystals are Arcane, not a real trait. See `data/_sources.md` A.
- **Personality & presentation cues (static battler; attack, cast, hit, faint and capture are shared effects, D-ART-015):** Curious and aloof; hangs back. **idle** wings half-fold and unfold in a slow hover, crystal pulses. **attack** swoop dive (bone-local), `impact` at the claw. **cast** wings open fully, the crest lights up, and motes drift out (`release` at the crest). **hit** wings snap in and flutter. **faint** wings fold and it drops, the crest dims. **capture** it spreads wide and its body breaks into motes that stream away as light.
- **Combat personality (director-approved, D-DES-045; presentation only):** mysterious. held back, wings half open, crystal glint, calm focused eyes
- **Element read through (color accents, materials, VFX hooks):** Deep indigo and violet with cool cyan glints; star-like motes. No runes or readable text. VFX at `fx_cast` (crest).
- **Must not resemble:** A demon bat or vampire; a horror bat with red eyes and fangs; a cute big-eared bat mascot; a crystalline creature copied from any existing franchise; a realistic bat photo. Also: no name, shape language, capsule shape or UI from any existing creature-collection franchise (GDD §14.1). 'Must not resemble' means: avoid generic mascot styling and copies of existing creatures. It does not mean the Beast must look realistic. Charming, expressive faces are wanted; appeal comes from expression and posture, never from oversized eyes or baby proportions.
- **Cards and which clip each uses:**

| Card concept | Unlock | Effect | Clip |
|---|---|---|---|
| Star Mote | L1 | Arcane attack | `cast` |
| Veil Pierce | L5 | Arcane attack on `any` enemy, bypassing rows | `cast` |
| Rune Boon | L12 | Empower on an ally | `cast` |

Basic Attack uses `attack`. **Defend** has no dedicated clip in the asset spec; PROPOSED: ENG shows a guard VFX over `idle` (ENG/ART to confirm; not a new clip). A failed capture uses `hit` + VFX (asset spec §3.2).
