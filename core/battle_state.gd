class_name BattleState
extends RefCounted
## 전투 규칙. 화면은 신호를 듣고 보여주기만 한다.

signal monster_spawned(monster: Combatant)
## 공격 동작 시작. windup초 뒤 무기가 닿거나 투사체가 떠나고, travel초 더 날아가 맞는다.
signal attack_started(attacker: Combatant, target: Combatant, windup: float, travel: float)
signal skill_cast(caster: Combatant, skill: SkillData, targets: Array[Combatant])
## 몬스터가 스킬을 쓴다. 공격 동작이 끝나고 skill.impact_delay초 뒤에 맞는다.
signal monster_cast(monster: Combatant, skill: SkillData, targets: Array[Combatant])
## attacker는 때린 쪽, skill은 기본 공격이면 null
signal damaged(target: Combatant, amount: int, attacker: Combatant, skill: SkillData, critical: bool)
signal dodged(target: Combatant, attacker: Combatant)
signal healed(target: Combatant, amount: int)
signal died(unit: Combatant)
signal revived(unit: Combatant)
signal coins_gained(amount: int, source: Combatant)
signal stones_gained(amount: int)
signal stage_changed(stage: int)
signal party_wiped

enum Phase { RUNNING, FIGHTING, WIPED }

## 달리기 동작에서 발이 땅을 미는 속도와 같아야 미끄러져 보이지 않는다.
const SCROLL_SPEED: float = 442.0
## 앞서 나간 캐릭터를 동료들이 따라잡는 동안 더해지는 빠르기(px/s). 가까워질수록 느려진다.
const CATCH_UP_SPEED: float = 330.0
const CATCH_UP_MIN: float = 40.0
## 앞장서는 캐릭터가 적을 맞으러 나가는 한계. 더 나가면 동료와 따로 노는 것처럼 보인다.
const FRONT_LINE: float = 1080.0
## 싸우면서 다음 몬스터에게 다가가는 한계. 궁수의 화살이 닿는 곳까지다.
const ADVANCE_LINE: float = 1300.0
## 창이 화면을 가려도 맨 앞 몬스터는 이만큼 보이게 한다.
const FRONT_ROOM: float = 190.0
## 몬스터가 등장하는 자리. 화면 오른쪽 끝에서 이만큼 바깥이다.
const SPAWN_MARGIN: float = 130.0
const RUN_TIME: float = 0.8
const WIPE_TIME: float = 2.0
## 맨 앞 캐릭터와 맨 앞 몬스터의 몸 앞쪽 사이 거리. 칼끝이 몸속까지 들어가야 한다.
const MELEE_GAP: float = 245.0
## 무기가 나간 뒤 다음 공격을 시작할 수 있을 때까지(초)
const RECOVER_TIME: float = 0.15
## 전투가 붙으면 앞사람부터 차례로 공격을 시작하는 간격(초)
const OPENING_GAP: float = 0.16
const NEAR_RANGE: float = 420.0
const SPLASH_RANGE: float = 240.0

var game_data: GameData
var party: Array[Combatant] = []
var monsters: Array[Combatant] = []
var phase: Phase = Phase.RUNNING
var stage: int = 1
var wave: int = 1
var coins: int = 0
var stones: int = 0
var guard_left: float = 0.0
## 보스전 남은 시간. 보스전이 아니면 0
var boss_time_left: float = 0.0
## 화면의 가로 길이. 화면이 더 넓으면 화면 쪽에서 알려 준다.
var view_width: float = 1920.0
## 창에 가리지 않은 오른쪽 끝. 앞장서는 캐릭터는 창 뒤로 나가 싸우지 않는다.
var open_width: float = INF
var rng := RandomNumberGenerator.new()

var _phase_left: float = RUN_TIME
var _wave_size: int = 1
## 이번 웨이브의 몬스터와 맞붙었는지. 그 뒤로는 앞장선 캐릭터가 다음 적에게 나아갈 때만 움직인다.
var _engaged: bool = false
var _scroll: float = 0.0
var _slam_left: float = 0.0
## 개발용으로 보스전에 건너뛰기 전의 스테이지. 건너뛰지 않았으면 0
var _skipped_from: int = 0
var _guard_reduction: float = 0.0
var _pending: Array[PendingHit] = []
var _queued_skills: Array[SkillCast] = []


## 잠시 뒤 들어갈 타격
class PendingHit:
	var left: float
	var attacker: Combatant
	var target: Combatant
	var skill: SkillData


class SkillCast:
	var caster: Combatant
	var skill: SkillData


func _init(data: GameData, random_seed: int = -1) -> void:
	game_data = data
	if random_seed >= 0:
		rng.seed = random_seed
	else:
		rng.randomize()
	for character: CharacterData in data.party:
		var hero := Combatant.new()
		hero.data = character
		hero.is_hero = true
		hero.max_hp = character.max_hp
		hero.hp = character.max_hp
		hero.attack = character.attack
		hero.skill_attack = character.skill_attack
		hero.defense = character.defense
		hero.skill_defense = character.skill_defense
		hero.attack_interval = character.attack_interval
		hero.attack_speed = character.attack_speed
		hero.accuracy = character.accuracy
		hero.evasion = character.evasion
		hero.crit_chance = character.crit_chance
		hero.crit_damage = character.crit_damage
		hero.x = character.position_x
		party.append(hero)


func tick(delta: float) -> void:
	# 멈춘 프레임. 움직인 거리를 시간으로 나눌 수 없다.
	if delta <= 0.0:
		return
	guard_left = maxf(0.0, guard_left - delta)
	_tick_pending(delta)
	match phase:
		Phase.RUNNING:
			_move_party(delta)
			_phase_left -= delta
			if _phase_left <= 0.0:
				_spawn_wave()
		Phase.FIGHTING:
			_move_party(delta)
			_move_monsters(delta)
			_cast_queued_skills()
			_tick_attacks(delta)
			_tick_boss(delta)
		Phase.WIPED:
			_phase_left -= delta
			if _phase_left <= 0.0:
				_enter_stage(maxi(1, stage - 1))


## 저장된 스테이지에서 시작한다.
func start_at(saved_stage: int) -> void:
	_enter_stage(clampi(saved_stage, 1, game_data.last_stage))


## 개발용으로 건너뛴 스테이지는 저장하지 않는다.
func stage_to_save() -> int:
	return stage if _skipped_from == 0 else _skipped_from


## 개발 중 보스전을 바로 확인한다.
func skip_to_boss() -> void:
	_skipped_from = stage_to_save()
	_enter_stage(game_data.last_stage)
	wave = game_data.waves_per_stage


## 배경이 흐르고 파티가 달리는 중인지
func is_scrolling() -> bool:
	return phase == Phase.RUNNING or phase == Phase.FIGHTING and not _engaged


## 배경이 흐르는 빠르기(px/s)
func scroll_speed() -> float:
	return _scroll


## 땅을 딛고 나아가는 빠르기. 1이면 달리기 동작 그대로, 0이면 서 있고, 음수면 뒷걸음질이다.
func pace(unit: Combatant) -> float:
	# 싸우다 함께 나아갈 때는 하던 공격을 마저 하고 따라간다.
	if unit.is_hero and _engaged and unit.busy > 0.0:
		return 0.0
	var forward: float = unit.velocity + _scroll
	return forward / SCROLL_SPEED if unit.is_hero else -forward / (unit.data as MonsterData).speed


## 스테이지 진행도 0~1
func progress() -> float:
	var per_wave: float = 1.0 / game_data.waves_per_stage
	var killed: float = 0.0
	if phase == Phase.FIGHTING:
		killed = 1.0 - float(monsters.size()) / _wave_size
	return (wave - 1 + killed) * per_wave


func hero_for_symbol(symbol_id: StringName) -> Combatant:
	for hero: Combatant in party:
		if (hero.data as CharacterData).symbol_id == symbol_id:
			return hero
	return null


func apply_slot_result(result: SlotResult) -> void:
	if result.symbol == null:
		return
	var skill: SkillData = result.symbol.skill_for(result.match_count)
	match skill.kind:
		SkillData.Kind.DAMAGE:
			# 때릴 적이 없거나 시전자가 쓰러져 있으면 준비될 때까지 기다린다.
			var cast := SkillCast.new()
			cast.caster = hero_for_symbol(result.symbol.id)
			cast.skill = skill
			_queued_skills.append(cast)
		SkillData.Kind.HEAL:
			_heal_party(skill)
		SkillData.Kind.COINS:
			_gain_coins(roundi(game_data.coins_at(stage) * skill.power), null)
		SkillData.Kind.STONES:
			stones += roundi(skill.power)
			stones_gained.emit(roundi(skill.power))


func _spawn_wave() -> void:
	phase = Phase.FIGHTING
	_engaged = false
	var lineup: Array[MonsterData] = _pick_wave()
	_wave_size = lineup.size()
	var x: float = view_width + SPAWN_MARGIN
	for data: MonsterData in lineup:
		var monster := Combatant.new()
		monster.data = data
		monster.max_hp = game_data.hp_at(stage) * data.hp_scale
		monster.hp = monster.max_hp
		monster.attack = game_data.attack_at(stage) * data.attack_scale
		monster.skill_attack = monster.attack
		monster.defense = game_data.defense_at(stage) * data.defense_scale
		monster.skill_defense = game_data.defense_at(stage) * data.skill_defense_scale
		monster.accuracy = game_data.monster_accuracy
		monster.evasion = data.evasion
		monster.attack_interval = game_data.monster_attack_interval
		monster.cooldown = rng.randf_range(0.2, monster.attack_interval)
		monster.coins = roundi(game_data.coins_at(stage) * data.coin_scale)
		monster.x = x + data.width / 2.0
		x += data.width
		monsters.append(monster)
		monster_spawned.emit(monster)
		if data.is_boss:
			boss_time_left = game_data.boss_time_limit
			_slam_left = game_data.boss_slam_interval


func _pick_wave() -> Array[MonsterData]:
	var available: Array[MonsterData] = []
	var lineup: Array[MonsterData] = []
	var boss_wave: bool = stage == game_data.last_stage and wave == game_data.waves_per_stage
	for data: MonsterData in game_data.monsters:
		if data.is_boss and boss_wave:
			lineup.append(data)
			return lineup
		if not data.is_boss and stage >= data.first_stage:
			available.append(data)
	for i: int in game_data.monsters_per_wave:
		var data: MonsterData = available[rng.randi_range(0, available.size() - 1)]
		lineup.append(data)
		if data.max_per_wave > 0 and lineup.count(data) >= data.max_per_wave:
			available.erase(data)
	return lineup


## 앞장서는 캐릭터는 적이 나타나면 대열에서 뛰쳐나가 맞붙는다. 웨이브가 끝나면 동료들이 달려와 따라잡는다.
func _move_party(delta: float) -> void:
	_scroll = SCROLL_SPEED if is_scrolling() else 0.0
	for hero: Combatant in party:
		var data := hero.data as CharacterData
		if data.charge_speed <= 0.0:
			continue
		var from: float = hero.x
		var line: float = _front_line(data.position_x)
		if not hero.is_alive():
			# 쓰러진 자리는 땅과 함께 뒤로 흐른다.
			hero.x = move_toward(hero.x, minf(hero.x, data.position_x), _scroll * delta)
		elif hero.x > line:
			# 캐릭터는 하던 대로 달리거나 싸우고, 화면이 더 흘러 동료들이 가까워진다.
			hero.x = move_toward(hero.x, line, clampf((hero.x - line) * 4.0, CATCH_UP_MIN, CATCH_UP_SPEED) * delta)
			_scroll += (from - hero.x) / delta
		elif not monsters.is_empty() and (not _engaged or hero.busy <= 0.0):
			# 맨 앞 몬스터와 맞붙는 곳까지 간다. 쓰러졌다가 적 한가운데서 일어났으면 물러선다.
			var meet: float = monsters[0].x - (monsters[0].data as MonsterData).front - MELEE_GAP
			var next: float = move_toward(hero.x, maxf(meet, data.position_x), data.charge_speed * delta)
			hero.x = minf(next, line)
			if _engaged:
				# 더 나갈 자리가 없으면 화면이 흘러 동료들도 함께 다음 적에게 나아간다.
				_scroll += (next - hero.x) / delta
		hero.velocity = (hero.x - from) / delta


## 앞장서는 캐릭터가 화면에서 나갈 수 있는 한계. 줄 끝의 몬스터까지 보이고, 창 뒤로는 나가지 않는다.
func _front_line(home: float) -> float:
	if monsters.is_empty():
		return home
	var line: float = view_width - MELEE_GAP
	for monster: Combatant in monsters:
		line -= (monster.data as MonsterData).width
	line = minf(line, ADVANCE_LINE if _engaged else FRONT_LINE)
	return maxf(home, minf(line, open_width - FRONT_ROOM - MELEE_GAP))


func _move_monsters(delta: float) -> void:
	var front: Combatant = front_hero()
	var edge: float = (party[0] if front == null else front).x + MELEE_GAP
	var settled: bool = true
	for monster: Combatant in monsters:
		var data := monster.data as MonsterData
		var stop_x: float = edge + data.front
		var from: float = monster.x
		# 앞이 비면 다가서고, 쓰러졌던 앞사람이 일어나면 물러선다.
		monster.x = move_toward(monster.x, stop_x, (data.speed + _scroll) * delta)
		monster.velocity = (monster.x - from) / delta
		settled = settled and is_equal_approx(monster.x, stop_x)
		monster.arrived = settled
		# 뒤의 몬스터는 바로 앞 몬스터가 있는 곳까지만 온다. 느린 오우거를 앞질러 겹치지 않는다.
		edge = monster.x - data.front + data.width
	if not _engaged and not monsters.is_empty() and monsters[0].arrived:
		_engaged = true
		_scroll = 0.0
		for i: int in party.size():
			party[i].velocity = 0.0
			party[i].cooldown = maxf(party[i].cooldown, i * OPENING_GAP)


## 때리는 쪽에서 몬스터의 몸 앞쪽까지 거리
func _gap(hero: Combatant, monster: Combatant) -> float:
	return monster.x - (monster.data as MonsterData).front - hero.x


## 달리는 중이거나 앞선 동작이 끝나지 않았으면 새 동작을 시작하지 않는다.
func _can_act(unit: Combatant) -> bool:
	return _engaged and unit.is_alive() and unit.busy <= 0.0 and is_zero_approx(pace(unit))


func _tick_attacks(delta: float) -> void:
	for hero: Combatant in party:
		hero.busy = maxf(0.0, hero.busy - delta)
		hero.cooldown = maxf(0.0, hero.cooldown - delta)
		var target: Combatant = _front_monster()
		var data := hero.data as CharacterData
		if target == null or not _can_act(hero) or hero.cooldown > 0.0 or _gap(hero, target) > data.attack_range:
			continue
		hero.cooldown = hero.attack_interval / hero.attack_speed
		var travel: float = 0.0
		if data.projectile != null:
			travel = (target.x - hero.x) / data.projectile_speed
		_start_attack(hero, target, travel)
	for monster: Combatant in monsters:
		monster.busy = maxf(0.0, monster.busy - delta)
		if not monster.arrived:
			continue
		monster.cooldown = maxf(0.0, monster.cooldown - delta)
		var target: Combatant = front_hero()
		if target == null or not _can_act(monster) or monster.cooldown > 0.0:
			continue
		monster.cooldown = monster.attack_interval
		monster.swings += 1
		var data := monster.data as MonsterData
		if data.skill_every > 0 and monster.swings % data.skill_every == 0:
			_cast_monster_skill(monster)
		else:
			_start_attack(monster, target, 0.0)


func _tick_boss(delta: float) -> void:
	var boss: Combatant = _front_monster()
	if boss_time_left <= 0.0 or boss == null or not boss.arrived:
		return
	boss_time_left -= delta
	_slam_left -= delta
	if _slam_left <= 0.0 and boss.busy <= 0.0:
		_slam_left = game_data.boss_slam_interval
		boss.cooldown = boss.attack_interval
		_cast_monster_skill(boss)
	if boss_time_left <= 0.0:
		_wipe()


func _start_attack(attacker: Combatant, target: Combatant, travel: float) -> void:
	var windup: float = attacker.data.attack_windup / attacker.attack_speed
	attacker.busy = windup + RECOVER_TIME
	attack_started.emit(attacker, target, windup, travel)
	_schedule_hit(windup + travel, attacker, target, null)


func _cast_monster_skill(monster: Combatant) -> void:
	var skill: SkillData = (monster.data as MonsterData).skill
	var targets: Array[Combatant] = party.filter(func(hero: Combatant) -> bool: return hero.is_alive())
	if skill.target == SkillData.Target.REAR:
		targets = targets.slice(-1)
	monster.busy = monster.data.attack_windup + RECOVER_TIME
	monster_cast.emit(monster, skill, targets)
	for hero: Combatant in targets:
		_schedule_hit(monster.data.attack_windup + skill.impact_delay, monster, hero, skill)


func _cast_queued_skills() -> void:
	var front: Combatant = _front_monster()
	if front == null:
		return
	for cast: SkillCast in _queued_skills.duplicate():
		if not _can_act(cast.caster) or _gap(cast.caster, front) > (cast.caster.data as CharacterData).attack_range:
			continue
		_queued_skills.erase(cast)
		_cast(cast.caster, cast.skill)


func _cast(caster: Combatant, skill: SkillData) -> void:
	var targets: Array[Combatant] = targets_for(skill.target)
	if skill.guard_time > 0.0:
		guard_left = skill.guard_time
		_guard_reduction = skill.guard_reduction
	# 연타는 마지막 한 발까지 한 동작이고, 기본 공격은 동작이 끝난 뒤에 잇는다.
	caster.busy = skill.busy_time(caster.data.attack_windup) + RECOVER_TIME
	caster.cooldown = maxf(caster.cooldown, caster.busy + caster.data.attack_time - caster.data.attack_windup)
	skill_cast.emit(caster, skill, targets)
	for hit: int in skill.hits:
		for target: Combatant in targets:
			_schedule_hit(skill.hit_time(hit, target.x - targets[0].x), caster, target, skill)


func targets_for(target: SkillData.Target) -> Array[Combatant]:
	var found: Array[Combatant] = []
	var front: Combatant = _front_monster()
	if front == null:
		return found
	match target:
		SkillData.Target.FRONT:
			found.append(front)
		SkillData.Target.SPLASH:
			found = monsters.filter(func(m: Combatant) -> bool: return m.x - front.x <= SPLASH_RANGE)
		SkillData.Target.NEAR:
			found = monsters.filter(func(m: Combatant) -> bool: return m.x - front.x <= NEAR_RANGE)
		SkillData.Target.ALL:
			found = monsters.duplicate()
		SkillData.Target.STRONGEST:
			var strongest: Combatant = front
			for monster: Combatant in monsters:
				if monster.hp > strongest.hp:
					strongest = monster
			found.append(strongest)
	return found


func _damage(target: Combatant, amount: float, attacker: Combatant = null, skill: SkillData = null, critical: bool = false) -> void:
	if not target.is_alive():
		return
	if target.is_hero and guard_left > 0.0:
		amount *= 1.0 - _guard_reduction
	var dealt: int = maxi(1, roundi(amount))
	target.hp = maxf(0.0, target.hp - dealt)
	damaged.emit(target, dealt, attacker, skill, critical)
	if target.is_alive():
		return
	died.emit(target)
	if target.is_hero:
		if front_hero() == null:
			_wipe()
	else:
		monsters.erase(target)
		_gain_coins(target.coins, target)
		if monsters.is_empty():
			_finish_wave()


func _finish_wave() -> void:
	_engaged = false
	_pending.clear()
	if wave < game_data.waves_per_stage:
		wave += 1
		phase = Phase.RUNNING
		_phase_left = RUN_TIME
	else:
		_enter_stage(mini(game_data.last_stage, stage + 1))


func _wipe() -> void:
	phase = Phase.WIPED
	_scroll = 0.0
	for unit: Combatant in party + monsters:
		unit.velocity = 0.0
	_phase_left = WIPE_TIME
	_pending.clear()
	_queued_skills.clear()
	boss_time_left = 0.0
	party_wiped.emit()


func _enter_stage(next_stage: int) -> void:
	stage = next_stage
	wave = 1
	monsters.clear()
	_pending.clear()
	guard_left = 0.0
	boss_time_left = 0.0
	_engaged = false
	phase = Phase.RUNNING
	_phase_left = RUN_TIME
	for hero: Combatant in party:
		var was_down: bool = not hero.is_alive()
		hero.hp = hero.max_hp
		hero.cooldown = 0.0
		hero.busy = 0.0
		if was_down:
			revived.emit(hero)
	stage_changed.emit(stage)


func _heal_party(skill: SkillData) -> void:
	if phase == Phase.WIPED:
		return
	for hero: Combatant in party:
		var was_down: bool = not hero.is_alive()
		if was_down and not skill.revives:
			continue
		var before: float = hero.hp
		hero.hp = minf(hero.max_hp, hero.hp + hero.max_hp * skill.power)
		if was_down:
			revived.emit(hero)
		healed.emit(hero, roundi(hero.hp - before))


func _gain_coins(amount: int, source: Combatant) -> void:
	coins += amount
	coins_gained.emit(amount, source)


func _front_monster() -> Combatant:
	return null if monsters.is_empty() else monsters[0]


func front_hero() -> Combatant:
	for hero: Combatant in party:
		if hero.is_alive():
			return hero
	return null


func _schedule_hit(delay: float, attacker: Combatant, target: Combatant, skill: SkillData) -> void:
	var hit := PendingHit.new()
	hit.left = delay
	hit.attacker = attacker
	hit.target = target
	hit.skill = skill
	_pending.append(hit)


func _tick_pending(delta: float) -> void:
	for hit: PendingHit in _pending.duplicate():
		hit.left -= delta
		# 앞선 타격으로 웨이브가 끝나면 남은 타격은 비워진다.
		if hit.left > 0.0 or not _pending.has(hit):
			continue
		_pending.erase(hit)
		_land_hit(hit)


func _land_hit(hit: PendingHit) -> void:
	var target: Combatant = hit.target
	# 한 명만 노리는 연타는 대상이 쓰러지면 남은 타격이 다음 적에게 넘어간다.
	if not target.is_alive() and hit.skill != null and hit.skill.hits > 1 and hit.skill.target in [SkillData.Target.FRONT, SkillData.Target.STRONGEST]:
		var next: Array[Combatant] = targets_for(hit.skill.target)
		if not next.is_empty():
			target = next[0]
	if not target.is_alive():
		return
	# 스킬은 빗나가지 않는다. 슬롯이 맞았는데 헛치면 허탈하다.
	if hit.skill == null and rng.randf() < target.dodge_chance(hit.attacker):
		dodged.emit(target, hit.attacker)
		return
	var critical: bool = rng.randf() < hit.attacker.crit_chance
	var amount: float = hit.attacker.damage_to(target, hit.skill)
	_damage(target, amount * (hit.attacker.crit_damage if critical else 1.0), hit.attacker, hit.skill, critical)
