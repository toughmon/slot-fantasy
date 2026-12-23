class_name Growth
extends RefCounted
## 캐릭터마다 능력치를 몇 번 올렸는지 관리한다. 코인과 강화석은 전투가 들고 있다.

signal upgraded(hero: Combatant, upgrade: UpgradeData)

var upgrades: Array[UpgradeData]

var _battle: BattleState
var _levels: Dictionary[Combatant, Dictionary] = {}


func _init(data: GameData, battle: BattleState) -> void:
	upgrades = data.upgrades
	_battle = battle
	for hero: Combatant in battle.party:
		_levels[hero] = {}


func level(hero: Combatant, upgrade: UpgradeData) -> int:
	return _levels[hero].get(upgrade.stat, 0)


## 저장된 값을 불러올 때 쓴다.
func set_level(hero: Combatant, upgrade: UpgradeData, count: int) -> void:
	_levels[hero][upgrade.stat] = maxi(0, count if upgrade.max_level == 0 else mini(count, upgrade.max_level))
	_apply(hero, upgrade)


## steps번 더 올렸을 때의 능력치
func value(hero: Combatant, upgrade: UpgradeData, steps: int = 0) -> float:
	return upgrade.value_at(hero.data.get(upgrade.stat), level(hero, upgrade) + steps)


func cost(hero: Combatant, upgrade: UpgradeData) -> int:
	return upgrade.cost_at(level(hero, upgrade))


func can_buy(hero: Combatant, upgrade: UpgradeData) -> bool:
	return not upgrade.is_max(level(hero, upgrade)) and _money(upgrade) >= cost(hero, upgrade)


func can_buy_any() -> bool:
	for hero: Combatant in _battle.party:
		for upgrade: UpgradeData in upgrades:
			if can_buy(hero, upgrade):
				return true
	return false


func buy(hero: Combatant, upgrade: UpgradeData) -> bool:
	if not can_buy(hero, upgrade):
		return false
	if upgrade.currency == UpgradeData.Currency.COINS:
		_battle.coins -= cost(hero, upgrade)
	else:
		_battle.stones -= cost(hero, upgrade)
	_levels[hero][upgrade.stat] = level(hero, upgrade) + 1
	_apply(hero, upgrade)
	upgraded.emit(hero, upgrade)
	return true


func _money(upgrade: UpgradeData) -> int:
	return _battle.coins if upgrade.currency == UpgradeData.Currency.COINS else _battle.stones


func _apply(hero: Combatant, upgrade: UpgradeData) -> void:
	var before: float = hero.max_hp
	hero.set(upgrade.stat, value(hero, upgrade))
	# 최대 체력이 늘어난 만큼 지금 체력도 찬다. 쓰러진 캐릭터는 일어나지 않는다.
	if hero.is_alive():
		hero.hp = clampf(hero.hp + hero.max_hp - before, 1.0, hero.max_hp)
