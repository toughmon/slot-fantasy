extends SceneTree
## 컨셉아트 렌더러.
## godot --path . --rendering-method forward_plus -s tools/concept/render.gd -- <3d|2d|model:이름> <모델 폴더> <출력.png> [배율]

const SIZE := Vector2i(1920, 1080)

var _hud: RefCounted


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var args := OS.get_cmdline_user_args()
	var mode: String = args[0]
	var zoom: float = float(args[3]) if args.size() > 3 else 1.0
	var dir: String = (get_script() as Script).resource_path.get_base_dir()
	dir = ProjectSettings.globalize_path(dir) if dir.begins_with("res://") else dir
	RenderingServer.directional_shadow_atlas_set_size(8192, false)
	RenderingServer.directional_soft_shadow_filter_set_quality(RenderingServer.SHADOW_QUALITY_SOFT_HIGH)
	RenderingServer.positional_soft_shadow_filter_set_quality(RenderingServer.SHADOW_QUALITY_SOFT_HIGH)
	RenderingServer.environment_set_volumetric_fog_volume_size(192, 128)
	RenderingServer.environment_set_ssao_quality(RenderingServer.ENV_SSAO_QUALITY_HIGH, false, 0.5, 2, 50, 300)
	RenderingServer.camera_attributes_set_dof_blur_quality(RenderingServer.DOF_BLUR_QUALITY_HIGH, false)
	var stage: RefCounted = load(dir + "/scene3d.gd").new(dir, args[1], mode == "2d")
	stage.zoom = zoom
	var view := SubViewport.new()
	view.size = Vector2i(Vector2(SIZE) * zoom)
	view.own_world_3d = true
	view.msaa_3d = Viewport.MSAA_4X
	view.positional_shadow_atlas_size = 8192
	view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(view)
	view.add_child(stage.root)
	var final: SubViewport = view
	if mode.begins_with("model:"):
		_studio(stage, mode.trim_prefix("model:"))
	else:
		stage.build()
		_hud = load(dir + "/hud.gd").new()
		final = _hud.compose(self, view, stage, dir, args[1])
	for i in 45 if mode == "3d" else 8:
		await process_frame
		RenderingServer.force_draw(false)
	final.get_texture().get_image().save_png(args[2])
	print("saved ", args[2])
	quit()


## 모델 확인용 스튜디오 조명
func _studio(stage: RefCounted, id: String) -> void:
	var we := WorldEnvironment.new()
	we.environment = stage.environment()
	we.environment.volumetric_fog_enabled = false
	we.environment.fog_enabled = false
	we.environment.background_color = Color("55656d")
	we.environment.ambient_light_energy = 0.8
	stage.root.add_child(we)
	var tall: float = {"treant": 6.6, "wolf": 1.8, "ruin": 8.5, "cathedral": 27.0, "tree1": 13.0}.get(id, 2.5)
	stage.model(id, stage.root, Vector3(-tall * 0.42, 0, 0), 0)
	stage.model(id, stage.root, Vector3(tall * 0.42, 0, 0), -45)
	var cam := Camera3D.new()
	stage.root.add_child(cam)
	cam.fov = 20
	cam.look_at_from_position(Vector3(0, tall * 0.5, tall * 3.1), Vector3(0, tall * 0.48, 0))
	stage.spot(Vector3(-tall, tall * 1.6, tall * 1.8), Vector3(0, tall * 0.5, 0), Color.WHITE, 14.0, tall * 5, 40)
	stage.spot(Vector3(tall, tall * 1.6, -tall * 1.6), Vector3(0, tall * 0.5, 0), Color("a8d0ff"), 26.0, tall * 5, 40)
