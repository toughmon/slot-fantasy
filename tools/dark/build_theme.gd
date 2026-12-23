extends SceneTree
## 어두운 판타지 화면의 글꼴과 테마, 인물 수치를 만든다.
## 실행: godot --headless --path . -s tools/dark/build_theme.gd  (그다음 tools/sprites/build_frames.gd)


func _initialize() -> void:
	var font := FontVariation.new()
	font.base_font = load("res://assets/fonts/EBGaramond.ttf")
	font.variation_opentype = {"wght": 600}
	font.fallbacks = [load("res://assets/fonts/NanumMyeongjo-ExtraBold.ttf")]
	ResourceSaver.save(font, "res://assets/fonts/serif.tres")
	font = load("res://assets/fonts/serif.tres")
	var t := Theme.new()
	t.default_font = font
	t.default_font_size = 38
	t.set_color("font_color", "Label", Color("d9c7a4"))
	t.set_color("font_outline_color", "Label", Color("120d0b"))
	t.set_constant("outline_size", "Label", 5)
	for v: Array in [["TitleLabel", 44, 6], ["SmallLabel", 24, 5]]:
		t.set_type_variation(v[0], "Label")
		t.set_font_size("font_size", v[0], v[1])
		t.set_constant("outline_size", v[0], v[2])
	for part: Array in [["background", "bar_back", 0.0], ["fill", "bar_fill", 0.0]]:
		var box := StyleBoxTexture.new()
		box.texture = load("res://assets/images/hud/%s.png" % part[1])
		if part[0] == "background":
			box.texture_margin_left = 6
			box.texture_margin_right = 6
			box.expand_margin_left = 4
			box.expand_margin_right = 4
			box.expand_margin_top = 2
			box.expand_margin_bottom = 2
		else:
			box.expand_margin_top = -2.5
			box.expand_margin_bottom = -2.5
		t.set_stylebox(part[0], "ProgressBar", box)
	print(error_string(ResourceSaver.save(t, "res://scenes/ui/game_theme.tres")))

	for c: Array in [["hero", "b8492f", 725.0, 290.0, Vector2(130, -150), 560.0], ["archer", "9aa898", 505.0, 278.0, Vector2(118, -186), 1300.0], ["mage", "8a63d8", 300.0, 390.0, Vector2(112, -374), 1500.0]]:
		var path: String = "res://data/characters/%s.tres" % c[0]
		var r: CharacterData = load(path)
		r.color = Color(c[1])
		r.position_x = c[2]
		r.height = c[3]
		r.muzzle = c[4]
		r.attack_range = maxf(r.attack_range, c[5])
		if c[0] == "archer":
			r.projectile_scale = 0.42
		elif c[0] == "mage":
			r.projectile_scale = 0.5
		ResourceSaver.save(r, path)
	var monsters: Array[MonsterData] = []
	for m: Array in [
		["wolf", &"wolf", "그림자 늑대", 178.0, 0.9, 1.0, 1.0, 450.0, 1, 190.0, false, "6d82b4"],
		["wraith", &"wraith", "망령 늑대", 215.0, 1.0, 1.1, 1.1, 340.0, 2, 190.0, false, "7f79bd"],
		["ogre", &"ogre", "오우거", 312.0, 2.4, 1.6, 2.4, 99.0, 3, 320.0, false, "96231a"],
		["ogre_chief", &"ogre", "오우거 족장", 450.0, 15.0, 2.5, 20.0, 143.0, 10, 440.0, true, "96231a"],
	]:
		var path: String = "res://data/monsters/%s.tres" % m[0]
		var r: MonsterData = load(path) if ResourceLoader.exists(path) else MonsterData.new()
		r.id = m[1]
		r.display_name = m[2]
		r.height = m[3]
		r.hp_scale = m[4]
		r.attack_scale = m[5]
		r.coin_scale = m[6]
		r.speed = m[7]
		r.first_stage = m[8]
		r.width = m[9]
		r.is_boss = m[10]
		r.max_per_wave = 1 if m[0] == "ogre" else 0
		# 맞을 때 튀는 색
		r.color = Color(m[11])
		ResourceSaver.save(r, path)
		monsters.append(load(path))
	var game: GameData = load("res://data/game_data.tres")
	game.monsters = monsters
	ResourceSaver.save(game, "res://data/game_data.tres")
	for s: Array in [["sword", "c9552f"], ["staff", "8a63d8"], ["bow", "a8a08a"], ["potion", "b23a34"], ["coin", "d9a552"], ["chest", "a8783f"]]:
		var path: String = "res://data/symbols/%s.tres" % s[0]
		var r: SymbolData = load(path)
		r.color = Color(s[1])
		ResourceSaver.save(r, path)
	quit()
