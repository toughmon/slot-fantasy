shader_type spatial;
render_mode unshaded, fog_disabled, depth_test_disabled, depth_draw_never, cull_disabled, shadows_disabled;
// 깊이와 면 방향이 바뀌는 곳에 먹선을 긋는다.
uniform sampler2D screen : hint_screen_texture, repeat_disable, filter_linear;
uniform sampler2D depth_map : hint_depth_texture, repeat_disable, filter_nearest;
uniform sampler2D normal_map : hint_normal_roughness_texture, repeat_disable, filter_linear;
uniform float width = 2.0;
void vertex() { POSITION = vec4(VERTEX.xy, 1.0, 1.0); }
float h(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float n2(vec2 p) { vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f); return mix(mix(h(i), h(i+vec2(1,0)), f.x), mix(h(i+vec2(0,1)), h(i+vec2(1,1)), f.x), f.y); }
float dist(vec2 uv, mat4 inv) { vec4 v = inv * vec4(uv * 2.0 - 1.0, texture(depth_map, uv).r, 1.0); return -v.z / v.w; }
void fragment() {
	vec2 px = 1.0 / VIEWPORT_SIZE;
	vec2 uv = SCREEN_UV + (vec2(n2(FRAGCOORD.xy * 0.03), n2(FRAGCOORD.xy * 0.03 + 9.0)) - 0.5) * px * 2.5;
	float w = width * mix(0.55, 1.45, n2(FRAGCOORD.xy * 0.012 + 4.0));
	float d0 = dist(uv, INV_PROJECTION_MATRIX);
	vec4 a = texture(normal_map, uv);
	vec3 n0 = a.xyz * 2.0 - 1.0;
	float outer = 0.0, inner = 0.0;
	for (int i = 0; i < 8; i++) {
		float t = float(i) * 0.7854;
		vec2 o = vec2(cos(t), sin(t)) * px;
		outer = max(outer, abs(dist(uv + o * w, INV_PROJECTION_MATRIX) - d0));
		vec3 n1 = texture(normal_map, uv + o * w * 0.55).xyz * 2.0 - 1.0;
		inner = max(inner, 1.0 - dot(normalize(n0), normalize(n1)));
	}
	float quiet = step(0.95, a.w) + step(a.w, 0.02);
	float near = smoothstep(19.5, 16.0, d0);
	float line = smoothstep(0.10, 0.22, outer) * mix(0.10, 1.0, smoothstep(30.0, 15.5, d0));
	line = max(line, smoothstep(0.38, 0.62, inner) * near * 0.9) * (1.0 - clamp(quiet, 0.0, 1.0));
	ALBEDO = mix(texture(screen, SCREEN_UV).rgb, vec3(0.004, 0.005, 0.008), line);
}
