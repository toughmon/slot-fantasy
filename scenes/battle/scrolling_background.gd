class_name ScrollingBackground
extends Node2D
## 옆으로 끝없이 흐르는 배경.
## 자식 Sprite2D가 뒤에서 앞 순서로 층을 이룬다. 그림은 좌우가 이어져야 한다.
## 아래 배열은 자식 순서대로이며, 위치와 배율은 화면 높이 1080 기준이다.

const DESIGN_HEIGHT: float = 1080.0

## 멀리 있을수록 느리게 한다.
@export var layer_speeds: Array[float] = []
@export var layer_tops: Array[float] = []
@export var layer_scales: Array[float] = []


func fit(view_size: Vector2) -> void:
	var factor: float = view_size.y / DESIGN_HEIGHT
	for i: int in get_child_count():
		var layer: Sprite2D = get_child(i)
		layer.scale = Vector2.ONE * factor * layer_scales[i]
		layer.position.y = layer_tops[i] * factor
		layer.region_rect.size = Vector2(ceilf(view_size.x / layer.scale.x), layer.texture.get_height())


func scroll(distance: float) -> void:
	for i: int in get_child_count():
		var layer: Sprite2D = get_child(i)
		var moved: float = distance * layer_speeds[i] / layer.scale.x
		layer.region_rect.position.x = fposmod(layer.region_rect.position.x + moved, layer.texture.get_width())
