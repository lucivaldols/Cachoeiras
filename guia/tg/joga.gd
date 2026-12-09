extends Node3D
# Joga sozinho e confere. Usa os mesmos comandos de quem joga (joystick, botao), nunca teleporta no percurso.
var P; var J: Jogador; var erros := 0; var n := 0
func foto(nome):
	for i in 4: await get_tree().process_frame
	await RenderingServer.frame_post_draw
	n += 1; get_viewport().get_texture().get_image().save_png("user://%02d_%s.png" % [n, nome])
func vale(ok, o):
	print("ok   " if ok else "ERRO ", o)
	if not ok: erros += 1
func espera(s): await get_tree().create_timer(s, true, true).timeout
func anda(q: Vector2, perto := 1.5, limite := 60.0, correr := true) -> bool:
	var t := 0.0; var ult := J.global_position; var parado := 0.0; var desvio := 0.0; var dl := 1.0
	Controles.correr_toque = correr
	while t < limite:
		await get_tree().physics_frame
		t += 1.0 / 60.0
		var d := q - Vector2(J.global_position.x, J.global_position.z)
		if d.length() < perto: Controles.joystick = Vector2.ZERO; return true
		J._giro = atan2(-d.x, -d.y)
		parado = parado + 1.0 / 60 if J.global_position.distance_to(ult) < 0.02 else 0.0
		ult = J.global_position
		if parado > 0.4: desvio = 0.7; dl = -dl; parado = 0.0; travou += 1
		desvio -= 1.0 / 60
		Controles.joystick = Vector2(0, -1) if desvio <= 0 else Vector2(dl, -0.25).normalized()
	Controles.joystick = Vector2.ZERO
	print("   parou em ", J.global_position, " querendo ", q); return false
var travou := 0
func rota(limite := 240.0) -> bool:
	for q in P.guia.rota().slice(1):
		if not await anda(q, 2.0, limite): return false
	return true
func aperta(a):
	Controles.apertar(a); await get_tree().process_frame; Controles.apertar(a, false); await espera(0.15)
func botao(t) -> bool:
	for b: Button in P.hud.painel.find_children("*", "Button", true, false):
		if b.text.begins_with(t): b.pressed.emit(); return true
	return false
func fala_com(id):
	for x in get_tree().get_nodes_in_group("pessoas"):
		if x.id == id:
			vale(await anda(Vector2(x.global_position.x, x.global_position.z), 2.0), "chegou perto de " + id)
			await espera(0.4); vale(J.alvo == x, "pode conversar com " + id); await aperta("interagir"); vale(P.hud.painel != null, "abriu conversa com " + id)
			return x
func _ready():
	var so := OS.get_cmdline_user_args()
	Jogo.sem_salvar = true
	P = load("res://scenes/main.tscn").instantiate(); add_child(P)
	while not P.inicio: await get_tree().process_frame
	await espera(1.2); await foto("inicio")
	P.comecar("Turista", false); J = P.jogador; await espera(0.6); await foto("comeco")
	print("fps ", Engine.get_frames_per_second())
	await fala_com("pesquisador"); await foto("conversa")
	botao("O que é"); await espera(0.2); await foto("resposta"); botao("Aceitar"); await espera(0.5)
	vale(Jogo.estado("nascente") == "ativa", "missao da nascente aceita"); await foto("missao")
	J.trocar_camera(); await espera(0.6); await foto("primeira_pessoa"); J.trocar_camera()
	P.hud.abrir_mapa(); await espera(0.3); await foto("mapa"); P.hud.fechar()
	Engine.time_scale = 3.0; Engine.physics_ticks_per_second = 180; Engine.max_physics_steps_per_frame = 16
	var t0 := Time.get_ticks_msec(); var metade = P.guia.rota(); var a := 0
	for q in metade.slice(1):
		vale(await anda(q, 2.5, 120), "ponto do caminho %d" % a) if a % 8 == 0 else await anda(q, 2.5, 120)
		a += 1
		if a in [8, 14, 22, 34]: await foto("caminho%d" % a); print("   fps ", Engine.get_frames_per_second())
	await espera(0.5); vale(Jogo.estado("nascente") == "concluida", "nascente encontrada"); await foto("nascente")
	print("   tempo ", (Time.get_ticks_msec() - t0) / 1000.0 * 3, " s de jogo; desvios ", travou)
	# ponte e cachoeira
	for q in [Vector2(-346, -304), Vector2(-338, -316), Vector2(-338, -322)]: await anda(q, 1.6)
	await foto("ponte"); vale(await anda(Vector2(-338, -340), 1.5), "atravessou a ponte"); vale(not J.nadando, "passou por cima da ponte")
	await fala_com("guia"); botao("Aceitar"); await espera(0.3)
	vale(Jogo.estado("cachoeira") == "ativa", "missao da cachoeira aceita"); await rota(); await espera(0.6)
	vale(Jogo.estado("cachoeira") == "concluida", "chegou na cachoeira"); await foto("cachoeira")
	await anda(Vector2(-340, -394), 2.5, 25); await espera(1); vale(J.nadando, "esta nadando"); await foto("nadando")
	var antes: int = Jogo.d.album.size()
	for i in 40:
		await espera(0.2)
		if J.alvo is Animal: await aperta("interagir"); break
	vale(Jogo.d.album.size() > antes, "registrou um bicho na agua"); await espera(0.5); await foto("registro")
	vale(await anda(Vector2(-329, -380), 2.0, 40), "saiu da agua")
	# mirante
	for q in [Vector2(-338, -342), Vector2(-338, -318), Vector2(-345, -304), Vector2(-362, -302), Vector2(-378, -308)]: await anda(q, 1.8)
	Jogo.d.missoes["lixo"] = {"estado": "concluida", "n": 6}; Jogo.aceitar("mirante")
	var es: Area3D = get_tree().get_nodes_in_group("escada")[0]; var f := es.global_basis.z; var pe := es.global_position + f * 4.6; await anda(Vector2(pe.x, pe.z), 0.8); await foto("escada")
	Controles.correr_toque = false
	for i in 900:
		await get_tree().physics_frame
		J._giro = atan2(f.x, f.z); Controles.joystick = Vector2(0, -1)
		if i % 100 == 0: print("   escada ", i, " ", J.global_position.y - es.global_position.y, " frente ", (J.global_position - es.global_position).dot(f))
	Controles.joystick = Vector2.ZERO; await espera(1.0); print("   altura ", J.global_position.y - Jogo.mapa.pontos.mirante[1], " frente ", (J.global_position - es.global_position).dot(f)); vale(Jogo.estado("mirante") == "concluida" and J.is_on_floor() and (J.global_position - es.global_position).dot(f) < 1.3, "subiu no mirante"); await foto("mirante")
	for i in 1500:
		await get_tree().physics_frame
		J._giro = atan2(-f.x, -f.z); Controles.joystick = Vector2(0, -1)
		if J.global_position.y < es.global_position.y + 1.0 and J.is_on_floor(): break
	Controles.joystick = Vector2.ZERO; await espera(0.5); vale(J.global_position.y < es.global_position.y + 1.0, "desceu do mirante")
	P.hud.abrir_album(); await espera(0.3); await foto("album"); P.hud.fechar()
	Controles.toque = true; await espera(0.3); await foto("celular"); P.hud.abrir_pausa(); await espera(0.3); await foto("pausa"); P.hud.fechar()
	var salvo = JSON.parse_string(JSON.stringify(Jogo.d)); Jogo.recomecar("Guia"); vale(Jogo.restaurar(salvo) and Jogo.estado("nascente") == "concluida" and Jogo.d.personagem == "Turista", "salvar e voltar")
	print("ERROS: ", erros); get_tree().quit()
