class_name Combatant
extends RefCounted
## 전투 중인 캐릭터나 몬스터 하나의 상태.

var data: UnitData
var is_hero: bool = false
var max_hp: float = 1.0
var hp: float = 1.0
var attack: float = 1.0
var skill_attack: float = 1.0
var defense: float = 0.0
var skill_defense: float = 0.0
var attack_interval: float = 1.0
## 1이면 원래 빠르기. 공격 간격과 공격 동작이 함께 빨라진다.
var attack_speed: float = 1.0
var accuracy: float = 100.0
var evasion: float = 0.0
var crit_chance: float = 0.0
var crit_damage: float = 1.5
var cooldown: float = 0.0
## 공격 동작이 끝날 때까지 남은 시간. 이 동안에는 다른 공격을 시작하지 않는다.
var busy: float = 0.0
## 지금까지 공격한 횟수. 몬스터가 몇 번째 공격마다 스킬을 쓸지 센다.
var swings: int = 0
var coins: int = 0
var x: float = 0.0
## 화면 위에서 움직이는 빠르기(px/s). 오른쪽이 +이고, 뒷줄 캐릭터는 늘 제자리라 0이다.
var velocity: float = 0.0
## 맨 앞 몬스터부터 차례로 자리를 잡았는지. 그 전에는 공격하지 않는다.
var arrived: bool = false


func is_alive() -> bool:
	return hp > 0.0


func hp_ratio() -> float:
	return clampf(hp / max_hp, 0.0, 1.0)


## 치명타를 뺀 한 번의 피해. 방어력이 공격력과 같으면 절반만 들어간다. skill이 null이면 기본 공격
func damage_to(target: Combatant, skill: SkillData = null) -> float:
	var power: float = attack if skill == null else skill_attack
	var armor: float = target.defense if skill == null else target.skill_defense
	if power <= 0.0:
		return 0.0
	return power * power / (power + armor) * (1.0 if skill == null else skill.power)


## attacker의 기본 공격을 피할 확률 0~1
func dodge_chance(attacker: Combatant) -> float:
	return evasion / (evasion + attacker.accuracy) if evasion > 0.0 else 0.0
