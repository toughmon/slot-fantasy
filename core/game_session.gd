class_name GameSession
extends RefCounted
## 전투와 슬롯을 함께 진행시킨다.

var battle: BattleState
var slot: SlotMachine


func _init(data: GameData, random_seed: int = -1) -> void:
	battle = BattleState.new(data, random_seed)
	slot = SlotMachine.new(SlotLogic.new(data.slot_table, random_seed))
	slot.effect_triggered.connect(battle.apply_slot_result)


func tick(delta: float) -> void:
	battle.tick(delta)
	slot.tick(delta)
