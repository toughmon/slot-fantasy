extends RefCounted
## 3D 컨셉 장면: 모델 배치, 재질, 조명, 안개.

const MATERIALS := {
	"steel": {"base": Color("9aa3ad"), "dirt": Color("4a4744"), "dirt_amount": 0.45, "metal": 1.0, "rough": 0.33, "grain": 48.0, "bump": 0.07},
	"blade": {"base": Color("c9d2da"), "dirt": Color("4b4a4a"), "dirt_amount": 0.25, "metal": 1.0, "rough": 0.20, "grain": 60.0, "bump": 0.05},
	"mail": {"base": Color("4a4e55"), "dirt": Color("0e0e10"), "dirt_amount": 0.7, "metal": 0.8, "rough": 0.55, "grain": 120.0, "bump": 0.5},
	"void": {"base": Color("020203"), "rough": 1.0},
	"gold": {"base": Color("c69a4c"), "dirt": Color("3a2410"), "dirt_amount": 0.45, "metal": 1.0, "rough": 0.32, "grain": 50.0, "bump": 0.10},
	"leather": {"base": Color("4a3323"), "dirt": Color("150e0a"), "dirt_amount": 0.6, "rough": 0.62, "grain": 60.0, "bump": 0.22},
	"red": {"base": Color("670e12"), "dirt": Color("220709"), "dirt_amount": 0.55, "rough": 0.82, "grain": 46.0, "bump": 0.16, "backlight": 0.28},
	"cloth": {"base": Color("22262b"), "dirt": Color("0b0c0e"), "rough": 0.9, "grain": 70.0, "bump": 0.25},
	"blue": {"base": Color("24465c"), "dirt": Color("0a141c"), "dirt_amount": 0.55, "rough": 0.85, "grain": 50.0, "bump": 0.18, "backlight": 0.4},
	"violet": {"base": Color("33254d"), "dirt": Color("0d0915"), "dirt_amount": 0.5, "rough": 0.8, "grain": 50.0, "bump": 0.16, "backlight": 0.35},
	"dviolet": {"base": Color("221a33"), "dirt": Color("08060d"), "dirt_amount": 0.5, "rough": 0.75, "grain": 55.0, "bump": 0.2, "backlight": 0.2},
	"skin": {"base": Color("c99c80"), "dirt": Color("6d4635"), "dirt_amount": 0.25, "rough": 0.55, "grain": 40.0, "bump": 0.03, "backlight": 0.25},
	"blond": {"base": Color("a98a55"), "dirt": Color("4a3518"), "dirt_amount": 0.4, "rough": 0.5, "grain": 30.0, "backlight": 0.5, "rim": 0.4},
	"silver": {"base": Color("8d909c"), "dirt": Color("44464f"), "dirt_amount": 0.4, "rough": 0.55, "grain": 30.0, "backlight": 0.25, "rim": 0.2},
	"wood": {"base": Color("54402d"), "dirt": Color("1a120c"), "dirt_amount": 0.5, "rough": 0.6, "grain": 45.0, "bump": 0.2},
	"string": {"base": Color("b8c4cc"), "glow": Color("9fd8ff"), "glow_power": 0.5},
	"arrow": {"base": Color("bfe8ff"), "glow": Color("6fc8ff"), "glow_power": 9.0},
	"crystal": {"base": Color("9d6bff"), "glow": Color("8f55ff"), "glow_power": 7.0, "rough": 0.1},
	"gem": {"base": Color("a01010"), "glow": Color("ff2a12"), "glow_power": 1.6, "rough": 0.08},
	"bark": {"base": Color("4b4640"), "dirt": Color("15140f"), "dirt_amount": 0.6, "rough": 0.86, "grain": 9.0, "bump": 0.30, "stretch": Vector3(1, 0.22, 1)},
	"skull": {"base": Color("a3967a"), "dirt": Color("2c2418"), "dirt_amount": 0.6, "rough": 0.6, "grain": 11.0, "bump": 0.12},
	"antler": {"base": Color("6e6250"), "dirt": Color("1f1a13"), "dirt_amount": 0.6, "rough": 0.7, "grain": 14.0, "bump": 0.25},
	"moss": {"base": Color("3f4d2a"), "dirt": Color("141a0d"), "rough": 0.95, "grain": 12.0, "backlight": 0.5},
	"ember": {"base": Color("200400"), "glow": Color("ff5a14"), "glow_power": 9.0, "grain": 14.0},
	"fur": {"base": Color("3b3d44"), "dirt": Color("0d0e11"), "dirt_amount": 0.6, "rough": 0.7, "grain": 26.0, "bump": 0.2, "backlight": 0.25, "rim": 0.3},
	"beast": {"base": Color("ffb020"), "glow": Color("ff8a10"), "glow_power": 10.0},
	"bone": {"base": Color("cfc3a4"), "dirt": Color("5a4a30"), "rough": 0.4},
	"stone": {"base": Color("6d7278"), "dirt": Color("22261f"), "dirt_amount": 0.7, "rough": 0.9, "grain": 5.0, "bump": 0.35},
	"ground": {"vertex_paint": true, "grain": 26.0, "bump": 0.22},
	"grass": {"base": Color("33422a"), "dirt": Color("10160d"), "dirt_amount": 0.6, "rough": 0.8, "grain": 3.0, "bump": 0.0, "backlight": 0.8},
}

## 2D에서는 색을 더 또렷하게 쓴다.
const INK := {
	"steel": {"base": Color("6f7a83"), "metal": 0.6}, "blade": {"base": Color("c2c8c4"), "metal": 0.7}, "mail": {"base": Color("3a3f45")}, "gold": {"base": Color("c08f3e")},
	"leather": {"base": Color("5a3d28")}, "red": {"base": Color("9c1a1c")}, "cloth": {"base": Color("2a2f34")}, "blue": {"base": Color("2f6078")},
	"violet": {"base": Color("4b3570")}, "dviolet": {"base": Color("33254f")}, "skin": {"base": Color("c79a7c")}, "blond": {"base": Color("b8924f")},
	"silver": {"base": Color("aeb2ba")}, "wood": {"base": Color("6a4d33")}, "bark": {"base": Color("565048")}, "moss": {"base": Color("4c5a30"), "no_line": 1.0}, "skull": {"base": Color("b9aa88")}, "antler": {"base": Color("7d6f59")},
	"fur": {"base": Color("444852")}, "stone": {"base": Color("6c7476")}, "grass": {"base": Color("34452f"), "no_line": 1.0, "depth_fog": 1.0}, "ground": {"depth_fog": 1.0}, "crystal": {"glow_power": 1.6},
	"arrow": {"glow_power": 1.6}, "ember": {"glow_power": 1.7}, "beast": {"glow_power": 1.6}, "string": {"glow_power": 0.4, "no_line": 1.0}, "gem": {"glow_power": 0.8},
}

var folder: String
var ink: bool = false
var zoom: float = 1.0
var root: Node3D
var camera: Camera3D
var _shader: Shader
var _dir: String
var _cache: Dictionary = {}


func _init(tool_dir: String, model_dir: String, ink_style := false) -> void:
	folder = model_dir
	ink = ink_style
	_dir = tool_dir
	_shader = Shader.new()
	_shader.code = FileAccess.get_file_as_string(tool_dir + ("/ink.gdshader" if ink else "/surface.gdshader"))
	root = Node3D.new()


## layer: 2D에서 뒤로 갈수록 안개색에 묻히는 정도(0~1)
func material(kind: String, layer := 0.0) -> ShaderMaterial:
	var id: String = "%s:%.2f" % [kind, layer]
	if not _cache.has(id):
		var m := ShaderMaterial.new()
		m.shader = _shader
		var values: Dictionary = MATERIALS.get(kind, {}).duplicate()
		if ink:
			values.merge(INK.get(kind, {}), true)
			m.set_shader_parameter("fog_mix", layer)
			m.set_shader_parameter("fog_low", Color("6f9190"))
			m.set_shader_parameter("fog_high", Color("1e3b43"))
		for key: String in values:
			m.set_shader_parameter(key, values[key])
		_cache[id] = m
	return _cache[id]


func model(id: String, parent: Node3D, at := Vector3.ZERO, yaw := 0.0, size := 1.0, layer := 0.0, far := false) -> Node3D:
	var node: Node3D
	if ink and far:
		# 원근 대신 크기와 위치를 줄여 겹겹이 세운다.
		var f: float = 13.4 / (13.4 - at.z)
		at = Vector3(at.x * f, at.y, at.z * 0.35 - 1.2)
		size *= f
	if _cache.has("model:" + id):
		node = _cache["model:" + id].duplicate()
	else:
		var doc := GLTFDocument.new()
		var state := GLTFState.new()
		assert(doc.append_from_file("%s/%s.glb" % [folder, id], state) == OK)
		node = doc.generate_scene(state)
		_cache["model:" + id] = node.duplicate()
	for mesh: MeshInstance3D in node.find_children("*", "MeshInstance3D", true, false):
		mesh.material_override = material(mesh.name.split("__")[0], layer)
	parent.add_child(node)
	node.position = at
	node.rotation_degrees.y = yaw
	node.scale = Vector3.ONE * size
	return node


func shader_material(code: String, params := {}) -> ShaderMaterial:
	var s := Shader.new()
	s.code = code
	var m := ShaderMaterial.new()
	m.shader = s
	for key: String in params:
		m.set_shader_parameter(key, params[key])
	return m


func quad(size: Vector2, at: Vector3, mat: Material) -> MeshInstance3D:
	var mesh := QuadMesh.new()
	mesh.size = size
	var node := MeshInstance3D.new()
	node.mesh = mesh
	node.material_override = mat
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.position = at
	root.add_child(node)
	return node


func omni(at: Vector3, color: Color, energy: float, reach: float, fog := 1.0, shadow := true) -> OmniLight3D:
	var l := OmniLight3D.new()
	l.position = at
	l.light_color = color
	l.light_energy = energy
	l.omni_range = reach
	l.omni_attenuation = 1.4
	l.light_volumetric_fog_energy = fog
	l.shadow_enabled = shadow
	l.light_size = 0.06
	root.add_child(l)
	return l


func spot(at: Vector3, target: Vector3, color: Color, energy: float, reach: float, angle: float, fog := 0.0, shadow := true) -> SpotLight3D:
	var l := SpotLight3D.new()
	root.add_child(l)
	l.look_at_from_position(at, target)
	l.light_color = color
	l.light_energy = energy
	l.spot_range = reach
	l.spot_angle = angle
	l.spot_attenuation = 0.7
	l.light_volumetric_fog_energy = fog
	l.shadow_enabled = shadow
	return l


func environment() -> Environment:
	var e := Environment.new()
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color("0b1a22")
	var sky := Sky.new()
	sky.sky_material = shader_material("""
shader_type sky;
void sky() {
	vec3 d = EYEDIR;
	vec3 c = mix(vec3(0.010, 0.016, 0.022), vec3(0.10, 0.17, 0.22), smoothstep(-0.1, 0.7, d.y));
	c += vec3(0.75, 0.95, 1.15) * 1.6 * smoothstep(0.80, 0.98, dot(d, normalize(vec3(-0.35, 0.55, -0.8))));
	c += vec3(0.55, 0.75, 0.95) * 1.1 * smoothstep(0.86, 0.98, dot(d, normalize(vec3(-0.7, 0.75, 0.5))));
	c += vec3(1.3, 0.42, 0.12) * 1.2 * smoothstep(0.80, 0.99, dot(d, normalize(vec3(0.95, 0.12, 0.25))));
	COLOR = c;
}""")
	e.sky = sky
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color("4a6b80")
	e.ambient_light_energy = 0.30
	e.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	e.tonemap_mode = Environment.TONE_MAPPER_ACES
	e.tonemap_exposure = 1.0
	e.tonemap_white = 6.0
	e.ssao_enabled = true
	e.ssao_radius = 0.6
	e.ssao_intensity = 3.0
	e.ssil_enabled = true
	e.ssr_enabled = true
	e.ssr_max_steps = 96
	e.glow_enabled = true
	e.glow_intensity = 0.55
	e.glow_bloom = 0.04
	e.glow_hdr_threshold = 1.0
	e.glow_blend_mode = Environment.GLOW_BLEND_MODE_SCREEN
	for i in 7:
		e.set_glow_level(i, [0.0, 0.6, 0.8, 0.8, 0.6, 0.4, 0.2][i])
	e.fog_enabled = true
	e.fog_light_color = Color("3d6672")
	e.fog_light_energy = 0.30
	e.fog_density = 0.011
	e.fog_sky_affect = 0.0
	e.volumetric_fog_enabled = true
	e.volumetric_fog_density = 0.0065
	e.volumetric_fog_albedo = Color("a9c6cf")
	e.volumetric_fog_anisotropy = 0.55
	e.volumetric_fog_length = 48.0
	e.volumetric_fog_detail_spread = 1.6
	e.volumetric_fog_ambient_inject = 0.02
	return e


const MIST := """
shader_type spatial;
render_mode unshaded, cull_disabled, fog_disabled, depth_draw_never, shadows_disabled;
uniform vec3 tint : source_color; uniform float density = 0.5; uniform float seed = 0.0; uniform vec2 stretch = vec2(6.0, 2.0);
float h(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float n(vec2 p) { vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f); return mix(mix(h(i), h(i+vec2(1,0)), f.x), mix(h(i+vec2(0,1)), h(i+vec2(1,1)), f.x), f.y); }
void fragment() {
	vec2 p = UV * stretch + seed; float a = 0.0, w = 0.5;
	p += n(p * 0.8) * 0.8;
	for (int i = 0; i < 5; i++) { a += n(p) * w; p = p * 2.02 + 3.0; w *= 0.5; }
	float edge = smoothstep(0.0, 0.25, UV.x) * smoothstep(1.0, 0.75, UV.x) * smoothstep(0.0, 0.55, UV.y) * smoothstep(1.0, 0.8, UV.y);
	ALBEDO = tint; ALPHA = clamp(smoothstep(0.25, 0.85, a) * edge * density, 0.0, 1.0);
}"""


func mist(at: Vector3, size: Vector2, tint: Color, density: float, seed: float) -> void:
	quad(size, at, shader_material(MIST, {"tint": tint, "density": density, "seed": seed}))


## 불티: 크기와 밝기가 제각각인 작은 점
func sparks(count: int, area: AABB, color: Color, power: float, size: Vector2, seed: int) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = seed
	var mesh := QuadMesh.new()
	mesh.size = Vector2.ONE
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.mesh = mesh
	mm.instance_count = count
	for i in count:
		var s: float = lerpf(size.x, size.y, pow(rng.randf(), 5.0))
		var p := area.position + area.size * Vector3(rng.randf(), pow(rng.randf(), 1.4), rng.randf())
		var basis := Basis(Vector3.BACK, rng.randf_range(-0.9, 0.9)).scaled(Vector3(s, s * rng.randf_range(1.0, 3.4), s))
		mm.set_instance_transform(i, Transform3D(basis, p))
		mm.set_instance_color(i, Color(1, 1, 1, rng.randf_range(0.25, 1.0)))
	var node := MultiMeshInstance3D.new()
	node.multimesh = mm
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.material_override = shader_material("""
shader_type spatial; render_mode unshaded, blend_add, cull_disabled, fog_disabled, shadows_disabled;
uniform vec3 tint : source_color; uniform float power = 4.0;
void fragment() { float r = length(UV - 0.5) * 2.0; float a = smoothstep(1.0, 0.0, r); ALBEDO = mix(tint, vec3(1.0, 0.9, 0.7), a * a * 0.6) * power * COLOR.a; ALPHA = a * a; }""", {"tint": color, "power": power})
	root.add_child(node)


## 칼이 지나간 불꽃 궤적
func slash(center: Vector3, from_deg: float, to_deg: float, inner: float, outer: float, tilt: Vector3) -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
	for i in 97:
		var u: float = i / 96.0
		var a: float = deg_to_rad(lerpf(from_deg, to_deg, u))
		for v: float in [0.0, 1.0]:
			var r: float = lerpf(lerpf(outer * 0.93, inner, pow(u, 0.7)), outer, v)
			st.set_uv(Vector2(u, v))
			st.add_vertex(Vector3(cos(a) * r, sin(a) * r, 0))
	var node := MeshInstance3D.new()
	node.mesh = st.commit()
	node.position = center
	node.rotation_degrees = tilt
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.material_override = shader_material("""
shader_type spatial; render_mode unshaded, blend_add, cull_disabled, fog_disabled, shadows_disabled;
float h(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float n(vec2 p) { vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f); return mix(mix(h(i), h(i+vec2(1,0)), f.x), mix(h(i+vec2(0,1)), h(i+vec2(1,1)), f.x), f.y); }
void fragment() {
	float u = UV.x, v = UV.y;
	float s = n(vec2(u * 5.0, v * 26.0)) * 0.6 + n(vec2(u * 12.0, v * 60.0)) * 0.4;
	float body = pow(u, 1.7) * smoothstep(0.0, 0.5, v + s * 0.45 - 0.25 * (1.0 - u));
	float edge = smoothstep(0.80, 0.985, v) * smoothstep(1.0, 0.985, v) * pow(u, 0.8);
	float a = body * smoothstep(0.34, 0.90, s + 0.30 * u) * 0.60 + edge * 1.2;
	a *= smoothstep(1.0, 0.985, u);
	ALBEDO = mix(vec3(1.0, 0.13, 0.02), vec3(1.0, 0.62, 0.26), clamp(edge + a * a * 0.4, 0.0, 1.0)) * 1.9; ALPHA = clamp(a, 0.0, 1.0);
}""")
	root.add_child(node)


func build() -> void:
	var we := WorldEnvironment.new()
	we.environment = environment()
	root.add_child(we)
	camera = Camera3D.new()
	camera.fov = 25.6
	camera.near = 0.3
	camera.far = 150.0
	root.add_child(camera)
	camera.position = Vector3(0.1, 2.0, 13.4)
	camera.look_at_from_position(camera.position, Vector3(0.1, 2.12, 0))
	var attr := CameraAttributesPractical.new()
	attr.dof_blur_far_enabled = true
	attr.dof_blur_far_distance = 24.0
	attr.dof_blur_far_transition = 22.0
	attr.dof_blur_near_enabled = true
	attr.dof_blur_near_distance = 9.2
	attr.dof_blur_near_transition = 2.6
	attr.dof_blur_amount = 0.07
	camera.attributes = attr

	model("knight", root, Vector3(-1.05, 0.02, 0.25), -14)
	model("archer", root, Vector3(-2.95, 0.02, -0.35), -6)
	model("mage", root, Vector3(-4.42, 0.02, 0.15), -16)
	model("wolf", root, Vector3(1.72, 0.12, 0.75), 10, 1.08)
	model("treant", root, Vector3(4.15, -0.05, -1.3), 4, 0.79 if ink else 0.86)
	model("ground", root)
	model("ruin", root, Vector3(-2.9, -0.3, -9.5), 10, 0.80, 0.62, true)
	model("cathedral", root, Vector3(3.4, -0.5, -44), 0, 0.50, 0.88, true)
	var trees := [["tree1", -7.6, -3.6, 20, 1.0], ["tree2", 6.9, -4.6, 130, 1.1], ["tree3", -9.8, -8.5, 60, 1.2], ["tree4", 3.6, -8.0, 200, 1.0], ["tree1", 9.8, -9.5, 250, 1.3], ["tree2", -13.5, -15, 10, 1.2], ["tree3", 6.6, -15, 310, 1.1], ["tree4", 12.5, -17, 80, 1.2], ["tree1", -9.5, -21, 140, 1.2], ["tree2", 9.6, -24, 35, 1.3], ["tree3", -17, -26, 200, 1.4], ["tree4", 16.5, -28, 0, 1.4], ["tree1", 5.2, -31, 75, 1.2], ["tree4", -12, -33, 300, 1.3]]
	for t: Array in trees:
		model(t[0], root, Vector3(t[1], -0.1, t[2]), t[3], t[4], clampf(remap(-t[2], 3.0, 32.0, 0.30, 0.86), 0.0, 1.0), true)
	var boss_bark := material("bark").duplicate() as ShaderMaterial
	boss_bark.set_shader_parameter("base", Color("3f3833"))
	boss_bark.set_shader_parameter("crack", Vector4(-0.7, 3.2, 0.5, 2.4))
	boss_bark.set_shader_parameter("crack_power", 1.0 if ink else 3.2)
	for mesh: MeshInstance3D in root.find_children("bark__*", "MeshInstance3D", true, false):
		if mesh.name in ["bark__body", "bark__horns"]:
			mesh.material_override = boss_bark

	# 달빛은 뒤에서, 약한 보조광은 앞에서
	var moon := DirectionalLight3D.new()
	root.add_child(moon)
	moon.look_at_from_position(Vector3(-5, 9, -12), Vector3.ZERO)
	moon.light_color = Color("a8d0ea")
	moon.light_energy = 2.6
	moon.light_volumetric_fog_energy = 1.5
	moon.shadow_enabled = true
	moon.light_angular_distance = 0.6
	moon.directional_shadow_max_distance = 60.0
	spot(Vector3(-7, 6.5, 9), Vector3(-2.5, 1.2, 0), Color("cfe0ea"), 15.0, 24, 30)
	spot(Vector3(1.5, 5.0, 11), Vector3(3.2, 2.6, 0), Color("a9c4d4"), 9.0, 22, 26)
	omni(Vector3(2.35, 2.75, 0.75), Color("ff6a22"), 2.0, 6.0, 0.8)
	omni(Vector3(3.05, 3.10, 0.15), Color("ff6a22"), 0.7, 2.0, 0.5, false)
	omni(Vector3(0.05, 1.75, 1.05), Color("ff7a30"), 2.6, 4.2, 0.6)
	omni(Vector3(-3.78, 2.18, 0.45), Color("9a62ff"), 2.4, 2.5, 1.3)
	omni(Vector3(-2.02, 1.50, 0.02), Color("6cc4ff"), 1.1, 1.7, 0.8, false)
	omni(Vector3(-2.6, 2.2, -12.0), Color("ff9a4a"), 3.0, 9.0, 1.4)

	var sky: MeshInstance3D = quad(Vector2(150, 80), Vector3(0, 18, -72), shader_material("""
shader_type spatial; render_mode unshaded, fog_disabled, shadows_disabled;
uniform vec2 moon; uniform bool flat_paint = false;
float h(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float n(vec2 p) { vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f); return mix(mix(h(i), h(i+vec2(1,0)), f.x), mix(h(i+vec2(0,1)), h(i+vec2(1,1)), f.x), f.y); }
void fragment() {
	vec2 p = (UV - moon) * vec2(150.0, 80.0);
	float r = length(p); float c = 0.0, w = 0.5; vec2 q = p * vec2(0.045, 0.11) + 4.0;
	for (int i = 0; i < 6; i++) { c += n(q + c * 0.7) * w; q = q * 2.03 + 1.7; w *= 0.5; }
	float disc = smoothstep(4.3, 4.15, r) * (0.82 + 0.25 * n(p * 0.9) - 0.2 * n(p * 2.1));
	float cloud = smoothstep(0.42, 0.75, c);
	vec3 col = mix(vec3(0.010, 0.030, 0.042), vec3(0.045, 0.115, 0.14), smoothstep(34.0, 0.0, r) + 0.25 * c);
	col += vec3(0.30, 0.50, 0.56) * exp(-r / 7.5) * (0.5 + 0.8 * c);
	col += vec3(0.95, 1.0, 0.92) * disc * mix(1.0, 0.28, cloud) * 1.15;
	if (flat_paint) {
		float t = floor((exp(-r / 13.0) + (c - 0.5) * 0.55) * 5.0) / 5.0;
		col = mix(vec3(0.020, 0.075, 0.092), vec3(0.30, 0.46, 0.43), clamp(t, 0.0, 1.0));
		col = mix(col, vec3(0.86, 0.82, 0.66) * (0.90 + 0.12 * step(0.55, n(p * 0.9))), step(r, 5.6) * (1.0 - 0.28 * step(0.60, c)));
	}
	ALBEDO = col;
}""", {"flat_paint": ink, "moon": Vector2(0.405, 0.425) if ink else Vector2(0.375, 0.575)}))
	if ink:
		sky.scale = Vector3.ONE * 0.165
		sky.position = Vector3(0, -0.6, -24)
	mist(Vector3(-1, 3.2, -34), Vector2(70, 13), Color("5d8791"), 0.75, 1.0)
	mist(Vector3(2, 2.0, -20), Vector2(50, 8), Color("52797f"), 0.6, 4.0)
	mist(Vector3(-2, 1.4, -7.4), Vector2(34, 4.6), Color("45686f"), 0.5, 8.0)
	mist(Vector3(1, 0.5, -2.4), Vector2(24, 2.2), Color("48686d"), 0.34, 13.0)
	mist(Vector3(0, 0.0, 3.0), Vector2(17, 1.5), Color("3c575c"), 0.26, 21.0)
	sparks(420, AABB(Vector3(-0.8, 0.0, -1.5), Vector3(6.5, 5.6, 4.5)), Color("ff6a1c"), 2.4, Vector2(0.006, 0.030), 1)
	sparks(170, AABB(Vector3(-2.6, 0.3, -0.4), Vector3(3.6, 2.7, 1.6)), Color("ff7a24"), 2.8, Vector2(0.006, 0.026), 2)
	sparks(110, AABB(Vector3(-4.45, 1.4, -0.5), Vector3(1.3, 1.6, 1.4)), Color("9a6cff"), 5.0, Vector2(0.007, 0.03), 3)
	slash(Vector3(-0.72, 1.26, 0.45), 188, 24, 0.98, 1.44, Vector3(0, -14, 0))
	if ink:
		_ink_stage()


## 2D: 원근 없는 카메라, 끊어지는 조명, 먹선
func _ink_stage() -> void:
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.size = 6.15
	camera.look_at_from_position(Vector3(0.1, 2.0 + 20.0 * sin(deg_to_rad(8.5)), 20.0 * cos(deg_to_rad(8.5))), Vector3(0.1, 2.0, 0))
	camera.attributes = null
	for node: Node in root.get_children():
		if node is Light3D:
			root.remove_child(node)
		elif node is WorldEnvironment:
			var e: Environment = node.environment
			e.volumetric_fog_enabled = false
			e.fog_enabled = false
			e.ssao_enabled = false
			e.ssil_enabled = false
			e.ssr_enabled = false
			e.tonemap_mode = Environment.TONE_MAPPER_LINEAR
			e.glow_intensity = 0.35
			e.glow_bloom = 0.0
			e.glow_hdr_threshold = 0.95
	for l: Array in [[Vector3(-5, 8, 9), Color(1, 1, 1), 1.0], [Vector3(6, 7, -5), Color("5fb6cc"), 0.75]]:
		var d := DirectionalLight3D.new()
		root.add_child(d)
		d.look_at_from_position(l[0], Vector3.ZERO)
		d.light_color = l[1]
		d.light_energy = l[2]
		d.shadow_enabled = l[2] == 1.0
		d.directional_shadow_max_distance = 60.0
	omni(Vector3(1.9, 1.4, 1.4), Color("ff5a1a"), 1.3, 2.9, 0.0, false)
	omni(Vector3(0.3, 1.9, 1.2), Color("ff6a24"), 1.7, 2.6, 0.0, false)
	omni(Vector3(-3.7, 2.2, 0.9), Color("8a55ff"), 2.0, 2.2, 0.0, false)
	var post: MeshInstance3D = quad(Vector2(2, 2), Vector3.ZERO, null)
	var m := ShaderMaterial.new()
	m.shader = Shader.new()
	m.shader.code = FileAccess.get_file_as_string(_dir + "/lines.gdshader")
	m.set_shader_parameter("width", 2.3 * zoom)
	m.render_priority = -100
	post.material_override = m
	post.extra_cull_margin = 16384.0
