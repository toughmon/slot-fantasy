class_name GameData
extends Resource
## 게임 전체 수치 묶음 (data/game_data.tres).

@export var party: Array[CharacterData] = []
@export var monsters: Array[MonsterData] = []
@export var slot_table: SlotTable
@export var upgrades: Array[UpgradeData] = []

@export_group("스테이지")
@export var chapter_name: String = ""
@export var last_stage: int = 10
@export var waves_per_stage: int = 3
@export var monsters_per_wave: int = 4

@export_group("보스")
@export var boss_time_limit: float = 30.0
@export var boss_slam_interval: float = 8.0

@export_group("몬스터 1스테이지 기준값")
@export var monster_hp: float = 130.0
@export var monster_hp_growth: float = 1.08
## 기본 공격과 스킬에 함께 쓴다.
@export var monster_attack: float = 16.0
@export var monster_attack_growth: float = 1.06
## 방어력과 스킬 방어력에 함께 쓴다.
@export var monster_defense: float = 10.0
@export var monster_defense_growth: float = 1.10
@export var monster_accuracy: float = 100.0
@export var monster_attack_interval: float = 1.5
@export var monster_coins: float = 10.0
@export var monster_coins_growth: float = 1.12


func hp_at(stage: int) -> float:
	return monster_hp * pow(monster_hp_growth, stage - 1)


func attack_at(stage: int) -> float:
	return monster_attack * pow(monster_attack_growth, stage - 1)


func defense_at(stage: int) -> float:
	return monster_defense * pow(monster_defense_growth, stage - 1)


func coins_at(stage: int) -> float:
	return monster_coins * pow(monster_coins_growth, stage - 1)
