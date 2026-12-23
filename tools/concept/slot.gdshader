shader_type canvas_item;
// 슬롯 그림 둘레에 불씨 빛무리와 어두운 윤곽을 넣는다.
uniform bool ink = false;
void fragment() {
	vec4 c = texture(TEXTURE, UV);
	vec2 px = 1.0 / vec2(760.0, 300.0);
	float halo = 0.0, edge = 0.0;
	for (int i = 0; i < 24; i++) {
		vec2 d = vec2(cos(float(i) * 0.2618), sin(float(i) * 0.2618));
		edge = max(edge, texture(TEXTURE, UV + d * px * (ink ? 3.2 : 1.6)).a);
		for (int r = 1; r <= 6; r++) halo += texture(TEXTURE, UV + d * px * float(r) * 5.0).a * (1.0 - float(r) / 7.0);
	}
	halo = pow(clamp(halo / 62.0, 0.0, 1.0), 1.25);
	vec3 glow = mix(vec3(0.95, 0.24, 0.05), vec3(1.0, 0.66, 0.30), halo);
	float ga = halo * (ink ? 0.75 : 0.85);
	vec3 rgb = glow; float a = ga;
	float e = edge * (1.0 - c.a);
	rgb = mix(rgb, vec3(0.02, 0.018, 0.02), e * 0.92); a = max(a, e * 0.92);
	vec3 body = c.a > 0.0 ? c.rgb / max(c.a, 0.001) : vec3(0.0);
	rgb = mix(rgb, body * 1.10 + vec3(0.05, 0.02, 0.0), c.a); a = max(a, c.a);
	COLOR = vec4(rgb, a);
}
