extends GutTest
## 소리 파일과 음량 설정 확인

const TEST_SETTINGS: String = "user://test_settings.cfg"

var _music: float
var _effects: float


func before_each() -> void:
	_music = Sound.volume(Sound.MUSIC_BUS)
	_effects = Sound.volume(Sound.EFFECTS_BUS)
	Sound.settings_path = TEST_SETTINGS


func after_each() -> void:
	Sound.settings_path = Sound.SETTINGS_PATH
	Sound.set_volume(Sound.MUSIC_BUS, _music)
	Sound.set_volume(Sound.EFFECTS_BUS, _effects)
	DirAccess.remove_absolute(ProjectSettings.globalize_path(TEST_SETTINGS))


func test_every_effect_has_a_file() -> void:
	for effect: StringName in Sound.LEVELS:
		assert_true(ResourceLoader.exists(Sound.SFX_PATH % [effect, 1]), "%s 소리 파일이 없다" % effect)


func test_every_monster_and_skill_has_a_sound() -> void:
	var data: GameData = load("res://data/game_data.tres")
	for monster: MonsterData in data.monsters:
		for action: String in ["attack", "die"]:
			assert_has(Sound.LEVELS, StringName("%s_%s" % [monster.id, action]))
	var main: Script = load("res://scenes/main/main.gd")
	var constants: Dictionary = main.get_script_constant_map()
	for symbol: SymbolData in data.slot_table.symbols:
		for skill: SkillData in [symbol.pair_skill, symbol.triple_skill]:
			if skill.kind == SkillData.Kind.DAMAGE:
				assert_has(constants.SKILL_HITS, skill.visual)
	for effect: StringName in constants.SKILL_HITS.values() + constants.WEAPON_HITS.values():
		assert_has(Sound.LEVELS, effect)


func test_music_repeats() -> void:
	for track: StringName in Sound.TRACKS:
		assert_true((load(Sound.TRACKS[track][0]) as AudioStreamOggVorbis).loop, "%s 곡이 되풀이되지 않는다" % track)


func test_volume_is_kept_after_saving() -> void:
	Sound.set_volume(Sound.MUSIC_BUS, 0.35)
	Sound.set_volume(Sound.EFFECTS_BUS, 0.0)
	Sound.save_settings()
	Sound.set_volume(Sound.MUSIC_BUS, 1.0)
	Sound.set_volume(Sound.EFFECTS_BUS, 1.0)
	Sound.load_settings()
	assert_almost_eq(Sound.volume(Sound.MUSIC_BUS), 0.35, 0.01)
	assert_eq(Sound.volume(Sound.EFFECTS_BUS), 0.0, "0이면 완전히 꺼진다")


func test_music_does_not_restart_the_same_track() -> void:
	Sound.music(&"forest")
	var player: AudioStreamPlayer = Sound._music
	Sound.music(&"forest")
	assert_eq(Sound._music, player)
	Sound.music(&"boss")
	assert_ne(Sound._music, player)
