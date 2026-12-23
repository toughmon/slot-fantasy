shader_type canvas_item;
// 밝기 단계에 색을 입힌다: 0 먹, 0.5 맞은 쪽의 색, 1 밝은 심지 (tools/dark/impacts.py)
uniform vec3 ink : source_color = vec3(0.05, 0.04, 0.045);
uniform vec3 tint : source_color = vec3(0.7, 0.2, 0.15);
uniform vec3 core : source_color = vec3(1.0, 0.95, 0.86);

void fragment() {
	float step_value = texture(TEXTURE, UV).r;
	COLOR.rgb = step_value < 0.5 ? mix(ink, tint, step_value * 2.0) : mix(tint, core, step_value * 2.0 - 1.0);
}
