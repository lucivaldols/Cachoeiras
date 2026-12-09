class_name Lixo
extends Node3D
## Peça de lixo na beira da trilha.

var id := ""
var alcance := 2.6
var meio := 0.25


func _ready() -> void:
	add_to_group("interativo")
	add_to_group("lixo")


func pode_interagir() -> bool:
	return true


func acao() -> String:
	return "Recolher o lixo"


func interagir(_quem: Jogador) -> void:
	remove_from_group("interativo")
	remove_from_group("lixo")
	Som.tocar("pegar", -8.0, 0.05)
	Jogo.coletar(id)
	var t := create_tween()
	t.tween_property(self, "scale", Vector3.ONE * 0.01, 0.18)
	t.tween_callback(queue_free)
