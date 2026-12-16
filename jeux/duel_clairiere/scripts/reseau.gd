extends Node

signal connexion_reussie
signal connexion_echouee
signal pair_arrive(id: int)
signal pair_parti(id: int)
signal serveur_perdu

var est_hote := false

func _ready() -> void:
	multiplayer.peer_connected.connect(func(id: int) -> void: pair_arrive.emit(id))
	multiplayer.peer_disconnected.connect(func(id: int) -> void: pair_parti.emit(id))
	multiplayer.connected_to_server.connect(func() -> void: connexion_reussie.emit())
	multiplayer.connection_failed.connect(func() -> void:
		fermer()
		connexion_echouee.emit())
	multiplayer.server_disconnected.connect(func() -> void:
		fermer()
		serveur_perdu.emit())

func heberger(port: int = Regles.PORT) -> int:
	fermer()
	var pair := ENetMultiplayerPeer.new()
	var erreur := pair.create_server(port, 1)
	if erreur != OK:
		return erreur
	multiplayer.multiplayer_peer = pair
	est_hote = true
	return OK

func rejoindre(adresse: String, port: int = Regles.PORT) -> int:
	fermer()
	var pair := ENetMultiplayerPeer.new()
	var erreur := pair.create_client(adresse, port)
	if erreur != OK:
		return erreur
	multiplayer.multiplayer_peer = pair
	est_hote = false
	return OK

func fermer() -> void:
	if multiplayer.multiplayer_peer != null and not (multiplayer.multiplayer_peer is OfflineMultiplayerPeer):
		multiplayer.multiplayer_peer.close()
	multiplayer.multiplayer_peer = OfflineMultiplayerPeer.new()
	est_hote = false

func actif() -> bool:
	return multiplayer.multiplayer_peer != null and not (multiplayer.multiplayer_peer is OfflineMultiplayerPeer)

func mon_id() -> int:
	return multiplayer.get_unique_id()

func adversaire() -> int:
	var pairs := multiplayer.get_peers()
	return pairs[0] if pairs.size() > 0 else 0

func adresses_locales() -> Array:
	var resultat: Array = []
	for adresse in IP.get_local_addresses():
		var texte := String(adresse)
		if texte.count(".") == 3 and not texte.begins_with("127.") and not texte.begins_with("169.254."):
			resultat.append(texte)
	return resultat
