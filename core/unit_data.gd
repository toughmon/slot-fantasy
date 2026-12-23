class_name UnitData
extends Resource
## 캐릭터와 몬스터가 함께 쓰는 정보.

@export var id: StringName = &""
@export var display_name: String = ""
@export var texture: Texture2D
@export var color: Color = Color.WHITE
## 원본 그림 크기에 곱하는 배율
@export var visual_scale: float = 1.0
