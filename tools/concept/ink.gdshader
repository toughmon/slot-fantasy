shader_type spatial;
render_mode cull_disabled, ambient_light_disabled, specular_disabled;
// 2D 일러스트용: 평면 채색 + 끊어지는 그림자 + 빗금
uniform vec3 base : source_color = vec3(0.5);
uniform vec3 ink : source_color = vec3(0.02, 0.022, 0.03);
uniform float metal = 0.0;
uniform vec3 glow : source_color = vec3(0.0);
uniform float glow_power = 0.0;
uniform vec4 crack = vec4(0.0);
uniform float crack_power = 0.0;
uniform bool vertex_paint = false;
uniform vec3 fog_low : source_color = vec3(0.2);
uniform vec3 fog_high : source_color = vec3(0.1);
uniform float fog_mix = 0.0;
uniform float no_line = 0.0;
uniform float depth_fog = 0.0;
varying vec3 op;
varying vec3 wp;
float hash(vec3 p) { p = fract(p * 0.3183099 + 0.1); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float vnoise(vec3 x) {
	vec3 i = floor(x), f = fract(x);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(hash(i), hash(i + vec3(1,0,0)), f.x), mix(hash(i + vec3(0,1,0)), hash(i + vec3(1,1,0)), f.x), f.y),
		mix(mix(hash(i + vec3(0,0,1)), hash(i + vec3(1,0,1)), f.x), mix(hash(i + vec3(0,1,1)), hash(i + vec3(1,1,1)), f.x), f.y), f.z);
}
float fbm(vec3 p) { return vnoise(p) * 0.5 + vnoise(p * 2.03 + 3.1) * 0.3 + vnoise(p * 4.1 + 7.7) * 0.2; }
varying flat float fogm;
void vertex() { op = VERTEX; wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; fogm = fog_mix; }
void fragment() {
	vec3 c = vertex_paint ? COLOR.rgb * 2.4 : base;
	float brush = fbm(vec3(wp.xy * vec2(3.0, 9.0), 1.0) + op * 2.0);
	c *= 0.82 + 0.36 * smoothstep(0.35, 0.65, brush);
	float fm = max(fogm, depth_fog * smoothstep(-1.6, -9.0, wp.z) * 0.92);
	vec3 fog = mix(fog_low, fog_high, clamp(wp.y / 6.0, 0.0, 1.0)) * (0.92 + 0.16 * smoothstep(0.4, 0.6, brush));
	ALBEDO = c * (1.0 - fm);
	EMISSION = glow * glow_power + ink * (1.0 - fm) + fog * fm;
	ROUGHNESS = mix(0.4, 1.0, no_line);
	if (crack_power > 0.0) {
		float r = 1.0 - abs(fbm(op * vec3(2.6, 1.3, 2.6) + vnoise(op * 1.7) * 1.2) * 2.0 - 1.0);
		float near = smoothstep(crack.w, crack.w * 0.15, distance(op, crack.xyz));
		EMISSION += (step(0.965, r * mix(0.97, 1.0, near)) * vec3(1.0, 0.20, 0.03) + step(0.985, r) * vec3(0.3, 0.42, 0.16)) * step(0.12, near) * crack_power;
	}
}
void light() {
	float d = dot(NORMAL, LIGHT);
	float wob = (vnoise(vec3(FRAGCOORD.xy * 0.045, 2.0)) - 0.5) * 0.16;
	if (LIGHT_COLOR.b > LIGHT_COLOR.r * 1.3 || LIGHT_COLOR.r > LIGHT_COLOR.b * 1.3) {
		// 색이 있는 조명은 윤곽을 따라 한 톤으로 끊는다.
		DIFFUSE_LIGHT += step(0.42, d * ATTENUATION + wob * 0.6) * LIGHT_COLOR / PI;
	} else {
		d = d * mix(0.25, 1.0, step(0.5, ATTENUATION)) + wob;
		float hatch = step(0.30, abs(fract((FRAGCOORD.x + FRAGCOORD.y * 0.8) / 9.0 + wob) - 0.5));
		float mid = max(step(0.34, d), step(0.18, d) * hatch);
		float hi = step(mix(0.80, 0.70, metal), d) * mix(0.45, 0.95, metal);
		DIFFUSE_LIGHT += (mid * 0.62 + hi) * LIGHT_COLOR / PI;
	}
}
