extends SceneTree
## 스프라이트 시트(assets/sprites)를 게임에서 쓰는 SpriteFrames로 바꾸고
## 캐릭터, 몬스터 데이터의 발 위치와 타격 시점을 맞춘다. 체력 같은 수치는 건드리지 않는다.
## 실행: godot --headless --path . -s tools/sprites/build_frames.gd [-- hero mage ...]   (이름을 주면 그것만)


func _initialize() -> void:
	DirAccess.make_dir_recursive_absolute("res://data/sprites")
	var only: PackedStringArray = OS.get_cmdline_user_args()
	for folder: String in ["characters", "monsters"]:
		for file: String in DirAccess.get_files_at("res://data/" + folder):
			var path: String = "res://data/%s/%s" % [folder, file]
			var unit: UnitData = load(path)
			if unit == null:
				printerr(path, " 을 읽지 못했습니다")
				quit(1)
				return
			if not only.is_empty() and unit.id not in only:
				continue
			_build(unit)
			ResourceSaver.save(unit, path)
			print(unit.display_name, " 완료")
	_remove_unused_pages()
	quit()


## 시트 장수가 줄었으면 남은 장을 지운다. 새 데이터를 저장한 뒤에 지워야 참조가 끊기지 않는다.
func _remove_unused_pages() -> void:
	for file: String in DirAccess.get_files_at("res://assets/sprites"):
		if file.get_extension() != "json":
			continue
		var id: String = file.get_basename()
		var info: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/sprites/" + file))
		var page: int = int(info.get("pages", 1)) + 1
		while FileAccess.file_exists("res://assets/sprites/%s_%d.png" % [id, page]):
			for suffix: String in ["", ".import"]:
				DirAccess.remove_absolute("res://assets/sprites/%s_%d.png%s" % [id, page, suffix])
			print("안 쓰는 장 지움: ", id, "_", page)
			page += 1


func _build(unit: UnitData) -> void:
	var id: String = unit.id
	var info: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/sprites/%s.json" % id))
	var sheets: Array[Texture2D] = []
	for page: int in info.get("pages", 1):
		sheets.append(load("res://assets/sprites/%s%s.png" % [id, "" if page == 0 else "_%d" % (page + 1)]))
	var size := Vector2(info.size[0], info.size[1])
	var frames := SpriteFrames.new()
	frames.remove_animation(&"default")
	for key: String in info.anims:
		var anim: Dictionary = info.anims[key]
		frames.add_animation(key)
		frames.set_animation_speed(key, anim.fps)
		frames.set_animation_loop(key, anim.loop)
		for f: Array in anim.frames:
			var texture := AtlasTexture.new()
			texture.atlas = sheets[f[6] if f.size() > 6 else 0]
			texture.region = Rect2(f[0], f[1], f[2], f[3])
			texture.margin = Rect2(Vector2(f[4], f[5]), size - Vector2(f[2], f[3]))
			texture.filter_clip = true
			frames.add_frame(key, texture)
	var out: String = "res://data/sprites/%s.tres" % id
	ResourceSaver.save(frames, out)
	unit.frames = ResourceLoader.load(out, "", ResourceLoader.CACHE_MODE_REPLACE)
	unit.foot = Vector2(info.foot[0], info.foot[1])
	unit.frame_height = info.height
	unit.attack_windup = info.anims.attack.hit / float(info.anims.attack.fps)
	unit.attack_time = info.anims.attack.frames.size() / float(info.anims.attack.fps)
	var character := unit as CharacterData
	if character == null:
		return
	# 투사체는 손에 든 무기에서 떠나고, 칼은 실제로 그려진 만큼만 닿는다.
	var ratio: float = unit.height / unit.frame_height
	if info.has("muzzle"):
		character.muzzle = Vector2(info.muzzle[0], info.muzzle[1]) * ratio
	if info.has("skill_point"):
		character.skill_point = Vector2(info.skill_point[0], info.skill_point[1]) * ratio
	if info.has("guard_point"):
		character.guard_point = Vector2(info.guard_point[0], info.guard_point[1]) * ratio
	if info.has("reach"):
		character.reach = info.reach[0] * ratio
