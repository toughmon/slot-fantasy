class_name SlotResult
extends RefCounted
## 스핀 한 번의 결과. 릴 연출은 이 결과를 보여주기만 한다.

var reels: Array[SymbolData] = []
## 맞은 그림. 하나도 안 맞으면 null
var symbol: SymbolData
## 0, 2, 3 중 하나
var match_count: int = 0


func is_hit(reel: int) -> bool:
	return symbol != null and reels[reel] == symbol
