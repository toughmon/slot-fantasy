shader_type canvas_item;
// 색 보정, 비네트, 필름 입자. 2D는 붓 자국(쿠와하라)과 종이 결을 더한다.
uniform bool ink = false;
float h(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float n(vec2 p) { vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f); return mix(mix(h(i), h(i+vec2(1,0)), f.x), mix(h(i+vec2(0,1)), h(i+vec2(1,1)), f.x), f.y); }
vec3 paint(sampler2D t, vec2 uv, vec2 px, float r) {
	vec3 best = vec3(0.0); float total = 0.0;
	for (int k = 0; k < 8; k++) {
		vec3 m = vec3(0.0), s = vec3(0.0); float w = 0.0;
		for (int i = 0; i < 3; i++) for (int j = -1; j <= 1; j++) {
			float a = (float(k) + float(j) * 0.36) * 0.7854, d = r * (float(i) + 0.4) / 2.4;
			vec3 c = texture(t, uv + vec2(cos(a), sin(a)) * d * px).rgb;
			m += c; s += c * c; w += 1.0;
		}
		m /= w; s = abs(s / w - m * m);
		float q = 1.0 / (1.0 + pow(900.0 * (s.r + s.g + s.b), 3.0));
		best += m * q; total += q;
	}
	return best / total;
}
void fragment() {
	vec2 px = 1.0 / vec2(1920.0, 1080.0);
	vec3 c = ink ? paint(TEXTURE, UV, px, 3.6) : texture(TEXTURE, UV).rgb;
	float l = dot(c, vec3(0.3, 0.59, 0.11));
	c = mix(vec3(l), c, ink ? 1.02 : 0.94);
	c = mix(c, c * vec3(0.88, 1.00, 1.08), smoothstep(0.45, 0.0, l));
	c = mix(c, smoothstep(vec3(0.0), vec3(1.0), c), ink ? 0.22 : 0.35);
	vec2 p = (UV - 0.5) * vec2(1.0, 0.92);
	c *= mix(1.0, 0.26, smoothstep(0.36, 0.80, length(p)));
	c *= mix(1.0, 0.72, smoothstep(0.26, 0.0, UV.y));
	vec2 f = UV * vec2(1920.0, 1080.0);
	if (ink) {
		float grain = n(f * 0.5) * 0.5 + n(f * vec2(0.09, 0.9)) * 0.25 + n(f * vec2(0.9, 0.09)) * 0.25;
		c *= 0.90 + 0.20 * grain;
	} else {
		c += (h(f) - 0.5) * 0.018;
	}
	COLOR = vec4(c, 1.0);
}
