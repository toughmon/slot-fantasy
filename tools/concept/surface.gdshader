shader_type spatial;
render_mode cull_disabled;
// 재질 하나로 금속, 천, 나무, 돌을 모두 표현한다.
uniform vec3 base : source_color = vec3(0.5);
uniform vec3 dirt : source_color = vec3(0.1);
uniform float dirt_amount = 0.5;
uniform float metal = 0.0;
uniform float rough = 0.7;
uniform float grain = 30.0;
uniform float bump = 0.15;
uniform float backlight = 0.0;
uniform float rim = 0.0;
uniform vec3 glow : source_color = vec3(0.0);
uniform float glow_power = 0.0;
uniform vec4 crack = vec4(0.0);
uniform float crack_power = 0.0;
uniform bool vertex_paint = false;
uniform vec3 stretch = vec3(1.0);
varying vec3 op;

float hash(vec3 p) { p = fract(p * 0.3183099 + 0.1); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float vnoise(vec3 x) {
	vec3 i = floor(x), f = fract(x);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(hash(i), hash(i + vec3(1,0,0)), f.x), mix(hash(i + vec3(0,1,0)), hash(i + vec3(1,1,0)), f.x), f.y),
		mix(mix(hash(i + vec3(0,0,1)), hash(i + vec3(1,0,1)), f.x), mix(hash(i + vec3(0,1,1)), hash(i + vec3(1,1,1)), f.x), f.y), f.z);
}
float fbm(vec3 p) { return vnoise(p) * 0.5 + vnoise(p * 2.03 + 3.1) * 0.3 + vnoise(p * 4.1 + 7.7) * 0.2; }

void vertex() { op = VERTEX * stretch; }

void fragment() {
	float n = fbm(op * grain);
	float m = fbm(op * grain * 0.17 + 5.0);
	vec3 n0 = normalize(NORMAL);
	float e = 0.35 / grain;
	vec3 g = vec3(fbm((op + vec3(e,0,0)) * grain), fbm((op + vec3(0,e,0)) * grain), fbm((op + vec3(0,0,e)) * grain)) - n;
	g = (VIEW_MATRIX * MODEL_MATRIX * vec4(g, 0.0)).xyz;
	NORMAL = normalize(n0 - bump * 6.0 * (g - dot(g, n0) * n0));
	float worn = smoothstep(0.62 - dirt_amount * 0.35, 0.8 - dirt_amount * 0.35, m * 0.7 + n * 0.3);
	if (vertex_paint) {
		ALBEDO = COLOR.rgb * (0.75 + 0.5 * n) * mix(1.0, 0.55, COLOR.a);
		ROUGHNESS = mix(0.82, 0.10 + 0.25 * n, COLOR.a);
		SPECULAR = 0.55;
	} else {
		ALBEDO = mix(dirt, base, mix(1.0, worn, dirt_amount)) * (0.72 + 0.56 * n);
		ROUGHNESS = clamp(rough + (n - 0.5) * 0.4 + (1.0 - worn) * 0.25 * metal, 0.06, 1.0);
		METALLIC = metal * mix(1.0, 0.55 + 0.45 * worn, dirt_amount);
		BACKLIGHT = base * backlight;
	}
	EMISSION = glow * glow_power;
	if (crack_power > 0.0) {
		float r = 1.0 - abs(fbm(op / stretch * vec3(2.6, 1.3, 2.6) + vnoise(op / stretch * 1.7) * 1.2) * 2.0 - 1.0);
		float near = smoothstep(crack.w, crack.w * 0.15, distance(op / stretch, crack.xyz));
		float line = smoothstep(0.955, 0.995, r) * near;
		EMISSION += mix(vec3(1.0, 0.16, 0.02), vec3(1.0, 0.62, 0.2), line) * line * crack_power;
	}
	RIM = rim;
	RIM_TINT = 0.6;
}
