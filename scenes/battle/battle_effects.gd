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


func projectile(texture: Texture2D, from: Vector2, to: Vector2, time: float, size: float = 0.5) -> void:
	var sprite: Sprite2D = _sprite(texture, from, size)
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
func play_skill(skill: SkillData, from: Vector2, targets: Array[Vector2]) -> void:
	if targets.is_empty():
		return
	var center := Vector2.ZERO
	for target: Vector2 in targets:
		center += target / targets.size()
	match skill.visual:
		&"slash":
			_later(skill.impact_delay - 0.06, slash.bind(targets[0], 0.95))
		&"whirl":
			for i: int in 3:
				_later(skill.impact_delay - 0.1 + i * 0.09, slash.bind(center + Vector2((i - 1) * 130, 0), 1.5))
			_later(skill.impact_delay, ring.bind(center, 330.0, Color("e0524d")))
		&"fireball":
			projectile(fireball_texture, from, targets[0], skill.impact_delay, 0.8)
			_later(skill.impact_delay, ring.bind(targets[0], 190.0, GOLD))
		&"meteor":
			var sprite: Sprite2D = _sprite(meteor_texture, center + Vector2(-620, -900), 1.0)
			var tween: Tween = create_tween()
			tween.tween_property(sprite, "position", center, skill.impact_delay).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
			tween.tween_callback(sprite.queue_free)
			_later(skill.impact_delay, ring.bind(center, 520.0, Color("8b5cf6")))
			_later(skill.impact_delay, ring.bind(center, 340.0, GOLD))
		&"arrows":
			for i: int in skill.hits:
				var start: Vector2 = from + Vector2(0, randf_range(-60, 30))
				var goal: Vector2 = targets[0] + Vector2(randf_range(-24, 24), randf_range(-34, 24))
				var flight: float = 0.2
				_later(skill.impact_delay + i * skill.hit_gap - flight, projectile.bind(arrow_texture, start, goal, flight, 0.7))


## 퍼져 나가며 사라지는 충격 고리
func ring(at: Vector2, radius: float, color: Color) -> void:
	var node := Node2D.new()
	node.position = at
	node.scale = Vector2.ONE * 0.2
	node.draw.connect(func() -> void:
		node.draw_circle(Vector2.ZERO, radius, Color(color, 0.35))
		node.draw_arc(Vector2.ZERO, radius, 0.0, TAU, 64, CREAM, 12.0, true))
	add_child(node)
	var tween: Tween = create_tween().set_parallel()
	tween.tween_property(node, "scale", Vector2.ONE, 0.35).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)
	tween.tween_property(node, "modulate:a", 0.0, 0.35)
	tween.chain().tween_callback(node.queue_free)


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
