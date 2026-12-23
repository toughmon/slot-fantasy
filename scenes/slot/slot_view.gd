class_name SlotView
extends Node2D
## 배경판 없이 화면 위에 떠 있는 슬롯과 행운 게이지.

## 맞은 그림 하나가 날아가기 시작한다.
signal symbol_launched(symbol: SymbolData, from: Vector2, time: float)

## 릴이 하나씩 멈추는 간격(초)
const STOP_GAP: float = 0.3
## 맞은 그림이 빛난 뒤 날아가기까지(초)
const CELEBRATE_TIME: float = 0.28
## 뒤에 멈추는 릴일수록 멈추는 소리가 높아진다.
const STOP_PITCH: float = 0.09

@export var gem_full: Texture2D
@export var gem_empty: Texture2D

var _machine: SlotMachine
var _gems: Array[Sprite2D] = []
var _sequence: Tween

@onready var _reels: Array[Reel] = [$Reel1, $Reel2, $Reel3]
@onready var _luck: Node2D = $Luck


func setup(machine: SlotMachine) -> void:
	_machine = machine
	var symbols: Array[SymbolData] = machine.logic.table.symbols
	for i: int in _reels.size():
		_reels[i].symbols = symbols
		_reels[i].show_symbol(symbols[i])
	var count: int = machine.logic.table.luck_max
	for i: int in count:
		var gem := Sprite2D.new()
		gem.scale = Vector2.ONE * 0.5
		gem.position.x = (i - (count - 1) / 2.0) * 43.0
		_luck.add_child(gem)
		_gems.append(gem)
	_show_luck()
	machine.spin_started.connect(_on_spin_started)
	machine.spin_stopped.connect(_on_spin_stopped)


func _on_spin_started(result: SlotResult) -> void:
	if result.match_count == 3:
		_show_luck()
	if _sequence != null:
		_sequence.kill()
	_sequence = create_tween().set_parallel()
	Sound.play(&"reel_spin")
	for i: int in _reels.size():
		_reels[i].start()
		var wait: float = _machine.logic.table.spin_time - (_reels.size() - 1 - i) * STOP_GAP
		_sequence.tween_callback(func() -> void:
			_reels[i].stop(result.reels[i])
			Sound.play(&"reel_stop", 0.0, 1.0 + i * STOP_PITCH)).set_delay(wait - 0.02)


func _on_spin_stopped(result: SlotResult) -> void:
	_show_luck()
	if result.symbol == null:
		for reel: Reel in _reels:
			reel.rest()
		return
	Sound.play(&"match_three" if result.match_count == 3 else &"match_two")
	var flight: float = _machine.logic.table.effect_delay - CELEBRATE_TIME
	if _sequence != null:
		_sequence.kill()
	_sequence = create_tween().set_parallel()
	for i: int in _reels.size():
		if result.is_hit(i):
			_reels[i].celebrate(result.match_count == 3)
			_sequence.tween_callback(func() -> void:
				symbol_launched.emit(result.symbol, _reels[i].global_position, flight)
				_reels[i].fly_away()).set_delay(CELEBRATE_TIME)
		else:
			_reels[i].dim()
			_sequence.tween_callback(_reels[i].rest).set_delay(1.0)


func _show_luck() -> void:
	for i: int in _gems.size():
		var filled: bool = i < _machine.logic.luck
		var texture: Texture2D = gem_full if filled else gem_empty
		if _gems[i].texture == texture:
			continue
		_gems[i].texture = texture
		_gems[i].modulate.a = 1.0 if filled else 0.85
		if filled:
			Sound.play(&"luck", 0.0, 1.0 + i * 0.05)
			_gems[i].scale = Vector2.ONE * 0.85
			create_tween().tween_property(_gems[i], "scale", Vector2.ONE * 0.5, 0.3).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_BACK)
