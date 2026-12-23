shader_type canvas_item;
// 땅 위를 천천히 흐르는 안개
uniform vec4 tint : source_color = vec4(0.55, 0.57, 0.64, 1.0);
uniform float density = 0.42;

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

float noise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
}

void fragment() {
	vec2 p = UV * vec2(5.0, 5.5) + vec2(TIME * 0.05, 0.0);
	float cloud = noise(p) * 0.55 + noise(p * 2.1 + vec2(TIME * 0.04, 3.0)) * 0.3 + noise(p * 4.3) * 0.15;
	float band = smoothstep(0.42, 0.70, UV.y) * smoothstep(0.92, 0.76, UV.y);
	COLOR = vec4(tint.rgb, smoothstep(0.32, 0.78, cloud) * band * density);
}
