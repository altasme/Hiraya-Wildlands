# Formation screen and pre-battle confirmation: review pack (ENG-020)

Screenshots rendered by Godot 4.8 (software GL, desktop 1920x1080, **container only, not a device result**) with `client/scenes/formation_demo.tscn` and fixed EXAMPLE data (placeholder names, not game values):
`HIRAYA_SHOT_DIR=<dir> xvfb-run -a godot --path client --rendering-driver opengl3 --resolution 1920x1080 res://scenes/formation_demo.tscn`

| File | State |
|---|---|
| formation_edit.png | out-of-battle formation screen with a fainted Beast listed (dimmed, not placeable), Save |
| formation_confirm_wild.png | pre-battle confirmation, wild: "Your formation", approved copy, Fight / Edit formation / Not now, "The Beast will still be here." |
| formation_confirm_wild_edit.png | same, Edit formation pressed, Front Beast selected (this battle only) |
| formation_confirm_adjusted.png | U6: the server replaced an unavailable Beast; changed position highlighted, neutral line |
| formation_confirm_npc.png | NPC: name and the Beasts on stage at round 1; no wild line |
| formation_confirm_unknown.png | U2: an unknown entry is a silhouette with "?" |

Not shown / not verified: phone layout (Redmi 14C), touch, fonts on Web/Android, final art for Beasts (placeholders), localisation. The unknown-silhouette look is a placeholder (class I).
