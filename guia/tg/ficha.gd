extends Node3D
var P; var n := 0
func espera(s): await get_tree().create_timer(s).timeout
func foto(nome):
	for i in 3: await get_tree().process_frame
	await RenderingServer.frame_post_draw
	n += 1; get_viewport().get_texture().get_image().save_png("user://%02d_%s.png" % [n, nome])
func _ready():
	Jogo.sem_salvar = true; P = load("res://scenes/main.tscn").instantiate(); add_child(P)
	while not P.inicio: await get_tree().process_frame
	P.comecar("Guia", false); await espera(0.8)
	for id in ["cachoeira", "poco_limpo", "nascentes", "ciencia"]:   # os 2 textos de fim mais longos
		for m in Jogo.missoes: if m.id == id: P.hud._festa(m)
		await espera(0.6); await foto(id); P.hud.fechar(); await espera(0.3)
	get_tree().quit()
