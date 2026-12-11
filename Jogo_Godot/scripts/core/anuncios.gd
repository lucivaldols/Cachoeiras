extends Node
## Vídeo com recompensa do AdMob: só aparece quando a pessoa escolhe assistir.
## Fora do Android (PC, testes, editor) nada carrega e o botão não aparece.

signal pronto_mudou

## IDs de teste do Google. Trocar pelos do app no AdMob antes de publicar na loja
## (o ID do app fica em project.godot, admob/general/android/app_id).
const BLOCO_RECOMPENSA := "ca-app-pub-3940256099942544/5224354917"
const MOEDAS := 60
const ESPERA := 180       ## segundos entre um vídeo e outro
const POR_DIA := 8

var _video: RewardedAd
var _carregando := false
var _ligado := false
var _iniciou := false


func _ready() -> void:
	if OS.get_name() != "Android" or not Engine.has_singleton("PoingGodotAdMob"):
		return
	_ligado = true
	_pedir_consentimento()


## Tem vídeo pronto e a pessoa ainda pode ganhar hoje.
func pode() -> bool:
	return _ligado and _video != null and _falta_espera() == 0 and _vistos_hoje() < POR_DIA


## Explica por que o botão não está ativo (vazio quando pode).
func motivo() -> String:
	if not _ligado:
		return ""
	if _vistos_hoje() >= POR_DIA:
		return "Vídeos de hoje acabaram"
	var s := _falta_espera()
	if s > 0:
		return "Novo vídeo em %d:%02d" % [s / 60, s % 60]
	if _video == null:
		return "Carregando vídeo..."
	return ""


func ligado() -> bool:
	return _ligado


## Mostra o vídeo; ao_ganhar só é chamado se a pessoa assistir até o fim.
func mostrar(ao_ganhar: Callable) -> void:
	if not pode():
		return
	var ganhou := OnUserEarnedRewardListener.new()
	ganhou.on_user_earned_reward = func(_item: RewardedItem) -> void:
		var a: Dictionary = _registro()
		a.vistos += 1
		a.ultimo = int(Time.get_unix_time_from_system())
		Jogo.d["anuncio"] = a
		ao_ganhar.call()
	_video.show(ganhou)


func _registro() -> Dictionary:
	var hoje := Time.get_date_string_from_system()
	var a: Dictionary = Jogo.d.get("anuncio", {})
	if a.get("dia", "") != hoje:
		a = {"dia": hoje, "vistos": 0, "ultimo": a.get("ultimo", 0)}
	return a


func _vistos_hoje() -> int:
	return int(_registro().vistos)


func _falta_espera() -> int:
	var passou := int(Time.get_unix_time_from_system()) - int(_registro().ultimo)
	return maxi(0, ESPERA - passou)


func _pedir_consentimento() -> void:
	UserMessagingPlatform.consent_information.update(ConsentRequestParameters.new(), _consentimento_ok, _erro_form)


func _consentimento_ok() -> void:
	if UserMessagingPlatform.consent_information.get_is_consent_form_available():
		UserMessagingPlatform.load_consent_form(_formulario_pronto, _erro_form)
	else:
		_iniciar()


func _formulario_pronto(form: ConsentForm) -> void:
	var info := UserMessagingPlatform.consent_information
	if info.get_consent_status() == info.ConsentStatus.REQUIRED:
		form.show(_erro_form)
	else:
		_iniciar()


func _erro_form(_e: FormError = null) -> void:
	_iniciar()


func _iniciar() -> void:
	if _iniciou:
		return
	_iniciou = true
	var fim := OnInitializationCompleteListener.new()
	fim.on_initialization_complete = func(_s: InitializationStatus) -> void: _carregar()
	MobileAds.initialize(fim)


func _carregar() -> void:
	if _carregando or _video != null:
		return
	_carregando = true
	var cb := RewardedAdLoadCallback.new()
	cb.on_ad_loaded = func(ad: RewardedAd) -> void:
		_carregando = false
		_video = ad
		var tela := FullScreenContentCallback.new()
		tela.on_ad_dismissed_full_screen_content = func() -> void: _descartar()
		tela.on_ad_failed_to_show_full_screen_content = func(_e: AdError) -> void: _descartar()
		_video.full_screen_content_callback = tela
		pronto_mudou.emit()
	cb.on_ad_failed_to_load = func(_e: LoadAdError) -> void:
		_carregando = false
		get_tree().create_timer(60.0).timeout.connect(_carregar)
	RewardedAdLoader.new().load(BLOCO_RECOMPENSA, AdRequest.new(), cb)


func _descartar() -> void:
	if _video:
		_video.destroy()
	_video = null
	pronto_mudou.emit()
	_carregar()
