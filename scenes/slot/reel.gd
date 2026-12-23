class_name Reel
extends Node2D
## 릴 하나. 창이나 테두리 없이 그림만 위아래로 흐르며 끝에서 옅어진다.

const SPACING: float = 150.0
const SPEED: float = 1900.0
const FADE_DISTANCE: float = 150.0
const SYMBOL_SCALE: float = 0.55
const IDLE_ALPHA: float = 0.9
const GLOW: Shader = preload("res://scenes/slot/symbol_glow.gdshader")

var symbols: Array[SymbolData] = []

var _strip: Array[Sprite2D] = []
var _offset: float = 0.0
var _spinning: bool = false
var _time: float = 0.0
var _tween: Tween

## 멈춰 있을 때 보이는 가운데 그림
@onready var _center := _make_sprite()


func _ready() -> void:
	for i: int in 3:
		var sprite: Sprite2D = _make_sprite()
		sprite.visible = false
		sprite.scale.y *= 1.15
		_strip.append(sprite)


func _process(delta: float) -> void:
	_time += delta
	if _spinning:
		_offset += SPEED * delta
		for i: int in _strip.size():
			var y: float = fposmod(i * SPACING + _offset, SPACING * 3.0) - SPACING * 1.5
			if y < _strip[i].position.y:
				_strip[i].texture = symbols.pick_random().texture
			_strip[i].position.y = y
			_strip[i].modulate.a = clampf(1.0 - absf(y) / FADE_DISTANCE, 0.0, 1.0)
	elif _tween == null or not _tween.is_running():
		_center.position.y = sin(_time * 2.2 + position.x) * 5.0


func show_symbol(symbol: SymbolData) -> void:
	_center.texture = symbol.texture
	_center.modulate.a = IDLE_ALPHA


func start() -> void:
	_kill_tween()
	_spinning = true
	_center.visible = false
	for sprite: Sprite2D in _strip:
		sprite.texture = symbols.pick_random().texture
		sprite.visible = true


func stop(symbol: SymbolData) -> void:
	_spinning = false
	for sprite: Sprite2D in _strip:
		sprite.visible = false
	_center.texture = symbol.texture
	_center.visible = true
	_center.modulate = Color.WHITE
	_center.scale = Vector2.ONE * SYMBOL_SCALE
	_set_glow(0.0)
	_center.position.y = -70.0
	_kill_tween()
	_tween = create_tween()
	_tween.tween_property(_center, "position:y", 0.0, 0.22).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_BACK)


## 맞은 그림이 커지며 빛난다.
func celebrate(strong: bool) -> void:
	_kill_tween()
	_center.position.y = 0.0
	_tween = create_tween().set_parallel()
	_tween.tween_method(_set_glow, 0.0, 34.0 if strong else 20.0, 0.15)
	_tween.tween_property(_center, "scale", Vector2.ONE * SYMBOL_SCALE * (1.3 if strong else 1.12), 0.18).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_BACK)


func dim() -> void:
	_kill_tween()
	_tween = create_tween()
	_tween.tween_property(_center, "modulate:a", 0.45, 0.2)


## 그림이 캐릭터에게 날아간 뒤 제자리에 은은하게 돌아온다.
func fly_away() -> void:
	_kill_tween()
	_set_glow(0.0)
	_center.scale = Vector2.ONE * SYMBOL_SCALE
	_center.position.y = 0.0
	_center.modulate.a = 0.0
	_tween = create_tween()
	_tween.tween_interval(0.5)
	_tween.tween_property(_center, "modulate:a", IDLE_ALPHA, 0.3)


func rest() -> void:
	_kill_tween()
	_tween = create_tween()
	_tween.tween_property(_center, "modulate:a", IDLE_ALPHA, 0.2)


func _set_glow(size: float) -> void:
	(_center.material as ShaderMaterial).set_shader_parameter("glow_size", size)


func _kill_tween() -> void:
	if _tween != null:
		_tween.kill()


func _make_sprite() -> Sprite2D:
	var sprite := Sprite2D.new()
	sprite.scale = Vector2.ONE * SYMBOL_SCALE
	var material_with_glow := ShaderMaterial.new()
	material_with_glow.shader = GLOW
	sprite.material = material_with_glow
	add_child(sprite)
	return sprite
