class_name SlotLogic
extends RefCounted
## 슬롯 추첨. 화면과 무관하므로 테스트에서 수만 번 돌릴 수 있다.

var table: SlotTable
var luck: int = 0
var rng := RandomNumberGenerator.new()


func _init(slot_table: SlotTable, random_seed: int = -1) -> void:
	table = slot_table
	if random_seed >= 0:
		rng.seed = random_seed
	else:
		rng.randomize()


func spin() -> SlotResult:
	if luck >= table.luck_max:
		luck = 0
		return make_result(_pick_triple(), 3)

	var roll: float = rng.randf() * 100.0
	for symbol: SymbolData in table.symbols:
		if roll < symbol.triple_chance:
			return make_result(symbol, 3)
		roll -= symbol.triple_chance
	for symbol: SymbolData in table.symbols:
		if roll < symbol.pair_chance:
			return make_result(symbol, 2)
		roll -= symbol.pair_chance

	luck += 1
	return make_result(null, 0)


func make_result(symbol: SymbolData, match_count: int) -> SlotResult:
	var result := SlotResult.new()
	result.symbol = symbol
	result.match_count = match_count
	for i: int in match_count:
		result.reels.append(symbol)
	var others: Array[SymbolData] = table.symbols.duplicate()
	others.erase(symbol)
	while result.reels.size() < 3:
		var pick: SymbolData = others[rng.randi_range(0, others.size() - 1)]
		others.erase(pick)
		result.reels.append(pick)
	# 2개 일치가 늘 왼쪽에만 나오지 않도록 섞는다.
	for i: int in range(2, 0, -1):
		var j: int = rng.randi_range(0, i)
		var held: SymbolData = result.reels[i]
		result.reels[i] = result.reels[j]
		result.reels[j] = held
	return result


func _pick_triple() -> SymbolData:
	var total: float = 0.0
	for symbol: SymbolData in table.symbols:
		total += symbol.triple_chance
	var roll: float = rng.randf() * total
	for symbol: SymbolData in table.symbols:
		if roll < symbol.triple_chance:
			return symbol
		roll -= symbol.triple_chance
	return table.symbols.back()
