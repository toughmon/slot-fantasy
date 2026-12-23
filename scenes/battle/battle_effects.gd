class_name BattleEffects
extends Node2D
## 공격, 스킬, 숫자 연출. 그림은 아래 텍스처를 바꾸면 교체된다.

const FONT: Font = preload("res://assets/fonts/Jua-Regular.ttf")
const NAVY := Color("1e2a4a")
const CREAM := Color("fff4dc")
const GOLD := Color("f2b84b")

@export var slash_texture: Texture2D
@export var arrow_texture: Texture2D
@export var fireball_texture: Texture2D
@export var meteor_texture: Texture2D
@export var whirl_texture: Texture2D
@export var volley_texture: Texture2D

var _glow := GradientTexture2D.new()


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


func projectile(texture: Texture2D, from: Vector2, to: Vector2, time: float, size: float = 0.5, level: bool = false) -> void:
	var sprite: Sprite2D = _sprite(texture, from, size)
	if not level:
		sprite.rotation = (to - from).angle()
	var tween: Tween = create_tween()
	tween.tween_property(sprite, "position", to, time)
	tween.tween_callback(sprite.queue_free)


func slash(at: Vector2, size: float) -> void:
	var sprite: Sprite2D = _sprite(slash_texture, at, size * 0.6)
	sprite.rotation = -0.5
	var tween: Tween = create_tween().set_parallel()
	tween.tween_property(sprite, "scale", Vector2.ONE * size, 0.14).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_BACK)
	tween.tween_property(sprite, "rotation", 0.25, 0.2)
	tween.tween_property(sprite, "modulate:a", 0.0, 0.14).set_delay(0.12)
	tween.chain().tween_callback(sprite.queue_free)


## 스킬 이름에 맞는 연출. 타격 시점은 SkillData의 impact_delay, hit_gap과 맞춘다.
func play_skill(skill: SkillData, from: Vector2, targets: Array[Vector2], windup: float) -> void:
	if targets.is_empty():
		return
	var center := Vector2.ZERO
	for target: Vector2 in targets:
		center += target / targets.size()
	match skill.visual:
		&"slash":
			_later(skill.impact_delay - 0.06, slash.bind(targets[0], 0.95))
		&"whirl":
			_later(skill.impact_delay - 0.12, whirl.bind(center, 1.5))
			_later(skill.impact_delay, burst.bind(center, 380.0, Color("e0524d")))
		&"fireball":
			_later(windup, projectile.bind(fireball_texture, from, targets[0], skill.impact_delay - windup, 0.5))
			_later(skill.impact_delay, burst.bind(targets[0], 240.0, Color("ff8a3c")))
		&"meteor":
			var sprite: Sprite2D = _sprite(meteor_texture, center + Vector2(560, -640), 1.15)
			# 불덩이 머리(왼쪽 아래)가 목표점에 닿도록 중심을 옮긴다.
			sprite.offset = meteor_texture.get_size() * Vector2(0.24, -0.24)
			var tween: Tween = create_tween()
			tween.tween_property(sprite, "position", center, skill.impact_delay).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
			tween.tween_callback(sprite.queue_free)
			_later(skill.impact_delay, burst.bind(center, 620.0, Color("8b5cf6")))
			_later(skill.impact_delay + 0.05, burst.bind(center, 340.0, CREAM))
		&"arrows":
			if skill.hits >= 6:
				for i: int in 3:
					_later(skill.impact_delay - 0.2 + i * 0.22, projectile.bind(volley_texture, from, targets[0] + Vector2(0, -30 + i * 25), 0.24, 0.75, true))
			for i: int in skill.hits:
				var start: Vector2 = from + Vector2(0, randf_range(-60, 30))
				var goal: Vector2 = targets[0] + Vector2(randf_range(-24, 24), randf_range(-34, 24))
				var flight: float = 0.2
				_later(skill.impact_delay + i * skill.hit_gap - flight, projectile.bind(arrow_texture, start, goal, flight, 0.65))


## 크게 한 바퀴 휩쓰는 베기
func whirl(at: Vector2, size: float) -> void:
	var sprite: Sprite2D = _sprite(whirl_texture, at, size * 0.55)
	sprite.rotation = -1.0
	var tween: Tween = create_tween().set_parallel()
	tween.tween_property(sprite, "scale", Vector2.ONE * size, 0.2).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_BACK)
	tween.tween_property(sprite, "rotation", 0.35, 0.32).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUAD)
	tween.tween_property(sprite, "modulate:a", 0.0, 0.18).set_delay(0.24)
	tween.chain().tween_callback(sprite.queue_free)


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


func number(at: Vector2, text: String, color: Color, size: int) -> void:
	var label: Label = _label(text, color, size)
	label.position = at + Vector2(randf_range(-26, 26), randf_range(-16, 8)) - label.size / 2.0
	var tween: Tween = create_tween().set_parallel()
	label.scale = Vector2.ONE * 0.5
	tween.tween_property(label, "scale", Vector2.ONE, 0.14).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_BACK)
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
	label.text = text
	label.add_theme_font_override("font", FONT)
	label.add_theme_font_size_override("font_size", size)
	label.add_theme_color_override("font_color", color)
	label.add_theme_color_override("font_outline_color", NAVY)
	label.add_theme_constant_override("outline_size", 12)
	add_child(label)
	label.reset_size()
	label.pivot_offset = label.size / 2.0
	return label


func _later(delay: float, action: Callable) -> void:
	var tween: Tween = create_tween()
	tween.tween_interval(maxf(0.0, delay))
	tween.tween_callback(action)
