# The starter-kit message (PT-05). Text is DES's ui.starter.result (documentation/design/text/prototype_strings_v1.json, PROPOSED): "Your starter Beast is ready. Starter kit: {capsule_qty}
# Essence Capsules and {potion_qty} Healing Potion." The quantities and item names come from what the server says it granted (the data), never from this file.
class_name StarterNotice
extends RefCounted

## `kit` is the server's list of what the claim granted: [{itemId, qty}]. An empty list (already granted, or no kit configured) gives "" so nothing is shown.
static func text(kit: Array) -> String:
	if kit.is_empty():
		return ""
	var parts: PackedStringArray = []
	for it in kit:
		var qty := int(it.qty)
		parts.append("%d %s%s" % [qty, DisplayNames.of(str(it.itemId)), "s" if qty != 1 else ""])
	var list := parts[0] if parts.size() == 1 else ", ".join(parts.slice(0, parts.size() - 1)) + " and " + parts[parts.size() - 1]
	return "Your starter Beast is ready. Starter kit: %s." % list
