class_name SaveFile
extends RefCounted
## 진행 상황을 저장하고 불러온다.

const PATH: String = "user://save.cfg"


## 쓰는 도중에 꺼져도 앞서 저장한 것이 남도록 새 파일에 쓴 뒤 바꿔치기한다.
static func save(session: GameSession, path: String = PATH) -> Error:
	var file := ConfigFile.new()
	var battle: BattleState = session.battle
	file.set_value("progress", "stage", battle.stage_to_save())
	file.set_value("progress", "coins", battle.coins)
	file.set_value("progress", "stones", battle.stones)
	for hero: Combatant in battle.party:
		for upgrade: UpgradeData in session.growth.upgrades:
			file.set_value(String(hero.data.id), String(upgrade.stat), session.growth.level(hero, upgrade))
	var error: Error = file.save(path + ".new")
	if error != OK:
		return error
	return DirAccess.rename_absolute(ProjectSettings.globalize_path(path + ".new"), ProjectSettings.globalize_path(path))


## 저장된 것이 없거나 읽을 수 없으면 처음 상태 그대로 두고 false를 돌려준다.
static func restore(session: GameSession, path: String = PATH) -> bool:
	if not FileAccess.file_exists(path):
		return false
	var file := ConfigFile.new()
	if file.parse(FileAccess.get_file_as_string(path)) != OK or not file.has_section("progress"):
		# 다음 저장이 덮어쓰기 전에 깨진 파일을 따로 남겨 둔다.
		DirAccess.rename_absolute(ProjectSettings.globalize_path(path), ProjectSettings.globalize_path(path + ".broken"))
		return false
	var battle: BattleState = session.battle
	battle.coins = _count(file, "progress", "coins")
	battle.stones = _count(file, "progress", "stones")
	for hero: Combatant in battle.party:
		for upgrade: UpgradeData in session.growth.upgrades:
			session.growth.set_level(hero, upgrade, _count(file, String(hero.data.id), String(upgrade.stat)))
	battle.start_at(_count(file, "progress", "stage"))
	return true


## 없거나 숫자가 아니면 0
static func _count(file: ConfigFile, section: String, key: String) -> int:
	var value: Variant = file.get_value(section, key, 0)
	return maxi(0, int(value)) if value is int or value is float else 0
