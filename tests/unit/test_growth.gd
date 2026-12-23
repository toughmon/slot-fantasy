extends GutTest
## 능력치 강화와 비용.

var data: GameData = load("res://data/game_data.tres")
var session: GameSession


func before_each() -> void:
	session = GameSession.new(data, 7)


func _upgrade(stat: StringName) -> UpgradeData:
	for upgrade: UpgradeData in data.upgrades:
		if upgrade.stat == stat:
			return upgrade
	return null


func test_ten_stats_exist_on_heroes_and_fighters() -> void:
	assert_eq(data.upgrades.size(), 10)
	var hero: Combatant = session.battle.party[0]
	for upgrade: UpgradeData in data.upgrades:
		assert_not_null(hero.data.get(upgrade.stat), upgrade.display_name)
		assert_eq(hero.get(upgrade.stat), hero.data.get(upgrade.stat), "%s: 강화 전에는 데이터 값 그대로" % upgrade.display_name)


func test_costs_follow_the_plan() -> void:
	assert_eq(_upgrade(&"attack").cost_at(0), 30)
	assert_eq(_upgrade(&"attack").cost_at(9), 60)
	assert_eq(_upgrade(&"defense").cost_at(0), 15)
	var stones: int = 0
	for level: int in 10:
		stones += _upgrade(&"evasion").cost_at(level)
	assert_eq(stones, 55, "1개부터 10개까지")


func test_buying_spends_coins_and_raises_only_that_hero() -> void:
	var hero: Combatant = session.battle.party[0]
	session.battle.coins = 70
	assert_true(session.growth.buy(hero, _upgrade(&"attack")))
	assert_eq(session.battle.coins, 40)
	assert_almost_eq(hero.attack, 22.0 * 1.05, 0.001)
	assert_eq(session.battle.party[1].attack, 28.0)
	assert_true(session.growth.buy(hero, _upgrade(&"attack")))
	assert_eq(session.battle.coins, 8)
	assert_false(session.growth.buy(hero, _upgrade(&"attack")), "코인이 모자라다")
	assert_eq(session.battle.coins, 8)
	assert_eq(session.growth.level(hero, _upgrade(&"attack")), 2)


func test_stone_upgrades_stop_at_the_limit() -> void:
	var archer: Combatant = session.battle.party[1]
	session.battle.stones = 1000
	for i: int in 15:
		session.growth.buy(archer, _upgrade(&"attack_speed"))
	assert_eq(session.battle.stones, 945)
	assert_almost_eq(archer.attack_speed, 1.5, 0.001)
	assert_false(session.growth.can_buy(archer, _upgrade(&"attack_speed")))


func test_health_upgrade_fills_the_new_part_but_does_not_revive() -> void:
	session.battle.coins = 1000
	var hero: Combatant = session.battle.party[0]
	hero.hp = 100.0
	session.growth.buy(hero, _upgrade(&"max_hp"))
	assert_almost_eq(hero.hp, 125.0, 0.001)
	hero.hp = 0.0
	session.growth.buy(hero, _upgrade(&"max_hp"))
	assert_false(hero.is_alive())


func test_can_buy_any_turns_on_with_enough_money() -> void:
	assert_false(session.growth.can_buy_any())
	session.battle.coins = 14
	assert_false(session.growth.can_buy_any())
	session.battle.coins = 15
	assert_true(session.growth.can_buy_any())
	session.battle.coins = 0
	session.battle.stones = 1
	assert_true(session.growth.can_buy_any())


## stats 가운데 살 수 있는 가장 싼 것부터 산다. 가장 멀리 간 스테이지와 첫 보스 처치 시각(분, 못 잡으면 0)을 돌려준다.
func _play(minutes: float, random_seed: int, stats: Array) -> Vector2:
	var game := GameSession.new(data, random_seed)
	var result: Array[float] = [1.0, 0.0]
	var clock: Array[float] = [0.0]
	game.battle.stage_changed.connect(func(stage: int) -> void: result[0] = maxf(result[0], stage))
	game.battle.died.connect(func(unit: Combatant) -> void:
		if not unit.is_hero and (unit.data as MonsterData).is_boss and result[1] == 0.0:
			result[1] = clock[0] / 60.0)
	for i: int in roundi(minutes * 60.0 * 30.0):
		game.tick(1.0 / 30.0)
		clock[0] += 1.0 / 30.0
		if i % 30 == 0:
			_buy_cheapest(game, stats)
		if result[1] > 0.0:
			break
	return Vector2(result[0], result[1])


func _buy_cheapest(game: GameSession, stats: Array) -> void:
	while true:
		var best: Array = []
		for hero: Combatant in game.battle.party:
			for upgrade: UpgradeData in data.upgrades:
				if upgrade.stat in stats and game.growth.can_buy(hero, upgrade) and (best.is_empty() or game.growth.cost(hero, upgrade) < game.growth.cost(best[0], best[1])):
					best = [hero, upgrade]
		if best.is_empty():
			return
		game.growth.buy(best[0], best[1])


func test_first_chapter_is_easy_whatever_you_upgrade() -> void:
	var every: Array = data.upgrades.map(func(upgrade: UpgradeData) -> StringName: return upgrade.stat)
	for random_seed: int in [1, 2, 3]:
		for stats: Array in [every, [&"attack"]]:
			var way: String = "골고루" if stats == every else "공격력만"
			var minutes: float = _play(20.0, random_seed, stats).y
			gut.p("%s 올리면 보스 처치까지 %.1f분" % [way, minutes])
			assert_between(minutes, 5.0, 15.0, "%s 올려도 1장을 깬다" % way)


func test_first_boss_still_needs_upgrades() -> void:
	for random_seed: int in [1, 2, 3]:
		var without: Vector2 = _play(20.0, random_seed, [])
		assert_eq(without.y, 0.0, "강화하지 않으면 못 잡는다")
		assert_gt(without.x, 5.0, "그래도 절반은 지나간다")
