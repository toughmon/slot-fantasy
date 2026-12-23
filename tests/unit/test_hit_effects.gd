extends GutTest
## 몬스터가 맞을 때의 이펙트와 반응.

const EFFECTS: PackedScene = preload("res://scenes/battle/battle_effects.tscn")
const UNIT_VIEW: PackedScene = preload("res://scenes/battle/unit_view.tscn")

var data: GameData = load("res://data/game_data.tres")


func _view(monster: MonsterData) -> UnitView:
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
	effects.projectile(effects.arrow_texture, Vector2.ZERO, view.body_position(), 0.3, 0.5, false, view)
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


func test_every_hero_weapon_has_a_hit_effect() -> void:
	var main: GDScript = load("res://scenes/main/main.gd")
	for character: CharacterData in data.party:
		var kind: StringName = main.HIT_KINDS.get(character.symbol_id, &"")
		assert_true(BattleEffects.HITS.has(kind), "%s의 타격 이펙트" % character.display_name)
