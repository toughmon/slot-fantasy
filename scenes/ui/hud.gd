class_name Hud
extends CanvasLayer
## 화면 위에 떠 있는 정보와 버튼.

## 아직 기능이 없는 버튼을 눌렀다.
signal unfinished_pressed

var _coins: int = 0
var _shown_coins: float = 0.0
var _progress: float = 0.0

@onready var _coin_icon: TextureRect = %CoinIcon
@onready var _coin_label: Label = %CoinLabel
@onready var _stone_icon: TextureRect = %StoneIcon
@onready var _stone_label: Label = %StoneLabel
@onready var _stage_label: Label = %StageLabel
@onready var _wave_label: Label = %WaveLabel
@onready var _progress_bar: ProgressBar = %StageProgress


func _ready() -> void:
	for button: Button in [$Root/Settings, $Root/Menu/Upgrade, $Root/Menu/Equipment, $Root/Menu/Slot]:
		button.pressed.connect(unfinished_pressed.emit)


func _process(delta: float) -> void:
	_shown_coins = move_toward(_shown_coins, _coins, maxf(30.0, absf(_coins - _shown_coins) * 6.0) * delta)
	_coin_label.text = with_commas(roundi(_shown_coins))
	_progress_bar.value = lerpf(_progress_bar.value, _progress, 1.0 - exp(-10.0 * delta))


func show_stage(chapter: String, stage: int) -> void:
	_stage_label.text = "%s 1-%d" % [chapter, stage]
	_progress_bar.value = 0.0


func show_progress(ratio: float, wave: int, waves: int) -> void:
	_progress = ratio
	_wave_label.text = "웨이브 %d / %d" % [wave, waves]


func show_boss_time(seconds: float) -> void:
	_wave_label.text = "보스 %d초" % ceili(seconds)


func set_coins(amount: int) -> void:
	_coins = amount


func set_stones(amount: int) -> void:
	_stone_label.text = with_commas(amount)


func coin_position() -> Vector2:
	return _coin_icon.get_global_rect().get_center()


func stone_position() -> Vector2:
	return _stone_icon.get_global_rect().get_center()


static func with_commas(value: int) -> String:
	var digits: String = str(value)
	var out: String = ""
	for i: int in digits.length():
		if i > 0 and (digits.length() - i) % 3 == 0:
			out += ","
		out += digits[i]
	return out
