extends GutTest
## 진행 상황 저장과 불러오기.

const PATH: String = "user://test_save.cfg"

var data: GameData = load("res://data/game_data.tres")


func after_each() -> void:
	for suffix: String in ["", ".new", ".broken"]:
		if FileAccess.file_exists(PATH + suffix):
			DirAccess.remove_absolute(ProjectSettings.globalize_path(PATH + suffix))


func _write(text: String) -> void:
	var file := FileAccess.open(PATH, FileAccess.WRITE)
	file.store_string(text)
	file.close()


func test_everything_comes_back() -> void:
	var before := GameSession.new(data, 1)
	before.battle.start_at(6)
	before.battle.coins = 100000
	before.battle.stones = 50
	var mage: Combatant = before.battle.party[2]
	for upgrade: UpgradeData in data.upgrades:
		before.growth.buy(mage, upgrade)
		before.growth.buy(mage, upgrade)
	assert_eq(SaveFile.save(before, PATH), OK)
	assert_eq(SaveFile.save(before, PATH), OK, "이미 있는 파일 위에도 저장된다")
	assert_false(FileAccess.file_exists(PATH + ".new"))

	var after := GameSession.new(data, 2)
	assert_true(SaveFile.restore(after, PATH))
	assert_eq(after.battle.stage, 6)
	assert_eq(after.battle.coins, before.battle.coins)
	assert_eq(after.battle.stones, before.battle.stones)
	for upgrade: UpgradeData in data.upgrades:
		assert_eq(after.growth.level(after.battle.party[2], upgrade), 2, upgrade.display_name)
		assert_almost_eq(float(after.battle.party[2].get(upgrade.stat)), float(mage.get(upgrade.stat)), 0.001)
		assert_eq(after.growth.level(after.battle.party[0], upgrade), 0)
	assert_eq(after.battle.party[2].hp, after.battle.party[2].max_hp, "늘어난 체력까지 가득 찬 채로 시작한다")


func test_first_run_starts_fresh() -> void:
	var session := GameSession.new(data, 1)
	assert_false(SaveFile.restore(session, PATH))
	assert_eq(session.battle.stage, 1)


func test_broken_file_starts_fresh_and_is_kept_aside() -> void:
	_write("이건 저장 파일이 아니다")
	var session := GameSession.new(data, 1)
	assert_false(SaveFile.restore(session, PATH))
	assert_eq(session.battle.coins, 0)
	assert_true(FileAccess.file_exists(PATH + ".broken"))


func test_strange_values_are_made_safe() -> void:
	_write('[progress]\nstage=999\ncoins=-5\nstones="많이"\n[hero]\nattack_speed=500\nattack=-3\n')
	var session := GameSession.new(data, 1)
	assert_true(SaveFile.restore(session, PATH))
	assert_eq(session.battle.stage, data.last_stage)
	assert_eq(session.battle.coins, 0)
	assert_eq(session.battle.stones, 0)
	assert_almost_eq(session.battle.party[0].attack_speed, 1.5, 0.001)
	assert_eq(session.battle.party[0].attack, 22.0)


func test_skipping_to_the_boss_is_not_saved() -> void:
	var session := GameSession.new(data, 1)
	session.battle.start_at(3)
	session.battle.skip_to_boss()
	session.battle.skip_to_boss()
	SaveFile.save(session, PATH)
	var after := GameSession.new(data, 1)
	SaveFile.restore(after, PATH)
	assert_eq(after.battle.stage, 3)
