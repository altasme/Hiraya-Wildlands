// ART variant of town_ground.gdshader for the production world (H-ART-0202): same ground, plus a feathered alpha at the region edge and around placeholder water, a darker forest-floor
// step west of the lane, worn kerb stones at the lane end and a soft mossy variation on the paving. town_ground.gdshader (ENG, Tamer Center test scene) is unchanged.
// Original header: Town ground (D-ENG-079): grass A/B blended by soft noise, paving where the cell lookup says "road", masked and kerbed by ART's 47-case road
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
uniform sampler2D water_mask : filter_linear, repeat_disable;     // one texel per cell, r = 1 where the placeholder world has water (linear filter = soft shoreline)
uniform float feather_tiles = 2.5;                                // alpha ramps up over this many tiles from the region edge
uniform vec4 lane_tint = vec4(19.0, 11.0, 0.14, 0.0);             // x: tint starts (tiles), y: full tint (tiles), z: darkening, w unused (forest floor step west of the lane, spec item 3)
uniform vec4 lane_band = vec4(38.0, 54.0, 13.0, 17.0);            // y min, y max (tiles) of the west lane zone; x min, x max: kerb stones worn here (spec item 1)

void fragment() {
	vec2 wt = origin + UV * region_size;                          // world position in tiles
	vec3 a = texture(grass_a, wt * tex_px_per_tile / vec2(textureSize(grass_a, 0))).rgb;
	vec3 b = texture(grass_b, (wt * tex_px_per_tile + vec2(313.0, 171.0)) / vec2(textureSize(grass_b, 0))).rgb;
	float w = smoothstep(0.38, 0.62, texture(soft_noise, wt / 28.0).r);
	vec3 col = mix(a, b, w);
	float paved_here = 0.0;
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
			float worn = smoothstep(0.55, 0.78, texture(soft_noise, wt / 9.0 + vec2(0.37, 0.61)).r);   // soft mossy variation on large paved areas
			stone = mix(stone, stone * vec3(0.93, 0.98, 0.90), worn * 0.6);
			vec2 blk = floor(wt / 2.0);                                              // restrained plaza variation: two-tile paver batches differ by a few percent, plus slow warm/cool patches
			float batch = fract(sin(dot(blk, vec2(127.1, 311.7))) * 43758.5453) - 0.5;
			float patch_t = texture(soft_noise, wt / 17.0 + vec2(0.71, 0.13)).r - 0.5;
			stone *= 1.0 + batch * 0.07 + patch_t * 0.10;
			stone = mix(stone, stone * vec3(1.04, 1.0, 0.94), smoothstep(-0.05, 0.2, patch_t) * 0.5);
			col = mix(col, stone, m);
			paved_here = 1.0;
			vec4 k = texture(kerb_atlas, uv);
			float ka = k.a * kerb_alpha;
			if (wt.y > lane_band.x && wt.y < lane_band.y && wt.x > lane_band.z - 1.0 && wt.x < lane_band.w + 4.0) {
				vec2 h = floor(wt * 2.0);
				ka *= step(0.4, fract(sin(dot(h, vec2(12.9898, 78.233))) * 43758.5453));   // 1 in 3 half-tile kerb stones missing
			}
			col = mix(col, k.rgb, ka);
		}
	}
	float forest = 1.0 - smoothstep(lane_tint.y, lane_tint.x, wt.x);          // 0 at x >= tint start, 1 at x <= full tint
	if (wt.y > lane_band.x - 4.0 && wt.y < lane_band.y + 4.0) {
		col *= 1.0 - lane_tint.z * forest;
	}
	vec2 nrm = wt - origin;
	vec2 edge_d = min(nrm, region_size - nrm);                                  // tiles to the nearest region edge
	float warp = (texture(edge_noise, wt / 6.0).r - 0.5) * 1.2;
	float alpha = smoothstep(0.0, feather_tiles, min(edge_d.x, edge_d.y) + warp);
	if (paved_here > 0.5 && edge_d.y == nrm.y && nrm.y < feather_tiles + 1.0) {
		alpha = 1.0;                                                              // north edge: the cave-gate apron paving stays solid up to the gate (was fading into tan placeholder dirt)
	}
	float wm = texture(water_mask, (wt - origin) / region_size + (texture(edge_noise, wt / 3.0).rg - 0.5) * 0.02).r;
	alpha *= 1.0 - smoothstep(0.25, 0.62, wm);                                       // painted grass fades out where the placeholder water begins
	COLOR = vec4(col, alpha);
}
