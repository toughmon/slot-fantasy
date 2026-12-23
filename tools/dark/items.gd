extends SceneTree
## 물약과 상자를 먹선 그림으로 찍는다. -- <모델 폴더> <출력 폴더>


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var args := OS.get_cmdline_user_args()
	var dir := ProjectSettings.globalize_path("res://tools/concept")
	for id: String in ["potion", "chest"]:
		var s: RefCounted = load(dir + "/scene3d.gd").new(dir, args[0], true)
		var v := SubViewport.new()
		v.size = Vector2i(768, 768)
		v.own_world_3d = true
		v.transparent_bg = true
		v.msaa_3d = Viewport.MSAA_4X
		v.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		root.add_child(v)
		v.add_child(s.root)
		for c: Array in [["red", "5e1214"], ["steel", "3c3b3a"], ["wood", "4a3524"], ["leather", "5a4630"], ["bone", "a99a78"], ["gold", "a87c38"]]:
			s.material(c[0]).set_shader_parameter("base", Color(c[1]))
		var cam := Camera3D.new()
		s.root.add_child(cam)
		cam.projection = Camera3D.PROJECTION_ORTHOGONAL
		cam.size = 1.5
		cam.look_at_from_position(Vector3(0, 0.9, 5), Vector3(0, 0.08, 0))
		s.model(id, s.root, Vector3.ZERO, 0.0 if id == "potion" else 24.0)
		for l: Array in [[Vector3(-3, 4, 4), Color.WHITE, 1.0], [Vector3(4, 2, -1), Color("ff7a3a"), 0.6]]:
			var d := DirectionalLight3D.new()
			s.root.add_child(d)
			d.look_at_from_position(l[0], Vector3.ZERO)
			d.light_color = l[1]
			d.light_energy = l[2]
			d.shadow_enabled = true
		for i in 6:
			await process_frame
			RenderingServer.force_draw(false)
		v.get_texture().get_image().save_png("%s/%s_raw.png" % [args[1], id])
	print("saved")
	quit()
