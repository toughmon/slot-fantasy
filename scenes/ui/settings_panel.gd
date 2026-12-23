class_name SettingsPanel
extends Control
## 배경음과 효과음 크기를 조절하는 창. 닫을 때 저장한다.

@onready var _music: HSlider = %MusicSlider
@onready var _effects: HSlider = %EffectsSlider


func _ready() -> void:
	_connect_slider(_music, %MusicValue, Sound.MUSIC_BUS)
	_connect_slider(_effects, %EffectsValue, Sound.EFFECTS_BUS)
	# 바꾼 크기를 바로 들어볼 수 있게 한다.
	_effects.drag_ended.connect(func(_changed: bool) -> void: Sound.play(&"sword_hit"))
	%Close.pressed.connect(close)
	$Shade.gui_input.connect(func(event: InputEvent) -> void:
		if event is InputEventMouseButton and event.pressed:
			close())


func _unhandled_key_input(event: InputEvent) -> void:
	if visible and event.is_action_pressed(&"ui_cancel"):
		close()
		get_viewport().set_input_as_handled()


func open() -> void:
	_music.value = Sound.volume(Sound.MUSIC_BUS) * 100.0
	_effects.value = Sound.volume(Sound.EFFECTS_BUS) * 100.0
	show()
	Sound.play(&"panel")


func close() -> void:
	hide()
	Sound.play(&"click")
	Sound.save_settings()


func _connect_slider(slider: HSlider, label: Label, bus: StringName) -> void:
	slider.value_changed.connect(func(value: float) -> void:
		label.text = "%d" % roundi(value)
		Sound.set_volume(bus, value / 100.0))
