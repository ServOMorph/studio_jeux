import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from quotas import RYTHMES, ecrire_rythme, lire_quotas
from serveur import creer_app

SOURCE_INJOIGNABLE = "http://exemple.invalid/api/quotas"


@pytest.fixture
def source():
    etat = {"corps": {}, "methodes": []}

    class Gestion(BaseHTTPRequestHandler):
        def do_GET(self):
            etat["methodes"].append(("GET", self.path))
            corps = json.dumps(etat["corps"]).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(corps)))
            self.end_headers()
            self.wfile.write(corps)

        def do_POST(self):
            etat["methodes"].append(("POST", self.path))
            self.send_response(405)
            self.end_headers()

        def log_message(self, *arguments):
            pass

    serveur = ThreadingHTTPServer(("127.0.0.1", 0), Gestion)
    fil = threading.Thread(target=serveur.serve_forever, daemon=True)
    fil.start()
    yield f"http://127.0.0.1:{serveur.server_address[1]}/api/quotas", etat
    serveur.shutdown()
    serveur.server_close()
    fil.join(timeout=5)


def creer_client(tmp_path, url=SOURCE_INJOIGNABLE, chemin=None):
    registre = tmp_path / "projets.json"
    registre.write_text('{"projets": []}', encoding="utf-8")
    client = creer_app(registre=registre, donnees=tmp_path / "donnees", commande_chat=["commande_absente"],
                       racine=tmp_path, quotas_url=url,
                       quotas_chemin=chemin if chemin is not None else tmp_path / "absent.json").test_client()
    client.environ_base["HTTP_HOST"] = "127.0.0.1:4100"
    return client


def test_source_simulee_et_echec(tmp_path, source):
    url, etat = source
    etat["corps"] = {
        "releve": "2026-12-17T15:00:00+00:00",
        "ageSecondes": 120,
        "services": [
            {"nom": "claude", "niveau": "OK", "mesures": {
                "5h": {"pourcent": 37, "remise_a_zero": "lun. 18:00"},
                "semaine": {"pourcent": 12, "remise_a_zero": "dim. 3 janv."}}},
            {"nom": "codex", "niveau": "ECHEC", "erreur": "jeton absent"},
            {"nom": "opencode", "niveau": "RESERVE", "mesures": {
                "fable": {"pourcent": -5, "remise_a_zero": "à la demande"}}},
        ],
    }
    reponse = creer_client(tmp_path, url).get("/api/quotas")
    assert reponse.status_code == 200
    donnees = reponse.get_json()
    assert donnees["releve"] == "2026-12-17T15:00:00+00:00"
    assert donnees["ageSecondes"] == 120 and donnees["perime"] is False
    assert [s["nom"] for s in donnees["services"]] == ["claude", "opencode", "codex", "agy"]
    par_nom = {s["nom"]: s for s in donnees["services"]}
    assert par_nom["claude"]["niveau"] == "OK"
    assert par_nom["claude"]["mesures"]["5h"] == {"pourcent": 37, "remise_a_zero": "lun. 18:00"}
    assert par_nom["claude"]["mesures"]["semaine"]["pourcent"] == 12
    assert par_nom["claude"]["mesures"]["fable"] == {"pourcent": None, "remise_a_zero": None}
    assert par_nom["codex"] == {"nom": "codex", "niveau": "ECHEC", "erreur": "jeton absent", "mesures": {}}
    assert par_nom["opencode"]["mesures"]["fable"] == {"pourcent": -5, "remise_a_zero": "à la demande"}
    assert par_nom["agy"]["niveau"] == "inconnu"
    assert etat["methodes"] == [("GET", "/api/quotas")]


def test_releve_perime(tmp_path, source):
    url, etat = source
    etat["corps"] = {"ageSecondes": 1201, "services": []}
    donnees = lire_quotas(url, tmp_path / "absent.json")
    assert donnees["perime"] is True
    etat["corps"] = {"ageSecondes": 1200, "services": []}
    assert lire_quotas(url, tmp_path / "absent.json")["perime"] is False
    etat["corps"] = {"ageSecondes": "illisible", "services": []}
    donnees = lire_quotas(url, tmp_path / "absent.json", maintenant=1_800_000_000)
    assert donnees["ageSecondes"] is None and donnees["perime"] is False


def test_repli_sur_fichier_puis_absent_ou_illisible(tmp_path):
    chemin = tmp_path / "quotas_etat.json"
    chemin.write_text(json.dumps({"services": {"claude": {
        "niveau": "OK", "mesures": {"5h": {"pourcent": 50, "remise_a_zero": "midi"}}}}}), encoding="utf-8")
    donnees = lire_quotas(SOURCE_INJOIGNABLE, chemin)
    par_nom = {s["nom"]: s for s in donnees["services"]}
    assert par_nom["claude"]["niveau"] == "OK"
    assert par_nom["claude"]["mesures"]["5h"] == {"pourcent": 50, "remise_a_zero": "midi"}
    assert par_nom["codex"]["niveau"] == "inconnu"
    assert donnees["releve"] is None and donnees["ageSecondes"] is not None and donnees["perime"] is False
    chemin.write_text("{abime", encoding="utf-8")
    donnees = lire_quotas(SOURCE_INJOIGNABLE, chemin)
    assert all(s["niveau"] == "inconnu" for s in donnees["services"])
    assert donnees["ageSecondes"] is None and donnees["perime"] is False
    chemin.unlink()
    donnees = lire_quotas(SOURCE_INJOIGNABLE, chemin)
    assert all(s["niveau"] == "inconnu" for s in donnees["services"])


def test_rythme_par_defaut_et_valeurs(tmp_path):
    client = creer_client(tmp_path)
    assert client.get("/api/rythme").get_json() == {"consigne": "normal"}
    for valeur in RYTHMES:
        reponse = client.post("/api/rythme", json={"consigne": valeur})
        assert reponse.status_code == 200 and reponse.get_json()["consigne"] == valeur
        assert client.get("/api/rythme").get_json() == {"consigne": valeur}
        assert json.loads((tmp_path / "donnees" / "rythme.json").read_text(encoding="utf-8")) == {"consigne": valeur}
    (tmp_path / "donnees" / "rythme.json").write_text("{abime", encoding="utf-8")
    assert client.get("/api/rythme").get_json() == {"consigne": "normal"}


def test_rythme_valeur_refusee_et_origin(tmp_path):
    client = creer_client(tmp_path)
    assert client.post("/api/rythme", json={"consigne": "boost"}).status_code == 200
    for corps in ({"consigne": "turbo"}, {"consigne": ""}, {"consigne": None}, {}, {"autre": "stop"},
                  {"consigne": ["stop"]}, "turbo", [1]):
        assert client.post("/api/rythme", json=corps).status_code == 400
    assert client.get("/api/rythme").get_json() == {"consigne": "boost"}
    externe = {"Origin": "http://exemple.invalid"}
    assert client.post("/api/rythme", json={"consigne": "stop"}, headers=externe).status_code == 403
    assert client.get("/api/quotas", headers=externe).status_code == 403
    assert client.post("/api/rythme", json={"consigne": "stop"}, headers={"Host": "exemple.invalid"}).status_code == 403
    assert client.post("/api/quotas").status_code == 405
    with pytest.raises(ValueError):
        ecrire_rythme(tmp_path / "donnees", "turbo")


def _etat_pilote(tmp_path, niveau, releve="2026-12-18T01:00:00+01:00"):
    import json as _json
    chemin = tmp_path / "etat_rythme.json"
    chemin.write_text(_json.dumps({"releve": releve, "valide_s": 1200, "niveaux": {"claude": niveau}}), encoding="utf-8")
    return chemin


def test_pilote_niveaux_et_releve_perime(tmp_path):
    import quotas
    from datetime import datetime
    instant = datetime.fromisoformat("2026-12-18T01:05:00+01:00").timestamp()
    for niveau, consigne in quotas.NIVEAUX.items():
        assert quotas.lire_pilote(_etat_pilote(tmp_path, niveau), instant)["consigne"] == consigne
    vieux = quotas.lire_pilote(_etat_pilote(tmp_path, "ACCELERER"), instant + 3600)
    assert vieux == {"niveau": "RESERVE", "consigne": "stop", "releve": "2026-12-18T01:00:00+01:00", "perime": True}
    assert quotas.lire_pilote(tmp_path / "absent.json", instant)["niveau"] == "RESERVE"
    assert quotas.lire_pilote(_etat_pilote(tmp_path, "INCONNU"), instant)["consigne"] == "stop"


def test_pilote_donne_le_general_et_plafonne_les_agents(tmp_path, monkeypatch):
    import quotas
    import vitesses
    donnees = tmp_path / "donnees"
    donnees.mkdir()
    vitesses.regler_general(donnees, "boost")
    alias = next(iter(vitesses.reglables(donnees)))
    vitesses.regler_agent(donnees, alias, "boost")
    monkeypatch.setattr(quotas, "lire_pilote", lambda *a, **k: {"niveau": "RALENTIR", "consigne": "ralenti", "releve": None, "perime": False})
    monkeypatch.setattr(vitesses, "lire_pilote", quotas.lire_pilote)
    assert quotas.lire_rythme(donnees) == "ralenti"
    assert vitesses.lire_vitesse(donnees, alias) == "ralenti"
    vitesses.regler_agent(donnees, alias, "stop")
    assert vitesses.lire_vitesse(donnees, alias) == "stop"
    assert vitesses.vue(donnees)["pilote"]["niveau"] == "RALENTIR"
    with pytest.raises(PermissionError):
        vitesses.regler_general(donnees, "boost")
