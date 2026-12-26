extends Node
## Estado do jogo: progresso, missões, álbum e salvamento.
## Não sabe nada de cena nem de tela; os outros sistemas escutam os sinais daqui.

signal mudou
signal aviso(texto: String)
signal missao_concluida(missao: Dictionary)
signal especie_registrada(id: String)
signal lugar_visitado(titulo: String, fato: String)
signal desmaiou

var arquivo := "user://progresso.json" ## os testes trocam este nome para nunca tocar no progresso de quem joga
const PERSONAGENS: Array[String] = ["Guia", "Turista", "Aventureira", "Brigadista", "Ambientalista"]
const XP_POR_NIVEL := 100
const VIDA_MAX := 100
const CABEM := 9 ## quantos de cada fruta ou bebida cabem na mochila
## Ajustes dos controles de toque (menu Configurações): sensibilidade da câmera, tamanho e opacidade dos botões, joystick que aparece onde o dedo toca.
const CONFIG := {"sens": 1.0, "tam": 1.0, "opac": 0.55, "flutuante": true}
signal config_mudou

var mapa: Dictionary
var missoes: Array
var npcs: Dictionary
var animais: Dictionary
var loja: Dictionary
var chefes: Dictionary
var d: Dictionary          ## o que é salvo
var jogando := false       ## falso na tela inicial
var painel_aberto := false ## conversa, álbum ou pausa: o jogador fica parado
## Modo leve: menos detalhe longe, para caber na memória e não esquentar o celular.
var leve := OS.has_feature("mobile") or "leve" in OS.get_cmdline_user_args()
var sem_salvar := false    ## usado pelo teste automático


func _ready() -> void:
	mapa = ler_json("res://data/mapa.json")
	missoes = ler_json("res://data/missoes.json")
	npcs = ler_json("res://data/npcs.json")
	animais = ler_json("res://data/animais.json")
	var mais: Dictionary = ler_json("res://data/espalhados.json")
	mapa.lixo.append_array(mais.lixo)
	for id: String in mais.animais:
		animais[id].lugares.append_array(mais.animais[id])
	loja = ler_json("res://data/loja.json")
	chefes = ler_json("res://data/chefes.json")
	_historia()
	d = _novo()


## Lugares do roteiro: viram pontos de missão, com placa e objetos em volta.
var lugares := {}


func _historia() -> void:
	var h: Variant = ler_json("res://data/historia.json")
	if not h is Dictionary:
		return
	lugares = h.lugares
	for id: String in lugares:
		var l: Dictionary = lugares[id]
		mapa.pontos[id] = [l.x, l.y, l.z]
		for c: Dictionary in l.coisas:
			mapa.props.append({"m": c.m, "x": c.x, "y": c.y, "z": c.z, "g": c.get("g", 0.0), "e": c.get("e", 1.0), "c": c.get("c", "")})
			if c.m == "cenarios/Placa" and l.t != "":
				mapa.placas.append({"t": l.t, "x": c.x, "y": c.y + 2.7, "z": c.z, "g": c.get("g", 0.0), "b": true})


## Pontos que a missão de lugar pede (um ou vários, separados por vírgula).
func pontos_de(m: Dictionary) -> PackedStringArray:
	return str(m.alvo).split(",")


func visitados(id: String) -> Array:
	return d.missoes.get(id, {}).get("vistos", [])


## O jogador chegou a um dos lugares da missão.
func visitar(id: String, ponto: String) -> void:
	var m := missao(id)
	if estado(id) != "ativa" or ponto in visitados(id) or not ponto in pontos_de(m):
		return
	var e: Dictionary = d.missoes[id]
	e["vistos"] = visitados(id) + [ponto]
	e.n = feito(id) + 1
	var l: Dictionary = lugares.get(ponto, {})
	if str(l.get("f", "")) != "":
		lugar_visitado.emit(str(l.t), str(l.f))
	_conferir(m)
	mudou.emit()
	salvar()


## Ação no Painel Ambiental ("ano:2012", "toque:queimou"...): conta para as missões de painel ativas.
func painel(ponto: String) -> void:
	for m: Dictionary in ativas():
		if m.tipo == "painel":
			visitar(m.id, ponto)


func _novo() -> Dictionary:
	return {"versao": 1, "personagem": "Guia", "moedas": 0, "xp": 0, "missoes": {}, "album": [], "coletados": [], "posicao": [], "som": true,
		"vida": VIDA_MAX, "mana": 100, "itens": {"umbu": 2, "agua": 1}, "usando": {}, "radio_volume": 0.7, "carro": "", "volumes": {"musica": 1.0, "efeitos": 1.0, "ambiente": 1.0},
		"config": CONFIG.duplicate()}


static func ler_json(caminho: String) -> Variant:
	return JSON.parse_string(FileAccess.get_file_as_string(caminho))


# ---------- salvamento
func tem_salvo() -> bool:
	return not sem_salvar and FileAccess.file_exists(arquivo)


func carregar() -> bool:
	if not tem_salvo():
		return false
	return restaurar(ler_json(arquivo))


## Aceita só campos conhecidos e do tipo certo, para um arquivo estragado não quebrar o jogo.
func restaurar(lido: Variant) -> bool:
	if not lido is Dictionary:
		return false
	var novo := _novo()
	for k: String in novo:
		if not lido.has(k):
			continue
		if novo[k] is int and lido[k] is float:
			novo[k] = int(lido[k])
		elif typeof(lido[k]) == typeof(novo[k]):
			novo[k] = lido[k]
	if not novo.personagem in PERSONAGENS:
		novo.personagem = "Guia"
	novo.radio_volume = clampf(novo.radio_volume, 0.0, 1.0)
	d = novo
	Radio.volume = d.radio_volume
	for c: String in Som.CANAIS:
		d.volumes[c] = clampf(float(d.volumes.get(c, 1.0)), 0.0, 1.0)
	Som.aplicar(d.volumes)
	for k: String in CONFIG:      # salvo antigo ou estragado: completa e põe dentro do limite
		if typeof(d.config.get(k)) != typeof(CONFIG[k]):
			d.config[k] = CONFIG[k]
	d.config.sens = clampf(d.config.sens, 0.3, 2.5)
	d.config.tam = clampf(d.config.tam, 0.7, 1.4)
	d.config.opac = clampf(d.config.opac, 0.2, 1.0)
	_arrumar_mochila()
	mudou.emit()
	return true


## Tira da mochila o que não existe na loja e põe vida e mana dentro do limite.
func _arrumar_mochila() -> void:
	for id: String in d.itens.keys():
		var n: Variant = d.itens[id]
		if loja.has(id) and (n is float or n is int) and n > 0:
			d.itens[id] = clampi(int(n), 1, 1 if loja[id].tipo == "equipa" else CABEM)
		else:
			d.itens.erase(id)
	for lugar: String in d.usando.keys():
		var id: Variant = d.usando[lugar]
		if not id is String or not d.itens.has(id) or loja[id].get("lugar", "") != lugar:
			d.usando.erase(lugar)
	d.vida = clampi(d.vida, 1, VIDA_MAX)
	d.mana = clampi(d.mana, 0, mana_max())


func cfg(k: String) -> Variant:
	return d.get("config", CONFIG).get(k, CONFIG[k]) if d else CONFIG[k]


func ajustar(k: String, v: Variant) -> void:
	if not d.has("config"):
		d.config = CONFIG.duplicate()
	d.config[k] = v
	config_mudou.emit()


func salvar() -> void:
	if sem_salvar or not jogando:
		return
	var f := FileAccess.open(arquivo, FileAccess.WRITE)
	if f:
		f.store_string(JSON.stringify(d))


func recomecar(personagem: String) -> void:
	var som: bool = d.som
	var vol: float = d.radio_volume
	var volumes: Dictionary = d.volumes
	var config: Dictionary = d.get("config", CONFIG.duplicate())
	d = _novo()
	d.volumes = volumes
	d.config = config
	d.som = som
	d.radio_volume = vol
	d.personagem = personagem
	mudou.emit()


# ---------- progresso
func nivel() -> int:
	return floori(d.xp / float(XP_POR_NIVEL)) + 1


func missao(id: String) -> Dictionary:
	for m: Dictionary in missoes:
		if m.id == id:
			return m
	return {}


func estado(id: String) -> String:
	return d.missoes[id].estado if d.missoes.has(id) else "nova"


func feito(id: String) -> int:
	return int(d.missoes[id].n) if d.missoes.has(id) else 0


func ativas() -> Array:
	return missoes.filter(func(m: Dictionary) -> bool: return estado(m.id) == "ativa")


## Primeira missão que este personagem pode oferecer agora (ou vazio).
func oferta_de(npc: String) -> Dictionary:
	for m: Dictionary in missoes:
		if m.dono == npc and estado(m.id) == "nova" and (m.requer == "" or estado(m.requer) == "concluida"):
			return m
	return {}


func ativa_de(npc: String) -> Dictionary:
	for m: Dictionary in ativas():
		if m.dono == npc:
			return m
	return {}


func aceitar(id: String) -> void:
	if estado(id) != "nova":
		return
	var m := missao(id)
	# O que já foi feito antes de aceitar também conta.
	var n := 0
	if m.tipo == "registro":
		n = d.album.size() if m.alvo == "" else d.album.filter(func(e: String) -> bool: return e in pontos_de(m)).size()
	elif m.tipo == "coleta":
		n = d.coletados.size()
	elif m.tipo == "radio" and Radio.ligado and Radio.atual().id == m.alvo:
		n = 1
	d.missoes[id] = {"estado": "ativa", "n": mini(n, int(m.total))}
	aviso.emit("Nova missão: " + str(m.titulo))
	_conferir(m)
	mudou.emit()
	salvar()


## Os sistemas avisam o que aconteceu; as missões ativas decidem se conta.
func evento(tipo: String, alvo: String) -> void:
	for m: Dictionary in ativas():
		if m.tipo == tipo and (m.alvo == "" or alvo in pontos_de(m)):
			d.missoes[m.id].n = feito(m.id) + 1
			_conferir(m)
	mudou.emit()
	salvar()


func _conferir(m: Dictionary) -> void:
	if estado(m.id) != "ativa" or feito(m.id) < int(m.total):
		return
	d.missoes[m.id].estado = "concluida"
	d.moedas += int(m.moedas)
	missao_concluida.emit(m)
	_ganhar_xp(int(m.xp))


func _ganhar_xp(n: int) -> void:
	var antes := nivel()
	d.xp += n
	if nivel() > antes:
		d.vida = VIDA_MAX
		d.mana = mana_max()
		aviso.emit("Você subiu para o nível %d!" % nivel())


func registrar(especie: String) -> bool:
	if especie in d.album:
		return false
	d.album.append(especie)
	d.moedas += 10
	especie_registrada.emit(especie)
	_ganhar_xp(10)
	if d.album.size() % 5 == 0:   # educação ambiental: cada 5 espécies fotografadas vale um prêmio
		d.moedas += 25
		aviso.emit("Guardião da biodiversidade: %d espécies no álbum, +25 moedas" % d.album.size())
	evento("registro", especie)
	return true


func coletar(id: String) -> void:
	if id in d.coletados:
		return
	d.coletados.append(id)
	d.moedas += 5
	evento("coleta", "lixo")


# ---------- vida, mana, mochila e loja
func tem(id: String) -> int:
	return int(d.itens.get(id, 0))


func _soma(campo: String) -> int:
	var n := 0
	for id: String in d.usando.values():
		n += int(loja[id].get(campo, 0))
	return n


func mana_max() -> int:
	return 100 + _soma("mana")


## Sem nada na mão, o jogador bate palmas.
func ataque() -> int:
	return maxi(10, _soma("ataque"))


func alcance_do_ataque() -> float:
	return float(loja[d.usando.mao].alcance) if d.usando.has("mao") else 2.6


## Quanto do dano é evitado, em porcentagem.
func defesa() -> int:
	return mini(80, _soma("defesa"))


## Diz por que não dá para comprar, ou "" se dá.
func falta_para(id: String) -> String:
	var i: Dictionary = loja[id]
	if i.tipo == "equipa" and tem(id) > 0:
		return "Você já tem"
	if tem(id) >= CABEM:
		return "Mochila cheia"
	if d.moedas < int(i.preco):
		return "Faltam %d moedas" % (int(i.preco) - d.moedas)
	return ""


func comprar(id: String) -> bool:
	if falta_para(id):
		return false
	d.moedas -= int(loja[id].preco)
	d.itens[id] = tem(id) + 1
	if loja[id].tipo == "equipa" and not d.usando.has(loja[id].lugar):
		d.usando[loja[id].lugar] = id
	evento("compra", id)
	return true


## Come, bebe ou usa o kit. Não gasta se já estiver cheio.
func usar(id: String) -> bool:
	if tem(id) <= 0 or loja[id].tipo == "equipa":
		return false
	var mana: bool = loja[id].tipo == "mana"
	var campo := "mana" if mana else "vida"
	var cheio := mana_max() if mana else VIDA_MAX
	if d[campo] >= cheio:
		aviso.emit("Sua %s já está cheia." % campo)
		return false
	d[campo] = mini(cheio, d[campo] + int(loja[id].valor))
	d.itens[id] = tem(id) - 1
	if d.itens[id] <= 0:
		d.itens.erase(id)
	mudou.emit()
	salvar()
	return true


## Entre os que tem do tipo, escolhe o menor que enche; senão, o maior.
func melhor(tipo: String) -> String:
	var falta: int = mana_max() - d.mana if tipo == "mana" else VIDA_MAX - d.vida
	var maior := ""
	for id: String in loja: # em loja.json, do mais fraco para o mais forte
		if loja[id].tipo == tipo and tem(id) > 0:
			maior = id
			if int(loja[id].valor) >= falta:
				break
	return maior


func equipar(id: String) -> void:
	var lugar: String = loja[id].lugar
	if d.usando.get(lugar, "") == id:
		d.usando.erase(lugar)
	elif tem(id) > 0:
		d.usando[lugar] = id
	d.mana = mini(d.mana, mana_max())
	mudou.emit()
	salvar()


func gastar_mana(n: int) -> bool:
	if d.mana < n:
		return false
	d.mana -= n
	mudou.emit()
	return true


func sofrer(n: int) -> void:
	d.vida = maxi(0, d.vida - n)
	if d.vida == 0:
		d.vida = VIDA_MAX
		d.mana = mana_max()
		desmaiou.emit()
	mudou.emit()


## Moedas de recompensa (vídeo opcional da loja).
func ganhar_moedas(n: int) -> void:
	d.moedas += n
	mudou.emit()
	salvar()


## Bicho bravo que foi embora.
func espantou(moedas: int) -> void:
	d.moedas += moedas
	_ganhar_xp(5)
	mudou.emit()
	salvar()
