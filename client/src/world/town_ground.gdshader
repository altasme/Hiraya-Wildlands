// Town ground (D-ENG-079): grass A/B blended by soft noise, paving where the cell lookup says "road", masked and kerbed by ART's 47-case road
// autotile atlases (E1). Runs on the GPU over the whole region rectangle: no baked image, no per-cell draw calls. Presentation only.
shader_type canvas_item;

uniform sampler2D grass_a : filter_linear, repeat_enable;
uniform sampler2D grass_b : filter_linear, repeat_enable;
uniform sampler2D paver : filter_linear, repeat_enable;
uniform sampler2D mask_atlas : filter_linear, repeat_disable;
uniform sampler2D kerb_atlas : filter_linear, repeat_disable;
uniform sampler2D cells : filter_nearest, repeat_disable;        // per cell: r = atlas column, g = atlas row, b = 1 when paved
uniform sampler2D soft_noise : filter_linear, repeat_enable;
uniform sampler2D edge_noise : filter_linear, repeat_enable;
uniform vec2 origin = vec2(0.0);                                  // region top-left, in tiles
uniform vec2 region_size = vec2(1.0);                             // in tiles
uniform float kerb_alpha = 0.45;
uniform float tex_px_per_tile = 128.0;                            // the E1 art is authored at 128 px per tile
uniform float cell_pitch = 132.0;
uniform float cell_margin = 2.0;

void fragment() {
	vec2 wt = origin + UV * region_size;                          // world position in tiles
	vec3 a = texture(grass_a, wt * tex_px_per_tile / vec2(textureSize(grass_a, 0))).rgb;
	vec3 b = texture(grass_b, (wt * tex_px_per_tile + vec2(313.0, 171.0)) / vec2(textureSize(grass_b, 0))).rgb;
	float w = smoothstep(0.38, 0.62, texture(soft_noise, wt / 28.0).r);
	vec3 col = mix(a, b, w);
	vec2 p = wt + (texture(edge_noise, wt / 5.0).rg - 0.5) * 0.2;  // organic paving edges (R-ART-072: 0.12 -> 0.2 tile, about +-13 px at 128 px per tile)
	ivec2 c = ivec2(floor(p - origin));
	ivec2 n = textureSize(cells, 0);
	if (c.x >= 0 && c.y >= 0 && c.x < n.x && c.y < n.y) {
		vec4 e = texelFetch(cells, c, 0);
		if (e.b > 0.5) {
			vec2 local = fract(p);
			vec2 px = vec2(round(e.r * 255.0), round(e.g * 255.0)) * cell_pitch + cell_margin + local * 128.0;
			vec2 uv = px / vec2(textureSize(mask_atlas, 0));
			vec2 e1 = vec2(2.0) / vec2(textureSize(mask_atlas, 0));              // R-ART-072: soften the stepped edge, a 5-tap blur of the mask inside the cell (margin 2 px)
			float m = texture(mask_atlas, uv).r * 0.4 + 0.15 * (texture(mask_atlas, uv + vec2(e1.x, 0.0)).r + texture(mask_atlas, uv - vec2(e1.x, 0.0)).r + texture(mask_atlas, uv + vec2(0.0, e1.y)).r + texture(mask_atlas, uv - vec2(0.0, e1.y)).r);
			vec3 stone = texture(paver, wt * tex_px_per_tile / vec2(textureSize(paver, 0))).rgb;
			col = mix(col, stone, m);
			vec4 k = texture(kerb_atlas, uv);
			col = mix(col, k.rgb, k.a * kerb_alpha);
		}
	}
	COLOR = vec4(col, 1.0);
}
