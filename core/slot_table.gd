class_name SlotTable
extends Resource
## 슬롯에 나오는 그림 목록과 회전 규칙.

@export var symbols: Array[SymbolData] = []
## 스핀 시작부터 다음 스핀 시작까지(초)
@export var spin_interval: float = 5.0
## 마지막 릴이 멈출 때까지(초)
@export var spin_time: float = 1.5
## 맞은 그림이 날아가 효과가 나올 때까지(초)
@export var effect_delay: float = 0.7
@export var luck_max: int = 5


func find(id: StringName) -> SymbolData:
	for symbol: SymbolData in symbols:
		if symbol.id == id:
			return symbol
	return null
