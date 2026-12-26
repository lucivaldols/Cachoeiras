extends Node3D
# AGENTE FISCAL (25/12/2026): varre o mapa INTEIRO do jogo como o jogador vê e anota TODOS os defeitos, sem parar no primeiro.
# Uso: cd guia && . ./env.sh && T=600 bash tg/roda.sh fiscal.gd <caminho absoluto do trilhas.json>
# Saída: user://fiscal_jogo.json (o roda.sh não move .json; o guia/fiscal.sh copia e o fiscal_junta.py compila a lista).
# Checa: 1) piso sem textura (material de chão que não ganhou a textura da v7)
#        2) coisa com colisão em cima da rua/estrada/trilha (parede invisível, casa, placa, poste)
#        3) coisa visível em cima da via, mesmo sem colisão (placa no meio da rua)
#        4) início de trilha sem placa indicativa
const VIA := ["Rua de paralelepipedo", "Rua da Palha", "Terra batida", "Asfalto", "Cimento do beco"]
const PERMITIDO := ["Ponte", "ponte", "Lombada", "faixa", "Faixa", "guia", "Guia", "meio-fio", "Meio-fio", "Meios-fios", "Bueiro", "Tabua", "Tábua", "Corrimao", "Viga", "Pilar da ponte", "Calcada", "Caminho", "Estrada", "Rua", "Trilhas e estradas", "Beco", "Travessa", "Cruzamento", "Largo", "Ramal", "Pedra do triangulo", "Lajes", "Piso"]
var P
var R := {"calcada_na_rua": [], "mover": [], "pisos": [], "sem_textura": [], "colisao": {}, "visivel": {}, "trilhas": [], "pontos_via": 0}

func espera(s): await get_tree().create_timer(s).timeout

func _permitido(n: String) -> bool:
	for p in PERMITIDO:
		if n.begins_with(p) or n.contains("(" + p):
			return true
	return false

func _caminho(n: Node) -> String:
	var s := str(n.name)
	var p := n.get_parent()
	while p and p != P.mundo and s.length() < 120:
		s = str(p.name) + "/" + s
		p = p.get_parent()
	return s

func _ready():
	var args := OS.get_cmdline_user_args()
	Jogo.sem_salvar = true; P = load("res://scenes/main.tscn").instantiate(); add_child(P)
	while not P.inicio: await get_tree().process_frame
	P.comecar("Guia", false); P.hud.visible = false; await espera(1.0)
	for i in 5: await get_tree().physics_frame
	var mundo: Node = P.mundo
	var pisos_ok: Dictionary = mundo.PISOS
	var pontos := {}          # chave de grade 1 m -> Vector3 (ponto na superfície da via)
	var miudos: Array = []    # [aabb, nome] das peças pequenas que não são chão
	for n: Node in mundo.find_children("*", "MeshInstance3D", true, false):
		var m := n as MeshInstance3D
		if not m.mesh or not m.is_visible_in_tree():
			continue
		var marca := ""
		if m.has_meta("extras"): marca = str((m.get_meta("extras") as Dictionary).get("jogo", ""))
		if marca == "" and m.get_parent() and m.get_parent().has_meta("extras"):
			marca = str((m.get_parent().get_meta("extras") as Dictionary).get("jogo", ""))
		var caixa := m.global_transform * m.get_aabb()
		if str(m.name).begins_with("Terreno"):
			continue
		if marca == "chao":
			for i in m.mesh.get_surface_count():
				var mat := m.mesh.surface_get_material(i)
				var nome := mat.resource_name if mat else "(sem material)"
				var achou := false
				for k: String in pisos_ok:
					if nome.begins_with(k): achou = true
				R.pisos.append({"peca": str(m.name), "material": nome, "textura": achou})
				var nm_peca := str(m.name)
				var e_piso_via := nm_peca.begins_with("Trilhas e estradas") or (nm_peca.begins_with("Rua") or nm_peca.begins_with("Estrada") or nm_peca.begins_with("BA-425") or nm_peca.begins_with("Beco") or nm_peca.begins_with("Travessa") or nm_peca.begins_with("Ramal")) and not (nm_peca.contains("faixa") or nm_peca.contains("guia") or nm_peca.contains("fio"))
				if not achou and e_piso_via:
					R.sem_textura.append({"peca": str(m.name), "material": nome, "x": snappedf(caixa.get_center().x, 0.1), "z": snappedf(caixa.get_center().z, 0.1), "tam": snappedf(caixa.size.length(), 1)})
				var e_via := false
				for v in VIA:
					if nome.begins_with(v): e_via = true
				# guarda a superfície MAIS ALTA de cada célula de 1 m (a que aparece): laje da praça e calçada por cima da rua não contam como rua
				var arr := m.mesh.surface_get_arrays(i)
				var vs: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
				var ids = arr[Mesh.ARRAY_INDEX]
				var t := m.global_transform
				var nt: int = ids.size() / 3 if ids else vs.size() / 3
				for j in nt:
					var a: Vector3; var b: Vector3; var c: Vector3
					if ids: a = vs[ids[j * 3]]; b = vs[ids[j * 3 + 1]]; c = vs[ids[j * 3 + 2]]
					else: a = vs[j * 3]; b = vs[j * 3 + 1]; c = vs[j * 3 + 2]
					a = t * a; b = t * b; c = t * c
					# espalha amostras pelo triângulo (triângulo grande da rua cobre várias células)
					var lado := maxf(maxf(a.distance_to(b), b.distance_to(c)), c.distance_to(a))
					var nn := clampi(ceili(lado / 1.0), 1, 40)
					for u in nn + 1:
						for w in nn + 1 - u:
							var q := a + (b - a) * (float(u) / nn) + (c - a) * (float(w) / nn)
							var k := Vector2i(floori(q.x), floori(q.z))
							if not pontos.has(k):
								pontos[k] = {"p": q, "mat": nome, "via": e_via, "via_baixo": false}
							elif pontos[k].p.y < q.y - 0.02:
								var vb: bool = pontos[k].via or pontos[k].via_baixo
								pontos[k] = {"p": q, "mat": nome, "via": e_via, "via_baixo": vb}
							elif e_via:
								pontos[k].via_baixo = true
		elif caixa.size.length() < 9.0 and caixa.size.y > 0.4 and not _permitido(str(m.name)) and not _permitido(str(m.get_parent().name)):
			miudos.append([caixa, _caminho(m)])
	var nvia := 0
	for k in pontos:
		if pontos[k].via: nvia += 1
	R.pontos_via = nvia
	print("fiscal: pontos de via ", pontos.size(), " pecas miudas ", miudos.size())
	# grade das peças miúdas
	var grade := {}
	for i in miudos.size():
		var cx: AABB = miudos[i][0]
		for gx in range(floori(cx.position.x / 4.0), floori(cx.end.x / 4.0) + 1):
			for gz in range(floori(cx.position.z / 4.0), floori(cx.end.z / 4.0) + 1):
				var k := Vector2i(gx, gz)
				if not grade.has(k): grade[k] = []
				grade[k].append(i)
	var espaco := get_world_3d().direct_space_state
	var forma := CylinderShape3D.new(); forma.radius = 0.25; forma.height = 1.0
	var qp := PhysicsShapeQueryParameters3D.new(); qp.shape = forma; qp.collide_with_areas = false
	var feitos := 0
	var coberto := {}   # célula de via debaixo de algo -> [dono, altura do que cobre]
	var avista := {}    # célula de via à vista
	for k in pontos:
		var d: Dictionary = pontos[k]
		var p: Vector3 = d.p
		if not d.via:
			continue
		# coberto (telhado, varanda): a malha da rua passa por baixo da casa; isso não é rua à vista do jogador
		var rc := PhysicsRayQueryParameters3D.create(d.p + Vector3(0, 0.3, 0), d.p + Vector3(0, 14, 0))
		var hc := espaco.intersect_ray(rc)
		if not hc.is_empty() and hc.collider and P.mundo.is_ancestor_of(hc.collider) and not (hc.collider is CharacterBody3D):
			var dn: Node = hc.collider.get_parent() if hc.collider is StaticBody3D and hc.collider.get_parent() else hc.collider
			coberto[k] = [_caminho(dn), hc.position.y - p.y, str(hc.collider.name) in ["Chao", "ChaoVila"]]
			continue
		avista[k] = true
		# só o MIOLO da via: os 4 vizinhos de 1 m também são via à vista (fachada colada na beira da rua não conta)
		var miolo := true
		for o in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
			if not pontos.has(k + o) or not pontos[k + o].via: miolo = false
		if not miolo:
			continue
		# colisão entre 0,4 e 1,4 m acima da via (o que trava o jogador ou o carro)
		qp.transform = Transform3D(Basis(), p + Vector3(0, 0.9, 0))
		for h in espaco.intersect_shape(qp, 8):
			var col: Node = h.collider
			if not col or str(col.name) in ["Chao", "ChaoVila"] or col == P.jogador or col is CharacterBody3D or not P.mundo.is_ancestor_of(col):
				continue
			var dono: Node = col.get_parent() if col is StaticBody3D and col.get_parent() else col
			var nm := _caminho(dono)
			if not R.colisao.has(nm): R.colisao[nm] = {"x": snappedf(p.x, 0.1), "z": snappedf(p.z, 0.1), "via": d.mat, "pontos": 0}
			R.colisao[nm].pontos += 1
		# peça visível em cima da via (placa, poste, banco...)
		var kk := Vector2i(floori(p.x / 4.0), floori(p.z / 4.0))
		for i in grade.get(kk, []):
			var cx: AABB = miudos[i][0]
			if p.x > cx.position.x + 0.1 and p.x < cx.end.x - 0.1 and p.z > cx.position.z + 0.1 and p.z < cx.end.z - 0.1 and cx.position.y < p.y + 1.8 and cx.end.y > p.y + 0.3:
				var nm: String = miudos[i][1]
				if not R.visivel.has(nm): R.visivel[nm] = {"x": snappedf(p.x, 0.1), "z": snappedf(p.z, 0.1), "via": d.mat, "pontos": 0}
				R.visivel[nm].pontos += 1
		feitos += 1
		if feitos % 5000 == 0: await get_tree().process_frame
	# 6) calçada cortando a rua (esquina): calçada por cima da rua, com rua à vista dos dois lados
	var vistos := {}
	for k in pontos:
		var d: Dictionary = pontos[k]
		if d.via or not d.via_baixo or not (str(d.mat).begins_with("Calcada") or str(d.mat).begins_with("Lajes") or str(d.mat).begins_with("Caminho")): continue
		var corta := false
		for o in [Vector2i(1, 0), Vector2i(0, 1), Vector2i(1, 1), Vector2i(1, -1)]:
			for dist in [2, 3]:
				var a: Vector2i = k + o * dist; var b: Vector2i = k - o * dist
				if pontos.has(a) and pontos[a].via and pontos.has(b) and pontos[b].via: corta = true
		if not corta: continue
		var g := Vector2i(floori(k.x / 6.0), floori(k.y / 6.0))
		if not vistos.has(g): vistos[g] = {"x": d.p.x, "z": d.p.z, "calcada": d.mat, "celulas": 0}
		vistos[g].celulas += 1
	R.calcada_na_rua = vistos.values()
	# 7) (26/12) BLOCO NO MEIO DA RUA: coisa que cobre a rua e tem rua à vista dos DOIS lados opostos (casa na beira tem rua de um lado só)
	var EIXOS := [Vector2i(1, 0), Vector2i(0, 1), Vector2i(1, 1), Vector2i(1, -1)]
	var lados_opostos := func(k: Vector2i, alvo: Dictionary, ate: int) -> bool:
		for o in EIXOS:
			var a := false; var b := false
			for dist in range(1, ate + 1):
				if not a and alvo.has(k + o * dist): a = true
				if not b and alvo.has(k - o * dist): b = true
			if a and b: return true
		return false
	var blocos := {}
	for k in coberto:
		if coberto[k][1] > 9.0: continue          # copa de árvore, fio, telhado alto
		if not lados_opostos.call(k, avista, 4): continue
		var nm: String = "chão do terreno por cima da rua (rua enterrada)" if coberto[k][2] else coberto[k][0]
		if coberto[k][2]: nm += " #%d,%d" % [floori(k.x / 12.0), floori(k.y / 12.0)]
		if not blocos.has(nm): blocos[nm] = {"nome": nm, "x": pontos[k].p.x, "z": pontos[k].p.z, "via": pontos[k].mat, "celulas": 0}
		blocos[nm].celulas += 1
	R.bloco_na_rua = blocos.values().filter(func(e): return e.celulas >= 3)
	# 8) VÃO ENTRE RUAS: célula sem piso (terra do terreno) ou com outro piso de via, espremida entre a MESMA rua dos dois lados (até 3 m)
	var vaos := {}
	var cand := {}
	for k in avista:
		cand[k] = true
		for dx in range(-3, 4):
			for dz in range(-3, 4):
				var q: Vector2i = k + Vector2i(dx, dz)
				if not pontos.has(q): cand[q] = true
	for k in cand:
		var tipo := ""
		if pontos.has(k):
			tipo = "faixa de " + str(pontos[k].mat)
		else:
			tipo = "terra (sem piso)"
		var ok := false
		var hy := 0.0
		for o in EIXOS:
			for da in range(1, 4):
				for db in range(1, 4):
					if da + db > 5: continue
					var a: Vector2i = k + o * da; var b: Vector2i = k - o * db
					if not ok and avista.has(a) and avista.has(b) and str(pontos[a].mat) == str(pontos[b].mat) and (tipo.begins_with("terra") or str(pontos[a].mat) != str(pontos[k].mat)):
						ok = true; hy = (pontos[a].p.y + pontos[b].p.y) * 0.5
		if not ok: continue
		var rv := PhysicsRayQueryParameters3D.create(Vector3(k.x + 0.5, hy + 0.3, k.y + 0.5), Vector3(k.x + 0.5, hy + 14, k.y + 0.5))
		var hv := espaco.intersect_ray(rv)
		if not hv.is_empty() and hv.collider and P.mundo.is_ancestor_of(hv.collider) and not (hv.collider is CharacterBody3D): continue
		# a rua continua dos dois lados: se for só a beira (rua acaba), não conta
		var g := Vector2i(floori(k.x / 6.0), floori(k.y / 6.0))
		if not vaos.has(g): vaos[g] = {"x": float(k.x) + 0.5, "z": float(k.y) + 0.5, "tipo": tipo, "celulas": 0}
		vaos[g].celulas += 1
	R.vao_entre_ruas = vaos.values().filter(func(e): return e.celulas >= 2)
	# 9) DEGRAU ENTRE TRECHOS DE RUA: duas células de via vizinhas à vista com diferença de altura > 0,2 m (peças sobrepostas que não se unem)
	var degraus := {}
	for k in avista:
		for o in [Vector2i(1, 0), Vector2i(0, 1)]:
			var q: Vector2i = k + o
			if not avista.has(q): continue
			var dy: float = absf(pontos[k].p.y - pontos[q].p.y)
			if dy < 0.2: continue
			var r0: float = pontos[q].p.y - pontos[k].p.y
			var antes: Vector2i = k - o; var depois: Vector2i = q + o
			if not avista.has(antes) or not avista.has(depois): continue
			var r1: float = pontos[k].p.y - pontos[antes].p.y; var r2: float = pontos[depois].p.y - pontos[q].p.y
			if absf(r0 - r1) < 0.18 or absf(r0 - r2) < 0.18: continue      # a rampa segue: é ladeira, não degrau
			var g := Vector2i(floori(k.x / 6.0), floori(k.y / 6.0))
			if not degraus.has(g): degraus[g] = {"x": pontos[k].p.x, "z": pontos[k].p.z, "pisos": str(pontos[k].mat) + " / " + str(pontos[q].mat), "maior_m": 0.0, "celulas": 0}
			degraus[g].celulas += 1; degraus[g].maior_m = maxf(degraus[g].maior_m, snappedf(dy, 0.01))
	R.degrau_na_rua = degraus.values()
	# 10) CALÇADA COM PONTA SOLTA: a calçada acaba, mas a rua do lado continua (a calçada some no meio do quarteirão)
	var e_calc := func(q: Vector2i) -> bool:
		return pontos.has(q) and not pontos[q].via and (str(pontos[q].mat).begins_with("Calcada") or str(pontos[q].mat).begins_with("Lajes"))
	var pontas := {}
	for k in pontos:
		if not e_calc.call(k): continue
		for o in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
			# fim de calçada na direção o: atrás é calçada, à frente (2 e 3 m) não é calçada, nem via, nem coberto
			if not e_calc.call(k - o) or e_calc.call(k + o): continue
			var frente_livre := true
			for dist in [1, 2, 3]:
				var q: Vector2i = k + o * dist
				if e_calc.call(q) or avista.has(q) or coberto.has(q): frente_livre = false
			if not frente_livre: continue
			var bloqueado := false
			for dist in [1, 2]:
				var pq: Vector3 = pontos[k].p + Vector3(o.x * dist, 0, o.y * dist)
				qp.transform = Transform3D(Basis(), pq + Vector3(0, 0.9, 0))
				for h in espaco.intersect_shape(qp, 4):
					if h.collider and P.mundo.is_ancestor_of(h.collider) and not str(h.collider.name) in ["Chao", "ChaoVila"] and not (h.collider is CharacterBody3D): bloqueado = true
				var ru := PhysicsRayQueryParameters3D.create(pq + Vector3(0, 0.3, 0), pq + Vector3(0, 14, 0))
				var hu := espaco.intersect_ray(ru)
				if not hu.is_empty() and hu.collider and P.mundo.is_ancestor_of(hu.collider) and not (hu.collider is CharacterBody3D): bloqueado = true
			if bloqueado: continue
			var lado := Vector2i(o.y, o.x)
			var rua_continua := false
			for s in [1, -1]:
				for dist in [1, 2, 3]:
					if avista.has(k + o * 2 + lado * s * dist) and avista.has(k + lado * s * dist): rua_continua = true
			if not rua_continua: continue
			var g := Vector2i(floori(k.x / 6.0), floori(k.y / 6.0))
			if not pontas.has(g): pontas[g] = {"x": pontos[k].p.x, "z": pontos[k].p.z, "calcada": pontos[k].mat, "celulas": 0}
			pontas[g].celulas += 1
	R.calcada_solta = pontas.values()
	print("fiscal: bloco na rua ", R.bloco_na_rua.size(), " vao ", R.vao_entre_ruas.size(), " degrau ", R.degrau_na_rua.size(), " calcada solta ", R.calcada_solta.size())
	# 5) placas, objetos de missão, pontos de missão e pessoas DENTRO de casa ou em cima da via: anota e sugere o ponto livre mais perto
	var glb: Node = mundo.get_node("MundoBlender")
	var cil := CylinderShape3D.new(); cil.radius = 0.35; cil.height = 1.3
	var q2 := PhysicsShapeQueryParameters3D.new(); q2.shape = cil
	var chao_em := func(x: float, z: float) -> float:
		var rq := PhysicsRayQueryParameters3D.create(Vector3(x, 400, z), Vector3(x, -200, z))
		var fora: Array[RID] = []
		for tent in 12:
			rq.exclude = fora
			var h := espaco.intersect_ray(rq)
			if h.is_empty(): return mundo.altura(x, z)
			if str(h.collider.name) in ["Chao", "ChaoVila"]: return h.position.y
			fora.append(h.rid)
		return mundo.altura(x, z)
	var em_casa := func(x: float, z: float, y: float) -> String:
		q2.transform = Transform3D(Basis(), Vector3(x, y + 1.0, z))
		for h in espaco.intersect_shape(q2, 6):
			if h.collider and glb.is_ancestor_of(h.collider): return _caminho(h.collider.get_parent() if h.collider is StaticBody3D else h.collider)
		return ""
	var na_via := func(x: float, z: float, folga: int) -> bool:
		for ox in range(-folga, folga + 1):
			for oz in range(-folga, folga + 1):
				var kk := Vector2i(floori(x) + ox, floori(z) + oz)
				if pontos.has(kk) and pontos[kk].via: return true
		return false
	var itens: Array = []
	var orig = JSON.parse_string(FileAccess.get_file_as_string("res://data/mapa.json"))
	for i in orig.props.size(): itens.append({"tipo": "prop", "id": str(i), "nome": orig.props[i].m, "x": orig.props[i].x, "z": orig.props[i].z})
	for id: String in Jogo.lugares:
		var l: Dictionary = Jogo.lugares[id]
		itens.append({"tipo": "ponto", "id": id, "nome": "ponto de missão", "x": l.x, "z": l.z})
		for j in l.coisas.size(): itens.append({"tipo": "coisa", "id": id, "j": j, "nome": l.coisas[j].m, "x": l.coisas[j].x, "z": l.coisas[j].z})
	for id in Jogo.npcs: itens.append({"tipo": "npc", "id": id, "nome": "pessoa", "x": Jogo.npcs[id].x, "z": Jogo.npcs[id].z})
	for it in itens:
		var x: float = it.x; var z: float = it.z; var y: float = chao_em.call(x, z)
		var casa: String = em_casa.call(x, z, y)
		var rua: bool = na_via.call(x, z, 0)
		if casa == "" and not rua: continue
		var novo = null
		cil.radius = 0.8      # o lugar novo precisa de folga (placa não fica colada na parede)
		for r in range(1, 41):
			for a in 24:
				var cx := x + r * 0.5 * cos(TAU * a / 24.0); var cz := z + r * 0.5 * sin(TAU * a / 24.0)
				if na_via.call(cx, cz, 1): continue
				var cy: float = chao_em.call(cx, cz)
				if em_casa.call(cx, cz, cy) != "": continue
				novo = [snappedf(cx, 0.01), snappedf(cy, 0.01), snappedf(cz, 0.01)]; break
			if novo != null: break
		cil.radius = 0.35
		it.y = snappedf(y, 0.01); it.motivo = ("dentro de " + casa) if casa != "" else "em cima da via"; it.novo = novo
		R.mover.append(it)
	print("fiscal: itens fora do lugar ", R.mover.size(), " de ", itens.size())
	# início de trilha sem placa (trilhas.json do Blender: x, y -> jogo x, -y)
	if args.size() > 0 and FileAccess.file_exists(args[0]):
		var tj = JSON.parse_string(FileAccess.get_file_as_string(args[0]))
		var placas: Array = []
		for i in miudos.size():
			if (miudos[i][1] as String).to_lower().contains("placa"): placas.append((miudos[i][0] as AABB).get_center())
		for n: Node in mundo.find_children("*Placa*", "Node3D", true, false):
			placas.append((n as Node3D).global_position)
		for tr in tj:
			var ini := -1
			var cam: Array = tr.caminho
			for i in cam.size():
				if cam[i][2] in ["relevo", "path", "footway"]: ini = i; break
			if ini < 0: continue
			var pt := Vector3(cam[ini][0], 0, -cam[ini][1])
			var perto := 9999.0
			for q: Vector3 in placas: perto = minf(perto, Vector2(q.x - pt.x, q.z - pt.z).length())
			R.trilhas.append({"cachoeira": tr.nome, "x": pt.x, "z": pt.z, "placa_mais_perto_m": snappedf(perto, 0.1), "ok": perto < 15.0})
	var f := FileAccess.open("user://fiscal_jogo.json", FileAccess.WRITE); f.store_string(JSON.stringify(R, " ")); f.close()
	print("fiscal: sem textura ", R.sem_textura.size(), " colisao na via ", R.colisao.size(), " visivel na via ", R.visivel.size())
	get_tree().quit()
