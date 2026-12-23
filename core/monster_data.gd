class_name MonsterData
extends UnitData

@export var hp_scale: float = 1.0
@export var attack_scale: float = 1.0
@export var defense_scale: float = 1.0
@export var skill_defense_scale: float = 1.0
@export var evasion: float = 0.0
@export var coin_scale: float = 1.0
@export var speed: float = 90.0
@export var first_stage: int = 1
## 줄을 설 때 차지하는 가로 폭
@export var width: float = 150.0
## 발에서 몸 앞쪽 끝까지의 거리. 무기가 닿는지 잴 때 쓴다.
@export var front: float = 100.0
## 한 웨이브에 나올 수 있는 최대 수. 0이면 제한 없음
@export var max_per_wave: int = 0
## 마지막 스테이지의 마지막 웨이브에 혼자 나온다.
@export var is_boss: bool = false

@export_group("스킬")
@export var skill: SkillData
## 몇 번째 공격마다 스킬을 쓰는지. 보스는 0으로 두고 정해진 시간마다 쓴다.
@export var skill_every: int = 0
