class_name UnitData
extends Resource
## 캐릭터와 몬스터가 함께 쓰는 정보.

@export var id: StringName = &""
@export var display_name: String = ""
## 동작별 프레임: idle, run, attack, hurt, down (tools/sprites에서 제작)
@export var frames: SpriteFrames
## 프레임 안에서 발이 닿는 지점
@export var foot: Vector2 = Vector2.ZERO
## 프레임 안에서 캐릭터의 키(px)
@export var frame_height: float = 100.0
## 공격 동작을 시작해서 무기가 닿거나 화살이 떠날 때까지(초)
@export var attack_windup: float = 0.25
## 공격 동작 전체 길이(초)
@export var attack_time: float = 0.8
@export var color: Color = Color.WHITE
## 화면에 보이는 키(px, 1920x1080 기준)
@export var height: float = 200.0
