extends GutTest
## 슬롯 스킬 연출

var data: GameData = load("res://data/game_data.tres")


func _skills() -> Array[SkillData]:
	var found: Array[SkillData] = []
	for symbol: SymbolData in data.slot_table.symbols:
		for skill: SkillData in [symbol.pair_skill, symbol.triple_skill]:
			if skill.kind == SkillData.Kind.DAMAGE:
				found.append(skill)
	return found


func _view(unit_data: UnitData, x: float) -> UnitView:
	var unit := Combatant.new()
	unit.data = unit_data
	unit.x = x
	unit.is_hero = unit_data is CharacterData
	var view: UnitView = load("res://scenes/battle/unit_view.tscn").instantiate()
	add_child_autofree(view)
	view.setup(unit)
	return view


func test_every_skill_shows_and_cleans_up() -> void:
	var caster: UnitView = _view(data.party[0], 700.0)
	var targets: Array[UnitView] = [_view(data.monsters[0], 1100.0), _view(data.monsters[0], 1300.0)]
	var shows: Dictionary[SkillData, SkillEffects] = {}
	var most: Dictionary[SkillData, int] = {}
	for skill: SkillData in _skills():
		shows[skill] = SkillEffects.new()
		most[skill] = 0
		add_child_autofree(shows[skill])
		shows[skill].play(skill, caster, targets, 900.0)
	# 도중에 몬스터가 쓰러져 사라져도 탈이 없어야 한다.
	for i: int in 55:
		await wait_seconds(0.08)
		for skill: SkillData in shows:
			most[skill] = maxi(most[skill], shows[skill].get_child_count())
		if i == 14:
			targets[0].free()
	for skill: SkillData in shows:
		assert_gt(most[skill], 2, "%s 연출이 보이지 않는다" % skill.display_name)
		assert_eq(shows[skill].get_child_count(), 0, "%s 연출이 남아 있다" % skill.display_name)


func test_triple_match_is_grander_than_pair() -> void:
	for symbol: SymbolData in data.slot_table.symbols:
		if symbol.pair_skill.kind == SkillData.Kind.DAMAGE:
			assert_false(symbol.pair_skill.grand)
			assert_true(symbol.triple_skill.grand)
			assert_gt(symbol.triple_skill.power * symbol.triple_skill.hits, 3.0 * symbol.pair_skill.power * symbol.pair_skill.hits)
