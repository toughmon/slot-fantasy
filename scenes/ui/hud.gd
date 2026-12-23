class_name Hud
extends CanvasLayer
## 화면 위에 떠 있는 정보와 버튼.

## 아직 기능이 없는 버튼을 눌렀다.
signal unfinished_pressed

const HOVER := Color(1.3, 1.25, 1.15)
const PRESSED := Color(0.7, 0.66, 0.62)
## 폰의 둥근 모서리에 닿지 않게 두는 최소 여백
const PHONE_MARGIN: float = 28.0

var _coins: int = 0
var _shown_coins: float = 0.0
var _progress: float = 0.0
var _growth: Growth

@onready var _coin_icon: TextureRect = %CoinIcon
@onready var _coin_label: Label = %CoinLabel
@onready var _stone_icon: TextureRect = %StoneIcon
@onready var _stone_label: Label = %StoneLabel
@onready var _stage_label: Label = %StageLabel
@onready var _wave_label: Label = %WaveLabel
@onready var _progress_bar: ProgressBar = %StageProgress
@onready var _upgrade_mark: TextureRect = %UpgradeMark
@onready var _upgrade_panel: UpgradePanel = $UpgradePanel


func _ready() -> void:
	$Root/Settings.pressed.connect(($SettingsPanel as SettingsPanel).open)
	$Root/Upgrade.pressed.connect(_upgrade_panel.open)
	for button: TextureButton in [$Root/Equipment, $Root/Slot]:
		button.pressed.connect(unfinished_pressed.emit)
		button.pressed.connect(Sound.play.bind(&"click"))
	for button: TextureButton in [$Root/Settings, $Root/Upgrade, $Root/Equipment, $Root/Slot]:
		button.mouse_entered.connect(button.set_modulate.bind(HOVER))
		button.mouse_exited.connect(button.set_modulate.bind(Color.WHITE))
		button.button_down.connect(button.set_modulate.bind(PRESSED))
		button.button_up.connect(button.set_modulate.bind(Color.WHITE))
	if OS.has_feature("mobile"):
		get_viewport().size_changed.connect(_avoid_cutout)
		_avoid_cutout()


func setup(session: GameSession) -> void:
	_growth = session.growth
	_upgrade_panel.setup(session)
	_coins = session.battle.coins
	_shown_coins = _coins
	set_stones(session.battle.stones)


## 카메라 구멍과 둥근 모서리를 피해 화면 요소를 안쪽으로 들인다.
func _avoid_cutout() -> void:
	var margin: float = side_margin(DisplayServer.window_get_size(), DisplayServer.get_display_safe_area(), get_viewport().get_visible_rect().size.x)
	var root: Control = $Root
	root.offset_left = margin
	root.offset_right = -margin
	_upgrade_panel.offset_right = -margin


## 가운데 표시가 슬롯과 어긋나지 않게 양쪽을 똑같이 들인다.
static func side_margin(window: Vector2i, safe: Rect2i, view_width: float) -> float:
	if window.x <= 0 or safe.size.x <= 0:
		return PHONE_MARGIN
	var inset: int = maxi(safe.position.x, window.x - safe.end.x)
	return maxf(PHONE_MARGIN, inset * view_width / window.x)


func _process(delta: float) -> void:
	_shown_coins = move_toward(_shown_coins, _coins, maxf(30.0, absf(_coins - _shown_coins) * 6.0) * delta)
	_coin_label.text = with_commas(roundi(_shown_coins))
	_progress_bar.value = lerpf(_progress_bar.value, _progress, 1.0 - exp(-10.0 * delta))


func show_stage(stage: int) -> void:
	_stage_label.text = "1-%d" % stage
	_progress_bar.value = 0.0


func show_progress(ratio: float) -> void:
	_progress = ratio
	_wave_label.text = ""


func show_boss_time(seconds: float) -> void:
	_wave_label.text = "보스 %d초" % ceili(seconds)


func set_coins(amount: int) -> void:
	_coins = amount
	_refresh_upgrades()


func set_stones(amount: int) -> void:
	_stone_label.text = with_commas(amount)
	_refresh_upgrades()


## 살 수 있는 강화가 있으면 강화 버튼에 보석을 띄운다.
func _refresh_upgrades() -> void:
	_upgrade_mark.visible = _growth.can_buy_any()
	_upgrade_panel.refresh()


## 강화 창에 가리지 않은 화면의 오른쪽 끝
func open_width() -> float:
	return _upgrade_panel.left_edge()


func coin_position() -> Vector2:
	return _coin_icon.get_global_rect().get_center()


func stone_position() -> Vector2:
	return _stone_icon.get_global_rect().get_center()


static func stat_text(upgrade: UpgradeData, value: float) -> String:
	return "%d%%" % roundi(value * 100.0) if upgrade.percent else with_commas(roundi(value))


static func with_commas(value: int) -> String:
	var digits: String = str(value)
	var out: String = ""
	for i: int in digits.length():
		if i > 0 and (digits.length() - i) % 3 == 0:
			out += ","
		out += digits[i]
	return out
