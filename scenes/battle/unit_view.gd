class_name UnitView
extends Node2D
## 캐릭터나 몬스터 하나를 그린다. 원점은 발 위치.

## 달리는 발이 땅에 닿았다.
signal stepped

const INK := Color("0d0a09")
const BAR_BACK := Color("231e1c")
const BAR_EDGE := Color("6b5b4a")
const BAR_FILL := Color("a93f28")
const BAR_LOST := Color("f0ddb4")
const BAR_SIZE := Vector2(90, 9)
## 연달아 맞을 때 피격 동작을 다시 하기까지(초)
const HURT_GAP: float = 0.4
## 다시 환하게 번쩍이기까지(초)
const FLASH_GAP: float = 0.35
const FLASH: Shader = preload("res://scenes/battle/flash.gdshader")
## 밀려났다가 제자리로 돌아오는 용수철의 세기
const PUSH_SPRING: float = 21.0
## 이 키의 몬스터를 기준으로 클수록 덜 밀린다.
const PUSH_HEIGHT: float = 190.0
## 공격을 피할 때 물러서는 거리(px)
const DODGE_STEP: float = 34.0
## 달리기 동작을 가장 빠르게 돌리는 배율. 더 빠르면 종종걸음처럼 보인다.
const MAX_STRIDE: float = 1.5

var unit: Combatant
## 땅을 딛고 나아가는 빠르기 (BattleState.pace)
var pace: float = 0.0
var running: bool:
	get:
		return absf(pace) > 0.05
var guarded: bool = false

var _shown_ratio: float = 1.0
## 방금 깎인 만큼을 잠깐 밝게 남긴다.
var _lost_ratio: float = 1.0
var _lost_wait: float = 0.0
var _push: float = 0.0
var _push_speed: float = 0.0
var _freeze_left: float = 0.0
var _base_scale: Vector2 = Vector2.ONE
var _flash := ShaderMaterial.new()
var _flash_tween: Tween
var _flash_wait: float = 0.0
var _height: float = 0.0
var _hurt_wait: float = 0.0
var _down: bool = false
var _time: float = 0.0

@onready var _sprite: AnimatedSprite2D = $Sprite
@onready var _dust: CPUParticles2D = $Dust


func setup(combatant: Combatant) -> void:
	unit = combatant
	position.x = unit.x
	_height = unit.data.height
	_sprite.sprite_frames = unit.data.frames
	_sprite.offset = -unit.data.foot
	_base_scale = Vector2.ONE * _height / unit.data.frame_height
	_sprite.scale = _base_scale
	_flash.shader = FLASH
	_sprite.material = _flash
	_sprite.frame_changed.connect(_on_frame_changed)
	_sprite.play(&"run")
	# 같은 몬스터가 똑같이 움직이지 않게 시작 프레임을 흩뜨린다.
	_sprite.frame = randi() % _sprite.sprite_frames.get_frame_count(&"run")


func _process(delta: float) -> void:
	_react(delta)
	if unit == null:
		return
	_time += delta
	_hurt_wait -= delta
	position.x = unit.x
	_shown_ratio = lerpf(_shown_ratio, unit.hp_ratio(), 1.0 - exp(-26.0 * delta))
	_lost_wait -= delta
	if _lost_wait <= 0.0 or _lost_ratio < _shown_ratio:
		_lost_ratio = maxf(_shown_ratio, move_toward(_lost_ratio, _shown_ratio, 1.6 * delta))
	_update_loop()
	_dust.emitting = running and unit.data.id != &"wraith"
	_dust.speed_scale = maxf(1.0, absf(pace))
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
		if running:
			# 셋이 발을 똑같이 맞춰 뛰지 않게 한다.
			_sprite.frame = randi() % _sprite.sprite_frames.get_frame_count(next)
	# 나아가는 만큼 발을 굴러 땅에서 미끄러지지 않게 한다.
	var stride: float = clampf(pace, -MAX_STRIDE, MAX_STRIDE)
	if running and not is_equal_approx(_sprite.get_playing_speed(), stride):
		_sprite.play(&"run", stride)


## 몸 가운데의 화면 위치. 투사체와 날아오는 그림의 목표점.
func body_position() -> Vector2:
	return global_position + Vector2(0, -_height * 0.5)


## 무기가 닿는 지점: 몸 앞쪽에서 조금씩 어긋난다. 캐릭터는 오른쪽, 몬스터는 왼쪽이 앞이다. 방패가 있으면 방패로 막는다.
func hit_position() -> Vector2:
	var character := unit.data as CharacterData
	if character != null and character.guard_point != Vector2.ZERO:
		return global_position + character.guard_point + Vector2(randf_range(-8.0, 12.0), randf_range(-0.10, 0.10) * _height)
	return body_position() + Vector2(-_back() * _height * 0.16, randf_range(-0.12, 0.10) * _height)


## 뒤로 물러서는 방향
func _back() -> float:
	return -1.0 if unit.is_hero else 1.0


func top_position() -> Vector2:
	return global_position + Vector2(0, -_height - 64.0)


func muzzle_position() -> Vector2:
	var character := unit.data as CharacterData
	return global_position + character.muzzle if character != null else body_position()


## 스킬 동작에서 힘이 모이는 지점
func skill_position() -> Vector2:
	return global_position + (unit.data as CharacterData).skill_point


## 연타 스킬은 따로 만든 동작이 있으면 그것을 쓴다. speed는 동작의 빠르기
func attack(skill: SkillData = null, speed: float = 1.0) -> void:
	if _down:
		return
	var volley: bool = skill != null and skill.hits > 1 and _sprite.sprite_frames.has_animation(&"skill")
	_sprite.stop()
	_sprite.play(&"skill" if volley else &"attack", speed)


## 때리고 맞는 순간 아주 잠깐 멈춰 무게를 싣는다.
func freeze(seconds: float) -> void:
	_freeze_left = maxf(_freeze_left, seconds)
	_sprite.speed_scale = 0.0


## 맞은 반응: 번쩍이고 뒤로 밀리며 젖혀진다. strength는 밀리는 거리(px), glare는 번쩍이는 세기
func struck(strength: float, color: Color, glare: float = 0.95) -> void:
	hurt()
	_lost_wait = 0.22
	_push_speed += _back() * strength * clampf(PUSH_HEIGHT / _height, 0.35, 1.0) * PUSH_SPRING * exp(1.0)
	_flash.set_shader_parameter(&"color", color.lerp(Color.WHITE, 0.72))
	# 셋이 연달아 때려도 계속 하얗게 깜빡이지 않게, 잇따른 번쩍임은 약하게 한다.
	var peak: float = minf(0.35, glare) if _flash_wait > 0.0 else glare
	_flash_wait = FLASH_GAP
	if _flash_tween != null:
		_flash_tween.kill()
	_flash_tween = create_tween()
	_flash_tween.tween_method(_set_flash, peak, peak * 0.85, 0.05)
	_flash_tween.tween_method(_set_flash, peak * 0.55, 0.0, 0.14)


## 공격을 피하며 뒤로 살짝 물러선다.
func dodge() -> void:
	_push_speed += _back() * DODGE_STEP * PUSH_SPRING * exp(1.0)


## 화살이 잠시 박혀 있다가 사라진다.
func stick(texture: Texture2D, size: float, angle: float = 0.0) -> void:
	var arrow := Sprite2D.new()
	arrow.texture = texture
	arrow.offset.x = -texture.get_width() * 0.36
	arrow.rotation = angle + randf_range(-0.16, 0.22)
	arrow.scale = Vector2.ONE * size / _base_scale
	_sprite.add_child(arrow)
	arrow.global_position = hit_position()
	var tween: Tween = arrow.create_tween()
	tween.tween_interval(0.9)
	tween.tween_property(arrow, "modulate:a", 0.0, 0.25)
	tween.tween_callback(arrow.queue_free)


## 달리기 동작은 한 바퀴에 두 번, 처음과 가운데 프레임에서 발을 디딘다.
func _on_frame_changed() -> void:
	if running and _sprite.animation == &"run" and _sprite.frame % (_sprite.sprite_frames.get_frame_count(&"run") / 2) == 0:
		stepped.emit()


func _set_flash(amount: float) -> void:
	_flash.set_shader_parameter(&"amount", amount)


func _react(delta: float) -> void:
	_flash_wait -= delta
	if _freeze_left > 0.0:
		_freeze_left -= delta
		# 멈춘 동안에는 밀리지 않고 부르르 떤다.
		_sprite.position.x = _push + (randf_range(-5.0, 5.0) if _push_speed != 0.0 else 0.0)
		if _freeze_left > 0.0:
			return
		_sprite.speed_scale = 1.0
	# 출렁이지 않고 돌아오는 용수철. 화면 주사율이 달라도 밀리는 거리가 같다.
	var pull: float = (_push_speed + PUSH_SPRING * _push) * delta
	var fade: float = exp(-PUSH_SPRING * delta)
	_push = (_push + pull) * fade
	_push_speed = (_push_speed - PUSH_SPRING * pull) * fade
	_sprite.position.x = _push
	_sprite.rotation = clampf(_push * 0.0042, -0.3, 0.3)
	_sprite.scale = _base_scale * Vector2(1.0 - absf(_push) * 0.0016, 1.0 + absf(_push) * 0.0010)


func hurt() -> void:
	if _down or _hurt_wait > 0.0 or _sprite.animation in [&"attack", &"skill"] and _sprite.is_playing():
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
	_dust.emitting = false
	queue_redraw()
	_sprite.play(&"down")
	for arrow: Node in _sprite.get_children():
		arrow.queue_free()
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
	draw_circle(Vector2.ZERO, clampf(_height * 0.42, 80.0, 190.0), Color(INK, 0.30))
	draw_circle(Vector2.ZERO, clampf(_height * 0.28, 50.0, 130.0), Color(INK, 0.35))
	draw_set_transform(Vector2.ZERO)
	if not unit.is_alive():
		return
	if guarded:
		var center := Vector2(0, -_height * 0.5)
		var pulse: float = 0.75 + 0.25 * sin(_time * 6.0)
		draw_circle(center, _height * 0.55, Color(0.80, 0.42, 0.26, 0.07 * pulse))
		draw_arc(center, _height * 0.55, _time * 0.6, _time * 0.6 + TAU * 0.82, 48, Color(0.85, 0.55, 0.36, 0.35 * pulse), 2.0, true)
	var bar := Rect2(Vector2(-BAR_SIZE.x / 2.0, -_height - 30.0), BAR_SIZE)
	draw_rect(bar.grow(1.5), INK)
	draw_rect(bar, BAR_BACK)
	draw_rect(Rect2(bar.position, Vector2(bar.size.x * _lost_ratio, bar.size.y)), BAR_LOST)
	draw_rect(Rect2(bar.position, Vector2(bar.size.x * _shown_ratio, bar.size.y)), BAR_FILL)
	draw_rect(Rect2(bar.position, Vector2(bar.size.x * _shown_ratio, 2.5)), BAR_FILL.lightened(0.25))
	draw_rect(bar.grow(1.5), Color(BAR_EDGE, 0.7), false, 1.0)
