class_name MonsterData
extends UnitData

@export var hp_scale: float = 1.0
@export var attack_scale: float = 1.0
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
