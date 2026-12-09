extends Node3D
# chefe vencido morre de vez; o proximo nasce 3 s depois no ponto seguinte e o mapa so mostra o vivo
var P; var erros := 0
func vale(ok, o):
	print("ok   " if ok else "ERRO ", o)
	if not ok: erros += 1
func espera(s): await get_tree().create_timer(s).timeout
func vivos() -> Array: return get_tree().get_nodes_in_group("chefes").filter(func(m): return is_instance_valid(m) and not m.is_queued_for_deletion() and m.chefe == "escorpiao")
func _ready():
	Jogo.sem_salvar = true; P = load("res://scenes/main.tscn").instantiate(); add_child(P)
	while not P.inicio: await get_tree().process_frame
	P.comecar("Guia", false); await espera(0.8)
	Jogo.d.missoes["cachoeira"] = {"estado": "concluida", "n": 1}
	Jogo.aceitar("escorpiao"); await espera(0.5)
	var lug: Array = Jogo.chefes.escorpiao.lugares
	for k in lug.size():
		var v := vivos()
		vale(v.size() == 1, "chefe %d: so um vivo (%d)" % [k, v.size()])
		if v.is_empty(): break
		var m = v[0]
		vale(Vector2(m.global_position.x, m.global_position.z).distance_to(Vector2(lug[k][0], lug[k][1])) < 1.0, "chefe %d no ponto %s" % [k, str(lug[k])])
		P.jogador.global_position = m.global_position + Vector3(4, 0, 0)
		await espera(0.3)
		m.assustar(99999); await espera(2.6)
		vale(not is_instance_valid(m) or m.is_queued_for_deletion(), "chefe %d vencido sumiu de vez" % k)
		vale(vivos().is_empty(), "chefe %d: nenhum no mapa logo depois" % k)
		await espera(3.3)
	vale(Jogo.estado("escorpiao") == "concluida", "missao cumprida depois do ultimo")
	await espera(4.0)
	vale(vivos().is_empty(), "missao cumprida: nenhum chefe volta")
	print("ERROS: ", erros); get_tree().quit()
