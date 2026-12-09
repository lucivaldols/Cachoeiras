extends Node
## Rádio portátil do jogo. Quatro estações vêm no jogo; a Rádio Livre toca as
## músicas que já estão no aparelho (pastas Música e Download).

signal mudou

const PASTA := "res://audio/radio/"
const TIPOS := ["mp3", "ogg", "wav"]
const PERMISSAO_NOVA := "android.permission.READ_MEDIA_AUDIO"   # Android 13 ou mais novo
const PERMISSAO_VELHA := "android.permission.READ_EXTERNAL_STORAGE"

## nome, frase da estação e faixas: [arquivo, título]
var estacoes: Array[Dictionary] = [
	{"id": "itaitu", "nome": "Rádio Itaitu", "lema": "Forró e baião da serra", "cor": Color("f7bf3a"), "faixas": [
		["itaitu_1.ogg", "Baião da Praça"], ["itaitu_2.ogg", "Xote do Mirante"], ["itaitu_3.ogg", "Forró da Cachoeira"]]},
	{"id": "aventura", "nome": "Rádio Aventura", "lema": "Trilha sonora para explorar", "cor": Color("ff7d4d"), "faixas": [
		["aventura_1.ogg", "Subindo a Serra"], ["aventura_2.ogg", "Caverna Escura"], ["aventura_3.ogg", "Rumo ao Poço"]]},
	{"id": "natureza", "nome": "Rádio Natureza", "lema": "Pássaros, rio e mata", "cor": Color("6fd27f"), "faixas": [
		["natureza_1.ogg", "Manhã na mata"], ["natureza_2.ogg", "Beira do rio"], ["natureza_3.ogg", "Fim de tarde"]]},
	{"id": "comunitaria", "nome": "Rádio Comunitária", "lema": "Notícias e avisos da vila", "cor": Color("6fc3ff"), "faixas": []},
	{"id": "livre", "nome": "Rádio Livre", "lema": "As músicas do seu aparelho", "cor": Color("e58cff"), "faixas": []},
]
var ligado := false
var estacao := 0
var faixa := 0
var volume := 0.7:              ## 0 a 1
	set(v):
		volume = clampf(v, 0.0, 1.0)
		_ajustar_volume()
var no_carro := false:          ## dentro do carro o som fica mais cheio
	set(v):
		no_carro = v
		_ajustar_volume()
var aviso_livre := ""           ## explica por que a Rádio Livre está vazia
var _tocador: AudioStreamPlayer
var _procurou := false
var _pedido := 0                ## cada troca de faixa invalida a carga anterior
var carregando := false


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_tocador = AudioStreamPlayer.new()
	_tocador.bus = "musica"
	_tocador.finished.connect(proxima)
	add_child(_tocador)
	_ajustar_volume()
	_boletins()
	get_tree().on_request_permissions_result.connect(_permissao)


func _boletins() -> void:
	var c: Dictionary = estacoes[3]
	for f: String in ["comunitaria_1.ogg", "comunitaria_2.ogg", "comunitaria_3.ogg", "comunitaria_4.ogg", "comunitaria_5.ogg", "comunitaria_6.ogg"]:
		if ResourceLoader.exists(PASTA + f):
			c.faixas.append([f, ""])


func atual() -> Dictionary:
	return estacoes[estacao]


## Nome do que está tocando, para mostrar na tela.
func programa() -> String:
	var e := atual()
	if e.faixas.is_empty():
		return aviso_livre if e.id == "livre" else "Fora do ar"
	var f: Array = e.faixas[faixa % e.faixas.size()]
	if carregando and e.id == "livre":
		return "Abrindo " + str(f[1]) + "..."
	if e.id == "comunitaria":
		var m: Array = Jogo.ativas() if Jogo.d else []
		return "Boletim da vila" + (" • Missão: " + str(m[0].objetivo) if not m.is_empty() else "")
	return str(f[1])


func ligar(sim := true) -> void:
	ligado = sim
	if ligado:
		_tocar()
	else:
		_pedido += 1
		carregando = false
		_tocador.stop()
	mudou.emit()


func alternar() -> void:
	ligar(not ligado)


## Pausa e retoma sem perder o ponto da música.
func pausar(sim: bool) -> void:
	if ligado:
		_tocador.stream_paused = sim
	mudou.emit()


func pausado() -> bool:
	return ligado and _tocador.stream_paused


func trocar_estacao(passo: int) -> void:
	estacao = posmod(estacao + passo, estacoes.size())
	faixa = 0
	if atual().id == "livre":
		procurar_musicas()
	if ligado:
		_tocar()
	mudou.emit()


func proxima() -> void:
	var n: int = atual().faixas.size()
	faixa = (faixa + 1) % maxi(n, 1)
	if ligado:
		_tocar()
	mudou.emit()


func anterior() -> void:
	var n: int = atual().faixas.size()
	faixa = posmod(faixa - 1, maxi(n, 1))
	if ligado:
		_tocar()
	mudou.emit()


func _tocar() -> void:
	var e := atual()
	_tocador.stop()
	_tocador.stream_paused = false
	if e.faixas.is_empty():
		_tocador.stream = null
		return
	var f: Array = e.faixas[faixa % e.faixas.size()]
	_pedido += 1
	if e.id == "livre":     # música do aparelho: abre fora do jogo para não travar
		var pedido := _pedido
		var caminho: String = f[0]
		carregando = true
		WorkerThreadPool.add_task(func() -> void:
			var lido := _abrir(caminho)
			_carregou.call_deferred(pedido, caminho, lido))
		mudou.emit()
		return
	_comecar(_de_dentro(f[0]), e)


func _carregou(pedido: int, caminho: String, s: AudioStream) -> void:
	if pedido != _pedido or not ligado:
		return
	carregando = false
	var e := atual()
	if s == null:   # arquivo que não abre: tira da lista e segue
		for i in e.faixas.size():
			if e.faixas[i][0] == caminho:
				e.faixas.remove_at(i)
				break
		if not e.faixas.is_empty():
			faixa = faixa % e.faixas.size()
			_tocar()
		mudou.emit()
		return
	_comecar(s, e)
	mudou.emit()


func _comecar(s: AudioStream, e: Dictionary) -> void:
	if s == null:
		return
	_tocador.stream = s
	_tocador.play()
	if Jogo.jogando:
		Jogo.evento("radio", str(e.id))


func _de_dentro(arquivo: String) -> AudioStream:
	var c := PASTA + arquivo
	var s: AudioStream = load(c) if ResourceLoader.exists(c) else null
	if s is AudioStreamOggVorbis:
		(s as AudioStreamOggVorbis).loop = false
	return s


func _abrir(caminho: String) -> AudioStream:
	var f := FileAccess.open(caminho, FileAccess.READ)
	if f == null or f.get_length() > 200 * 1024 * 1024:   # mais de 200 MB pesa demais no celular
		return null
	f.close()
	match caminho.get_extension().to_lower():
		"mp3":
			return AudioStreamMP3.load_from_file(caminho)
		"ogg":
			return AudioStreamOggVorbis.load_from_file(caminho)
		"wav":
			return AudioStreamWAV.load_from_file(caminho)
	return null


func _ajustar_volume() -> void:
	if _tocador:
		_tocador.volume_db = linear_to_db(maxf(volume, 0.001)) - (4.0 if no_carro else 5.0)


# ---------- Rádio Livre: músicas do aparelho
func procurar_musicas() -> void:
	if OS.get_name() == "Android":
		var ok := OS.get_granted_permissions()
		if not (PERMISSAO_NOVA in ok or PERMISSAO_VELHA in ok):
			aviso_livre = "Toque em Ligar e permita o acesso às músicas"
			OS.request_permission(PERMISSAO_NOVA)
			OS.request_permission(PERMISSAO_VELHA)
			return
	_listar()


func _permissao(nome: String, aceitou: bool) -> void:
	if nome in [PERMISSAO_NOVA, PERMISSAO_VELHA]:
		if aceitou:
			_listar()
			if ligado and atual().id == "livre":
				_tocar()
		else:
			aviso_livre = "Sem permissão para ler as músicas do aparelho"
		mudou.emit()


func _listar() -> void:
	var achou: Array = []
	for pasta: String in _pastas():
		_varrer(pasta, achou, 0)
	achou.sort_custom(func(a: Array, b: Array) -> bool: return str(a[1]).naturalnocasecmp_to(str(b[1])) < 0)
	estacoes[4].faixas = achou.slice(0, 300)
	aviso_livre = "Nenhuma música (mp3, ogg ou wav) em Música ou Download" if achou.is_empty() else ""
	_procurou = true
	mudou.emit()


func _pastas() -> Array[String]:
	var p: Array[String] = []
	if OS.get_name() == "Android":
		for d: String in ["/storage/emulated/0/Music", "/storage/emulated/0/Download", "/storage/emulated/0/Musicas", "/storage/emulated/0/Músicas"]:
			p.append(d)
	else:
		p.append(OS.get_system_dir(OS.SYSTEM_DIR_MUSIC))
		p.append(OS.get_system_dir(OS.SYSTEM_DIR_DOWNLOADS))
	return p


func _varrer(pasta: String, achou: Array, fundo: int) -> void:
	var d := DirAccess.open(pasta)
	if d == null or fundo > 3 or achou.size() >= 300:
		return
	for f: String in d.get_files():
		if f.get_extension().to_lower() in TIPOS:
			achou.append([pasta.path_join(f), f.get_basename()])
	for sub: String in d.get_directories():
		if not sub.begins_with("."):
			_varrer(pasta.path_join(sub), achou, fundo + 1)
