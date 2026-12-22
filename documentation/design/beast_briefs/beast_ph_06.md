# beast_ph_06 — PH_Scalewall

> Status: **PROPOSED** (D-DES-008). Name is a placeholder until the client approves it. Card names below are
> **concepts**; real IDs, costs and numbers come from DES-006. Roster context: `documentation/design/vs1_roster.md`.
> Answers R-ART-001 for this Beast.

- **Element / rarity / habitat:** Mecha / Rare / Cave
- **Combat role:** Tank (very high DEF, low ATK).
- **Size class:** **M** (420 px battle height at 1080p, asset spec §3)
- **Body plan & silhouette:** domed back · small head · long heavy tail. Waist-high at the back; the plated dome is the main shape. Must pass the 64 px solid-black test; make the three thumbnails differ clearly in overall shape and posture, not only in detail.
- **Rig part notes (for ART):** 8: head, torso dome, plate cluster (front), plate cluster (back), front legs, hind legs, tail base, tail tip. Plate detail is painted, not separated. Keep to 6–14 parts (asset spec §3).
- **Reference note (R-ART-029; director D-ART-045):** the Scalewall v2 candidate is accepted as a **visual and construction reference only**. Where it differs, the inspiration line and the body plan below ("domed back", pangolin, riveted plates) are **superseded as reference** by `documentation/art/scalewall_v2_reference.md` (constructed machine, articulated joints, piston and gear detail, segmented tail). It is **not** an approved final asset, its silhouette is not approved as final (KI-ART-012), and the approved `beast_ph_06__*` files stay unchanged and in use. The personality line below is kept.
- **Inspiration:** Philippine pangolin (*Manis culionensis*): overlapping plates, strong forelimbs, long tail. The plates are riveted metal (Mecha) in this design. See `data/_sources.md` A.
- **Personality & presentation cues (static battler; attack, cast, hit, faint and capture are shared effects, D-ART-015):** Patient and gentle. **idle** slow breathing, plates click softly. **attack** tail swipe (bone-local), `impact` at the tail end. **cast** lowers the head and raises the plates like a shield wall (`release` as the plates flare). **hit** the plates ring and flash. **faint** tips slowly onto its side. **capture** plates lift off one by one and dissolve into light.
- **Combat personality (director-approved, D-DES-045; presentation only):** defensive. low braced stance, plates tightened, tail curled in
- **Element read through (color accents, materials, VFX hooks):** Brushed steel grey, bronze rivets; sparks on hit. Shield-flare VFX at `fx_hit`. Metal sheen via painting, no bright glow. **Colour (director ruling D-ART-043, R-ART-028):** orange is allowed as Scalewall's mechanical accent only; grey and steel stay dominant, brass and dark steel are allowed; orange is reserved for selected components, energy details and restrained illumination; the Mecha element colour in UI and icons is unchanged.
- **Must not resemble:** A round armadillo or ball-rolling mascot (keep the silhouette from reading as a ball or capsule); Scalewall must not resemble a generic humanoid robot or rely on a single glowing visor as its defining identity. Its mechanical identity must come from its constructed anatomy, articulated joints, mechanical plating and recognizable defensive Beast silhouette (director ruling D-ART-043, R-ART-028); a realistic pangolin photo; an armoured tank vehicle. Also: no name, shape language, capsule shape or UI from any existing creature-collection franchise (GDD §14.1). 'Must not resemble' means: avoid generic mascot styling and copies of existing creatures. It does not mean the Beast must look realistic. Charming, expressive faces are wanted; appeal comes from expression and posture, never from oversized eyes or baby proportions.
- **Cards and which clip each uses:**

| Card concept | Unlock | Effect | Clip |
|---|---|---|---|
| Plate Bash | L1 | Mecha attack | `attack` |
| Iron Guard | L5 | Guard on self or an ally | `cast` |
| Echo Plate | L12 | Defensive card with a damage-return effect; effect TBD in DES-006 | `cast` |

Basic Attack uses `attack`. **Defend** has no dedicated clip in the asset spec; PROPOSED: ENG shows a guard VFX over `idle` (ENG/ART to confirm; not a new clip). A failed capture uses `hit` + VFX (asset spec §3.2).
