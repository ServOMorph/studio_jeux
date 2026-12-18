import json
import time

import pytest

from vram import Reservations, ReservationEnCours, brancher_vram


class Verrou:
    """Faux vram_lock : rend les codes prevus pour acquire, note tous les appels."""

    def __init__(self, codes, detenteur=None):
        self.codes, self.detenteur, self.appels = list(codes), detenteur, []

    def __call__(self, arguments):
        self.appels.append(arguments)
        if arguments[0] == "acquire":
            code = self.codes.pop(0) if self.codes else 0
            if code == 0:
                return 0, "JETON jusqu'a 2026-12-17T20:00:00", "jeton=abc123\n"
            return code, {8: "SESSION_INCONNUE", 2: "ATTENDRE rang=1"}.get(code, ""), ""
        if arguments[0] == "status":
            return 0, json.dumps({"detenteur": self.detenteur,
                                  "attente": [{"session": "studio_jeux", "rang": 1}]}), ""
        return 0, "", ""

    def commandes(self):
        return [a[0] for a in self.appels]


def attendre(condition, delai=3.0):
    fin = time.time() + delai
    while time.time() < fin:
        if condition():
            return True
        time.sleep(0.01)
    return False


def creer(verrou, vivant=None, lancer=None):
    vivant = vivant if vivant is not None else {"oui": False}
    return Reservations(lancer or (lambda projet: "tache1"), lambda tache: vivant["oui"], appel=verrou,
                        intervalle=0.01)


def test_jeton_libre_lance_puis_libere():
    verrou = Verrou([0])
    r = creer(verrou)
    r.reserver("jeu", {"gb": 4, "minutes": 30})
    assert attendre(lambda: r.lire("jeu")["etat"] == "terminee")
    assert r.lire("jeu")["tache"] == "tache1"
    assert verrou.appels[0][:2] == ["acquire", "studio_jeux"]
    assert ["release", "studio_jeux", "--jeton", "abc123"] in verrou.appels
    assert "jeton" not in r.lire("jeu")


def test_attente_decrite_puis_lancement():
    detenteur = {"session": "creation_llm", "long": False, "jusqua": "2099-01-01T00:00:00"}
    verrou = Verrou([2, 2, 0], detenteur)
    vivant = {"oui": True}
    r = creer(verrou, vivant)
    r.reserver("jeu", {})
    assert attendre(lambda: r.lire("jeu")["etat"] == "lance")
    assert "status" in verrou.commandes()
    vivant["oui"] = False
    assert attendre(lambda: r.lire("jeu")["etat"] == "terminee")
    assert verrou.commandes()[-1] == "release"


def test_etat_d_attente_expose_rang_detenteur_et_reste():
    detenteur = {"session": "creation_llm", "long": True, "jusqua": "2099-01-01T00:00:00"}
    verrou = Verrou([2] * 1000, detenteur)
    r = creer(verrou)
    r.reserver("jeu", {})
    assert attendre(lambda: r.lire("jeu")["detenteur"] == "creation_llm")
    etat = r.lire("jeu")
    assert etat["etat"] == "attente" and etat["rang"] == 1 and etat["detenteur_long"] is True
    assert etat["reste_s"] > 0 and etat["attendu_s"] >= 0
    assert r.annuler("jeu") is True
    assert r.lire("jeu")["etat"] == "annulee"
    assert attendre(lambda: "cancel" in verrou.commandes())


def test_session_non_declaree_refusee_sans_lancement():
    lances = []
    verrou = Verrou([8])
    r = creer(verrou, lancer=lambda projet: lances.append(projet) or "t")
    r.reserver("jeu", {})
    assert attendre(lambda: r.lire("jeu")["etat"] == "refusee")
    assert "déclaré" in r.lire("jeu")["message"] and lances == []


def test_echec_du_lancement_libere_le_jeton():
    def lancer(projet):
        raise OSError("introuvable")

    verrou = Verrou([0])
    r = creer(verrou, lancer=lancer)
    r.reserver("jeu", {})
    assert attendre(lambda: r.lire("jeu")["etat"] == "refusee")
    assert "release" in verrou.commandes()


def test_une_seule_reservation_a_la_fois():
    verrou = Verrou([2] * 1000)
    r = creer(verrou)
    r.reserver("jeu", {})
    with pytest.raises(ReservationEnCours):
        r.reserver("autre", {})
    assert r.reserver("jeu", {})["etat"] == "attente"
    r.annuler("jeu")


def test_annuler_sans_attente():
    assert creer(Verrou([])).annuler("jeu") is False


class Taches:
    def __init__(self):
        self.lancees = []

    def demarrer(self, projet, action, commande, dossier):
        self.lancees.append((projet, action, commande, dossier))
        return "t1"

    def etat(self, tache):
        return {"etat": "terminee"}


def client(verrou):
    from flask import Flask
    app = Flask(__name__)
    projets = {"jeu": {"nom": "Jeu", "lancer": ["python", "x.py"], "dossier": ".", "vram": {"gb": 4, "minutes": 30}},
               "sans": {"nom": "Sans", "lancer": ["python", "y.py"], "dossier": "."},
               "muet": {"nom": "Muet", "lancer": [], "dossier": "."}}
    taches = Taches()
    reservations = Reservations(lambda p: taches.demarrer(p, "lancer", projets[p]["lancer"], projets[p]["dossier"]),
                                lambda t: False, appel=verrou, intervalle=0.01)
    brancher_vram(app, projets, taches, reservations)
    return app.test_client(), taches


def test_routes_reserver_lire_annuler():
    c, taches = client(Verrou([0]))
    assert c.get("/api/vram/jeu").get_json()["etat"] == "aucune"
    assert c.post("/api/vram/jeu/reserver").status_code == 202
    assert attendre(lambda: c.get("/api/vram/jeu").get_json()["etat"] == "terminee")
    assert taches.lancees == [("jeu", "lancer", ["python", "x.py"], ".")]
    assert c.post("/api/vram/jeu/annuler").status_code == 409


def test_routes_refusent_un_jeu_sans_reservation():
    c, _ = client(Verrou([0]))
    assert c.post("/api/vram/muet/reserver").status_code == 404
    assert c.get("/api/vram/inconnu").status_code == 404


def test_jeu_sans_reglage_reserve_un_go_par_defaut():
    verrou = Verrou([0])
    c, taches = client(verrou)
    assert c.post("/api/vram/sans/reserver").status_code == 202
    assert attendre(lambda: c.get("/api/vram/sans").get_json()["etat"] == "terminee")
    assert verrou.appels[0][2:4] == ["--gb", "1.0"] and taches.lancees[0][0] == "sans"


def test_etapes_dans_l_ordre_et_progression():
    ordre = []
    verrou = Verrou([0])
    r = Reservations(lambda p: ordre.append("lancer") or "t", lambda t: False, appel=verrou, intervalle=0.01,
                     optimiser=lambda: ordre.append("ram") or {"liberes": 300, "apres": 9000, "avant": 8700},
                     verifier=lambda p: ordre.append("verifier") or [])
    r.reserver("jeu", {})
    assert attendre(lambda: r.lire("jeu")["etat"] == "terminee")
    assert ordre == ["ram", "verifier", "lancer"]
    assert verrou.commandes()[0] == "acquire" and r.lire("jeu")["progression"] == 100
    assert len(r.lire("jeu")["etapes"]) == 5


def test_carte_occupee_sans_detenteur_est_l_etape_deux():
    verrou = Verrou([4] * 1000)
    r = creer(verrou)
    r.reserver("jeu", {})
    assert attendre(lambda: r.lire("jeu")["etape"] == 1)
    assert r.lire("jeu")["progression"] == 20
    r.annuler("jeu")


def test_verification_en_echec_refuse_et_libere():
    lances = []
    verrou = Verrou([0])
    r = Reservations(lambda p: lances.append(p) or "t", lambda t: False, appel=verrou, intervalle=0.01,
                     verifier=lambda p: ["mémoire vive insuffisante"])
    r.reserver("jeu", {})
    assert attendre(lambda: r.lire("jeu")["etat"] == "refusee")
    assert "mémoire vive insuffisante" in r.lire("jeu")["message"]
    assert lances == [] and "release" in verrou.commandes()


def test_verifier_signale_dossier_script_et_memoire(tmp_path):
    from preparation import verifier
    large = lambda: {"total": 32000, "libre": 16000}
    (tmp_path / "run.py").write_text("", encoding="utf-8")
    bon = {"lancer": ["python", "run.py"], "dossier": str(tmp_path)}
    assert verifier(bon, large) == []
    assert "script" in verifier({**bon, "lancer": ["python", "absent.py"]}, large)[0]
    assert "dossier" in verifier({**bon, "dossier": str(tmp_path / "nulle_part")}, large)[0]
    assert "mémoire" in verifier(bon, lambda: {"total": 32000, "libre": 500})[0]
    assert verifier({"lancer": [], "dossier": str(tmp_path)}, large) != []
