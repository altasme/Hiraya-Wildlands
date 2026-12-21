# Rig experiments (kept, not shipped)

Sprigdeer and Mudhorn skeletal rigs (ART-004/ART-011, H-ART-0029…). Superseded by static battlers +
reusable VFX (D-ART-015). Kept as a record and for the Tamer/NPC rig pipeline, outside the game asset
folders so `validate:assets` does not treat them as shipped Beast rigs.
Build scripts in `../` (`build_beast_ph_0N.gd`, `render_*`, `slice_*`) still point at the old
`assets/beasts/` paths; update before re-running.
