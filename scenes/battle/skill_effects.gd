class_name SkillEffects
extends Node2D
## 슬롯이 맞았을 때 나가는 스킬: 왼쪽에서 오른쪽으로 쏟아지는 불덩이, 수직으로 내리꽂히는 빛의 화살, 날아가는 검기.
## 맞는 시각은 SkillData.hit_time()과 같다. 슬롯 그림을 가리지 않게 슬롯보다 뒤에 그린다.

## 화면을 흔들어 달라
signal shook(strength: float)

const FIREBALL: Texture2D = preload("res://assets/images/effects/skill_fireball.png")
const BLAST: Texture2D = preload("res://assets/images/effects/skill_blast.png")
const WAVE: Texture2D = preload("res://assets/images/effects/skill_wave.png")
const ARROW: Texture2D = preload("res://assets/images/effects/skill_arrow.png")
const FIRE := Color("ff7a26")
const LIGHT := Color("ffcf78")
const CRIMSON := Color("ff3b22")

## 불덩이가 날아드는 방향과 거리, 걸리는 시간
const FALL_WAY := Vector2(0.55, 0.835)
const FALL_LENGTH: float = 1350.0
const FALL_TIME: float = 0.5
## 빛의 화살이 떨어지는 거리와 시간
const RAIN_LENGTH: float = 1300.0
const RAIN_TIME: float = 0.22
## 궁수가 연달아 시위를 놓는 간격 (tools/dark/archer.py의 7프레임)
const VOLLEY_GAP: float = 7.0 / 30.0
## 검기가 칼을 떠나 맨 앞 몬스터에 닿기까지(초)
const WAVE_LEAD: float = 0.13
## 연달아 나가는 검기의 크기와 기울기. 마지막이 가장 크다.
const WAVE_SHAPES: Array[Vector2] = [Vector2(0.72, -0.20), Vector2(0.76, 0.22), Vector2(1.22, 0.0)]

var _glow := GradientTexture2D.new()
var _light := CanvasItemMaterial.new()


func _ready() -> void:
	var gradient := Gradient.new()
	gradient.colors = PackedColorArray([Color.WHITE, Color(1, 1, 1, 0.45), Color(1, 1, 1, 0)])
	gradient.offsets = PackedFloat32Array([0.0, 0.32, 1.0])
	_glow.gradient = gradient
	_glow.fill = GradientTexture2D.FILL_RADIAL
	_glow.fill_from = Vector2(0.5, 0.5)
	_glow.fill_to = Vector2(1.0, 0.5)
	_glow.width = 128
	_glow.height = 128
	_light.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD


## targets는 앞에 선 몬스터부터. ground는 땅의 화면 높이.
func play(skill: SkillData, caster: UnitView, targets: Array[UnitView], ground: float) -> void:
	if targets.is_empty():
		return
	match skill.visual:
		&"fire_rain":
			_fire_rain(skill, caster, targets, ground)
		&"arrow_rain":
			_arrow_rain(skill, caster, targets, ground)
		&"wave":
			_waves(skill, caster, targets, ground)


# ---- 마법사: 쏟아지는 불덩이 ----

func _fire_rain(skill: SkillData, caster: UnitView, targets: Array[UnitView], ground: float) -> void:
	var front: float = targets[0].global_position.x
	var right: float = maxf(targets[-1].global_position.x + 220.0, get_viewport_rect().size.x - 60.0)
	var release: float = skill.impact_delay - FALL_TIME
	# 큰 스킬은 지팡이를 치켜들고, 작은 스킬은 앞으로 뻗는다.
	_later(release - 0.05, func() -> void:
		var crystal: Vector2 = caster.skill_position() if skill.grand else caster.muzzle_position()
		_flare(crystal, 420.0 if skill.grand else 260.0, Color("8a5cff"), 0.4)
		_flare(crystal, 220.0, FIRE, 0.5))
	var fillers: int = 9 if skill.grand else 7
	for index: int in skill.hits:
		# 몬스터마다 한 발씩 정확히 떨어지고, 사이사이를 작은 불덩이가 메운다.
		for target: UnitView in targets:
			var at := Vector2(target.global_position.x, ground)
			_later(skill.hit_time(index, at.x - front) - FALL_TIME, _drop_fire.bind(at, randf_range(0.95, 1.15) if skill.grand else 0.85, weakref(target)))
		for i: int in fillers:
			var x: float = lerpf(front - 90.0, right, (i + randf()) / fillers)
			var time: float = skill.hit_time(index, x - front) + randf_range(-0.05, 0.10)
			_later(time - FALL_TIME, _drop_fire.bind(Vector2(x, ground + randf_range(-26.0, 52.0)), randf_range(0.42, 0.78), weakref(null)))


## tracked는 따라갈 몬스터. 떨어지는 사이 쓰러져 사라졌으면 그 자리에 떨어진다.
func _drop_fire(at: Vector2, size: float, tracked: WeakRef) -> void:
	var goal: Array[Vector2] = [at]
	var ball: Sprite2D = _sprite(FIREBALL, at, size)
	ball.hframes = 4
	ball.vframes = 2
	# 불덩이 머리의 앞쪽이 떨어질 자리에 닿는다.
	ball.offset.x = -198.0
	ball.rotation = FALL_WAY.angle()
	var halo: Sprite2D = _shine(at, 210.0 * size, FIRE)
	halo.modulate.a = 0.55
	var phase: int = randi() % 8
	var move := func(t: float) -> void:
		var target := tracked.get_ref() as UnitView
		if target != null:
			goal[0].x = target.global_position.x
		ball.position = goal[0] - FALL_WAY * FALL_LENGTH * (1.0 - t)
		ball.frame = (phase + int(t * FALL_TIME * 26.0)) % 8
		halo.position = ball.position - FALL_WAY * 40.0 * size
	move.call(0.0)
	Sound.play(&"fire_fall")
	var tween: Tween = create_tween()
	tween.tween_method(move, 0.0, 1.0, FALL_TIME)
	tween.tween_callback(func() -> void:
		ball.queue_free()
		halo.queue_free()
		_explode(goal[0], size))


func _explode(at: Vector2, size: float) -> void:
	var fire: Sprite2D = _sprite(BLAST, at, size * 1.2)
	fire.hframes = 4
	fire.vframes = 3
	fire.offset = Vector2(0.0, -140.0)
	fire.flip_h = randf() < 0.5
	_flare(at + Vector2(0, -70.0 * size), 330.0 * size, FIRE, 0.36)
	# 땅에 번지는 불빛
	var floor_light: Sprite2D = _shine(at, 300.0 * size, Color("c8481a"))
	floor_light.scale.y *= 0.22
	_fade(floor_light, 0.7)
	var tween: Tween = create_tween()
	tween.tween_method(func(f: float) -> void: fire.frame = mini(11, int(f)), 0.0, 12.0, 0.52)
	tween.tween_callback(fire.queue_free)
	Sound.play(&"fire_hit", 0.0, 1.25 - 0.3 * size)
	shook.emit(13.0 * size)


# ---- 궁수: 빛의 화살비 ----

func _arrow_rain(skill: SkillData, caster: UnitView, targets: Array[UnitView], ground: float) -> void:
	var windup: float = caster.unit.data.attack_windup
	for i: int in 3:
		_later(windup + i * VOLLEY_GAP, _shoot_up.bind(caster, 5 if skill.grand else 2))
	var left: float = targets[0].global_position.x - 170.0
	var right: float = targets[-1].global_position.x + 190.0
	var length: float = (skill.hits - 1) * skill.hit_gap
	_later(skill.impact_delay - 0.3, _pillar.bind((left + right) / 2.0, right - left, length + 0.5, 0.55 if skill.grand else 0.32))
	if skill.grand:
		Sound.play(&"arrow_rain", skill.impact_delay - RAIN_TIME)
	for index: int in skill.hits:
		for target: UnitView in targets:
			_later(skill.hit_time(index, 0.0) - RAIN_TIME, _drop_arrow.bind(target.body_position() + Vector2(randf_range(-46.0, 46.0), randf_range(-20.0, 40.0)), 0.62, weakref(target)))
	for i: int in (110 if skill.grand else 22):
		var at := Vector2(randf_range(left, right), ground + randf_range(-24.0, 58.0))
		_later(skill.impact_delay - RAIN_TIME - 0.1 + randf() * (length + 0.3), _drop_arrow.bind(at, randf_range(0.36, 0.6), null))


func _shoot_up(caster: UnitView, count: int) -> void:
	if not is_instance_valid(caster):
		return
	var from: Vector2 = caster.skill_position()
	_flare(from, 230.0, LIGHT, 0.25)
	Sound.play(&"light_shot")
	for i: int in count:
		var way: Vector2 = Vector2.from_angle(deg_to_rad(-48.0 + (i - (count - 1) / 2.0) * 6.0))
		var arrow: Sprite2D = _light_arrow(from, 0.5, way.angle())
		var tween: Tween = create_tween()
		tween.tween_property(arrow, "position", from + way * 1500.0, 0.32)
		tween.tween_callback(arrow.queue_free)


## tracked가 null이면 땅에 꽂힌다.
func _drop_arrow(at: Vector2, size: float, tracked: WeakRef) -> void:
	var goal: Array[Vector2] = [at]
	var aimed: UnitView = null if tracked == null else tracked.get_ref() as UnitView
	var shift: float = 0.0 if aimed == null else at.x - aimed.global_position.x
	var follow: WeakRef = weakref(aimed)
	var in_ground: bool = tracked == null
	var arrow: Sprite2D = _light_arrow(at, size, PI / 2.0)
	var move := func(t: float) -> void:
		var target := follow.get_ref() as UnitView
		if target != null:
			goal[0].x = target.global_position.x + shift
		arrow.position = goal[0] - Vector2(0, RAIN_LENGTH * (1.0 - t))
	move.call(0.0)
	var tween: Tween = create_tween()
	tween.tween_method(move, 0.0, 1.0, RAIN_TIME)
	tween.tween_callback(func() -> void:
		_flare(goal[0], 120.0 * size, LIGHT, 0.22)
		if in_ground:
			var ripple: Sprite2D = _shine(goal[0], 130.0 * size, LIGHT)
			ripple.scale.y *= 0.2
			_fade(ripple, 0.35))
	# 꽂힌 채 빛이 사그라든다.
	tween.tween_property(arrow, "modulate:a", 0.0, 0.3).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
	tween.parallel().tween_property(arrow, "scale:y", size * 0.35, 0.3)
	tween.tween_callback(arrow.queue_free)


func _light_arrow(at: Vector2, size: float, angle: float) -> Sprite2D:
	var arrow: Sprite2D = _sprite(ARROW, at, size)
	arrow.offset.x = -346.0
	arrow.rotation = angle
	arrow.material = _light
	return arrow


## 하늘에서 내려오는 빛기둥
func _pillar(x: float, width: float, time: float, strength: float) -> void:
	var light: Sprite2D = _shine(Vector2(x, 420.0), 100.0, LIGHT.darkened(0.35))
	light.scale = Vector2(width * 1.25, 1900.0) / 128.0
	light.modulate.a = 0.0
	var tween: Tween = create_tween()
	tween.tween_property(light, "modulate:a", strength, 0.25)
	tween.tween_interval(time)
	tween.tween_property(light, "modulate:a", 0.0, 0.35)
	tween.tween_callback(light.queue_free)


# ---- 기사: 날아가는 검기 ----

func _waves(skill: SkillData, caster: UnitView, targets: Array[UnitView], ground: float) -> void:
	var start: float = targets[0].global_position.x - WAVE_LEAD * skill.sweep_speed
	for index: int in skill.hits:
		var shape: Vector2 = WAVE_SHAPES[index] if skill.grand else Vector2(0.78, -0.08)
		var last: bool = skill.grand and index == skill.hits - 1
		var launch: float = skill.hit_time(index, 0.0) - WAVE_LEAD
		if last:
			_later(launch - 0.34, _gather.bind(caster))
		_later(launch, _launch_wave.bind(Vector2(start, ground - 292.0 * shape.x), shape, skill.sweep_speed, index % 2 == 1, last))


## 큰 검기를 날리기 전 칼에 빛이 모인다.
func _gather(caster: UnitView) -> void:
	if not is_instance_valid(caster):
		return
	var at: Vector2 = caster.skill_position()
	for i: int in 16:
		var spark: Sprite2D = _shine(at + Vector2.from_angle(randf() * TAU) * randf_range(150.0, 330.0), 26.0, CRIMSON.lerp(LIGHT, randf()))
		var tween: Tween = create_tween()
		tween.tween_interval(randf() * 0.12)
		tween.tween_property(spark, "position", at, 0.2).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
		tween.tween_callback(spark.queue_free)
	var core: Sprite2D = _shine(at, 40.0, CRIMSON)
	var grow: Tween = create_tween()
	grow.tween_property(core, "scale", Vector2.ONE * 3.4, 0.33).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_CUBIC)
	grow.tween_callback(core.queue_free)


func _launch_wave(from: Vector2, shape: Vector2, speed: float, flipped: bool, last: bool) -> void:
	var size: float = shape.x
	var halo: Sprite2D = _shine(from, 100.0, CRIMSON)
	halo.scale = Vector2(5.2, 6.4) * size
	halo.modulate.a = 0.6
	var blade: Sprite2D = _sprite(WAVE, from, size)
	blade.hframes = 3
	blade.vframes = 2
	# 위치는 검기의 앞날이다.
	blade.offset.x = -282.0
	blade.rotation = shape.y
	blade.flip_v = flipped
	var sparks: CPUParticles2D = _ground_sparks(size, last)
	var ground: float = from.y + 292.0 * size
	var distance: float = get_viewport_rect().size.x + 560.0 * size - from.x
	var time: float = distance / speed
	var ghost_at: Array[float] = [0.0]
	var move := func(t: float) -> void:
		blade.position.x = from.x + distance * t
		blade.frame = int(t * time * 24.0) % 6
		blade.scale = Vector2.ONE * size * (0.55 + 0.45 * minf(1.0, t * time / 0.09))
		halo.position = blade.position + Vector2(-90.0 * size, 0)
		sparks.position = Vector2(blade.position.x - 60.0 * size, ground)
		if t * time >= ghost_at[0]:
			ghost_at[0] += 0.034
			_ghost(blade)
	move.call(0.0)
	var tween: Tween = create_tween()
	tween.tween_method(move, 0.0, 1.0, time)
	tween.tween_callback(func() -> void:
		blade.queue_free()
		halo.queue_free()
		sparks.emitting = false)
	tween.tween_interval(sparks.lifetime)
	tween.tween_callback(sparks.queue_free)
	_flare(from, 620.0 * size, CRIMSON, 0.3)
	_flare(from, 300.0 * size, LIGHT, 0.2)
	if last:
		_flash()
	Sound.play(&"wave_big" if last else &"wave_shot")
	shook.emit(18.0 if last else 9.0)


## 지나간 자리에 남는 잔상
func _ghost(blade: Sprite2D) -> void:
	var ghost: Sprite2D = _sprite(WAVE, blade.position, 1.0)
	move_child(ghost, blade.get_index())
	ghost.hframes = 3
	ghost.vframes = 2
	ghost.frame = blade.frame
	ghost.offset = blade.offset
	ghost.rotation = blade.rotation
	ghost.flip_v = blade.flip_v
	ghost.scale = blade.scale
	ghost.material = _light
	ghost.modulate = Color(0.9, 0.26, 0.16, 0.42)
	var tween: Tween = create_tween().set_parallel()
	tween.tween_property(ghost, "modulate:a", 0.0, 0.26)
	tween.tween_property(ghost, "scale:y", blade.scale.y * 0.86, 0.26)
	tween.chain().tween_callback(ghost.queue_free)


## 검기가 땅을 긁으며 튀는 불티
func _ground_sparks(size: float, many: bool) -> CPUParticles2D:
	var sparks := CPUParticles2D.new()
	sparks.texture = _glow
	sparks.material = _light
	sparks.local_coords = false
	sparks.amount = 90 if many else 40
	sparks.lifetime = 0.55
	sparks.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	sparks.emission_rect_extents = Vector2(50.0 * size, 8.0)
	sparks.direction = Vector2(-0.5, -1.0)
	sparks.spread = 38.0
	sparks.initial_velocity_min = 260.0 * size
	sparks.initial_velocity_max = 820.0 * size
	sparks.gravity = Vector2(0, 1500)
	sparks.scale_amount_min = 0.06
	sparks.scale_amount_max = 0.22
	sparks.color = Color("ff8a3c")
	var fade := Gradient.new()
	fade.colors = PackedColorArray([Color.WHITE, Color(1.0, 0.45, 0.25, 0.9), Color(0.6, 0.1, 0.05, 0.0)])
	fade.offsets = PackedFloat32Array([0.0, 0.4, 1.0])
	sparks.color_ramp = fade
	add_child(sparks)
	return sparks


## 화면 전체가 한순간 붉게 번쩍인다.
func _flash() -> void:
	var sheet := ColorRect.new()
	sheet.color = Color(1.0, 0.42, 0.26, 0.34)
	sheet.material = _light
	sheet.size = get_viewport_rect().size
	sheet.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(sheet)
	var tween: Tween = create_tween()
	tween.tween_property(sheet, "color:a", 0.0, 0.22)
	tween.tween_callback(sheet.queue_free)


# ---- 함께 쓰는 것 ----

## 확 커졌다가 사그라드는 빛
func _flare(at: Vector2, radius: float, color: Color, time: float) -> void:
	var light: Sprite2D = _shine(at, radius * 0.35, color)
	create_tween().tween_property(light, "scale", Vector2.ONE * radius / 64.0, time * 0.45).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)
	_fade(light, time)


func _fade(light: Sprite2D, time: float) -> void:
	var tween: Tween = create_tween()
	tween.tween_property(light, "modulate:a", 0.0, time).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
	tween.tween_callback(light.queue_free)


func _shine(at: Vector2, radius: float, color: Color) -> Sprite2D:
	var light: Sprite2D = _sprite(_glow, at, radius / 64.0)
	light.material = _light
	light.modulate = color
	return light


func _sprite(texture: Texture2D, at: Vector2, size: float) -> Sprite2D:
	var sprite := Sprite2D.new()
	sprite.texture = texture
	sprite.position = at
	sprite.scale = Vector2.ONE * size
	add_child(sprite)
	return sprite


func _later(delay: float, action: Callable) -> void:
	var tween: Tween = create_tween()
	tween.tween_interval(maxf(0.001, delay))
	tween.tween_callback(action)
