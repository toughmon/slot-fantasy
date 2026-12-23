extends GutTest
## 전투 진행과 슬롯 효과.

const STEP: float = 1.0 / 60.0

var data: GameData = load("res://data/game_data.tres")
var battle: BattleState


func before_each() -> void:
	battle = BattleState.new(data, 7)


func _run_until(condition: Callable, max_seconds: float = 60.0) -> bool:
	var left: float = max_seconds
	while left > 0.0:
		if condition.call():
			return true
		battle.tick(STEP)
		left -= STEP
	return condition.call()


func _apply(symbol_id: StringName, count: int) -> void:
	var symbol: SymbolData = data.slot_table.find(symbol_id)
	battle.apply_slot_result(SlotLogic.new(data.slot_table, 1).make_result(symbol, count))


func _fight() -> void:
	assert_true(_run_until(func() -> bool: return battle.phase == BattleState.Phase.FIGHTING and not battle.is_scrolling()))


func test_party_clears_first_stage_without_slot() -> void:
	assert_true(_run_until(func() -> bool: return battle.stage == 2, 90.0))
	assert_eq(battle.coins, 12 * 10, "몬스터 12마리분 코인")


func test_first_stage_takes_about_a_minute() -> void:
	var time: Array[float] = [0.0]
	_run_until(func() -> bool:
		time[0] += STEP
		return battle.stage == 2, 120.0)
	assert_between(time[0], 20.0, 75.0)


func test_party_stops_running_while_fighting() -> void:
	assert_true(battle.is_scrolling())
	_fight()
	assert_false(battle.is_scrolling())


func test_meteor_hits_every_monster() -> void:
	_fight()
	for monster: Combatant in battle.monsters:
		monster.max_hp = 100000.0
		monster.hp = 100000.0
		monster.skill_defense = 60.0
	var mage: Combatant = battle.party[2]
	mage.crit_chance = 0.0
	var hit: Dictionary = {}
	battle.damaged.connect(func(target: Combatant, amount: int, _attacker: Combatant, skill: SkillData, _critical: bool) -> void:
		if skill != null:
			hit[target] = hit.get(target, 0) + amount)
	_apply(&"staff", 3)
	_run_until(func() -> bool: return hit.size() == 4 and hit.values().min() >= 360, 6.0)
	assert_eq(hit.size(), 4)
	assert_eq(hit.values(), [360, 360, 360, 360], "스킬 공격력 60, 스킬 방어력 60이면 절반씩, 3배로 네 번")


func test_sweeping_skills_hit_from_left_to_right() -> void:
	_fight()
	for monster: Combatant in battle.monsters:
		monster.max_hp = 100000.0
		monster.hp = 100000.0
	for symbol_id: StringName in [&"sword", &"staff"]:
		var clock: Array[float] = [0.0]
		var first: Dictionary = {}
		var where: Dictionary = {}
		var cast := func(_c: Combatant, _s: SkillData, targets: Array[Combatant]) -> void:
			clock[0] = 0.0
			for target: Combatant in targets:
				where[target] = target.x
		var land := func(target: Combatant, _a: int, _by: Combatant, skill: SkillData, _critical: bool) -> void:
			if skill != null and not first.has(target):
				first[target] = clock[0]
		battle.skill_cast.connect(cast)
		battle.damaged.connect(land)
		_apply(symbol_id, 3)
		_run_until(func() -> bool:
			clock[0] += STEP
			return first.size() == 4, 6.0)
		battle.skill_cast.disconnect(cast)
		battle.damaged.disconnect(land)
		assert_eq(first.keys(), battle.monsters, "앞에 선 몬스터부터 차례로 맞는다")
		var skill: SkillData = data.slot_table.find(symbol_id).triple_skill
		for monster: Combatant in first:
			assert_almost_eq(first[monster], skill.hit_time(0, where[monster] - where[battle.monsters[0]]), 0.05, "이펙트가 지나가는 때에 맞는다")
		_run_until(func() -> bool: return battle._pending.is_empty(), 5.0)


func test_skill_waits_until_monsters_are_in_range() -> void:
	var casts: Array[SkillData] = []
	battle.skill_cast.connect(func(_c: Combatant, skill: SkillData, _t: Array[Combatant]) -> void: casts.append(skill))
	_apply(&"sword", 2)
	battle.tick(STEP)
	assert_eq(casts.size(), 0)
	_fight()
	assert_eq(casts.size(), 1)


func test_triple_sword_halves_damage_taken() -> void:
	_fight()
	_apply(&"sword", 3)
	# 앞선 공격 동작이 끝난 뒤에 나간다.
	assert_true(_run_until(func() -> bool: return battle.guard_left > 0.0, 1.5))
	var hero: Combatant = battle.party[0]
	hero.hp = hero.max_hp
	battle._damage(hero, 100.0)
	assert_eq(hero.hp, hero.max_hp - 50.0)


func test_potion_heals_and_only_triple_revives() -> void:
	var mage: Combatant = battle.party[2]
	mage.hp = 0.0
	_apply(&"potion", 2)
	assert_false(mage.is_alive())
	_apply(&"potion", 3)
	assert_eq(mage.hp, mage.max_hp * 0.4)


func test_coin_and_chest_rewards() -> void:
	_apply(&"coin", 2)
	assert_eq(battle.coins, 30)
	_apply(&"coin", 3)
	assert_eq(battle.coins, 180)
	_apply(&"chest", 2)
	assert_eq(battle.stones, 1)


func test_wipe_returns_to_previous_stage_with_full_health() -> void:
	battle.stage = 5
	_fight()
	for hero: Combatant in battle.party:
		battle._damage(hero, 100000.0)
	assert_eq(battle.phase, BattleState.Phase.WIPED)
	assert_true(_run_until(func() -> bool: return battle.phase != BattleState.Phase.WIPED, 5.0))
	assert_eq(battle.stage, 4)
	for hero: Combatant in battle.party:
		assert_eq(hero.hp, hero.max_hp)


func test_long_session_never_gets_stuck() -> void:
	var session := GameSession.new(data, 11)
	var stages: Array[int] = [0]
	session.battle.stage_changed.connect(func(_s: int) -> void: stages[0] += 1)
	for i: int in 60 * 60 * 20:
		session.tick(STEP)
	gut.p("20분 진행: 스테이지 %d, 전환 %d회, 코인 %d" % [session.battle.stage, stages[0], session.battle.coins])
	assert_gt(stages[0], 15)


func test_boss_appears_alone_and_fails_when_time_runs_out() -> void:
	battle.skip_to_boss()
	_fight()
	assert_eq(battle.monsters.size(), 1)
	assert_true((battle.monsters[0].data as MonsterData).is_boss)
	for hero: Combatant in battle.party:
		hero.max_hp = 1e9
		hero.hp = 1e9
		hero.attack = 0.0
	var slams: Array[int] = [0]
	battle.monster_cast.connect(func(_boss: Combatant, _s: SkillData, _t: Array[Combatant]) -> void: slams[0] += 1)
	assert_true(_run_until(func() -> bool: return battle.phase == BattleState.Phase.WIPED, 32.0))
	assert_eq(slams[0], 3, "30초 동안 8초마다")
	_run_until(func() -> bool: return battle.stage == 9, 5.0)
	assert_eq(battle.stage, 9)


func test_boss_does_not_appear_in_normal_waves() -> void:
	battle.stage = 10
	for i: int in 200:
		for data: MonsterData in battle._pick_wave():
			assert_false(data.is_boss)


func test_ogre_appears_at_most_once_per_wave() -> void:
	battle.stage = 5
	var seen: int = 0
	for i: int in 100:
		var ogres: int = battle._pick_wave().filter(func(m: MonsterData) -> bool: return m.id == &"ogre").size()
		assert_lt(ogres, 2)
		seen += ogres
	assert_gt(seen, 0)


func test_damage_tells_who_hit_and_with_what() -> void:
	var seen: Dictionary = {}
	battle.damaged.connect(func(target: Combatant, _amount: int, attacker: Combatant, skill: SkillData, _critical: bool) -> void:
		if not target.is_hero:
			seen[(attacker.data as CharacterData).symbol_id] = skill)
	_run_until(func() -> bool: return seen.size() == 3, 20.0)
	assert_eq(seen.size(), 3, "검, 활, 지팡이가 모두 때린다")
	assert_eq(seen.values(), [null, null, null], "기본 공격에는 스킬이 없다")


func test_nobody_attacks_while_running() -> void:
	var early: Array[int] = [0]
	battle.attack_started.connect(func(attacker: Combatant, _t: Combatant, _w: float, _tr: float) -> void:
		if attacker.is_hero and battle.is_scrolling():
			early[0] += 1)
	battle.skill_cast.connect(func(_c: Combatant, _s: SkillData, _t: Array[Combatant]) -> void:
		if battle.is_scrolling():
			early[0] += 1)
	for i: int in 60 * 60:
		if i % 300 == 0:
			_apply([&"sword", &"bow", &"staff"][i / 300 % 3], 3)
		battle.tick(STEP)
	assert_eq(early[0], 0, "달리는 중에는 공격 동작을 보여 줄 수 없다")


func test_each_attack_finishes_before_the_next_starts() -> void:
	battle.stage = 4
	var clock: Array[float] = [0.0]
	var free_at: Dictionary = {}
	var overlaps: Array[int] = [0]
	var starts: Array[int] = [0]
	var begin := func(who: Combatant, busy: float) -> void:
		starts[0] += 1
		if clock[0] + 0.001 < free_at.get(who, 0.0):
			overlaps[0] += 1
		free_at[who] = clock[0] + busy
	battle.attack_started.connect(func(who: Combatant, _t: Combatant, windup: float, _tr: float) -> void: begin.call(who, windup))
	battle.skill_cast.connect(func(who: Combatant, skill: SkillData, _t: Array[Combatant]) -> void:
		begin.call(who, skill.busy_time(who.data.attack_windup)))
	for i: int in 60 * 60:
		if i % 120 == 0:
			_apply([&"sword", &"bow", &"staff"][i / 120 % 3], 2 + i / 120 % 2)
		battle.tick(STEP)
		clock[0] += STEP
	assert_gt(starts[0], 60)
	assert_eq(overlaps[0], 0, "앞선 동작이 끝나기 전에 새 공격이 시작되면 안 된다")


func test_knight_only_swings_when_the_blade_reaches() -> void:
	var blade: float = (battle.party[0].data as CharacterData).reach
	var depth: Array[float] = []
	battle.attack_started.connect(func(attacker: Combatant, target: Combatant, _w: float, _tr: float) -> void:
		if attacker == battle.party[0]:
			depth.append(attacker.x + blade - (target.x - (target.data as MonsterData).front)))
	battle.stage = 4
	for i: int in 60 * 60:
		battle.tick(STEP)
	assert_gt(depth.size(), 20)
	assert_gt(depth.min(), 50.0, "칼끝이 몸속으로 50px 넘게 들어간다")


func test_monsters_close_in_when_thefront_hero_falls() -> void:
	_fight()
	for hero: Combatant in battle.party:
		hero.attack = 0.0
	var before: float = battle.monsters[0].x
	battle.party[0].hp = 0.0
	_run_until(func() -> bool: return false, 2.0)
	assert_lt(battle.monsters[0].x, before - 150.0, "궁수 앞까지 다가선다")
	battle.party[0].hp = battle.party[0].max_hp
	_run_until(func() -> bool: return false, 2.0)
	assert_almost_eq(battle.monsters[0].x, before, 1.0, "일어나면 물러선다")


func test_attack_motions_fit_their_intervals() -> void:
	for character: CharacterData in data.party:
		assert_lte(character.attack_time, character.attack_interval, "%s의 동작이 끝까지 보인다" % character.display_name)
		assert_lt(character.attack_windup, character.attack_time)
