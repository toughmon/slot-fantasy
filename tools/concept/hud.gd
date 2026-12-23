extends RefCounted
## 화면 후처리와 HUD. 슬롯은 테두리 없이 장면 위에 떠 있다.

const SIZE := Vector2(1920, 1080)
const BONE := Color("eadfc6")
const GOLD := Color("c7a262")
const DIM := Color("8f866f")
const BLOOD := Color("a3231c")

var bold: FontFile
var thin: FontFile
var _stage: RefCounted
var _ink: bool


func compose(tree: SceneTree, view: SubViewport, stage: RefCounted, dir: String, models: String) -> SubViewport:
	_stage = stage
	_ink = stage.ink
	bold = _font(models + "/../font/NanumMyeongjo-ExtraBold.ttf")
	thin = _font(models + "/../font/NanumMyeongjo-Regular.ttf")
	var final := SubViewport.new()
	final.size = Vector2i(SIZE)
	final.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	tree.root.add_child(final)
	var picture := _rect(view.get_texture(), Rect2(Vector2.ZERO, SIZE), dir + "/post.gdshader")
	(picture.material as ShaderMaterial).set_shader_parameter("ink", _ink)
	final.add_child(picture)
	var slots: SubViewport = _slots(tree, dir, models)
	var wheel := _rect(slots.get_texture(), Rect2(960 - 330, 112, 660, 260), dir + "/slot.gdshader")
	(wheel.material as ShaderMaterial).set_shader_parameter("ink", _ink)
	final.add_child(wheel)
	var hud := Control.new()
	hud.size = SIZE
	hud.draw.connect(_draw.bind(hud))
	final.add_child(hud)
	return final


func _font(path: String) -> FontFile:
	var f := FontFile.new()
	f.load_dynamic_font(path)
	return f


func _rect(texture: Texture2D, area: Rect2, shader: String) -> TextureRect:
	var r := TextureRect.new()
	r.texture = texture
	r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	r.position = area.position
	r.size = area.size
	r.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	var m := ShaderMaterial.new()
	m.shader = Shader.new()
	m.shader.code = FileAccess.get_file_as_string(shader)
	r.material = m
	return r


## 슬롯 그림: 게임과 같은 검 모델을 따로 찍는다.
func _slots(tree: SceneTree, dir: String, models: String) -> SubViewport:
	var s: RefCounted = load(dir + "/scene3d.gd").new(dir, models, _ink)
	var v := SubViewport.new()
	v.size = Vector2i(1520, 600)
	v.own_world_3d = true
	v.transparent_bg = true
	v.msaa_3d = Viewport.MSAA_4X
	v.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	tree.root.add_child(v)
	v.add_child(s.root)
	var we := WorldEnvironment.new()
	we.environment = s.environment()
	we.environment.volumetric_fog_enabled = false
	we.environment.fog_enabled = false
	we.environment.glow_enabled = false
	we.environment.ssr_enabled = false
	s.root.add_child(we)
	var cam := Camera3D.new()
	s.root.add_child(cam)
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.size = 1.62
	cam.position = Vector3(0, 0, 5)
	for i in 3:
		var pivot := Node3D.new()
		s.root.add_child(pivot)
		pivot.position = Vector3((i - 1) * 1.16, 0.0, 0)
		pivot.rotation_degrees = Vector3(0, 0, -38)
		var sword: Node3D = s.model("sword", pivot, Vector3(0, -0.34, 0), 24.0, 0.82)
		sword.scale = Vector3(1.25, 0.82, 1.4)
	s.spot(Vector3(-3, 4, 5), Vector3.ZERO, Color(1, 1, 1) if _ink else Color("e4ecf2"), 5.0 if _ink else 7.0, 20, 40)
	s.spot(Vector3(4, -2, 3), Vector3.ZERO, Color("ff7a2a"), 1.4 if _ink else 3.5, 20, 40)
	if _ink:
		var front := DirectionalLight3D.new()
		s.root.add_child(front)
		front.look_at_from_position(Vector3(-0.8, 1.2, 3), Vector3.ZERO)
	return v


func _text(c: Control, at: Vector2, text: String, size: int, color: Color, align := 0, font: Font = null, shadow := 0.75, spacing := 0) -> void:
	var f := FontVariation.new()
	f.base_font = font if font != null else bold
	f.spacing_glyph = spacing
	var w: float = f.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x
	at.x -= w * align * 0.5
	c.draw_string_outline(f, at + Vector2(0, 2), text, HORIZONTAL_ALIGNMENT_LEFT, -1, size, maxi(4, size / 6), Color(0.01, 0.012, 0.016, shadow * 0.6))
	c.draw_string(f, at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, size, color)


func _diamond(c: Control, at: Vector2, r: float, color: Color, filled := true) -> void:
	var p := PackedVector2Array([at + Vector2(0, -r * 1.25), at + Vector2(r, 0), at + Vector2(0, r * 1.25), at + Vector2(-r, 0)])
	if filled:
		c.draw_colored_polygon(p, color)
	p.append(p[0])
	c.draw_polyline(p, color, 1.5, true)


## 양끝이 가늘어지는 금색 선
func _rule(c: Control, from: Vector2, to: Vector2, color: Color) -> void:
	var mid := (from + to) * 0.5
	var clear := Color(color, 0.0)
	c.draw_polyline_colors([from, mid, to], [clear, color, clear], 1.5, true)


func _bar(c: Control, area: Rect2, ratio: float, color: Color, frame := true) -> void:
	c.draw_rect(area.grow(2), Color(0.01, 0.012, 0.016, 0.78))
	var fill := Rect2(area.position, Vector2(area.size.x * ratio, area.size.y))
	c.draw_rect(fill, color)
	c.draw_rect(Rect2(fill.position, Vector2(fill.size.x, maxf(1.0, area.size.y * 0.35))), color.lightened(0.22))
	if frame:
		c.draw_rect(area.grow(3), Color(GOLD, 0.65), false, 1.0)


func _screen(p: Vector3) -> Vector2:
	return _stage.camera.unproject_position(p) / _stage.zoom


func _draw(c: Control) -> void:
	# 위: 장 제목과 보스
	_text(c, Vector2(960, 44), "속삭이는 숲  I – X", 21, Color(BONE, 0.85), 1, thin, 0.8, 3)
	_rule(c, Vector2(620, 60), Vector2(1300, 60), GOLD)
	_diamond(c, Vector2(960, 60), 4.0, GOLD)
	_bar(c, Rect2(660, 76, 600, 9), 0.64, BLOOD)
	c.draw_rect(Rect2(660 + 600 * 0.64, 76, 34, 9), Color("d9b48a", 0.55))
	_diamond(c, Vector2(650, 80.5), 6.0, GOLD)
	_diamond(c, Vector2(1270, 80.5), 6.0, GOLD)
	_text(c, Vector2(1290, 90), "0:21", 20, Color(BONE, 0.9), 0, bold)
	_text(c, Vector2(630, 90), "고목 거인", 22, BONE, 2, bold, 0.8, 1)
	# 슬롯 아래: 다섯 칸 행운 표시와 기술 이름
	for i in 5:
		_diamond(c, Vector2(960 + (i - 2) * 26, 392), 5.0, Color("ff8a3c") if i < 3 else Color(BONE, 0.45), i < 3)
	_text(c, Vector2(960, 446), "회전 베기", 40, Color("ffd9a8"), 1, bold, 1.0, 8)
	_rule(c, Vector2(800, 462), Vector2(1120, 462), Color("ff9a4c"))
	# 왼쪽 위: 재화
	c.draw_circle(Vector2(58, 50), 13, Color("7a5a26"), true, -1, true)
	c.draw_arc(Vector2(58, 50), 13, 0, TAU, 40, Color("e6c27a"), 2.2, true)
	c.draw_arc(Vector2(58, 50), 8, 0, TAU, 32, Color("e6c27a", 0.6), 1.2, true)
	_diamond(c, Vector2(58, 50), 3.4, Color("f3d998"))
	_text(c, Vector2(84, 59), "12,480", 25, BONE)
	var g := Vector2(212, 50)
	c.draw_colored_polygon([g + Vector2(0, -16), g + Vector2(9, -5), g + Vector2(6, 14), g + Vector2(-6, 14), g + Vector2(-9, -5)], Color("3c7f92"))
	c.draw_colored_polygon([g + Vector2(0, -16), g + Vector2(2, -3), g + Vector2(-6, 14), g + Vector2(-9, -5)], Color("7cc3d2"))
	_text(c, Vector2(232, 59), "36", 25, BONE)
	# 오른쪽 위: 설정
	_ring(c, Vector2(1862, 50), 22)
	for i in 3:
		c.draw_line(Vector2(1853, 43 + i * 7), Vector2(1871, 43 + i * 7), BONE, 1.8, true)
	# 오른쪽 아래: 메뉴
	for i in 3:
		var p := Vector2(1610 + i * 116, 984)
		_ring(c, p, 41, i == 2)
		_icon(c, p, i)
		_text(c, p + Vector2(0, 66), ["강화", "장비", "슬롯"][i], 19, Color(BONE, 0.92), 1, bold, 0.9, 2)
	# 머리 위 체력
	for u: Array in [[Vector3(-4.30, 2.28, 0.2), 0.82, "8a63c9"], [Vector3(-2.93, 1.98, -0.3), 0.67, "4c93b5"], [Vector3(-0.80, 2.12, 0.3), 0.48, "b5402f"], [Vector3(1.35, 1.50, 0.8), 0.22, "7d2a22"]]:
		var at: Vector2 = _screen(u[0])
		_bar(c, Rect2(at - Vector2(45, 0), Vector2(90, 5)), u[1], Color(u[2]), false)
	# 피해량
	var hit: Vector2 = _screen(Vector3(1.15, 1.95, 0.8))
	_text(c, hit, "1,284", 50, Color("ffcf8a"), 1, bold, 1.0, 1)
	_text(c, hit + Vector2(0, -46), "치명타", 19, Color("ff7a3a"), 1, bold, 0.9, 4)
	_text(c, _screen(Vector3(2.45, 2.30, 0.5)), "312", 29, Color(BONE, 0.95), 1)
	_text(c, _screen(Vector3(-0.35, 0.92, 0.6)), "−46", 25, Color("d8543f"), 1)


func _ring(c: Control, p: Vector2, r: float, hot := false) -> void:
	c.draw_circle(p, r, Color(0.018, 0.024, 0.030, 0.72), true, -1, true)
	var tone := Color("ff9a4c") if hot else GOLD
	c.draw_arc(p, r, 0, TAU, 72, Color(tone, 0.95), 1.8, true)
	c.draw_arc(p, r - 5, 0, TAU, 72, Color(tone, 0.35), 1.0, true)
	if r > 30:
		for i in 4:
			_diamond(c, p + Vector2.from_angle(i * PI / 2) * r, 3.6, tone)


func _icon(c: Control, p: Vector2, i: int) -> void:
	var b := Color(BONE, 0.95)
	match i:
		0: # 모루 위 검
			c.draw_line(p + Vector2(0, -23), p + Vector2(0, 8), b, 4.0, true)
			c.draw_line(p + Vector2(-9, 2), p + Vector2(9, 2), b, 2.4, true)
			c.draw_colored_polygon([p + Vector2(-19, 11), p + Vector2(17, 11), p + Vector2(10, 17), p + Vector2(6, 17), p + Vector2(9, 24), p + Vector2(-9, 24), p + Vector2(-6, 17), p + Vector2(-12, 16)], b)
		1: # 투구
			c.draw_colored_polygon([p + Vector2(0, -23), p + Vector2(13, -16), p + Vector2(17, -2), p + Vector2(14, 15), p + Vector2(4, 24), p + Vector2(-4, 24), p + Vector2(-14, 15), p + Vector2(-17, -2), p + Vector2(-13, -16)], b)
			var k := Color(0.02, 0.026, 0.032)
			c.draw_line(p + Vector2(-13, -1), p + Vector2(13, -1), k, 4.0)
			c.draw_line(p + Vector2(0, -1), p + Vector2(0, 21), k, 3.0)
			for s: float in [-1.0, 1.0]:
				for j in 3:
					c.draw_circle(p + Vector2(s * 7, 7 + j * 5), 1.4, k)
		2: # 세 개의 룬
			for j in 3:
				var q := p + Vector2((j - 1) * 17, 0 if j == 1 else 3)
				_diamond(c, q, 8.0 if j == 1 else 6.5, Color("ffb066"), j == 1)
			c.draw_arc(p, 26, PI * 1.15, PI * 1.85, 24, Color("ffb066"), 1.8, true)
			c.draw_arc(p, 26, PI * 0.15, PI * 0.85, 24, Color("ffb066"), 1.8, true)
