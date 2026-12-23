class_name CharacterData
extends UnitData

## 이 그림이 맞으면 이 캐릭터가 스킬을 쓴다.
@export var symbol_id: StringName = &""
@export var max_hp: float = 100.0
@export var attack: float = 10.0
@export var skill_attack: float = 10.0
@export var defense: float = 10.0
@export var skill_defense: float = 10.0
@export var attack_interval: float = 1.0
@export var attack_speed: float = 1.0
@export var accuracy: float = 100.0
@export var evasion: float = 5.0
@export var crit_chance: float = 0.15
@export var crit_damage: float = 1.5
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
## 프레임 안에서 머리 꼭대기 가운데 (발 기준). 강화 창의 얼굴 그림을 자를 때 쓴다.
@export var face: Vector2 = Vector2(0, -280)
## 방패 한가운데 (발 기준). 있으면 몸 대신 방패에 맞는다. 없으면 0
@export var guard_point: Vector2 = Vector2.ZERO
## 화면에서 서 있는 가로 위치
@export var position_x: float = 0.0
## 대열 앞으로 뛰쳐나가 적을 맞는 빠르기(px/s). 0이면 자리를 지킨다.
@export var charge_speed: float = 0.0
