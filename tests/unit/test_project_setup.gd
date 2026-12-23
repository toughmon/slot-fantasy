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
	var main: Node = add_child_autofree(scene.instantiate())
	assert_true(main.is_inside_tree())
