class_name UnitView
extends Node2D
## 캐릭터나 몬스터 하나를 그린다. 원점은 발 위치.

const NAVY := Color("1e2a4a")
const BAR_SIZE := Vector2(96, 14)

var unit: Combatant
var running: bool = false
var guarded: bool = false

var _time: float = randf() * 10.0
var _shown_ratio: float = 1.0
var _height: float = 0.0
var _bar_back := StyleBoxFlat.new()
var _bar_fill := StyleBoxFlat.new()
var _shadow := StyleBoxFlat.new()

@onready var _pose: Node2D = $Pose
@onready var _sprite: Sprite2D = $Pose/Sprite


func setup(combatant: Combatant) -> void:
	unit = combatant
	position.x = unit.x
	var texture: Texture2D = unit.data.texture
	_sprite.texture = texture
	_sprite.scale = Vector2.ONE * unit.data.visual_scale
	_sprite.offset = Vector2(-texture.get_width() / 2.0, -texture.get_height())
	_height = texture.get_height() * unit.data.visual_scale
	for box: StyleBoxFlat in [_bar_back, _bar_fill, _shadow]:
		box.set_corner_radius_all(20)
	_bar_back.bg_color = NAVY
	_bar_fill.bg_color = unit.data.color
	_shadow.bg_color = Color(NAVY, 0.35)
	_shadow.set_corner_radius_all(60)


func _process(delta: float) -> void:
	if unit == null:
		return
	_time += delta
	position.x = unit.x
	_shown_ratio = lerpf(_shown_ratio, unit.hp_ratio(), 1.0 - exp(-14.0 * delta))
	if unit.is_alive():
		if running:
			_sprite.position.y = -absf(sin(_time * 10.0)) * 12.0
			_sprite.rotation = sin(_time * 10.0) * 0.04
		else:
			_sprite.position.y = 0.0
			_sprite.rotation = lerpf(_sprite.rotation, 0.0, 10.0 * delta)
		_pose.scale.y = 1.0 + sin(_time * 4.0) * 0.015
	queue_redraw()


## 몸 가운데의 화면 위치. 투사체와 날아오는 그림의 목표점.
func body_position() -> Vector2:
	return global_position + Vector2(0, -_height * 0.5)


func top_position() -> Vector2:
	return global_position + Vector2(0, -_height - 40.0)


func lunge(distance: float) -> void:
	var tween: Tween = create_tween()
	tween.tween_property(_pose, "position:x", distance, 0.1).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUAD)
	tween.tween_property(_pose, "position:x", 0.0, 0.16)


func jump() -> void:
	var tween: Tween = create_tween()
	tween.tween_property(_pose, "position:y", -46.0, 0.14).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUAD)
	tween.tween_property(_pose, "position:y", 0.0, 0.14).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)


func flash(color: Color) -> void:
	_sprite.modulate = color
	create_tween().tween_property(_sprite, "modulate", Color.WHITE, 0.2)


## 몬스터: 튕겨 나가며 사라진다.
func vanish() -> void:
	unit = null
	queue_redraw()
	var tween: Tween = create_tween().set_parallel()
	tween.tween_property(_pose, "position", Vector2(70, -50), 0.3).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUAD)
	tween.tween_property(_pose, "rotation", 0.7, 0.3)
	tween.tween_property(self, "modulate:a", 0.0, 0.3)
	tween.chain().tween_callback(queue_free)


## 캐릭터: 쓰러져 있다가 부활하면 일어난다.
func set_down(down: bool) -> void:
	var tween: Tween = create_tween().set_parallel()
	tween.tween_property(_pose, "rotation", -1.45 if down else 0.0, 0.3)
	tween.tween_property(_pose, "modulate", Color(0.55, 0.58, 0.7) if down else Color.WHITE, 0.3)


func _draw() -> void:
	if unit == null:
		return
	draw_style_box(_shadow, Rect2(-55, -9, 110, 20))
	if guarded and unit.is_alive():
		var center := Vector2(0, -_height * 0.5)
		draw_circle(center, _height * 0.62, Color(1.0, 0.957, 0.863, 0.14))
		draw_arc(center, _height * 0.62, 0.0, TAU, 48, Color(0.949, 0.722, 0.294, 0.8), 4.0, true)
	if not unit.is_alive():
		return
	var bar := Rect2(Vector2(-BAR_SIZE.x / 2.0, -_height - 30.0), BAR_SIZE)
	draw_style_box(_bar_back, bar)
	var inner: Rect2 = bar.grow(-3.0)
	inner.size.x = maxf(inner.size.y, inner.size.x * _shown_ratio)
	draw_style_box(_bar_fill, inner)
