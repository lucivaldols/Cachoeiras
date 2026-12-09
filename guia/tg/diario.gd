extends Node3D
func _ready():
	Diario.anotar(Vector3(1, 2, 3), 130.0); print(Diario.ultimo()); Diario.fechou_bem(); print("vazio: ", Diario.ultimo() == ""); get_tree().quit()
