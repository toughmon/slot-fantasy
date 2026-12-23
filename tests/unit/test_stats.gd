extends GutTest
## 능력치 10종과 피해 계산, 몬스터 스킬.

const STEP: float = 1.0 / 60.0

var data: GameData = load("res://data/game_data.tres")
var battle: BattleState


func before_each() -> void:
	battle = BattleState.new(data, 7)


func _unit(stats: Dictionary) -> Combatant:
	var unit := Combatant.new()
	for stat: StringName in stats:
		unit.set(stat, stats[stat])
	return unit


func _skill(power: float) -> SkillData:
	var skill := SkillData.new()
	skill.power = power
	return skill


## 원하는 몬스터만 나오는 전투
func _battle_with(id: String) -> BattleState:
	var only: GameData = data.duplicate()
	only.monsters = [load("res://data/monsters/%s.tres" % id)] as Array[MonsterData]
	only.monsters_per_wave = 1
	return BattleState.new(only, 3)


func test_armor_equal_to_attack_halves_damage() -> void:
	var attacker: Combatant = _unit({&"attack": 40.0, &"skill_attack": 100.0})
	assert_almost_eq(attacker.damage_to(_unit({&"defense": 0.0})), 40.0, 0.001)
	assert_almost_eq(attacker.damage_to(_unit({&"defense": 40.0})), 20.0, 0.001)
	assert_almost_eq(attacker.damage_to(_unit({&"skill_defense": 100.0}), _skill(3.0)), 150.0, 0.001)


func test_each_armor_blocks_only_its_own_kind() -> void:
	var attacker: Combatant = _unit({&"attack": 40.0, &"skill_attack": 40.0})
	assert_almost_eq(attacker.damage_to(_unit({&"skill_defense": 1000.0})), 40.0, 0.001)
	assert_almost_eq(attacker.damage_to(_unit({&"defense": 1000.0}), _skill(1.0)), 40.0, 0.001)


func test_zero_attack_does_not_divide_by_zero() -> void:
	assert_eq(_unit({&"attack": 0.0}).damage_to(_unit({&"defense": 0.0})), 0.0)


func test_dodge_chance_is_evasion_against_accuracy() -> void:
	assert_eq(_unit({&"evasion": 0.0}).dodge_chance(_unit({&"accuracy": 0.0})), 0.0)
	assert_almost_eq(_unit({&"evasion": 50.0}).dodge_chance(_unit({&"accuracy": 100.0})), 1.0 / 3.0, 0.001)
	assert_almost_eq(_unit({&"evasion": 50.0}).dodge_chance(_unit({&"accuracy": 200.0})), 0.2, 0.001)


## 기본 공격과 스킬을 많이 때려 피한 횟수와 치명타 횟수를 센다.
func _land(skill: SkillData, times: int) -> Dictionary:
	var hero: Combatant = battle.party[0]
	var monster := _unit({&"max_hp": 1e9, &"hp": 1e9, &"evasion": 100.0, &"data": data.monsters[0]})
	battle.monsters.append(monster)
	var seen: Dictionary = {"dodged": 0, "critical": 0}
	battle.dodged.connect(func(_t: Combatant, _a: Combatant) -> void: seen.dodged += 1)
	battle.damaged.connect(func(_t: Combatant, _n: int, _a: Combatant, _s: SkillData, critical: bool) -> void: seen.critical += int(critical))
	for i: int in times:
		battle._schedule_hit(0.0, hero, monster, skill)
		battle._tick_pending(STEP)
	return seen


func test_basic_attacks_miss_and_crit_at_the_given_rate() -> void:
	battle.party[0].crit_chance = 0.4
	var seen: Dictionary = _land(null, 4000)
	assert_between(seen.dodged, 1850, 2150, "회피 100, 명중 100이면 절반")
	assert_between(seen.critical, 700, 900, "맞은 절반 가운데 40%")


func test_skills_never_miss() -> void:
	assert_eq(_land(_skill(1.0), 500).dodged, 0)


func test_critical_multiplies_damage() -> void:
	var hero: Combatant = battle.party[0]
	hero.crit_chance = 1.0
	hero.crit_damage = 2.5
	hero.attack = 100.0
	var amounts: Array[int] = []
	battle.damaged.connect(func(_t: Combatant, n: int, _a: Combatant, _s: SkillData, _c: bool) -> void: amounts.append(n))
	battle._schedule_hit(0.0, hero, _unit({&"max_hp": 1e9, &"hp": 1e9, &"defense": 100.0}), null)
	battle._tick_pending(STEP)
	assert_eq(amounts, [125] as Array[int])


func test_attack_speed_shortens_motion_and_interval() -> void:
	var counts: Array[int] = []
	var windups: Array[float] = []
	for speed: float in [1.0, 1.5]:
		var fight := BattleState.new(data, 7)
		var hero: Combatant = fight.party[1]
		hero.attack_speed = speed
		for unit: Combatant in fight.party:
			unit.attack = 0.0
			unit.max_hp = 1e9
			unit.hp = 1e9
		var starts: Array[int] = [0]
		fight.attack_started.connect(func(who: Combatant, _t: Combatant, windup: float, _tr: float) -> void:
			if who == hero:
				starts[0] += 1
				if starts[0] == 1:
					windups.append(windup))
		for i: int in 60 * 40:
			fight.tick(STEP)
		counts.append(starts[0])
	assert_almost_eq(windups[0] / windups[1], 1.5, 0.001, "동작도 같이 빨라진다")
	assert_almost_eq(float(counts[1]) / counts[0], 1.5, 0.12)


func test_full_attack_speed_leaves_room_for_the_motion() -> void:
	for upgrade: UpgradeData in data.upgrades:
		if upgrade.stat == &"attack_speed":
			for hero: CharacterData in data.party:
				var speed: float = upgrade.value_at(hero.attack_speed, upgrade.max_level)
				assert_lt(hero.attack_windup / speed + BattleState.RECOVER_TIME, hero.attack_interval / speed, hero.display_name)


func _casts(fight: BattleState, seconds: float) -> Array:
	var seen: Array = []
	fight.monster_cast.connect(func(monster: Combatant, skill: SkillData, targets: Array[Combatant]) -> void:
		seen.append([monster.swings, skill, targets.duplicate()]))
	for hero: Combatant in fight.party:
		hero.attack = 0.0
		hero.max_hp = 1e9
		hero.hp = 1e9
	for i: int in roundi(seconds / STEP):
		fight.tick(STEP)
	return seen


func test_wraith_aims_at_the_last_hero_every_third_attack() -> void:
	var fight: BattleState = _battle_with("wraith")
	fight.stage = 2
	var seen: Array = _casts(fight, 25.0)
	assert_gt(seen.size(), 2)
	for cast: Array in seen:
		assert_eq(cast[0] % 3, 0)
		assert_eq(cast[2], [fight.party[2]] as Array[Combatant], "맨 뒤의 마법사")
	fight.party[2].hp = 0.0
	seen = _casts_after_mage_falls(fight)
	assert_eq(seen[0], [fight.party[1]] as Array[Combatant], "마법사가 쓰러지면 궁수")


func _casts_after_mage_falls(fight: BattleState) -> Array:
	var seen: Array = []
	fight.monster_cast.connect(func(_m: Combatant, _s: SkillData, targets: Array[Combatant]) -> void: seen.append(targets.duplicate()))
	for i: int in 60 * 8:
		fight.tick(STEP)
	return seen


func test_ogre_hits_everyone_every_fourth_attack() -> void:
	var fight: BattleState = _battle_with("ogre")
	fight.stage = 3
	var seen: Array = _casts(fight, 30.0)
	assert_gt(seen.size(), 2)
	for cast: Array in seen:
		assert_eq(cast[0] % 4, 0)
		assert_eq(cast[2].size(), 3)


func test_wolf_has_no_skill() -> void:
	assert_eq(_casts(_battle_with("wolf"), 20.0).size(), 0)


func test_rear_heroes_take_a_real_share_of_damage() -> void:
	var session := GameSession.new(data, 5)
	var taken: Dictionary[Combatant, int] = {}
	session.battle.damaged.connect(func(target: Combatant, amount: int, _a: Combatant, _s: SkillData, _c: bool) -> void:
		if target.is_hero:
			taken[target] = taken.get(target, 0) + amount)
	for i: int in 30 * 60 * 15:
		session.tick(STEP * 2.0)
	var total: float = taken[session.battle.party[0]] + taken[session.battle.party[1]] + taken[session.battle.party[2]]
	for hero: Combatant in session.battle.party:
		assert_between(taken[hero] / total, 0.1, 0.75, hero.data.display_name)
