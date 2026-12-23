class_name SkillData
extends Resource
## 슬롯이 맞았을 때 나가는 효과 하나. 수치는 data/ 폴더의 .tres에서 조정한다.

enum Kind { DAMAGE, HEAL, COINS, STONES }
enum Target { FRONT, SPLASH, NEAR, ALL, STRONGEST }

@export var display_name: String = ""
@export var kind: Kind = Kind.DAMAGE
@export var target: Target = Target.FRONT
## DAMAGE: 공격력 배율, HEAL: 최대 체력 비율, COINS: 몬스터 몇 마리분, STONES: 개수
@export var power: float = 1.0
@export var hits: int = 1
@export var hit_gap: float = 0.08
## 시전부터 첫 타격까지 걸리는 시간(초)
@export var impact_delay: float = 0.2
## 시전 후 파티가 받는 피해를 줄이는 시간(초)과 비율
@export var guard_time: float = 0.0
@export var guard_reduction: float = 0.0
@export var revives: bool = false
## 화면 연출 이름. battle_effects.gd에서 사용한다.
@export var visual: StringName = &""
