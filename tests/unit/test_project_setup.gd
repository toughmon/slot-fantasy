extends GutTest
## 기획서의 기술 스펙과 프로젝트 설정이 어긋나지 않는지 확인한다.


func test_base_resolution_is_full_hd_landscape() -> void:
	assert_eq(ProjectSettings.get_setting("display/window/size/viewport_width"), 1920)
	assert_eq(ProjectSettings.get_setting("display/window/size/viewport_height"), 1080)


func test_wider_screens_show_more_background() -> void:
	assert_eq(ProjectSettings.get_setting("display/window/stretch/mode"), "canvas_items")
	assert_eq(ProjectSettings.get_setting("display/window/stretch/aspect"), "expand")


func test_uses_compatibility_renderer() -> void:
	assert_eq(ProjectSettings.get_setting("rendering/renderer/rendering_method"), "gl_compatibility")


func test_main_scene_instantiates() -> void:
	var path: String = ProjectSettings.get_setting("application/run/main_scene")
	var scene: PackedScene = load(path)
	assert_not_null(scene)
	var main: Node = scene.instantiate()
	# 실제로 저장해 둔 진행 상황을 건드리지 않는다.
	main.save_path = "user://test_main_save.cfg"
	add_child(main)
	assert_true(main.is_inside_tree())
	main.free()
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://test_main_save.cfg"))


func test_hud_avoids_camera_cutout() -> void:
	# 2400x1080 폰, 왼쪽에 카메라 구멍 100px. 화면 좌표로는 100px이 그대로 100이다.
	assert_almost_eq(Hud.side_margin(Vector2i(2400, 1080), Rect2i(100, 0, 2300, 1080), 2400.0), 100.0, 0.1)
	# 해상도가 높은 폰은 화면 좌표로 줄여 계산한다.
	assert_almost_eq(Hud.side_margin(Vector2i(3200, 1440), Rect2i(0, 0, 3040, 1440), 2400.0), 120.0, 0.1)
	assert_eq(Hud.side_margin(Vector2i(2400, 1080), Rect2i(0, 0, 2400, 1080), 2400.0), Hud.PHONE_MARGIN)
	assert_eq(Hud.side_margin(Vector2i.ZERO, Rect2i(), 2400.0), Hud.PHONE_MARGIN)


func test_phone_textures_are_compressed() -> void:
	# 큰 그림이 압축 없이 올라가면 폰에서 메모리가 모자라 꺼질 수 있다.
	var data: GameData = load("res://data/game_data.tres")
	var units: Array[UnitData] = []
	units.append_array(data.party)
	units.append_array(data.monsters)
	for unit: UnitData in units:
		var frame := unit.frames.get_frame_texture(&"idle", 0) as AtlasTexture
		assert_true(frame.atlas is CompressedTexture2D and frame.atlas.get_image().is_compressed(), unit.display_name)
