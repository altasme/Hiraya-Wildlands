extends Node2D
## Beast rig root script (ART-004, copied from the ART-003 placeholder so real rigs do not depend on _placeholder/). Presentation only, no gameplay logic or numbers.
## The clips call anim_event("impact") / anim_event("release") at the keyed frames (asset_spec §3.2).
## This script only relays them as a signal. ENG may replace it with its own root script [ENG: R-ART-002].

signal anim_event_fired(event_name: StringName)

func anim_event(event_name: StringName) -> void:
	anim_event_fired.emit(event_name)
