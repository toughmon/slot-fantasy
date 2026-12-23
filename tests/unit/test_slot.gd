extends GutTest
## 슬롯 확률, 행운 게이지, 진행 순서.

var table: SlotTable = load("res://data/slot_table.tres")


func test_base_chances_match_design() -> void:
	var pair: float = 0.0
	var triple: float = 0.0
	for symbol: SymbolData in table.symbols:
		pair += symbol.pair_chance
		triple += symbol.triple_chance
	assert_almost_eq(pair, 40.0, 0.001)
	assert_almost_eq(triple, 20.0, 0.001)


func test_reels_always_show_the_drawn_result() -> void:
	var logic := SlotLogic.new(table, 1)
	var wrong: int = 0
	for i: int in 5000:
		var result: SlotResult = logic.spin()
		var distinct: Dictionary = {}
		for symbol: SymbolData in result.reels:
			distinct[symbol.id] = true
		var expected: int = {0: 3, 2: 2, 3: 1}[result.match_count]
		if result.reels.size() != 3 or distinct.size() != expected:
			wrong += 1
		if result.symbol != null and result.reels.count(result.symbol) != result.match_count:
			wrong += 1
	assert_eq(wrong, 0)


func test_long_run_rates_match_design() -> void:
	var logic := SlotLogic.new(table, 2)
	var counts: Dictionary = {0: 0, 2: 0, 3: 0}
	var spins: int = 100000
	for i: int in spins:
		counts[logic.spin().match_count] += 1
	assert_almost_eq(float(counts[3]) / spins, 0.26, 0.01, "3개 일치")
	assert_almost_eq(float(counts[2]) / spins, 0.37, 0.01, "2개 일치")


func test_full_luck_guarantees_triple_and_resets() -> void:
	var logic := SlotLogic.new(table, 3)
	for i: int in 50:
		logic.luck = table.luck_max
		assert_eq(logic.spin().match_count, 3)
		assert_eq(logic.luck, 0)


func test_machine_spins_every_interval_and_effect_follows_stop() -> void:
	var machine := SlotMachine.new(SlotLogic.new(table, 4))
	var log: Array[String] = []
	var starts: Array[float] = []
	var time: Array[float] = [0.0]
	machine.spin_started.connect(func(_r: SlotResult) -> void:
		log.append("start")
		starts.append(time[0]))
	machine.spin_stopped.connect(func(_r: SlotResult) -> void: log.append("stop"))
	machine.effect_triggered.connect(func(_r: SlotResult) -> void: log.append("effect"))
	machine.force(table.find(&"sword"), 3)
	while starts.size() < 3:
		time[0] += 1.0 / 60.0
		machine.tick(1.0 / 60.0)
	assert_eq(log.slice(0, 4), ["start", "stop", "effect", "start"])
	assert_almost_eq(starts[2] - starts[1], table.spin_interval, 0.05)
