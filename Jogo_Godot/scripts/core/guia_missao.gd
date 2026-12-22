class_name GuiaMissao
extends Node3D
## Diz para onde ir agora: alvo da missão ativa, ou a próxima pessoa com missão.
## Mostra um feixe de luz no lugar e calcula a rota pelo caminho da vila até a cachoeira.

const CHEGOU := {"nascente": 6.0, "cachoeira": 8.0, "mirante": 4.5}

var mundo: Mundo
var jogador: Jogador
var tem_alvo := false
var alvo := Vector3.ZERO
var titulo := ""
var objetivo := ""
var _caminho := PackedVector2Array()
var _feixe: MeshInstance3D
var _relogio := 0.0


func _ready() -> void:
	for p: Array in Jogo.mapa.caminho:
		_caminho.append(Vector2(p[0], p[1]))
	_feixe = MeshInstance3D.new()
	var c := CylinderMesh.new()
	c.top_radius = 0.5
	c.bottom_radius = 0.5
	c.height = 26.0
	c.cap_top = false
	c.cap_bottom = false
	c.radial_segments = 16
	var m := ShaderMaterial.new()
	m.shader = preload("res://shaders/feixe.gdshader")
	c.material = m
	_feixe.mesh = c
	_feixe.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_feixe)


func _process(dt: float) -> void:
	_relogio -= dt
	if not jogador or _relogio > 0.0:
		return
	_relogio = 0.2
	if Jogo.jogando:
		_conferir_lugares()
	_escolher()
	_feixe.visible = tem_alvo and Jogo.jogando and jogador.global_position.distance_to(alvo) > 7.0
	_feixe.position = alvo + Vector3.UP * 13.0


func _ponto(nome: String) -> Vector3:
	var p: Array = Jogo.mapa.pontos[nome]
	return Vector3(p[0], p[1], p[2])


func _chegada(nome: String) -> float:
	return CHEGOU.get(nome, Jogo.lugares.get(nome, {}).get("raio", 4.5))


func _conferir_lugares() -> void:
	for m: Dictionary in Jogo.ativas():
		if m.tipo != "local":
			continue
		for nome: String in _faltam(m):
			var d := jogador.global_position - _ponto(nome)
			if Vector2(d.x, d.z).length() < _chegada(nome) and (nome != "mirante" or d.y > 4.5):
				Jogo.visitar(m.id, nome)


func _faltam(m: Dictionary) -> Array:
	var vistos := Jogo.visitados(m.id)
	return Array(Jogo.pontos_de(m)).filter(func(n: String) -> bool: return not n in vistos)


## O lugar que falta mais perto do jogador.
func _lugar_mais_perto(m: Dictionary) -> void:
	var melhor := INF
	for nome: String in _faltam(m):
		var d := _ponto(nome).distance_to(jogador.global_position)
		if d < melhor:
			melhor = d
			_mirar(_ponto(nome))


func _escolher() -> void:
	tem_alvo = false
	titulo = ""
	objetivo = ""
	var ativas := Jogo.ativas()
	if ativas:
		var m: Dictionary = ativas[-1]
		titulo = m.titulo
		objetivo = m.objetivo
		if int(m.total) > 1:
			objetivo += " (%d de %d)" % [Jogo.feito(m.id), int(m.total)]
		if m.tipo == "local":
			_lugar_mais_perto(m)
		elif m.tipo == "compra":
			_mais_perto("lojas")
		elif m.tipo == "chefe":
			_mais_perto("chefes")
		elif m.tipo == "dirigir":
			if not jogador.carro:
				_mais_perto("carros_parados")
		elif m.tipo == "radio" or m.tipo == "painel":   # painel: o objetivo já diz para abrir o Menu
			pass
		else:
			_mais_perto("lixo" if m.tipo == "coleta" else "bichos")
		return
	var melhor := INF
	for n: Npc in get_tree().get_nodes_in_group("pessoas"):
		var d := n.global_position.distance_to(jogador.global_position)
		if not Jogo.oferta_de(n.id).is_empty() and d < melhor:
			melhor = d
			titulo = "Próximo passo"
			objetivo = "Converse com: " + str(n.dados.nome)
			_mirar(n.global_position)
	if not tem_alvo:
		titulo = "Passeio livre"
		objetivo = "Complete o álbum: %d de %d espécies" % [Jogo.d.album.size(), Jogo.animais.size()]


func _mais_perto(grupo: String) -> void:
	var melhor := INF
	for n: Node3D in get_tree().get_nodes_in_group(grupo):
		if grupo == "bichos" and n.especie in Jogo.d.album:
			continue
		if grupo == "chefes" and Jogo.estado(n.chefe) != "ativa":
			continue
		var d := n.global_position.distance_to(jogador.global_position)
		if d < melhor:
			melhor = d
			_mirar(n.global_position)


func _mirar(p: Vector3) -> void:
	tem_alvo = true
	alvo = p


func _indice(q: Vector2) -> int:
	var k := 0
	for i in _caminho.size():
		if q.distance_squared_to(_caminho[i]) < q.distance_squared_to(_caminho[k]):
			k = i
	return k


## Pontos do jogador até o alvo, seguindo o caminho conhecido quando é longe.
func rota() -> PackedVector2Array:
	var r := PackedVector2Array()
	if not tem_alvo:
		return r
	var eu := Vector2(jogador.global_position.x, jogador.global_position.z)
	var fim := Vector2(alvo.x, alvo.z)
	r.append(eu)
	if eu.distance_to(fim) > 45.0:
		var a := _indice(eu)
		var b := _indice(fim)
		var passo := 1 if b > a else -1
		if absi(b - a) > 1:
			for i in range(a + passo, b + passo, passo):
				r.append(_caminho[i])
	r.append(fim)
	return r


func distancia() -> int:
	var r := rota()
	var t := 0.0
	for i in range(1, r.size()):
		t += r[i - 1].distance_to(r[i])
	return int(t)
