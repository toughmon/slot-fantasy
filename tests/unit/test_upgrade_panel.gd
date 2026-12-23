extends GutTest
## 강화 창을 실제로 눌러 본다.

const SAVE: String = "user://test_panel_save.cfg"

var main: Node
var battle: BattleState
var panel: UpgradePanel


func before_each() -> void:
	main = load("res://scenes/main/main.tscn").instantiate()
	main.save_path = SAVE
	add_child_autofree(main)
	battle = main.session.battle
	panel = main.get_node("Hud/UpgradePanel")


func after_each() -> void:
	# 화면이 사라지며 마지막으로 저장한 뒤에 지운다.
	main.free()
	DirAccess.remove_absolute(ProjectSettings.globalize_path(SAVE))


func _card(stat: StringName) -> UpgradeCard:
	for upgrade: UpgradeData in main.game_data.upgrades:
		if upgrade.stat == stat:
			return panel._cards[upgrade]
	return null


func _give(coins: int, stones: int) -> void:
	battle.coins = coins
	battle.stones = stones
	main.get_node("Hud").set_coins(coins)


func test_button_opens_and_closes_the_panel() -> void:
	assert_false(panel.visible)
	main.get_node("Hud/Root/Upgrade").pressed.emit()
	assert_true(panel.visible)
	assert_eq(panel._cards.size(), 10)
	panel.get_node("%Close").pressed.emit()
	assert_false(panel.visible)


func test_mark_shows_only_when_something_is_affordable() -> void:
	var mark: TextureRect = main.get_node("Hud/%UpgradeMark")
	_give(0, 0)
	assert_false(mark.visible)
	_give(15, 0)
	assert_true(mark.visible)


func test_card_buys_for_the_selected_hero() -> void:
	panel.open()
	_give(40, 0)
	assert_false(_card(&"attack").disabled)
	assert_true(_card(&"evasion").disabled, "강화석이 없다")
	panel._tabs[battle.party[1]].pressed.emit()
	_card(&"attack").button_down.emit()
	assert_almost_eq(battle.party[1].attack, 28.0 * 1.05, 0.001)
	assert_eq(battle.party[0].attack, 22.0)
	assert_eq(battle.coins, 10)
	assert_true(_card(&"attack").disabled)
	assert_eq(_card(&"attack").get_node("%Level").text, "Lv 2")


func test_finished_upgrade_says_so() -> void:
	panel.open()
	_give(0, 100)
	for i: int in 10:
		_card(&"attack_speed").button_down.emit()
	assert_eq(battle.stones, 45)
	assert_eq(_card(&"attack_speed").get_node("%Price").text, "최대")
	assert_eq(_card(&"attack_speed").get_node("%Value").text, "150%")
	assert_true(_card(&"attack_speed").disabled)


func test_upgrades_are_saved_and_come_back() -> void:
	panel.open()
	_give(30, 0)
	_card(&"attack").button_down.emit()
	main._save()
	var again := GameSession.new(main.game_data)
	assert_true(SaveFile.restore(again, SAVE))
	assert_almost_eq(again.battle.party[0].attack, 22.0 * 1.05, 0.001)
