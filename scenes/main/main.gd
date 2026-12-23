extends Node2D
## 메인 전투 화면. 규칙(core)의 신호를 받아 각 화면 요소에 전달한다.

const UNIT_VIEW: PackedScene = preload("res://scenes/battle/unit_view.tscn")
const CREAM := Color("e8dcc2")
const GOLD := Color("e3a95a")
const HEAL_GREEN := Color("a9c79a")
const HURT_RED := Color("d4573d")
const HURT_NUMBER := Color("ffc4ae")
const CRITICAL := Color("ff8a3d")
const DODGE_BLUE := Color("a9c7e0")
## 몬스터가 쓰는 스킬의 이름과 피해 숫자
const CURSE_PURPLE := Color("bd96ee")
## 갑옷과 무기가 부딪쳐 튀는 불똥. 청소년도 하는 게임이라 맞은 자국에 핏빛은 쓰지 않는다.
const SPARK := Color("ffb840")
## 땅을 내려칠 때 이는 흙먼지
const DUST := Color("8d7a62")
## 할퀴어 공격하는 몬스터. 나머지는 무겁게 내려친다.
const CLAWED: Array[StringName] = [&"wolf", &"wraith"]
## 어두운 그림이라 1보다 큰 값으로 환하게 번쩍이게 한다.
const HURT_FLASH := Color(1.9, 1.8, 1.55)
const HEAL_FLASH := Color(1.5, 1.9, 1.4)
const UPGRADE_FLASH := Color(1.9, 1.6, 1.0)
## 캐릭터의 무기(슬롯 그림)별 타격 이펙트
const HIT_KINDS: Dictionary[StringName, StringName] = {&"sword": &"cut", &"bow": &"pierce", &"staff": &"arcane"}
## 발이 닿는 높이 (화면 높이 대비)
const GROUND_RATIO: float = 908.0 / 1080.0
const SLOT_Y: float = 234.0
const MAX_SHAKE: float = 18.0
## 근접 공격이 맞는 순간 멈추는 시간(초)
const HIT_STOP: float = 0.07
const SKILL_STOP: float = 0.11
## 소리가 가장 크게 터지기까지 걸리는 시간(초). 이만큼 먼저 틀어야 동작과 맞는다.
const SWING_LEAD: float = 0.09
const DRAW_TIME: float = 0.5
const CHARGE_TIME: float = 0.48
## 스킬 연출별로 몬스터가 맞는 순간의 소리
const SKILL_HITS: Dictionary[StringName, StringName] = {&"wave": &"heavy_hit", &"fire_rain": &"fire_hit", &"arrow_rain": &"arrow_hit"}
const WEAPON_HITS: Dictionary[StringName, StringName] = {&"cut": &"sword_hit", &"pierce": &"arrow_hit", &"arcane": &"magic_hit"}

## 강화한 뒤 저장하기까지 모아 두는 시간(초). 누르고 있는 동안 매번 쓰지 않는다.
const SAVE_GAP: float = 1.0
## 누르고 있을 때 머리 위 글자가 겹치지 않게 띄우는 간격(초)
const UPGRADE_TEXT_GAP: float = 0.3

@export var game_data: GameData

var session: GameSession
var save_path: String = SaveFile.PATH

var _views: Dictionary[Combatant, UnitView] = {}
var _shake: float = 0.0
var _shown_stage: int = 1
var _dim_tween: Tween
var _unsaved: bool = false
var _save_wait: float = 0.0
var _upgrade_text_wait: float = 0.0

@onready var _background: ScrollingBackground = $World/Background
@onready var _world: Node2D = $World
@onready var _mist: ColorRect = $World/Mist
@onready var _dim: ColorRect = $World/Dim
@onready var _vignette: ColorRect = $Vignette
@onready var _leaves: CPUParticles2D = $Leaves
@onready var _units: Node2D = $World/Units
@onready var _effects: BattleEffects = $Effects
@onready var _skills: SkillEffects = $Skills
@onready var _slot: SlotView = $Slot
@onready var _hud: Hud = $Hud


func _ready() -> void:
	session = GameSession.new(game_data)
	SaveFile.restore(session, save_path)
	var battle: BattleState = session.battle
	battle.monster_spawned.connect(_on_monster_spawned)
	battle.attack_started.connect(_on_attack_started)
	battle.skill_cast.connect(_on_skill_cast)
	battle.damaged.connect(_on_damaged)
	battle.dodged.connect(_on_dodged)
	battle.healed.connect(_on_healed)
	battle.died.connect(_on_died)
	battle.revived.connect(func(unit: Combatant) -> void: _views[unit].set_down(false))
	battle.coins_gained.connect(_on_coins_gained)
	battle.stones_gained.connect(_on_stones_gained)
	battle.stage_changed.connect(_on_stage_changed)
	battle.monster_cast.connect(_on_monster_cast)
	battle.party_wiped.connect(func() -> void:
		Sound.play(&"wipe")
		_effects.banner(_center(), "전멸! 이전 스테이지로 돌아갑니다", HURT_RED))
	session.growth.upgraded.connect(_on_upgraded)
	session.slot.effect_triggered.connect(_on_slot_effect)
	_hud.unfinished_pressed.connect(func() -> void: _effects.banner(_center(), "준비 중입니다", CREAM))
	_slot.symbol_launched.connect(_on_symbol_launched)
	_skills.shook.connect(func(strength: float) -> void: _shake = maxf(_shake, minf(strength, MAX_SHAKE)))
	_effects.shots = $World/Units/Shots

	# 뒤에 선 캐릭터부터 그려 앞사람이 위에 오게 한다.
	for i: int in range(battle.party.size() - 1, -1, -1):
		_add_unit(battle.party[i])
	# 마법과 화살은 맨 앞에 나선 기사의 얼굴을 가리지 않게 그 뒤로 지나간다.
	_units.move_child(_effects.shots, _views[battle.party[0]].get_index() - 1)
	_slot.setup(session.slot)
	_hud.setup(session)
	_shown_stage = battle.stage
	_hud.show_stage(battle.stage)
	Sound.music(&"forest")
	get_viewport().size_changed.connect(_layout)
	_layout()


func _process(delta: float) -> void:
	var battle: BattleState = session.battle
	battle.open_width = _hud.open_width()
	session.tick(delta)
	_background.scroll(battle.scroll_speed() * delta)
	for unit: Combatant in _views:
		_views[unit].pace = battle.pace(unit)
		_views[unit].guarded = unit.is_hero and battle.guard_left > 0.0
	_hud.show_progress(battle.progress())
	if battle.boss_time_left > 0.0:
		_hud.show_boss_time(battle.boss_time_left)
	_upgrade_text_wait -= delta
	_save_wait -= delta
	if _unsaved and _save_wait <= 0.0:
		_save()
	_shake = move_toward(_shake, 0.0, 60.0 * delta)
	_world.position = Vector2(randf_range(-_shake, _shake), randf_range(-_shake, _shake))


## 폰에서는 화면을 벗어난 뒤 말없이 꺼질 수 있어 그때도 저장한다.
func _notification(what: int) -> void:
	if session != null and what in [NOTIFICATION_APPLICATION_PAUSED, NOTIFICATION_EXIT_TREE]:
		_save()


func _save() -> void:
	_unsaved = false
	_save_wait = SAVE_GAP
	var error: Error = SaveFile.save(session, save_path)
	if error != OK:
		push_warning("진행 상황을 저장하지 못했다: %s" % error_string(error))


## 개발용: 숫자 1~6은 해당 그림 3개 일치, Shift와 함께 누르면 2개 일치. 0은 보스전.
func _unhandled_key_input(event: InputEvent) -> void:
	var key := event as InputEventKey
	if not OS.is_debug_build() or not key.pressed or key.echo:
		return
	if key.physical_keycode == KEY_0:
		session.battle.skip_to_boss()
	var index: int = key.physical_keycode - KEY_1
	if index >= 0 and index < game_data.slot_table.symbols.size():
		session.slot.force(game_data.slot_table.symbols[index], 2 if key.shift_pressed else 3)


## 개발용: 폰에는 숫자 키가 없어 화면을 눌러 확인한다. 캐릭터는 그 캐릭터의 스킬, 위쪽 스테이지 표시는 보스전.
func _unhandled_input(event: InputEvent) -> void:
	var press := event as InputEventMouseButton
	if not OS.is_debug_build() or press == null or not press.pressed or press.button_index != MOUSE_BUTTON_LEFT:
		return
	if absf(press.position.x - get_viewport_rect().size.x / 2.0) < 220.0 and press.position.y < 110.0:
		session.battle.skip_to_boss()
		return
	for hero: Combatant in session.battle.party:
		var offset: Vector2 = press.position - _views[hero].body_position()
		if absf(offset.x) < 100.0 and absf(offset.y) < hero.data.height * 0.6:
			session.slot.force(game_data.slot_table.find((hero.data as CharacterData).symbol_id), 3)
			return


func _layout() -> void:
	var view_size: Vector2 = get_viewport_rect().size
	# 화면이 흔들려도 가장자리가 비지 않게 배경을 조금 크게 깐다.
	_background.position = Vector2(-MAX_SHAKE, -MAX_SHAKE)
	_background.fit(view_size + Vector2(MAX_SHAKE, MAX_SHAKE) * 2.0)
	_mist.position = _background.position
	_mist.size = view_size + Vector2(MAX_SHAKE, MAX_SHAKE) * 2.0
	_dim.position = _mist.position
	_dim.size = _mist.size
	_vignette.size = view_size
	_leaves.position = Vector2(view_size.x * 0.6, -20.0)
	_leaves.emission_rect_extents.x = view_size.x * 0.7
	_units.position.y = view_size.y * GROUND_RATIO
	_slot.position = Vector2(view_size.x / 2.0, SLOT_Y)
	session.battle.view_width = maxf(1920.0, view_size.x)


func _add_unit(unit: Combatant) -> void:
	var view: UnitView = UNIT_VIEW.instantiate()
	_units.add_child(view)
	view.setup(unit)
	_views[unit] = view
	view.stepped.connect(_on_stepped.bind(unit))


func _on_monster_spawned(monster: Combatant) -> void:
	_add_unit(monster)
	if (monster.data as MonsterData).is_boss:
		Sound.music(&"boss")
		Sound.play(&"boss_roar", 0.3)


## 발소리는 맨 앞 캐릭터와 오우거만 낸다. 모두 내면 시끄럽다.
func _on_stepped(unit: Combatant) -> void:
	if unit.data.id == &"ogre":
		Sound.play(&"ogre_step")
	elif unit.is_hero and unit == session.battle.front_hero():
		Sound.play(&"step")


func _on_attack_started(attacker: Combatant, target: Combatant, windup: float, travel: float) -> void:
	_views[attacker].attack(null, attacker.attack_speed)
	_play_attack(attacker, windup)
	var character := attacker.data as CharacterData
	# 검이 지나간 자국은 공격 동작 안에 그려져 있다.
	if character == null or character.projectile == null:
		return
	# 투사체가 떠나는 프레임까지 기다린다.
	await get_tree().create_timer(windup).timeout
	if not attacker.is_alive() or not _views.has(target):
		return
	Sound.play(&"bow_shot" if HIT_KINDS[character.symbol_id] == &"pierce" else &"magic_shot")
	_effects.projectile(character.projectile, _views[attacker].muzzle_position(), _views[target].body_position(), travel, character.projectile_scale, _views[target])


func _play_attack(attacker: Combatant, windup: float) -> void:
	var character := attacker.data as CharacterData
	if character == null:
		Sound.play(StringName("%s_attack" % attacker.data.id))
		return
	match HIT_KINDS[character.symbol_id]:
		&"cut":
			Sound.play(&"sword_swing", windup - SWING_LEAD)
		&"pierce":
			Sound.play(&"bow_draw", windup - DRAW_TIME)
		&"arcane":
			Sound.play(&"magic_charge", windup - CHARGE_TIME)


func _on_skill_cast(caster: Combatant, skill: SkillData, targets: Array[Combatant]) -> void:
	var view: UnitView = _views[caster]
	view.attack(skill)
	_play_attack(caster, caster.data.attack_windup)
	_effects.banner(view.top_position(), skill.display_name + "!", caster.data.color.lerp(CREAM, 0.45))
	var views: Array[UnitView] = []
	for target: Combatant in targets:
		views.append(_views[target])
	_skills.play(skill, view, views, _units.global_position.y)
	if skill.grand:
		_darken(skill.hit_time(skill.hits - 1, 0.0))
		if skill.visual == &"fire_rain":
			Sound.play(&"meteor_fall")


## 큰 스킬이 나가는 동안 배경을 어둡게 해 이펙트가 돋보이게 한다.
func _darken(seconds: float) -> void:
	if _dim_tween != null:
		_dim_tween.kill()
	_dim_tween = create_tween()
	_dim_tween.tween_property(_dim, "color:a", 0.62, 0.25)
	_dim_tween.tween_interval(seconds)
	_dim_tween.tween_property(_dim, "color:a", 0.0, 0.5)


## 전원을 치는 스킬은 땅이 울리고, 맨 뒤를 노리는 스킬은 혼백이 날아간다.
func _on_monster_cast(monster: Combatant, skill: SkillData, targets: Array[Combatant]) -> void:
	var view: UnitView = _views[monster]
	var boss: bool = (monster.data as MonsterData).is_boss
	view.attack()
	Sound.play(StringName("%s_attack" % monster.data.id))
	if boss:
		_effects.banner(view.top_position(), skill.display_name + "!", HURT_RED)
	else:
		_effects.number(view.top_position(), skill.display_name, CURSE_PURPLE, 30)
	await get_tree().create_timer(monster.data.attack_windup).timeout
	if not _views.has(monster):
		return
	if skill.target == SkillData.Target.REAR:
		var orb: Texture2D = (session.battle.party.back().data as CharacterData).projectile
		Sound.play(&"magic_shot")
		_effects.projectile(orb, view.body_position(), _views[targets[0]].body_position(), skill.impact_delay, 0.4, _views[targets[0]])
		return
	Sound.play(&"boss_slam", 0.0, 1.0 if boss else 1.3)
	_shake = maxf(_shake, MAX_SHAKE if boss else 9.0)
	for target: Combatant in targets:
		_effects.burst(Vector2(target.x, _units.global_position.y), 320.0 if boss else 230.0, DUST)


func _on_dodged(target: Combatant, _attacker: Combatant) -> void:
	var view: UnitView = _views[target]
	view.dodge()
	if target.is_hero:
		_effects.number(view.top_position() + Vector2(0, 40), "회피", DODGE_BLUE, 32)
	else:
		_effects.number(view.top_position() + Vector2(0, 74), "빗나감", Color(CREAM, 0.75), 28)


func _on_damaged(target: Combatant, amount: int, attacker: Combatant, skill: SkillData, critical: bool) -> void:
	var view: UnitView = _views[target]
	if target.is_hero:
		Sound.play(&"armor_hit")
		view.flash(HURT_FLASH)
		_strike_hero(view, attacker, skill)
		# 맞은 자국과 겹쳐도 읽히게 밝은 색으로, 몸 위쪽에 쓴다.
		var at: Vector2 = view.body_position() - Vector2(0, target.data.height * 0.22)
		_effects.number(at, Hud.with_commas(amount), HURT_NUMBER if skill == null else CURSE_PURPLE, 32 if skill == null else 38)
	else:
		_strike(view, attacker, skill)
		# 연타는 숫자가 한 줄로 쌓이지 않게 흩뜨린다.
		var shift: float = randf_range(-80.0, 80.0) if skill != null and skill.hits > 1 else _number_shift(attacker)
		var color: Color = CRITICAL if critical else GOLD if skill != null else CREAM
		_effects.number(view.top_position() + Vector2(shift, 74), Hud.with_commas(amount), color, roundi(_number_size(skill) * (1.4 if critical else 1.0)))


## 쉴 새 없이 꽂히는 화살비는 숫자가 겹치지 않게 작게 쓴다.
func _number_size(skill: SkillData) -> int:
	if skill == null:
		return 36
	return 34 if skill.visual == &"arrow_rain" else 54


## 검사는 왼쪽, 궁수는 가운데, 마법사는 오른쪽에 숫자가 뜬다.
func _number_shift(attacker: Combatant) -> float:
	var order: int = [&"sword", &"bow", &"staff"].find((attacker.data as CharacterData).symbol_id) if attacker != null else 1
	return (order - 1) * 58.0


## 몬스터가 맞는 순간: 무기에 맞는 자국, 번쩍임, 밀려남, 멈칫함을 한꺼번에 건다.
func _strike(view: UnitView, attacker: Combatant, skill: SkillData) -> void:
	if attacker == null:
		return
	var character := attacker.data as CharacterData
	var kind: StringName = HIT_KINDS[character.symbol_id]
	# 마법은 마법사의 색으로, 베이거나 찔리면 몬스터마다 정한 색으로 튄다.
	var color: Color = character.color if kind == &"arcane" else view.unit.data.color
	var at: Vector2 = view.hit_position()
	Sound.play(WEAPON_HITS[kind] if skill == null else SKILL_HITS[skill.visual])
	if skill == null:
		_effects.hit(kind, at, color, 0.95 if kind == &"cut" else 0.72)
		view.struck(30.0 if kind == &"cut" else 18.0, color)
		if kind == &"cut":
			_views[attacker].freeze(HIT_STOP)
			view.freeze(HIT_STOP)
			_shake = maxf(_shake, 5.0)
	else:
		match skill.visual:
			&"wave":
				_effects.hit(kind, at, SPARK, 1.15)
				_effects.hit(&"crush", at, SPARK, 0.7)
				view.struck(52.0, SPARK)
				view.freeze(SKILL_STOP)
			&"fire_rain":
				view.struck(34.0, SkillEffects.FIRE)
			&"arrow_rain":
				_effects.hit(kind, at, SkillEffects.LIGHT, 0.6)
				view.struck(10.0, SkillEffects.LIGHT)
	if kind == &"pierce":
		view.stick(character.projectile, character.projectile_scale, 0.0 if skill == null else PI / 2.0)


## 캐릭터가 맞는 순간: 늑대는 할퀴고, 오우거는 짓누르고, 스킬은 종류에 맞는 자국을 남긴다.
func _strike_hero(view: UnitView, attacker: Combatant, skill: SkillData) -> void:
	if attacker == null:
		return
	var at: Vector2 = view.hit_position()
	if skill != null:
		if skill.target == SkillData.Target.REAR:
			_effects.hit(&"arcane", at, CURSE_PURPLE, 0.8, true)
			view.struck(30.0, CURSE_PURPLE, 0.6)
		else:
			_effects.hit(&"crush", at, DUST, 0.75, true)
			view.struck(48.0, DUST, 0.6)
		return
	if CLAWED.has(attacker.data.id):
		var claw: Color = attacker.data.color.lerp(Color.WHITE, 0.35)
		_effects.claw(at, claw, 0.6)
		view.struck(16.0, claw, 0.4)
		return
	var boss: bool = (attacker.data as MonsterData).is_boss
	_effects.hit(&"crush", at, SPARK, 0.9 if boss else 0.65, true)
	view.struck(44.0 if boss else 32.0, SPARK, 0.6)
	view.freeze(HIT_STOP)
	# 때리던 중에 쓰러져 이미 사라졌을 수 있다.
	if _views.has(attacker):
		_views[attacker].freeze(HIT_STOP)
	_shake = maxf(_shake, 9.0 if boss else 6.0)


func _on_healed(target: Combatant, amount: int) -> void:
	_views[target].flash(HEAL_FLASH)
	if amount == 0:
		return
	_effects.number(_views[target].body_position(), "+%d" % amount, HEAL_GREEN, 36)


func _on_died(unit: Combatant) -> void:
	if unit.is_hero:
		Sound.play(&"hero_down")
		_views[unit].set_down(true)
		return
	# 쓰러지는 순간에는 한 번 더 크게 터진다.
	_effects.hit(&"crush", _views[unit].body_position(), unit.data.color, clampf(unit.data.height / 260.0, 0.75, 1.5))
	Sound.play(&"burst")
	Sound.play(StringName("%s_die" % unit.data.id))
	_shake = maxf(_shake, 8.0)
	_views[unit].vanish()
	_views.erase(unit)


func _on_coins_gained(_amount: int, source: Combatant) -> void:
	_hud.set_coins(session.battle.coins)
	if source != null:
		var from := Vector2(source.x, _units.global_position.y - 60.0)
		_effects.fly(game_data.slot_table.find(&"coin").texture, from, _hud.coin_position(), 0.55, 0.22, 0.2)
		Sound.play(&"coin", 0.55)


func _on_stones_gained(_amount: int) -> void:
	_hud.set_stones(session.battle.stones)


func _on_upgraded(hero: Combatant, upgrade: UpgradeData) -> void:
	_unsaved = true
	_hud.set_coins(session.battle.coins)
	_hud.set_stones(session.battle.stones)
	Sound.play(&"coin" if upgrade.currency == UpgradeData.Currency.COINS else &"luck")
	if _upgrade_text_wait > 0.0:
		return
	_upgrade_text_wait = UPGRADE_TEXT_GAP
	_views[hero].flash(UPGRADE_FLASH)
	_effects.number(_views[hero].top_position(), "%s %s" % [upgrade.display_name, Hud.stat_text(upgrade, session.growth.value(hero, upgrade))], GOLD, 30)


func _on_stage_changed(stage: int) -> void:
	# 전멸로 돌아가면 남은 몬스터가 있으므로 화면에서도 치운다.
	for unit: Combatant in _views.keys():
		if not unit.is_hero:
			_views[unit].vanish()
			_views.erase(unit)
	_unsaved = true
	_hud.show_stage(stage)
	Sound.music(&"forest")
	if stage > _shown_stage:
		Sound.play(&"stage_clear")
	_shown_stage = stage


func _on_symbol_launched(symbol: SymbolData, from: Vector2, time: float) -> void:
	var skill: SkillData = symbol.triple_skill
	var target: Vector2
	match skill.kind:
		SkillData.Kind.COINS:
			target = _hud.coin_position()
		SkillData.Kind.STONES:
			target = _hud.stone_position()
		SkillData.Kind.HEAL:
			target = _views[session.battle.party[1]].body_position()
		_:
			target = _views[session.battle.hero_for_symbol(symbol.id)].body_position()
	_effects.fly(symbol.texture, from, target, time, 0.5, 0.22)


## 스킬은 시전할 때 이름이 나오므로 보상과 회복만 여기서 알린다.
func _on_slot_effect(result: SlotResult) -> void:
	var skill: SkillData = result.symbol.skill_for(result.match_count)
	var text: String = skill.display_name
	match skill.kind:
		SkillData.Kind.DAMAGE:
			return
		SkillData.Kind.HEAL:
			Sound.play(&"heal")
		SkillData.Kind.COINS:
			Sound.play(&"coins_big")
			text = "코인 +%s" % Hud.with_commas(roundi(game_data.coins_at(session.battle.stage) * skill.power))
		SkillData.Kind.STONES:
			Sound.play(&"chest")
			text = "강화석 +%d" % roundi(skill.power)
	_effects.banner(_slot.position + Vector2(0, 200), text, result.symbol.color.lerp(CREAM, 0.45))


func _center() -> Vector2:
	return get_viewport_rect().size * Vector2(0.5, 0.45)
