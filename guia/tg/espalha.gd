extends Node3D
# sorteia lugares livres para mais bichos e mais lixo e grava data/espalhados.json (sorteio fixo)
var M: Mundo; var cam := []; var R := RandomNumberGenerator.new(); var troncos := {}; var usados := []
func dist(q: Vector2) -> float:
	var b := INF
	for i in cam.size() - 1: b = minf(b, q.distance_to(Geometry2D.get_closest_point_to_segment(q, cam[i], cam[i + 1])))
	return b
func tronco(q: Vector2, r: float) -> bool:
	var c := Vector2i((q / 8).floor())
	for x in range(-1, 2):
		for z in range(-1, 2):
			for t in troncos.get(c + Vector2i(x, z), []): if t.distance_to(q) < r: return true
	return false
func livre(q: Vector2, folga: float, entre: float, agua := false) -> bool:
	var h := M.altura(q.x, q.y); var n := M.nivel_agua(q.x, q.y)
	if agua: if n < -900 or h > n - 1.25: return false
	elif n > h - 0.1 or M.tem_calcamento(q.x, q.y): return false
	for k in 8:
		var a := k * TAU / 8
		if not agua and absf(M.altura(q.x + cos(a) * 2, q.y + sin(a) * 2) - h) > 1.1: return false
	if not agua and tronco(q, folga): return false
	for u in usados: if u.distance_to(q) < entre: return false
	if agua: return true
	var f := SphereShape3D.new(); f.radius = 0.6; var p := PhysicsShapeQueryParameters3D.new(); p.shape = f; p.transform.origin = Vector3(q.x, h + 1.9, q.y); p.collision_mask = 1
	if get_world_3d().direct_space_state.intersect_shape(p, 2): return false
	# dentro de casa: um raio de cima nao pode bater em telhado
	var r := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(q.x, h + 30, q.y), Vector3(q.x, h + 0.5, q.y), 1)); return r.is_empty()
func sorteia(trecho: Array, perto: float, longe: float, folga: float, entre: float, agua := false):
	for t in 6000:
		var i: int = R.randi_range(trecho[0], trecho[1]); var a := R.randf() * TAU; var q: Vector2 = cam[i].lerp(cam[i + 1], R.randf()) + Vector2(cos(a), sin(a)) * R.randf_range(perto, longe)
		if agua: q = Vector2(R.randf_range(-360, -315), R.randf_range(-410, -335))
		var d := dist(q)
		if not agua and (d < perto or d > longe): continue
		if absf(q.x) < 440 and absf(q.y) < 440 and livre(q, folga, entre, agua): return q
	return null
func _ready():
	R.seed = 2026; M = Mundo.new(); add_child(M)
	for p in Jogo.mapa.caminho: cam.append(Vector2(p[0], p[1]))
	for k in Jogo.mapa.plantas:
		if "Flor" in k or "Samambaia" in k: continue
		for t in Jogo.mapa.plantas[k]: var q := Vector2(t[0], t[2]); var c := Vector2i((q / 8).floor()); troncos.get_or_add(c, []).append(q)
	await get_tree().physics_frame; await get_tree().physics_frame
	var base: Dictionary = Jogo.ler_json("res://data/animais.json")
	for id in base: for l in base[id].lugares: usados.append(Vector2(l[0], l[1]))
	var evita := []
	for n in Jogo.npcs.values(): evita.append(Vector2(n.x, n.z))
	for c in Jogo.chefes.values(): for k in 8: usados.append(Vector2(c.x, c.z) + Vector2.from_angle(k * TAU / 8) * 9)
	var mata0 := 0
	while cam[mata0].x > -175: mata0 += 1
	var mata := [mata0, cam.size() - 2]; var vila := [0, mata0 - 1]; var A := {}; var falta := []
	var poe := func(id, quantos, trecho, perto, longe, entre, agua := false):
		for i in quantos:
			var q = sorteia(trecho, perto, longe, 2.6 if base[id].has("perigo") else 1.6, entre, agua)
			if q == null: falta.append(id); continue
			if base[id].has("perigo"):
				var ruim := false
				for e in evita: if e.distance_to(q) < 25: ruim = true
				if ruim: falta.append(id); continue
			usados.append(q); A.get_or_add(id, []).append([snappedf(q.x, 0.1), snappedf(q.y, 0.1)])
	for x in [["Javali", 4, 18, 70], ["Cobra", 7, 9, 60], ["Escorpiao", 6, 9, 55], ["Carrapato", 6, 8, 50]]: poe.call(x[0], x[1], mata, x[2], x[3], 15.0)
	for x in [["Veado_Catingueiro", 6], ["Raposa_do_Campo", 5], ["Tatu", 6], ["Lagarto", 6], ["Bem_te_vi", 5], ["Sabia", 5], ["Borboleta", 7], ["Abelha", 5], ["Joaninha", 5]]: poe.call(x[0], x[1], mata, 5.0, 65.0, 11.0)
	poe.call("Peixe_Nativo", 4, mata, 0, 0, 2.2, true)
	for x in [["Cabra", 5], ["Bem_te_vi", 3], ["Sabia", 3], ["Borboleta", 4], ["Lagarto", 3], ["Tatu", 2]]: poe.call(x[0], x[1], vila, 6.0, 50.0, 18.0)
	var lixo := []; usados = usados.filter(func(u): return true); var velhos := []
	for l in Jogo.ler_json("res://data/mapa.json").lixo: velhos.append(Vector2(l.x, l.z))
	usados = velhos
	for e in evita: usados.append(e)
	for g in [[mata, 40, 2.5, 48.0, 9.0], [vila, 15, 3.0, 35.0, 16.0]]:
		for i in g[1]:
			var q = sorteia(g[0], g[2], g[3], 1.0, g[4])
			if q == null: falta.append("lixo"); continue
			usados.append(q); var k := lixo.size(); lixo.append({"id": "mais%d" % k, "m": "lixo/" + ["Garrafa", "Lata", "Saco"][k % 3], "x": snappedf(q.x, 0.01), "z": snappedf(q.y, 0.01), "y": snappedf(M.altura(q.x, q.y), 0.01), "g": k * 50 % 360})
	var t := 0
	for id in A: t += A[id].size(); print(id, " ", A[id].size())
	print("bichos novos ", t, " lixo novo ", lixo.size(), " sem lugar ", falta)
	FileAccess.open("res://data/espalhados.json", FileAccess.WRITE).store_string(JSON.stringify({"lixo": lixo, "animais": A}, " "))
	get_tree().quit()
