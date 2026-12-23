shader_type canvas_item;
// 그림 가장자리를 따라 빛나는 테두리. glow_size가 0이면 원본 그대로.

uniform vec4 glow_color : source_color = vec4(0.949, 0.722, 0.294, 1.0);
uniform float glow_size = 0.0;

varying vec4 tint;

void vertex() {
	tint = COLOR;
}

void fragment() {
	vec4 image = texture(TEXTURE, UV);
	float glow = 0.0;
	if (glow_size > 0.0) {
		for (int ring = 1; ring <= 4; ring++) {
			float reach = float(ring) / 4.0;
			for (int i = 0; i < 16; i++) {
				float angle = float(i) * TAU / 16.0;
				vec2 offset = vec2(cos(angle), sin(angle)) * TEXTURE_PIXEL_SIZE * glow_size * reach;
				glow = max(glow, texture(TEXTURE, UV + offset).a * (1.15 - reach));
			}
		}
	}
	glow = clamp(glow, 0.0, 1.0) * glow_color.a;
	float alpha = image.a + glow * (1.0 - image.a);
	vec3 rgb = mix(glow_color.rgb, image.rgb, image.a);
	COLOR = vec4(rgb, alpha) * tint;
}
