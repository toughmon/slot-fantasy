extends Node
## 효과음과 배경음악. 어디서든 Sound.play(&"이름")으로 부른다.
## 소리 파일은 tools/audio/build_sounds.py가 만든다.

const SFX_PATH: String = "res://assets/audio/sfx/%s_%d.wav"
const SETTINGS_PATH: String = "user://settings.cfg"
const MUSIC_BUS: StringName = &"Music"
const EFFECTS_BUS: StringName = &"Effects"
const DEFAULT_VOLUMES: Dictionary[StringName, float] = {MUSIC_BUS: 0.7, EFFECTS_BUS: 0.8}
const FADE_TIME: float = 1.4
const SILENT: float = -60.0
## 같은 소리가 한꺼번에 겹쳐 울릴 수 있는 수
const VOICES: int = 4

## 배경음악 파일과 음량(dB)
const TRACKS: Dictionary[StringName, Array] = {
	&"forest": ["res://assets/audio/music/forest.ogg", -5.0],
	&"boss": ["res://assets/audio/music/boss.ogg", -8.0],
}
## 효과음마다 음량(dB), 음높이가 흔들리는 폭(반음), 다시 울리기까지의 최소 간격(초).
## 자주 나는 소리일수록 작게, 드문 소리일수록 크게 둔다.
const LEVELS: Dictionary[StringName, Vector3] = {
	&"step": Vector3(-21, 1.5, 0.12),
	&"sword_swing": Vector3(-10, 1.2, 0.05),
	&"sword_hit": Vector3(-4, 1.2, 0.05),
	&"heavy_hit": Vector3(0, 0.6, 0.1),
	&"wave_shot": Vector3(-3, 0.8, 0.1),
	&"wave_big": Vector3(3, 0.3, 0.1),
	&"bow_draw": Vector3(-14, 1.0, 0.1),
	&"bow_shot": Vector3(-8, 1.0, 0.05),
	&"arrow_hit": Vector3(-8, 1.4, 0.06),
	&"light_shot": Vector3(-6, 0.8, 0.05),
	&"arrow_rain": Vector3(-3, 0.3, 0.3),
	&"magic_charge": Vector3(-13, 0.8, 0.1),
	&"magic_shot": Vector3(-8, 0.8, 0.05),
	&"magic_hit": Vector3(-6, 1.0, 0.06),
	&"meteor_fall": Vector3(-4, 0.4, 0.2),
	&"fire_fall": Vector3(-14, 1.6, 0.07),
	&"fire_hit": Vector3(-3, 1.2, 0.07),
	&"armor_hit": Vector3(-11, 1.4, 0.15),
	&"hero_down": Vector3(-3, 0.6, 0.1),
	&"burst": Vector3(-6, 1.2, 0.06),
	&"wolf_attack": Vector3(-14, 1.6, 0.7),
	&"wolf_die": Vector3(-11, 1.6, 0.25),
	&"wraith_attack": Vector3(-11, 1.2, 0.8),
	&"wraith_die": Vector3(-8, 1.0, 0.25),
	&"ogre_attack": Vector3(-7, 0.8, 0.5),
	&"ogre_die": Vector3(-4, 0.6, 0.2),
	&"ogre_step": Vector3(-8, 0.8, 0.1),
	&"boss_roar": Vector3(1, 0.0, 1.0),
	&"boss_slam": Vector3(2, 0.4, 0.3),
	&"reel_spin": Vector3(-17, 0.3, 0.2),
	&"reel_stop": Vector3(-9, 0.0, 0.05),
	&"match_two": Vector3(-9, 0.0, 0.1),
	&"match_three": Vector3(-2, 0.0, 0.1),
	&"luck": Vector3(-15, 0.0, 0.1),
	&"coin": Vector3(-14, 1.5, 0.06),
	&"coins_big": Vector3(-6, 0.3, 0.1),
	&"chest": Vector3(-5, 0.3, 0.1),
	&"heal": Vector3(-7, 0.3, 0.2),
	&"stage_clear": Vector3(-3, 0.0, 0.5),
	&"wipe": Vector3(0, 0.0, 0.5),
	&"click": Vector3(-8, 0.5, 0.03),
	&"panel": Vector3(-10, 0.5, 0.03),
}

var track: StringName = &""
var settings_path: String = SETTINGS_PATH

var _players: Dictionary[StringName, AudioStreamPlayer] = {}
var _last: Dictionary[StringName, float] = {}
var _clock: float = 0.0
var _music: AudioStreamPlayer
var _tracks: Dictionary[StringName, AudioStream] = {}


func _ready() -> void:
	for effect: StringName in LEVELS:
		_players[effect] = _make_player(effect)
	for name_of_track: StringName in TRACKS:
		_tracks[name_of_track] = load(TRACKS[name_of_track][0])
	load_settings()


func _process(delta: float) -> void:
	_clock += delta


## 울리던 소리를 멈추고 닫아야 종료할 때 찌꺼기가 남지 않는다.
func _exit_tree() -> void:
	for player: Node in get_children():
		(player as AudioStreamPlayer).stop()


## 효과음을 낸다. delay초 뒤에, pitch배 높이로.
func play(effect: StringName, delay: float = 0.0, pitch: float = 1.0) -> void:
	if delay > 0.0:
		await get_tree().create_timer(delay).timeout
	if _clock - _last.get(effect, -100.0) < LEVELS[effect].z:
		return
	_last[effect] = _clock
	_players[effect].pitch_scale = pitch
	_players[effect].play()


## 배경음악을 바꾼다. 앞 곡은 작아지고 새 곡이 커진다.
func music(next: StringName) -> void:
	if next == track:
		return
	track = next
	if _music != null:
		var old: AudioStreamPlayer = _music
		var fade: Tween = create_tween()
		fade.tween_property(old, "volume_db", SILENT, FADE_TIME)
		fade.tween_callback(old.queue_free)
	_music = AudioStreamPlayer.new()
	_music.stream = _tracks[next]
	_music.bus = MUSIC_BUS
	_music.volume_db = -30.0
	add_child(_music)
	_music.play()
	create_tween().tween_property(_music, "volume_db", TRACKS[next][1], FADE_TIME * 0.6)


## 0은 끔, 1은 최대
func volume(bus: StringName) -> float:
	var index: int = AudioServer.get_bus_index(bus)
	return 0.0 if AudioServer.is_bus_mute(index) else db_to_linear(AudioServer.get_bus_volume_db(index))


func set_volume(bus: StringName, value: float) -> void:
	var index: int = AudioServer.get_bus_index(bus)
	AudioServer.set_bus_mute(index, value <= 0.001)
	AudioServer.set_bus_volume_db(index, linear_to_db(maxf(value, 0.001)))


func save_settings() -> void:
	var file := ConfigFile.new()
	file.load(settings_path)
	for bus: StringName in DEFAULT_VOLUMES:
		file.set_value("volume", bus, snappedf(volume(bus), 0.01))
	file.save(settings_path)


func load_settings() -> void:
	var file := ConfigFile.new()
	file.load(settings_path)
	for bus: StringName in DEFAULT_VOLUMES:
		set_volume(bus, clampf(file.get_value("volume", bus, DEFAULT_VOLUMES[bus]), 0.0, 1.0))


func _make_player(effect: StringName) -> AudioStreamPlayer:
	var pool := AudioStreamRandomizer.new()
	var i: int = 1
	while ResourceLoader.exists(SFX_PATH % [effect, i]):
		pool.add_stream(-1, load(SFX_PATH % [effect, i]))
		i += 1
	pool.random_pitch = 2.0 ** (LEVELS[effect].y / 12.0)
	var player := AudioStreamPlayer.new()
	player.stream = pool
	player.bus = EFFECTS_BUS
	player.volume_db = LEVELS[effect].x
	player.max_polyphony = VOICES
	add_child(player)
	return player
