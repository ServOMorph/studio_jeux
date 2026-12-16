extends Node

signal salon_change
signal match_lance(graine: int)
signal manche_debut(numero: int)
signal manche_fin(gagnant: int)
signal match_fin(vainqueur: int)
signal retour_salon_demande
signal evenement(nom: String, donnees: Dictionary)

const DELAI_ENTRE_MANCHES := 4.0
const DELAI_FIN_MATCH := 6.0

var etat := "menu"
var choix := {}
var prets := {}
var score := ScoreMatch.new()
var graine := 0
var jauge_pleine := false
var _minuteur := 0.0
var _suite := ""

func _ready() -> void:
	Reseau.pair_parti.connect(_sur_pair_parti)

func ouvrir_salon() -> void:
	etat = "salon"
	choix.clear()
	prets.clear()
	score = ScoreMatch.new()
	salon_change.emit()

func fermer() -> void:
	etat = "menu"
	choix.clear()
	prets.clear()
	_suite = ""

func choisir(indice: int) -> void:
	if multiplayer.is_server():
		_traiter_choix(Reseau.mon_id(), indice)
	else:
		_demande_choix.rpc_id(1, indice)

func se_declarer_pret(pret: bool) -> void:
	if multiplayer.is_server():
		_traiter_pret(Reseau.mon_id(), pret)
	else:
		_demande_pret.rpc_id(1, pret)

func signaler_mort() -> void:
	if multiplayer.is_server():
		_traiter_mort(Reseau.mon_id())
	else:
		_demande_mort.rpc_id(1)

func demander_etat_salon() -> void:
	if not multiplayer.is_server():
		_demande_etat.rpc_id(1)

@rpc("any_peer", "call_remote", "reliable")
func _demande_choix(indice: int) -> void:
	if multiplayer.is_server():
		_traiter_choix(multiplayer.get_remote_sender_id(), indice)

@rpc("any_peer", "call_remote", "reliable")
func _demande_pret(pret: bool) -> void:
	if multiplayer.is_server():
		_traiter_pret(multiplayer.get_remote_sender_id(), pret)

@rpc("any_peer", "call_remote", "reliable")
func _demande_mort() -> void:
	if multiplayer.is_server():
		_traiter_mort(multiplayer.get_remote_sender_id())

@rpc("any_peer", "call_remote", "reliable")
func _demande_etat() -> void:
	if multiplayer.is_server():
		_maj_salon.rpc(choix, prets)

func _traiter_choix(joueur: int, indice: int) -> void:
	if etat != "salon" or indice < 0 or indice >= Regles.PERSONNAGES.size():
		return
	if prets.get(joueur, false):
		return
	for autre in choix:
		if autre != joueur and choix[autre] == indice:
			return
	choix[joueur] = indice
	_maj_salon.rpc(choix, prets)

func _traiter_pret(joueur: int, pret: bool) -> void:
	if etat != "salon" or not choix.has(joueur):
		return
	prets[joueur] = pret
	_maj_salon.rpc(choix, prets)
	var joueurs: Array = [1] + Array(multiplayer.get_peers())
	if joueurs.size() != 2:
		return
	for j in joueurs:
		if not prets.get(j, false):
			return
	graine = int(Time.get_unix_time_from_system()) % 100000
	score = ScoreMatch.new()
	for j in joueurs:
		score.inscrire(j)
	_lancer_match.rpc(graine, choix)
	_debut_manche.rpc(1, score.manches)

func _traiter_mort(joueur: int) -> void:
	if etat != "manche":
		return
	var gagnant := score.adversaire(joueur)
	if gagnant == 0:
		return
	score.manche_gagnee(gagnant)
	_fin_manche.rpc(gagnant, score.manches, score.vainqueur())
	_minuteur = DELAI_FIN_MATCH if score.vainqueur() != 0 else DELAI_ENTRE_MANCHES
	_suite = "salon" if score.vainqueur() != 0 else "manche"

func _process(delta: float) -> void:
	if _suite == "" or not multiplayer.is_server():
		return
	_minuteur -= delta
	if _minuteur > 0.0:
		return
	var suite := _suite
	_suite = ""
	if suite == "manche":
		_debut_manche.rpc(score.manche_courante + 1, score.manches)
	else:
		_retour_salon.rpc()

@rpc("authority", "call_local", "reliable")
func _maj_salon(nouveaux_choix: Dictionary, nouveaux_prets: Dictionary) -> void:
	choix = nouveaux_choix
	prets = nouveaux_prets
	salon_change.emit()

@rpc("authority", "call_local", "reliable")
func _lancer_match(nouvelle_graine: int, choix_finaux: Dictionary) -> void:
	graine = nouvelle_graine
	choix = choix_finaux
	etat = "match"
	evenement.emit("match_lance", {"graine": graine, "choix": choix})
	match_lance.emit(graine)

@rpc("authority", "call_local", "reliable")
func _debut_manche(numero: int, manches: Dictionary) -> void:
	score.manches = manches
	etat = "manche"
	evenement.emit("manche_debut", {"numero": numero})
	manche_debut.emit(numero)

@rpc("authority", "call_local", "reliable")
func _fin_manche(gagnant: int, manches: Dictionary, vainqueur: int) -> void:
	score.manches = manches
	etat = "fin_manche"
	evenement.emit("manche_fin", {"gagnant": gagnant, "manches": manches})
	manche_fin.emit(gagnant)
	if vainqueur != 0:
		etat = "fin_match"
		evenement.emit("match_fin", {"vainqueur": vainqueur, "manches": manches})
		match_fin.emit(vainqueur)

@rpc("authority", "call_local", "reliable")
func _retour_salon() -> void:
	ouvrir_salon()
	retour_salon_demande.emit()

func _sur_pair_parti(_id: int) -> void:
	_suite = ""

func nom_personnage(joueur: int) -> String:
	if not choix.has(joueur):
		return "?"
	return String(Regles.PERSONNAGES[int(choix[joueur])]["nom"])

func id_personnage(joueur: int) -> String:
	if not choix.has(joueur):
		return "erika"
	return String(Regles.PERSONNAGES[int(choix[joueur])]["id"])
