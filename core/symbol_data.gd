class_name SymbolData
extends Resource
## 슬롯 그림 한 종류의 확률과 효과.

@export var id: StringName = &""
@export var texture: Texture2D
@export var color: Color = Color.WHITE
## 행운 게이지를 뺀 기본 확률(%)
@export var pair_chance: float = 0.0
@export var triple_chance: float = 0.0
@export var pair_skill: SkillData
@export var triple_skill: SkillData


func skill_for(match_count: int) -> SkillData:
	match match_count:
		2: return pair_skill
		3: return triple_skill
	return null
