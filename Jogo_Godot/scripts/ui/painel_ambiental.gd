class_name PainelAmbiental
extends HBoxContainer
## Painel Ambiental de Itaitu: mapa com camadas (cobertura, fogo, curvas de nível, água e trilha)
## e seletor de anos reais. Só mostra dados do MapBiomas e do Copernicus, sempre com o selo "Dado real".

signal ano_mudou(ano: int)
signal acao(ponto: String) ## para as missões: "ano:2012", "toque:queimou", "toque:voltou", "toque:cidade"...

var jogador: Node3D
var ano := 0
var camadas := {"cobertura": true, "fogo": true, "curvas": true, "agua": true}
var t: Territorio
var _mapa: MapaAmbiental
var _selo: Label
var _ano_txt: Label
var _deslize: HSlider
var _numeros: Label
var _fogo_txt: Label
var _aqui: Label


func _init(dados: Territorio, quem: Node3D = null, ano_inicial := 0) -> void:
	t = dados
	jogador = quem
	ano = t.ano_valido(ano_inicial if ano_inicial > 0 else int(t.anos[-1]))
	add_theme_constant_override("separation", 18)
	_mapa = MapaAmbiental.new()
	_mapa.painel = self
	_mapa.custom_minimum_size = Vector2(590, 590.0 * t.nz / t.nx)
	_mapa.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	_mapa.tocou.connect(_tocou)
	add_child(_mapa)
	var lado := Tema.coluna(8)
	lado.custom_minimum_size.x = 470
	lado.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	add_child(lado)
	_selo = Tema.texto("", 16, Color("20302a"), true)
	var selo := PanelContainer.new()
	selo.add_theme_stylebox_override("panel", Tema.caixa(Color("bfe8c6"), 10, 6))
	selo.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	selo.add_child(_selo)
	lado.add_child(selo)
	# ano
	var l := Tema.linha(8)
	_ano_txt = Tema.texto("", 34, Tema.SOL, true)
	_ano_txt.custom_minimum_size.x = 96
	l.add_child(_ano_txt)
	l.add_child(_mini("◀", func() -> void: _passo(-1)))
	_deslize = HSlider.new()
	_deslize.min_value = 0
	_deslize.max_value = t.anos.size() - 1
	_deslize.step = 1
	_deslize.value = t.anos.find(ano)
	_deslize.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_deslize.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_deslize.custom_minimum_size.y = 40
	_deslize.focus_mode = Control.FOCUS_NONE
	_deslize.value_changed.connect(func(v: float) -> void: mostrar_ano(int(t.anos[int(v)])))
	l.add_child(_deslize)
	l.add_child(_mini("▶", func() -> void: _passo(1)))
	lado.add_child(l)
	# camadas
	var g := GridContainer.new()
	g.columns = 2
	g.add_theme_constant_override("h_separation", 10)
	g.add_theme_constant_override("v_separation", 2)
	for c: Array in [["cobertura", "Cobertura do solo"], ["fogo", "Fogo no ano"], ["curvas", "Curvas de nível"], ["agua", "Água e trilha"]]:
		var k: String = c[0]
		var b := CheckButton.new()
		b.text = c[1]
		b.button_pressed = camadas[k]
		b.focus_mode = Control.FOCUS_NONE
		b.add_theme_font_size_override("font_size", 17)
		for cor: String in ["font_color", "font_hover_color", "font_pressed_color", "font_hover_pressed_color", "font_focus_color"]:
			b.add_theme_color_override(cor, Tema.CREME)
		b.toggled.connect(func(sim: bool) -> void:
			camadas[k] = sim
			_mapa.queue_redraw())
		g.add_child(b)
	lado.add_child(g)
	# legenda
	var leg := GridContainer.new()
	leg.columns = 2
	leg.add_theme_constant_override("h_separation", 14)
	for c: String in t.info.legenda:
		var item := Tema.linha(6)
		var q := ColorRect.new()
		q.color = Color(str(t.info.legenda[c].cor))
		q.custom_minimum_size = Vector2(18, 18)
		q.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		item.add_child(q)
		item.add_child(Tema.texto(str(t.info.legenda[c].nome), 15))
		leg.add_child(item)
	var fogo := Tema.linha(6)
	var qf := ColorRect.new()
	qf.color = Color("ff5a00")
	qf.custom_minimum_size = Vector2(18, 18)
	qf.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	fogo.add_child(qf)
	fogo.add_child(Tema.texto("Cicatriz de fogo", 15))
	leg.add_child(fogo)
	lado.add_child(leg)
	_numeros = Tema.paragrafo("", 18)
	lado.add_child(_numeros)
	_fogo_txt = Tema.paragrafo("", 16, Color("ffc79a"))
	lado.add_child(_fogo_txt)
	_aqui = Tema.paragrafo("Toque no mapa para ver o que tem em cada lugar.", 16, Tema.APAGADO)
	_aqui.custom_minimum_size.y = 44
	lado.add_child(_aqui)
	mostrar_ano(ano)


func _mini(texto: String, acao: Callable) -> Button:
	var b := Tema.botao(texto, acao)
	b.custom_minimum_size = Vector2(48, 44)
	b.focus_mode = Control.FOCUS_NONE
	return b


func _passo(d: int) -> void:
	var i := clampi(t.anos.find(ano) + d, 0, t.anos.size() - 1)
	_deslize.value = i      # dispara mostrar_ano


func mostrar_ano(a: int) -> void:
	ano = t.ano_valido(a)
	_ano_txt.text = str(ano)
	_selo.text = "%s, ano %d" % [t.info.selo_real, ano]
	var r := t.resumo(ano)
	var g: Dictionary = r.grupos
	_numeros.text = "Vegetação nativa: %s%%   •   Área urbana: %s%%   •   Pasto e roça: %s%%" % [
		_num(r.nativa), _num(g.get("urbano", 0.0)), _num(g.get("uso", 0.0))]
	if ano in t.anos_fogo:
		var p: float = t.info.fogo_pct[str(ano)]
		_fogo_txt.text = ("Fogo em %d: %s%% desta área queimou." % [ano, _num(p)]) if p > 0.0 \
			else "Fogo em %d: houve cicatriz de fogo no distrito, mas fora desta área do mapa." % ano
	elif ano in t.info.anos_sem_cicatriz:
		_fogo_txt.text = "Fogo em %d: nenhuma cicatriz de fogo mapeada no distrito de Itaitu." % ano
	else:
		_fogo_txt.text = ""
	_mapa.queue_redraw()
	ano_mudou.emit(ano)
	acao.emit("ano:%d" % ano)


static func _num(v: Variant) -> String:
	return ("%.1f" % float(v)).replace(".", ",")


func _tocou(p: Vector2) -> void:
	var c := t.classe(p.x, p.y, ano)
	if c < 0:
		return
	var n := t.vezes_queimou(p.x, p.y)
	var u := t.ultimo_fogo(p.x, p.y)
	_aqui.text = "Aqui, em %d: %s. %s" % [ano, t.nome_classe(c),
		"Sem fogo mapeado desde 1985." if n == 0 else "Queimou %d %s desde 1985; a última em %d." % [n, "vez" if n == 1 else "vezes", u]]
	_aqui.add_theme_color_override("font_color", Tema.CREME)
	for ponto: String in o_que_tem(p):
		acao.emit(ponto)


## O que o toque em p (x, z do jogo) encontra, no ano mostrado. Só dado real.
func o_que_tem(p: Vector2) -> Array:
	var r := []
	var grupo := func(c: int) -> String: return str(t.info.legenda.get(str(c), {}).get("grupo", ""))
	var agora := t.classe(p.x, p.y, ano)
	match agora:
		3: r.append("toque:mata")
		4: r.append("toque:cerrado")
		24: r.append("toque:cidade")
	if t.vezes_queimou(p.x, p.y) > 0:
		r.append("toque:queimou")
	if ano >= 2000 and grupo.call(t.classe(p.x, p.y, 1985)) == "uso" and grupo.call(agora) in ["mata", "savana", "campo", "rocha"]:
		r.append("toque:voltou")
	if t.classe(p.x, p.y, 2005) != 24 and t.classe(p.x, p.y, 2025) == 24:
		r.append("toque:virou_cidade")
	var n: Array = Jogo.mapa.pontos.get("nascente", [])
	if n.size() == 3 and p.distance_to(Vector2(n[0], n[2])) < 40.0:
		r.append("toque:nascente")
	return r
