class_name Territorio
extends RefCounted
## Dados reais de Itaitu (MapBiomas e Copernicus), gerados por guia/geo/territorio.py.
## Responde: qual cobertura aqui neste ano, queimou aqui neste ano, quantas vezes queimou.
## Tudo que sai daqui é "Dado real"; o que o jogo inventa (chefão, plantio) é "Simulação educativa".

static var _eu: Territorio

var info: Dictionary = {}
var nx := 0
var nz := 0
var origem := Vector2.ZERO
var passo := 6.0
var anos: Array = []      ## anos de cobertura
var anos_fogo: Array = [] ## anos com cicatriz de fogo mapeada
var _dados := PackedByteArray()
var _texturas := {}


## Carrega uma vez e guarda. Devolve null se os arquivos faltarem (o jogo segue sem o painel).
static func dados() -> Territorio:
	if _eu == null:
		var t := Territorio.new()
		if t._ler():
			_eu = t
	return _eu


func _ler() -> bool:
	if not FileAccess.file_exists("res://data/territorio.json") or not FileAccess.file_exists("res://data/territorio.bin"):
		return false
	var j: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://data/territorio.json"))
	if not j is Dictionary:
		return false
	info = j
	nx = int(info.grade.tamanho[0])
	nz = int(info.grade.tamanho[1])
	origem = Vector2(float(info.grade.origem[0]), float(info.grade.origem[1]))
	passo = float(info.grade.passo_m)
	anos = _inteiros(info.anos_cobertura)       # o JSON traz número como 2025.0; find() precisa de int
	anos_fogo = _inteiros(info.anos_fogo)
	info.anos_sem_cicatriz = _inteiros(info.anos_sem_cicatriz)
	_dados = FileAccess.get_file_as_bytes("res://data/territorio.bin").decompress(int(info.bin.tamanho), FileAccess.COMPRESSION_GZIP)
	return _dados.size() == (anos.size() + anos_fogo.size() + 2) * nx * nz


static func _inteiros(lista: Array) -> Array:
	var r := []
	for v: Variant in lista:
		r.append(int(v))
	return r


func _celula(x: float, z: float) -> int:
	var i := floori((x - origem.x) / passo)
	var k := floori((z - origem.y) / passo)
	if i < 0 or k < 0 or i >= nx or k >= nz:
		return -1
	return k * nx + i


func _valor(grade: int, x: float, z: float) -> int:
	var c := _celula(x, z)
	return -1 if c < 0 or grade < 0 else _dados[grade * nx * nz + c]


## Ano real mais próximo do pedido, entre os que existem nos dados.
func ano_valido(ano: int) -> int:
	var melhor: int = anos[-1]
	for a: int in anos:
		if absi(a - ano) < absi(melhor - ano):
			melhor = a
	return melhor


## Código da classe MapBiomas no ponto (x, z) do jogo; -1 fora da área.
func classe(x: float, z: float, ano: int) -> int:
	return _valor(anos.find(ano_valido(ano)), x, z)


func nome_classe(codigo: int) -> String:
	var l: Variant = info.legenda.get(str(codigo))
	return str(l.nome) if l else "Sem dado"


func queimou(x: float, z: float, ano: int) -> bool:
	var g := anos_fogo.find(ano)
	return g >= 0 and _valor(anos.size() + g, x, z) > 0


func vezes_queimou(x: float, z: float) -> int:
	return maxi(_valor(anos.size() + anos_fogo.size(), x, z), 0)


## Último ano em que o ponto queimou (0 = sem fogo mapeado desde 1985).
func ultimo_fogo(x: float, z: float) -> int:
	var v := _valor(anos.size() + anos_fogo.size() + 1, x, z)
	return 0 if v <= 0 else v + 1900


## % de vegetação nativa e por grupo na área do jogo, no ano.
func resumo(ano: int) -> Dictionary:
	return info.resumo[str(ano_valido(ano))]


## Imagem da cobertura do ano (um pixel por célula). Cache por ano.
func textura_cobertura(ano: int) -> ImageTexture:
	var a := ano_valido(ano)
	var chave := "c%d" % a
	if not _texturas.has(chave):
		var cores := {}
		for c: String in info.legenda:
			cores[int(c)] = Color(str(info.legenda[c].cor))
		var g := anos.find(a) * nx * nz
		var img := Image.create(nx, nz, false, Image.FORMAT_RGBA8)
		for k in nz:
			for i in nx:
				img.set_pixel(i, k, cores.get(int(_dados[g + k * nx + i]), Color(0, 0, 0, 0)))
		_texturas[chave] = ImageTexture.create_from_image(img)
	return _texturas[chave]


## Manchas de fogo do ano (laranja, transparente onde não queimou). null se o ano não tem cicatriz.
func textura_fogo(ano: int) -> ImageTexture:
	var g := anos_fogo.find(ano)
	if g < 0:
		return null
	var chave := "f%d" % ano
	if not _texturas.has(chave):
		var base := (anos.size() + g) * nx * nz
		var img := Image.create(nx, nz, false, Image.FORMAT_RGBA8)
		for k in nz:
			for i in nx:
				if _dados[base + k * nx + i] > 0:
					img.set_pixel(i, k, Color("ff5a00"))
		_texturas[chave] = ImageTexture.create_from_image(img)
	return _texturas[chave]
