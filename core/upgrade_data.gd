class_name UpgradeData
extends Resource
## 강화할 수 있는 능력치 하나. 수치는 data/game_data.tres에서 조정한다.

enum Currency { COINS, STONES }

## CharacterData와 Combatant에 같은 이름으로 있는 능력치
@export var stat: StringName = &""
@export var display_name: String = ""
@export var currency: Currency = Currency.COINS
## 한 번 올릴 때 늘어나는 양
@export var gain: float = 0.05
## 참이면 지금 값의 gain배만큼, 거짓이면 gain을 그대로 더한다.
@export var compound: bool = true
## 올릴 수 있는 횟수. 0이면 제한 없음
@export var max_level: int = 0
@export var base_cost: int = 1
## 올릴 때마다 비용에 곱하는 값과 더하는 값
@export var cost_growth: float = 1.0
@export var cost_step: int = 0
## 화면에 백분율로 보여 준다.
@export var percent: bool = false


## level은 지금까지 올린 횟수
func value_at(base: float, level: int) -> float:
	return base * pow(1.0 + gain, level) if compound else base + gain * level


## level번 올린 상태에서 한 번 더 올리는 비용
func cost_at(level: int) -> int:
	return roundi(base_cost * pow(cost_growth, level)) + cost_step * level


func is_max(level: int) -> bool:
	return max_level > 0 and level >= max_level
