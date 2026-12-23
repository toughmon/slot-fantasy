class_name SlotMachine
extends RefCounted
## 슬롯이 언제 돌고 멈추는지 관리한다.

signal spin_started(result: SlotResult)
signal spin_stopped(result: SlotResult)
## 맞은 그림이 날아가 도착한 순간
signal effect_triggered(result: SlotResult)

enum Phase { WAITING, SPINNING, FLYING }

var logic: SlotLogic
var phase: Phase = Phase.WAITING

var _until_spin: float = 1.0
var _phase_left: float = 0.0
var _result: SlotResult
var _forced: SlotResult


func _init(slot_logic: SlotLogic) -> void:
	logic = slot_logic


func tick(delta: float) -> void:
	_until_spin -= delta
	match phase:
		Phase.WAITING:
			if _until_spin <= 0.0:
				_start_spin()
		Phase.SPINNING:
			_phase_left -= delta
			if _phase_left <= 0.0:
				_stop_spin()
		Phase.FLYING:
			_phase_left -= delta
			if _phase_left <= 0.0:
				phase = Phase.WAITING
				effect_triggered.emit(_result)


## 다음 스핀을 정해진 결과로 바로 돌린다. 개발 중 연출 확인용.
func force(symbol: SymbolData, match_count: int) -> void:
	_forced = logic.make_result(symbol, match_count)
	_until_spin = 0.0


func _start_spin() -> void:
	_until_spin = logic.table.spin_interval
	_result = _forced if _forced != null else logic.spin()
	_forced = null
	phase = Phase.SPINNING
	_phase_left = logic.table.spin_time
	spin_started.emit(_result)


func _stop_spin() -> void:
	if _result.symbol != null:
		phase = Phase.FLYING
		_phase_left = logic.table.effect_delay
	else:
		phase = Phase.WAITING
	spin_stopped.emit(_result)
