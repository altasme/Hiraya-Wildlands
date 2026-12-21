# ENG-016. Press-and-hold confirmation timer (GDD §6.5, UX harvest.md): the action is only confirmed after the button has been held
# for HOLD_MS without a release. Pure logic with an injected clock, so it can be tested without a frame loop.
class_name HoldTracker
extends RefCounted

const HOLD_MS := 1500

var _start_ms := -1
var confirmed := false

func press(now_ms: int) -> void:
	if not confirmed:
		_start_ms = now_ms

func release() -> void:
	if not confirmed:
		_start_ms = -1

func is_holding() -> bool:
	return _start_ms >= 0 and not confirmed

## 0.0 .. 1.0, for the progress ring.
func progress(now_ms: int) -> float:
	if confirmed:
		return 1.0
	if _start_ms < 0:
		return 0.0
	return clampf(float(now_ms - _start_ms) / float(HOLD_MS), 0.0, 1.0)

## Call every frame. Returns true exactly once: when the hold has lasted long enough.
func update(now_ms: int) -> bool:
	if confirmed or _start_ms < 0:
		return false
	if now_ms - _start_ms >= HOLD_MS:
		confirmed = true
		return true
	return false

func reset() -> void:
	_start_ms = -1
	confirmed = false
