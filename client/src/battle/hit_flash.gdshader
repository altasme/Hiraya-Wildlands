// VFX prototype: whole-sprite flash toward a colour (hit flash). Keeps the sprite's alpha. Compatibility-renderer safe (one texture read).
shader_type canvas_item;
uniform vec4 flash_color : source_color = vec4(1.0, 1.0, 1.0, 1.0);
uniform float flash : hint_range(0.0, 1.0) = 0.0;
void fragment() {
	vec4 c = texture(TEXTURE, UV);
	c.rgb = mix(c.rgb, flash_color.rgb, flash);
	COLOR = c;
}
