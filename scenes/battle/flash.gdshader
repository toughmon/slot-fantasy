shader_type canvas_item;
// 맞은 순간 온몸을 밝힌다. 어두운 그림은 밝기를 곱해도 티가 나지 않아 색을 섞되, 털과 근육의 결은 남긴다.
uniform float amount : hint_range(0.0, 1.0) = 0.0;
uniform vec3 color : source_color = vec3(1.0, 0.95, 0.86);

void fragment() {
	float light = dot(COLOR.rgb, vec3(0.30, 0.59, 0.11));
	COLOR.rgb = mix(COLOR.rgb, color * (0.30 + 2.6 * light), amount);
}
