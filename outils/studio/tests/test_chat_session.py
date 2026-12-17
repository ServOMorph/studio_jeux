from serveur import creer_app


def client(tmp_path):
    registre = tmp_path / "projets.json"
    registre.write_text('{"projets": []}', encoding="utf-8")
    app = creer_app(registre=registre, donnees=tmp_path / "donnees", commande_chat=["commande_absente"])
    return app.test_client()


def test_message_confie_a_la_session(tmp_path):
    c = client(tmp_path)
    assert c.get("/api/chat/attente", base_url="http://127.0.0.1:4100").json == []
    message = {"message": "Bonjour", "session": True}
    identifiant = c.post("/api/chat", json=message, base_url="http://127.0.0.1:4100").json["id"]
    attente = c.get("/api/chat/attente", base_url="http://127.0.0.1:4100").json
    assert [(m["id"], m["texte"]) for m in attente] == [(identifiant, "Bonjour")]
    url = f"/api/chat/{identifiant}/reponse"
    assert c.post(url, json={"texte": "Salut"}, base_url="http://127.0.0.1:4100").status_code == 200
    reponse = c.get("/api/chat", base_url="http://127.0.0.1:4100").json[-1]
    assert (reponse["texte"], reponse["etat"], reponse["via"]) == ("Salut", "terminee", "session")
    assert c.post(url, json={"texte": "Encore"}, base_url="http://127.0.0.1:4100").status_code == 404
