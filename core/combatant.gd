class_name Combatant
extends RefCounted
## 전투 중인 캐릭터나 몬스터 하나의 상태.

var data: UnitData
var is_hero: bool = false
var max_hp: float = 1.0
var hp: float = 1.0
var attack: float = 1.0
var attack_interval: float = 1.0
var cooldown: float = 0.0
## 공격 동작이 끝날 때까지 남은 시간. 이 동안에는 다른 공격을 시작하지 않는다.
var busy: float = 0.0
var coins: int = 0
var x: float = 0.0
var arrived: bool = false


func is_alive() -> bool:
	return hp > 0.0


func hp_ratio() -> float:
	return clampf(hp / max_hp, 0.0, 1.0)
