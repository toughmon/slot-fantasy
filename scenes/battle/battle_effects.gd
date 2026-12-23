class_name BattleEffects
extends Node2D
## 공격, 스킬, 숫자 연출. 그림은 아래 텍스처를 바꾸면 교체된다.

const FONT: Font = preload("res://assets/fonts/serif.tres")
const INK := Color("120d0b")
const CREAM := Color("e8dcc2")
const IMPACT: Shader = preload("res://scenes/battle/impact.gdshader")
## 맞는 순간의 이펙트. 그림마다 두 벌을 번갈아 쓴다. [그림들, 때린 지점(칸 안의 좌표)]
const HITS: Dictionary[StringName, Array] = {
	&"cut": [[preload("res://assets/images/effects/hit_cut_1.png"), preload("res://assets/images/effects/hit_cut_2.png")], Vector2(200, 170)],
	&"pierce": [[preload("res://assets/images/effects/hit_pierce_1.png"), preload("res://assets/images/effects/hit_pierce_2.png")], Vector2(130, 130)],
	&"arcane": [[preload("res://assets/images/effects/hit_arcane_1.png"), preload("res://assets/images/effects/hit_arcane_2.png")], Vector2(200, 200)],
	&"crush": [[preload("res://assets/images/effects/hit_crush_1.png"), preload("res://assets/images/effects/hit_crush_2.png")], Vector2(310, 290)],
}
const HIT_COLUMNS: int = 4
const HIT_ROWS: int = 3
const HIT_TIME: float = 0.36
## 화살이 그리는 포물선의 높이(px). 마법은 일직선으로 날아간다.
const ARROW_LIFT: float = 115.0
const TAIL_LENGTH: float = 760.0
## 마법은 몸 가운데보다 이만큼 위를 겨눈다. 앞에 선 검사의 얼굴을 비켜 간다.
const MAGIC_AIM: float = 34.0
## 궁수가 연달아 시위를 놓는 간격 (tools/dark/archer.py의 7프레임)
const VOLLEY_GAP: float = 7.0 / 30.0

@export var slash_texture: Texture2D
@export var arrow_texture: Texture2D
@export var fireball_texture: Texture2D
@export var meteor_texture: Texture2D
@export var whirl_texture: Texture2D
@export var volley_texture: Texture2D
@export var tail_texture: Texture2D

var _glow := GradientTexture2D.new()
var _tints: Dictionary[Color, ShaderMaterial] = {}


func _ready() -> void:
	var gradient := Gradient.new()
	gradient.colors = PackedColorArray([Color.WHITE, Color(1, 1, 1, 0.55), Color(1, 1, 1, 0)])
	gradient.offsets = PackedFloat32Array([0.0, 0.35, 1.0])
	_glow.gradient = gradient
	_glow.fill = GradientTexture2D.FILL_RADIAL
	_glow.fill_from = Vector2(0.5, 0.5)
	_glow.fill_to = Vector2(1.0, 0.5)
	_glow.width = 256
	_glow.height = 256


## target을 주면 날아가는 동안 표적이 움직여도 따라가 맞는다.
func projectile(texture: Texture2D, from: Vector2, to: Vector2, time: float, size: float = 0.5, level: bool = false, target: UnitView = null) -> void:
	var magic: bool = texture not in [arrow_texture, volley_texture]
	var sprite: Sprite2D = _sprite(texture, from, size)
	if texture == arrow_texture:
		# 화살촉이 몸에 닿는 순간 맞게 한다.
		sprite.offset.x = -texture.get_width() * 0.45
	var goal: Array[Vector2] = [to]
	var shift: Vector2 = Vector2.ZERO if target == null else to - target.body_position()
	var tracked: WeakRef = weakref(target)
	# 화살은 앞에 선 동료의 머리 위로 넘긴다.
	var lift: float = 0.0 if magic else ARROW_LIFT
	var move := func(t: float) -> void:
		var view := tracked.get_ref() as UnitView
		if view != null and view.unit != null:
			goal[0] = view.body_position() + shift
		sprite.position = from.lerp(goal[0], t) - Vector2(0, lift * 4.0 * t * (1.0 - t))
		if not level:
			sprite.rotation = (goal[0] - from - Vector2(0, lift * 4.0 * (1.0 - 2.0 * t))).angle()
	move.call(0.0)
	if magic:
		_trail(sprite, from, size, time)
		# 지팡이의 수정에서 빛이 터지며 구슬이 커져 나온다.
		burst(from, 170.0, Color("6a45c4"))
		sprite.scale = Vector2.ONE * size * 0.45
		create_tween().tween_property(sprite, "scale", Vector2.ONE * size, minf(0.12, time * 0.5)).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_BACK)
	var tween: Tween = create_tween()
	tween.tween_method(move, 0.0, 1.0, time)
	tween.tween_callback(sprite.queue_free)


func slash(at: Vector2, size: float) -> void:
	_sweep(_sprite(slash_texture, at, size * 0.8), size, 0.12, 0.10)


## 마법이 지나온 길에 남는 빛줄기. 구슬 뒤를 따라 길어졌다가 맞는 순간 스러진다.
func _trail(orb: Sprite2D, from: Vector2, size: float, time: float) -> void:
	var tail: Sprite2D = _sprite(tail_texture, from, size)
	move_child(tail, orb.get_index())
	tail.offset.x = -tail_texture.get_width() / 2.0
	var additive := CanvasItemMaterial.new()
	additive.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	tail.material = additive
	var follow := func(_t: float) -> void:
		var way: Vector2 = orb.position - from
		tail.position = orb.position
		tail.rotation = way.angle()
		tail.scale = Vector2(minf(way.length(), TAIL_LENGTH * size) / tail_texture.get_width(), size * 1.5)
	var tween: Tween = create_tween()
	tween.tween_method(follow, 0.0, 1.0, time)
	tween.tween_property(tail, "modulate:a", 0.0, 0.14)
	tween.parallel().tween_property(tail, "scale:y", 0.0, 0.14)
	tween.tween_callback(tail.queue_free)


## 스킬 이름에 맞는 연출. 타격 시점은 SkillData의 impact_delay, hit_gap과 맞춘다.
func play_skill(skill: SkillData, from: Vector2, targets: Array[Vector2], windup: float, first: UnitView = null) -> void:
	if targets.is_empty():
		return
	var center := Vector2.ZERO
	for target: Vector2 in targets:
		center += target / targets.size()
	match skill.visual:
		&"slash":
			_later(skill.impact_delay - 0.06, slash.bind(targets[0] + Vector2(-60, -10), 0.62))
		&"whirl":
			_later(skill.impact_delay - 0.12, whirl.bind(center + Vector2(-60, -20), 1.15))
			_later(skill.impact_delay, burst.bind(center, 380.0, Color("7a3524")))
		&"fireball":
			_later(windup, _shoot.bind(first, fireball_texture, from, targets[0] + Vector2(0, -MAGIC_AIM), skill.impact_delay - windup, 0.75))
			_later(skill.impact_delay, burst.bind(targets[0], 260.0, Color("6b46b8")))
		&"meteor":
			var sprite: Sprite2D = _sprite(meteor_texture, center + Vector2(560, -640), 1.15)
			# 불덩이 머리(왼쪽 아래)가 목표점에 닿도록 중심을 옮긴다.
			sprite.offset = meteor_texture.get_size() * Vector2(0.24, -0.24)
			var tween: Tween = create_tween()
			tween.tween_property(sprite, "position", center, skill.impact_delay).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
			tween.tween_callback(sprite.queue_free)
			_later(skill.impact_delay, burst.bind(center, 560.0, Color("382463")))
			_later(skill.impact_delay + 0.05, burst.bind(center, 240.0, Color("5d5378")))
		&"arrows":
			if skill.hits >= 6:
				for i: int in 3:
					_later(skill.impact_delay - 0.2 + i * VOLLEY_GAP, _shoot.bind(first, volley_texture, from, targets[0] + Vector2(0, -30 + i * 25), 0.24, 0.75, true))
			for i: int in skill.hits:
				var start: Vector2 = from + Vector2(0, randf_range(-60, 30))
				var goal: Vector2 = targets[0] + Vector2(randf_range(-24, 24), randf_range(-34, 24))
				var flight: float = 0.2
				_later(skill.impact_delay + i * skill.hit_gap - flight, _shoot.bind(first, arrow_texture, start, goal, flight, 0.5))


## 예약해 둔 발사. 그사이 표적이 사라졌으면 원래 자리로 쏜다.
func _shoot(target: Variant, texture: Texture2D, from: Vector2, to: Vector2, time: float, size: float, level: bool = false) -> void:
	projectile(texture, from, to, time, size, level, target if is_instance_valid(target) else null)


## 크게 휩쓰는 베기
func whirl(at: Vector2, size: float) -> void:
	_sweep(_sprite(whirl_texture, at, size * 0.7), size, 0.16, 0.16)


## 붓을 휘두르듯 돌며 커졌다가 사라진다.
func _sweep(sprite: Sprite2D, size: float, grow: float, hold: float) -> void:
	sprite.rotation = -0.7
	var tween: Tween = create_tween()
	tween.tween_property(sprite, "scale", Vector2.ONE * size, grow).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)
	tween.parallel().tween_property(sprite, "rotation", 0.05, grow).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)
	tween.tween_interval(hold)
	tween.tween_property(sprite, "modulate:a", 0.0, 0.16)
	tween.parallel().tween_property(sprite, "rotation", 0.16, 0.16)
	tween.tween_callback(sprite.queue_free)


## 무기가 몸에 맞은 자국과 튀는 파편. kind는 HITS의 이름.
func hit(kind: StringName, at: Vector2, color: Color, size: float) -> void:
	var sheets: Array = HITS[kind][0]
	var texture: Texture2D = sheets[randi() % sheets.size()]
	burst(at, 150.0 * size, color.darkened(0.5))
	var sprite: Sprite2D = _sprite(texture, at, size * randf_range(0.92, 1.1))
	sprite.hframes = HIT_COLUMNS
	sprite.vframes = HIT_ROWS
	sprite.offset = texture.get_size() / Vector2(HIT_COLUMNS, HIT_ROWS) / 2.0 - HITS[kind][1]
	sprite.material = _tint(color)
	match kind:
		&"arcane":
			sprite.rotation = randf() * TAU
		&"crush":
			sprite.rotation = randf_range(-0.2, 0.2)
		_:
			sprite.rotation = randf_range(-0.22, 0.22)
	var last: int = HIT_COLUMNS * HIT_ROWS - 1
	var tween: Tween = create_tween()
	# 맞은 순간의 그림을 잠깐 붙들었다가 흩뿌린다.
	sprite.frame = 1
	tween.tween_interval(0.045)
	tween.tween_method(func(f: float) -> void: sprite.frame = mini(last, int(f)), 2.0, last + 1.0, HIT_TIME)
	tween.tween_callback(sprite.queue_free)


func _tint(color: Color) -> ShaderMaterial:
	if not _tints.has(color):
		var tinted := ShaderMaterial.new()
		tinted.shader = IMPACT
		tinted.set_shader_parameter(&"tint", color)
		tinted.set_shader_parameter(&"core", color.lerp(Color("fff6e4"), 0.86))
		_tints[color] = tinted
	return _tints[color]


## 부드럽게 번지는 충격 빛
func burst(at: Vector2, radius: float, color: Color) -> void:
	var sprite: Sprite2D = _sprite(_glow, at, 0.2)
	sprite.modulate = color
	var additive := CanvasItemMaterial.new()
	additive.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	sprite.material = additive
	var tween: Tween = create_tween().set_parallel()
	tween.tween_property(sprite, "scale", Vector2.ONE * radius / 128.0, 0.18).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)
	tween.tween_property(sprite, "modulate:a", 0.0, 0.3).set_delay(0.1)
	tween.chain().tween_callback(sprite.queue_free)


## 피해 숫자. 겹치지 않게 때린 사람마다 자리를 달리해 부른다.
func number(at: Vector2, text: String, color: Color, size: int) -> void:
	var label: Label = _label(text, color, size)
	label.position = at + Vector2(randf_range(-10, 10), randf_range(-12, 6)) - label.size / 2.0
	var tween: Tween = create_tween().set_parallel()
	# 크게 찍혔다가 제 크기로 줄어든다.
	label.scale = Vector2.ONE * 1.7
	tween.tween_property(label, "scale", Vector2.ONE, 0.16).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)
	tween.tween_property(label, "position:y", label.position.y - 80.0, 0.75).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUAD)
	tween.tween_property(label, "modulate:a", 0.0, 0.25).set_delay(0.5)
	tween.chain().tween_callback(label.queue_free)


## 스킬 이름처럼 잠깐 머무는 글자
func banner(at: Vector2, text: String, color: Color) -> void:
	var label: Label = _label(text, color, 40)
	label.position = at - label.size / 2.0
	label.scale = Vector2.ONE * 0.4
	var tween: Tween = create_tween()
	tween.tween_property(label, "scale", Vector2.ONE, 0.18).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_BACK)
	tween.tween_interval(0.7)
	tween.tween_property(label, "modulate:a", 0.0, 0.25)
	tween.tween_callback(label.queue_free)


## 그림이 포물선을 그리며 날아간다 (코인, 맞은 슬롯 그림).
func fly(texture: Texture2D, from: Vector2, to: Vector2, time: float, from_size: float, to_size: float) -> void:
	var sprite: Sprite2D = _sprite(texture, from, from_size)
	var lift: Vector2 = (from + to) / 2.0 + Vector2(0, -160)
	var tween: Tween = create_tween().set_parallel()
	tween.tween_method(func(t: float) -> void:
		sprite.position = from.lerp(lift, t).lerp(lift.lerp(to, t), t),
		0.0, 1.0, time).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
	tween.tween_property(sprite, "scale", Vector2.ONE * to_size, time).set_ease(Tween.EASE_IN)
	tween.chain().tween_callback(sprite.queue_free)


func _sprite(texture: Texture2D, at: Vector2, size: float) -> Sprite2D:
	var sprite := Sprite2D.new()
	sprite.texture = texture
	sprite.position = at
	sprite.scale = Vector2.ONE * size
	add_child(sprite)
	return sprite


func _label(text: String, color: Color, size: int) -> Label:
	var label := Label.new()
	# 이펙트가 글자를 가리지 않게 한다.
	label.z_index = 1
	label.text = text
	label.add_theme_font_override("font", FONT)
	label.add_theme_font_size_override("font_size", size)
	label.add_theme_color_override("font_color", color)
	label.add_theme_color_override("font_outline_color", INK)
	label.add_theme_constant_override("outline_size", 9)
	add_child(label)
	label.reset_size()
	label.pivot_offset = label.size / 2.0
	return label


func _later(delay: float, action: Callable) -> void:
	var tween: Tween = create_tween()
	tween.tween_interval(maxf(0.0, delay))
	tween.tween_callback(action)
