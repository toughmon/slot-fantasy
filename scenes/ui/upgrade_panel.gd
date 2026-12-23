class_name UpgradePanel
extends Control
## 캐릭터를 고르고 능력치를 올리는 창. 전투가 보이도록 오른쪽에만 뜬다.

const CARD: PackedScene = preload("res://scenes/ui/upgrade_card.tscn")
const PORTRAIT_SIZE: float = 84.0
## 얼굴 그림에서 캐릭터의 키를 몇 px로 볼지. 클수록 얼굴이 크게 나온다.
const PORTRAIT_HEIGHT: float = 300.0

@export var tab_normal: StyleBox
@export var tab_selected: StyleBox

var _session: GameSession
var _hero: Combatant
var _tabs: Dictionary[Combatant, Button] = {}
var _cards: Dictionary[UpgradeData, UpgradeCard] = {}


func _ready() -> void:
	%Close.pressed.connect(close)
	$Outside.gui_input.connect(func(event: InputEvent) -> void:
		if event is InputEventMouseButton and event.pressed:
			close())


func _unhandled_key_input(event: InputEvent) -> void:
	if visible and event.is_action_pressed(&"ui_cancel"):
		close()
		get_viewport().set_input_as_handled()


func setup(session: GameSession) -> void:
	_session = session
	for hero: Combatant in session.battle.party:
		_tabs[hero] = _make_tab(hero.data as CharacterData)
		_tabs[hero].pressed.connect(func() -> void:
			Sound.play(&"click")
			_select(hero))
		%Tabs.add_child(_tabs[hero])
	# 왼쪽 줄은 코인, 오른쪽 줄은 강화석
	var columns: Array = [UpgradeData.Currency.COINS, UpgradeData.Currency.STONES].map(func(currency: UpgradeData.Currency) -> Array:
		return session.growth.upgrades.filter(func(upgrade: UpgradeData) -> bool: return upgrade.currency == currency))
	for row: int in maxi(columns[0].size(), columns[1].size()):
		for column: Array in columns:
			if row < column.size():
				_add_card(column[row])
			else:
				%Cards.add_child(Control.new())
	_select(session.battle.party[0])


func open() -> void:
	show()
	refresh()
	Sound.play(&"panel")


func close() -> void:
	hide()
	Sound.play(&"click")


## 창의 왼쪽 끝. 닫혀 있으면 아무것도 가리지 않는다.
func left_edge() -> float:
	return $Box.global_position.x if visible else INF


func refresh() -> void:
	if not visible:
		return
	for upgrade: UpgradeData in _cards:
		_cards[upgrade].show_upgrade(_session.growth, _hero, upgrade)


func _select(hero: Combatant) -> void:
	_hero = hero
	for other: Combatant in _tabs:
		var style: StyleBox = tab_selected if other == hero else tab_normal
		for state: StringName in [&"normal", &"hover", &"pressed"]:
			_tabs[other].add_theme_stylebox_override(state, style)
		_tabs[other].modulate = Color.WHITE if other == hero else Color(0.72, 0.7, 0.68)
	refresh()


func _add_card(upgrade: UpgradeData) -> void:
	var card: UpgradeCard = CARD.instantiate()
	_cards[upgrade] = card
	card.requested.connect(func() -> void: _session.growth.buy(_hero, upgrade))
	%Cards.add_child(card)


func _make_tab(character: CharacterData) -> Button:
	var tab := Button.new()
	tab.focus_mode = Control.FOCUS_NONE
	tab.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tab.custom_minimum_size.y = PORTRAIT_SIZE + 12.0
	var row := HBoxContainer.new()
	row.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 6)
	row.add_theme_constant_override(&"separation", 12)
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_child(_make_portrait(character))
	var label := Label.new()
	label.text = character.display_name
	label.add_theme_font_size_override(&"font_size", 28)
	row.add_child(label)
	tab.add_child(row)
	return tab


## 대기 동작의 첫 그림에서 얼굴 둘레만 보이게 자른다.
func _make_portrait(character: CharacterData) -> Control:
	var frame := Control.new()
	frame.clip_contents = true
	frame.custom_minimum_size = Vector2(PORTRAIT_SIZE, PORTRAIT_SIZE)
	frame.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var picture := TextureRect.new()
	picture.texture = character.frames.get_frame_texture(&"idle", 0)
	picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	picture.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var zoom: float = PORTRAIT_HEIGHT / character.frame_height
	picture.size = picture.texture.get_size() * zoom
	picture.position = Vector2(PORTRAIT_SIZE / 2.0, 8.0) - (character.foot + character.face) * zoom
	frame.add_child(picture)
	return frame
