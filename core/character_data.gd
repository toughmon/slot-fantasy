class_name CharacterData
extends UnitData

## 이 그림이 맞으면 이 캐릭터가 스킬을 쓴다.
@export var symbol_id: StringName = &""
@export var max_hp: float = 100.0
@export var attack: float = 10.0
@export var attack_interval: float = 1.0
## 몬스터의 몸 앞쪽까지 이 거리 안이면 공격한다.
@export var attack_range: float = 250.0
## 내려친 순간 칼끝이 나가는 거리 (발 기준). 근접 공격만 쓴다.
@export var reach: float = 0.0
## 투사체 그림. 비어 있으면 근접 공격
@export var projectile: Texture2D
@export var projectile_speed: float = 2000.0
@export var projectile_scale: float = 0.5
## 투사체가 떠나는 지점 (발 기준)
@export var muzzle: Vector2 = Vector2(60, -110)
## 스킬 동작에서 힘이 모이거나 떠나는 지점 (발 기준)
@export var skill_point: Vector2 = Vector2(0, -260)
## 화면에서 서 있는 가로 위치
@export var position_x: float = 0.0
