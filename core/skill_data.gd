class_name SkillData
extends Resource
## 슬롯이 맞았을 때 나가는 효과 하나. 수치는 data/ 폴더의 .tres에서 조정한다.

enum Kind { DAMAGE, HEAL, COINS, STONES }
## REAR는 몬스터가 맨 뒤 캐릭터를 노릴 때만 쓴다.
enum Target { FRONT, SPLASH, NEAR, ALL, STRONGEST, REAR }

@export var display_name: String = ""
@export var kind: Kind = Kind.DAMAGE
@export var target: Target = Target.FRONT
## DAMAGE: 스킬 공격력 배율, HEAL: 최대 체력 비율, COINS: 몬스터 몇 마리분, STONES: 개수
@export var power: float = 1.0
@export var hits: int = 1
@export var hit_gap: float = 0.08
## 시전부터 첫 타격까지 걸리는 시간(초)
@export var impact_delay: float = 0.2
## 이펙트가 왼쪽에서 오른쪽으로 쓸고 가는 속도(px/s). 멀리 있는 몬스터일수록 늦게 맞는다. 0이면 한꺼번에
@export var sweep_speed: float = 0.0
## 시전 동작이 끝나 다음 행동을 할 수 있을 때까지(초). 0이면 연타 횟수로 정한다.
@export var cast_time: float = 0.0
## 시전 후 파티가 받는 피해를 줄이는 시간(초)과 비율
@export var guard_time: float = 0.0
@export var guard_reduction: float = 0.0
@export var revives: bool = false
## 화면 연출 이름. skill_effects.gd에서 사용한다.
@export var visual: StringName = &""
## 그림 3개가 맞았을 때의 크고 화려한 연출
@export var grand: bool = false


## index번째 타격이 맨 앞 몬스터에서 distance만큼 떨어진 곳에 닿는 시각(시전부터 초)
func hit_time(index: int, distance: float) -> float:
	return impact_delay + index * hit_gap + (distance / sweep_speed if sweep_speed > 0.0 else 0.0)


func busy_time(windup: float) -> float:
	return cast_time if cast_time > 0.0 else windup + (hits - 1) * hit_gap
