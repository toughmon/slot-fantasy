class_name UpgradeCard
extends Button
## 능력치 하나를 올리는 버튼. 누르고 있으면 계속 올라간다.

signal requested

const HOLD_DELAY: float = 0.35
const REPEAT_GAP: float = 0.07
const BRIGHT := Color("ffe9c2")
const DIM := Color("8b7c66")
const GOLD := Color("e3a95a")
const DIM_GOLD := Color("8a6d42")
const SHORT := Color("d4573d")

@export var coin: Texture2D
@export var stone: Texture2D

var _wait: float = 0.0

@onready var _name: Label = %Name
@onready var _level: Label = %Level
@onready var _value: Label = %Value
@onready var _icon: TextureRect = %Icon
@onready var _price: Label = %Price


func _ready() -> void:
	set_process(false)
	button_down.connect(func() -> void:
		_wait = HOLD_DELAY
		set_process(true)
		requested.emit())


func _process(delta: float) -> void:
	if disabled or not is_pressed():
		set_process(false)
		return
	_wait -= delta
	if _wait <= 0.0:
		_wait = REPEAT_GAP
		requested.emit()


func show_upgrade(growth: Growth, hero: Combatant, upgrade: UpgradeData) -> void:
	var level: int = growth.level(hero, upgrade)
	var done: bool = upgrade.is_max(level)
	var affordable: bool = growth.can_buy(hero, upgrade)
	disabled = not affordable
	_name.text = upgrade.display_name
	_level.text = "Lv %d" % (level + 1) if upgrade.max_level == 0 else "%d / %d" % [level, upgrade.max_level]
	_value.text = Hud.stat_text(upgrade, growth.value(hero, upgrade))
	if not done:
		_value.text += " → " + Hud.stat_text(upgrade, growth.value(hero, upgrade, 1))
	_icon.texture = coin if upgrade.currency == UpgradeData.Currency.COINS else stone
	_icon.visible = not done
	_icon.modulate.a = 1.0 if affordable else 0.6
	_price.text = "최대" if done else Hud.with_commas(growth.cost(hero, upgrade))
	_name.add_theme_color_override(&"font_color", BRIGHT if affordable or done else DIM)
	_value.add_theme_color_override(&"font_color", BRIGHT if affordable or done else DIM)
	_level.add_theme_color_override(&"font_color", GOLD if affordable or done else DIM_GOLD)
	_price.add_theme_color_override(&"font_color", GOLD if done else BRIGHT if affordable else SHORT)
