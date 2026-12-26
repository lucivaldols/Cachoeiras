extends Node3D
# Fotos dos pontos que o agente fiscal anotou: argumentos "x,z" ... ; de cima (35 m) e na altura do olho.
var P; var n := 0
func foto(nome):
	for i in 3: await get_tree().process_frame
	await RenderingServer.frame_post_draw
	n += 1; get_viewport().get_texture().get_image().save_png("user://ff_%02d_%s.png" % [n, nome])
func espera(s): await get_tree().create_timer(s).timeout
func _ready():
	Jogo.sem_salvar = true; P = load("res://scenes/main.tscn").instantiate(); add_child(P)
	while not P.inicio: await get_tree().process_frame
	P.comecar("Guia", false); P.hud.visible = false; await espera(0.5)
	var cam := Camera3D.new(); add_child(cam); cam.current = true
	for a in OS.get_cmdline_user_args():
		var xz := a.split(","); var x := float(xz[0]); var z := float(xz[1]); var h: float = P.mundo.altura(x, z)
		P.mundo.alvo = cam
		if xz.size() >= 4:      # "x,z,olha_x,olha_z": foto na altura do jogador (3 m atrás, 2,5 m de altura), olhando para o ponto
			var ox := float(xz[2]); var oz := float(xz[3]); var dir := Vector3(ox - x, 0, oz - z).normalized()
			cam.global_position = Vector3(x, h + 2.6, z) - dir * 3.0; P.mundo.atualizar_blocos(99)
			cam.look_at(Vector3(ox, P.mundo.altura(ox, oz) + 1.0, oz)); await espera(1.2); await foto("%d_%d_olho" % [x, z])
			continue
		cam.global_position = Vector3(x, h + 45, z + 0.01); P.mundo.atualizar_blocos(99); cam.look_at(Vector3(x, h, z)); await espera(1.2); await foto("%d_%d_cima" % [x, z])
		cam.global_position = Vector3(x + 9, h + 2.0, z + 9); cam.look_at(Vector3(x, h + 1, z)); await espera(0.8); await foto("%d_%d_perto" % [x, z])
	get_tree().quit()
