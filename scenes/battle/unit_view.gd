class_name UnitView
extends Node2D
## 캐릭터나 몬스터 하나를 그린다. 원점은 발 위치.

const NAVY := Color("1e2a4a")
const BAR_SIZE := Vector2(96, 14)
## 연달아 맞을 때 피격 동작을 다시 하기까지(초)
const HURT_GAP: float = 0.7

var unit: Combatant
var running: bool = false
var guarded: bool = false

var _shown_ratio: float = 1.0
var _height: float = 0.0
var _hurt_wait: float = 0.0
var _down: bool = false
var _time: float = 0.0
var _bar_back := StyleBoxFlat.new()
var _bar_fill := StyleBoxFlat.new()

@onready var _sprite: AnimatedSprite2D = $Sprite


func setup(combatant: Combatant) -> void:
	unit = combatant
	position.x = unit.x
	_height = unit.data.height
	_sprite.sprite_frames = unit.data.frames
	_sprite.offset = -unit.data.foot
	_sprite.scale = Vector2.ONE * _height / unit.data.frame_height
	_sprite.play(&"run")
	# 같은 몬스터가 똑같이 움직이지 않게 시작 프레임을 흩뜨린다.
	_sprite.frame = randi() % _sprite.sprite_frames.get_frame_count(&"run")
	for box: StyleBoxFlat in [_bar_back, _bar_fill]:
		box.set_corner_radius_all(20)
	_bar_back.bg_color = NAVY
	_bar_fill.bg_color = unit.data.color


func _process(delta: float) -> void:
	if unit == null:
		return
	_time += delta
	_hurt_wait -= delta
	position.x = unit.x
	_shown_ratio = lerpf(_shown_ratio, unit.hp_ratio(), 1.0 - exp(-14.0 * delta))
	_update_loop()
	queue_redraw()


## 공격이나 피격 동작이 끝나면 달리기나 대기로 돌아간다.
func _update_loop() -> void:
	if _down:
		return
	var once: bool = not _sprite.sprite_frames.get_animation_loop(_sprite.animation)
	if once and _sprite.is_playing() and not running:
		return
	var next: StringName = &"run" if running else &"idle"
	if _sprite.animation != next:
		_sprite.play(next)


## 몸 가운데의 화면 위치. 투사체와 날아오는 그림의 목표점.
func body_position() -> Vector2:
	return global_position + Vector2(0, -_height * 0.5)


func top_position() -> Vector2:
	return global_position + Vector2(0, -_height - 64.0)


func muzzle_position() -> Vector2:
	var character := unit.data as CharacterData
	return global_position + character.muzzle if character != null else body_position()


func attack() -> void:
	if not _down:
		_sprite.stop()
		_sprite.play(&"attack")


func hurt() -> void:
	if _down or _hurt_wait > 0.0 or _sprite.animation == &"attack" and _sprite.is_playing():
		return
	_hurt_wait = HURT_GAP
	_sprite.play(&"hurt")


func flash(color: Color) -> void:
	_sprite.modulate = color
	create_tween().tween_property(_sprite, "modulate", Color.WHITE, 0.2)


## 몬스터: 쓰러진 뒤 사라진다.
func vanish() -> void:
	unit = null
	_down = true
	queue_redraw()
	_sprite.play(&"down")
	var tween: Tween = create_tween()
	tween.tween_interval(0.55)
	tween.tween_property(self, "modulate:a", 0.0, 0.3)
	tween.tween_callback(queue_free)


## 캐릭터: 쓰러져 있다가 부활하면 일어난다.
func set_down(down: bool) -> void:
	_down = down
	_sprite.play(&"down" if down else &"idle")


func _draw() -> void:
	if unit == null:
		return
	# 납작한 타원 그림자
	draw_set_transform(Vector2.ZERO, 0.0, Vector2(1.0, 0.16))
	draw_circle(Vector2.ZERO, clampf(_height * 0.3, 45.0, 170.0), Color(NAVY, 0.35))
	draw_set_transform(Vector2.ZERO)
	if not unit.is_alive():
		return
	if guarded:
		var center := Vector2(0, -_height * 0.5)
		var pulse: float = 0.75 + 0.25 * sin(_time * 6.0)
		draw_circle(center, _height * 0.62, Color(1.0, 0.957, 0.863, 0.1 * pulse))
		draw_arc(center, _height * 0.62, 0.0, TAU, 48, Color(0.949, 0.722, 0.294, 0.7 * pulse), 4.0, true)
	var bar := Rect2(Vector2(-BAR_SIZE.x / 2.0, -_height - 30.0), BAR_SIZE)
	draw_style_box(_bar_back, bar)
	var inner: Rect2 = bar.grow(-3.0)
	inner.size.x = maxf(inner.size.y, inner.size.x * _shown_ratio)
	draw_style_box(_bar_fill, inner)
