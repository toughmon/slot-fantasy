shader_type canvas_item;
// 화면 가장자리를 어둡게 눌러 가운데 전투에 눈이 가게 한다.
uniform vec4 ink : source_color = vec4(0.035, 0.028, 0.035, 1.0);

void fragment() {
	vec2 p = (UV - vec2(0.5, 0.48)) * vec2(1.0, 0.95);
	float edge = smoothstep(0.34, 0.74, length(p));
	float bottom = smoothstep(0.86, 1.02, UV.y) * 0.25;
	COLOR = vec4(ink.rgb, clamp(edge * 0.72 + bottom, 0.0, 0.92));
}
