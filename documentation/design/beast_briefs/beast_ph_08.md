# beast_ph_08 — PH_Stinkbloom

> Status: **PROPOSED** (D-DES-008). Name is a placeholder until the client approves it. Card names below are
> **concepts**; real IDs, costs and numbers come from DES-006. Roster context: `documentation/design/vs1_roster.md`.
> Answers R-ART-001 for this Beast.

- **Element / rarity / habitat:** Flora / Rare / Dense forest
- **Combat role:** Support (healer, high HP, slow).
- **Size class:** **L** (480 px battle height at 1080p, asset spec §3)
- **Body plan & silhouette:** giant five-lobed bloom · thick stalk neck · short root legs. The bloom reaches about 1.5 Tamer heights; it stands on short root legs. Must pass the 64 px solid-black test; make the three thumbnails differ clearly in overall shape and posture, not only in detail.
- **Rig part notes (for ART):** 9: bloom front petals, bloom back petals, bloom center (mouth), stalk, leaf collar, vine arm L, vine arm R, root legs (front pair), root legs (back pair). Keep to 6–14 parts (asset spec §3).
- **Inspiration:** Rafflesia (*Rafflesia* spp.): huge spotted five-lobed flower that grows on forest vines and smells foul. The roots-as-legs body is fictional. See `data/_sources.md` A.
- **Personality & presentation cues (static battler; attack, cast, hit, faint and capture are shared effects, D-ART-015):** Lazy and sleepy, a bit smelly (visible stink lines). **idle** the bloom breathes slowly and the petals lift and settle. **attack** slow petal slap (bone-local), `impact` at the petal. **cast** the bloom opens wide and pollen drifts out (`release` as the center opens). **hit** the petals clamp inward. **faint** the bloom wilts forward and droops. **capture** petals close, then dissolve into drifting pollen and light.
- **Combat personality (director-approved, D-DES-045; presentation only):** defensive. **faceless**: personality shows through petal posture (lifted and open when relaxed, clenched and lowered when guarding), thickness of the haze and vine tension; no face is required
- **Element read through (color accents, materials, VFX hooks):** Deep red and maroon petals with cream spots, green vines and leaves; yellow-green pollen VFX at `fx_cast`. Foul-smell hint as a faint wavy green haze, not a skull or gore.
- **Must not resemble:** A grinning man-eating plant with big teeth; a smiling sunflower or a flower with a cartoon face; a flower-bulb dinosaur; a carnivorous-plant monster gag character. Also: no name, shape language, capsule shape or UI from any existing creature-collection franchise (GDD §14.1). 'Must not resemble' means: avoid generic mascot styling and copies of existing creatures. It does not mean the Beast must look realistic. Charming, expressive faces are wanted; appeal comes from expression and posture, never from oversized eyes or baby proportions.
- **Cards and which clip each uses:**

| Card concept | Unlock | Effect | Clip |
|---|---|---|---|
| Petal Slap | L1 | Flora attack | `attack` |
| Pollen Mend | L5 | Heal one ally | `cast` |
| Bloom Haze | L12 | Heal all allies (small amount) | `cast` |

Basic Attack uses `attack`. **Defend** has no dedicated clip in the asset spec; PROPOSED: ENG shows a guard VFX over `idle` (ENG/ART to confirm; not a new clip). A failed capture uses `hit` + VFX (asset spec §3.2).
