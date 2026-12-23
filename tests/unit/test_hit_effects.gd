extends GutTest
## 몬스터가 맞을 때의 이펙트와 반응.

const EFFECTS: PackedScene = preload("res://scenes/battle/battle_effects.tscn")
const UNIT_VIEW: PackedScene = preload("res://scenes/battle/unit_view.tscn")

var data: GameData = load("res://data/game_data.tres")


func _view(monster: UnitData) -> UnitView:
	var unit := Combatant.new()
	unit.data = monster
	unit.max_hp = 100.0
	unit.hp = 100.0
	var view: UnitView = UNIT_VIEW.instantiate()
	add_child_autofree(view)
	view.setup(unit)
	view.set_process(false)
	return view


func _run(view: UnitView, seconds: float) -> float:
	for i: int in roundi(seconds * 60.0):
		view._react(1.0 / 60.0)
	return (view.get_node("Sprite") as AnimatedSprite2D).position.x


func test_every_hit_kind_shows_and_cleans_up() -> void:
	var effects: BattleEffects = EFFECTS.instantiate()
	add_child_autofree(effects)
	for kind: StringName in BattleEffects.HITS:
		effects.hit(kind, Vector2.ZERO, Color.RED, 1.0)
	assert_eq(effects.get_child_count(), BattleEffects.HITS.size() * 2, "자국과 빛이 하나씩")
	await wait_seconds(0.8)
	assert_eq(effects.get_child_count(), 0, "끝나면 남지 않는다")


func test_monster_is_pushed_back_and_returns() -> void:
	var view: UnitView = _view(data.monsters[0])
	view.struck(30.0, Color.RED)
	assert_almost_eq(_run(view, 0.05), 30.0, 3.0, "정한 만큼 뒤로 밀린다")
	assert_almost_eq(_run(view, 0.7), 0.0, 1.0, "제자리로 돌아온다")


func test_hero_is_pushed_the_other_way() -> void:
	var view: UnitView = _view(data.party[0])
	view.unit.is_hero = true
	view.struck(30.0, Color.RED)
	assert_lt(_run(view, 0.05), -10.0, "왼쪽으로 밀린다")
	assert_almost_eq(_run(view, 0.7), 0.0, 1.0, "제자리로 돌아온다")
	assert_gt(view.hit_position().x, view.body_position().x, "몬스터가 있는 오른쪽을 맞는다")


func test_knight_blocks_with_the_shield() -> void:
	var knight: CharacterData = data.party[0]
	assert_ne(knight.guard_point, Vector2.ZERO, "방패가 있다")
	var view: UnitView = _view(knight)
	view.unit.is_hero = true
	for i: int in 20:
		assert_lt(view.hit_position().distance_to(view.global_position + knight.guard_point), 40.0, "방패에 맞는다")


func test_feet_keep_up_with_the_ground() -> void:
	var view: UnitView = _view(data.party[0])
	var sprite: AnimatedSprite2D = view.get_node("Sprite")
	var strides: Dictionary = {1.0: 1.0, 1.4: 1.4, -0.5: -0.5, 1.95: UnitView.MAX_STRIDE}
	for pace: float in strides:
		view.pace = pace
		view._update_loop()
		assert_eq(sprite.animation, &"run")
		assert_almost_eq(sprite.get_playing_speed(), strides[pace], 0.001, "나아가는 만큼 발을 구른다")
	view.pace = 0.0
	view._update_loop()
	assert_eq(sprite.animation, &"idle")
	assert_almost_eq(sprite.get_playing_speed(), 1.0, 0.001)


func test_monster_hits_are_drawn_leftward() -> void:
	var effects: BattleEffects = EFFECTS.instantiate()
	add_child_autofree(effects)
	effects.hit(&"crush", Vector2.ZERO, Color.RED, 0.5, true)
	effects.claw(Vector2.ZERO, Color.RED, 0.5)
	var marks: Array = effects.get_children().filter(func(n: Node) -> bool: return n is Sprite2D and n.hframes > 1)
	assert_eq(marks.size(), 4, "충격 하나와 발톱 자국 셋")
	for mark: Sprite2D in marks:
		assert_lt(mark.scale.x, 0.0)
		assert_gt(mark.scale.y, 0.0)
	await wait_seconds(0.8)
	assert_eq(effects.get_child_count(), 0, "끝나면 남지 않는다")


## 실제 전투 화면에서 몬스터마다, 스킬마다 자국이 남는지, 청소년이 하기에 핏빛은 아닌지 본다.
func test_every_hit_leaves_a_bloodless_mark() -> void:
	var main: Node = load("res://scenes/main/main.tscn").instantiate()
	main.save_path = "user://test_hit_save.cfg"
	add_child(main)
	main.set_process(false)
	var hero: Combatant = main.session.battle.party[0]
	for monster_data: MonsterData in data.monsters:
		var monster := Combatant.new()
		monster.data = monster_data
		main._on_monster_spawned(monster)
		for skill: SkillData in [null, monster_data.skill]:
			var before: int = main.get_node("Effects").get_child_count()
			main._on_damaged(hero, 10, monster, skill, false)
			assert_gt(main.get_node("Effects").get_child_count(), before + 2, "%s: 숫자 말고도 자국과 빛" % monster_data.display_name)
		for attacker: Combatant in main.session.battle.party:
			var symbol: SymbolData = load("res://data/symbols/%s.tres" % (attacker.data as CharacterData).symbol_id)
			for skill: SkillData in [null, symbol.pair_skill, symbol.triple_skill]:
				main._on_damaged(monster, 10, attacker, skill, false)
		main._on_died(monster)
		main._shake = 0.0
		main._on_damaged(hero, 10, monster, null, false)
		if monster_data.id == &"ogre":
			assert_gt(main._shake, 0.0, "%s: 때리던 중에 쓰러져도 끝까지 보여 준다" % monster_data.display_name)
	var tints: Dictionary = main.get_node("Effects")._tints
	assert_gt(tints.size(), 5, "몬스터와 공격마다 색이 다르다")
	for tint: Color in tints:
		var red: bool = tint.s > 0.45 and (tint.h < 0.05 or tint.h > 0.93)
		assert_false(red, "%s은 핏빛이다" % tint.to_html(false))
	main.free()
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://test_hit_save.cfg"))


func test_bigger_monster_is_pushed_less() -> void:
	var small: UnitView = _view(data.monsters[0])
	var boss: UnitView = _view(data.monsters.back())
	small.struck(30.0, Color.RED)
	boss.struck(30.0, Color.RED)
	assert_gt(_run(small, 0.05), _run(boss, 0.05))


func test_hit_stop_ends() -> void:
	var view: UnitView = _view(data.monsters[0])
	view.freeze(0.05)
	var sprite: AnimatedSprite2D = view.get_node("Sprite")
	assert_eq(sprite.speed_scale, 0.0)
	_run(view, 0.2)
	assert_eq(sprite.speed_scale, 1.0)


func test_projectile_follows_moving_monster() -> void:
	var effects: BattleEffects = EFFECTS.instantiate()
	add_child_autofree(effects)
	var view: UnitView = _view(data.monsters[0])
	view.position = Vector2(900, 0)
	effects.projectile(effects.arrow_texture, Vector2.ZERO, view.body_position(), 0.3, 0.5, view)
	view.position.x = 500.0
	await wait_seconds(0.15)
	var arrow: Sprite2D = effects.get_child(0)
	var goal: Vector2 = view.body_position()
	var t: float = arrow.position.x / goal.x
	assert_between(t, 0.1, 0.95, "옮겨 간 자리로 가는 중이다")
	assert_almost_eq(arrow.position.y, goal.y * t - BattleEffects.ARROW_LIFT * 4.0 * t * (1.0 - t), 1.0, "동료 머리 위로 포물선을 그린다")


func test_magic_flies_in_a_straight_line() -> void:
	var effects: BattleEffects = EFFECTS.instantiate()
	add_child_autofree(effects)
	var goal := Vector2(600, 300)
	effects.projectile(effects.fireball_texture, Vector2.ZERO, goal, 0.3)
	var orb: Sprite2D = effects.get_children().filter(func(n: Node) -> bool: return n.texture == effects.fireball_texture)[0]
	for i: int in 4:
		await wait_seconds(0.05)
		assert_almost_eq(orb.position.angle(), goal.angle(), 0.001, "직선에서 벗어나지 않는다")
	assert_gt(orb.position.x, 60.0)


func test_shots_pass_behind_the_knight() -> void:
	var main: Node = load("res://scenes/main/main.tscn").instantiate()
	main.save_path = "user://test_shots_save.cfg"
	add_child(main)
	main.set_process(false)
	var party: Array[Combatant] = main.session.battle.party
	var shots: Node2D = main.get_node("World/Units/Shots")
	assert_lt(main._views[party[1]].get_index(), shots.get_index(), "궁수보다 앞에 그린다")
	assert_lt(shots.get_index(), main._views[party[0]].get_index(), "기사의 얼굴을 가리지 않는다")
	var from: Vector2 = main._views[party[2]].muzzle_position()
	main._effects.projectile((party[2].data as CharacterData).projectile, from, from + Vector2(900, 0), 0.3)
	assert_eq(shots.get_child_count(), 2, "구슬과 빛줄기")
	assert_almost_eq((shots.get_child(1) as Node2D).global_position, from, Vector2.ONE, "지팡이에서 떠난다")
	main.free()
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://test_shots_save.cfg"))


func test_every_hero_weapon_has_a_hit_effect() -> void:
	var main: GDScript = load("res://scenes/main/main.gd")
	for character: CharacterData in data.party:
		var kind: StringName = main.HIT_KINDS.get(character.symbol_id, &"")
		assert_true(BattleEffects.HITS.has(kind), "%s의 타격 이펙트" % character.display_name)
