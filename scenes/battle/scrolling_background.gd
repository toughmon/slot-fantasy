class_name ScrollingBackground
extends Node2D
## 옆으로 끝없이 흐르는 배경.
## 임시 그림은 좌우가 이어지지 않아 거울처럼 뒤집어 반복한다.
## 층을 나눈 배경이 준비되면 Sprite2D를 층마다 추가하고 layer_speeds를 채우면 된다.

## 자식 Sprite2D 순서대로 적용되는 이동 속도 비율
@export var layer_speeds: Array[float] = [1.0]


func fit(view_size: Vector2) -> void:
	for layer: Sprite2D in get_children():
		var texture_height: float = layer.texture.get_height()
		var factor: float = view_size.y / texture_height
		layer.scale = Vector2(factor, factor)
		layer.region_rect.size = Vector2(ceilf(view_size.x / factor), texture_height)


func scroll(distance: float) -> void:
	for i: int in get_child_count():
		var layer: Sprite2D = get_child(i)
		var loop: float = layer.texture.get_width() * 2.0
		var moved: float = distance * layer_speeds[i] / layer.scale.x
		layer.region_rect.position.x = fposmod(layer.region_rect.position.x + moved, loop)
