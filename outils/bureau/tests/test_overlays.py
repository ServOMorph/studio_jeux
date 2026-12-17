import os
import sys
import threading
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import annonce
import overlays


class Horloge:
    def __init__(self):
        self.valeur = 0.0

    def __call__(self):
        return self.valeur

    def avancer(self, secondes):
        self.valeur += secondes


@pytest.fixture
def bureau(tmp_path, monkeypatch):
    dossier = tmp_path / "donnees"
    monkeypatch.setattr(overlays, "DOSSIER", dossier)
    monkeypatch.setattr(overlays, "FILE", dossier / "overlays_file.json")
    monkeypatch.setattr(overlays, "JOURNAL", dossier / "overlays_journal.json")
    monkeypatch.setattr(overlays, "COURANT", dossier / "overlays_courant.json")
    monkeypatch.setattr(overlays, "VERROU", dossier / ".lock")
    monkeypatch.setattr(overlays, "VERROU_SERVEUR", dossier / "overlays_serveur.lock")
    return dossier


def test_ordre_arrivee(bureau):
    overlays.ajouter("premier", 4)
    overlays.ajouter("second", 4)
    assert [d["texte"] for d in overlays.etat()["attente"]] == ["premier", "second"]
    assert [d["position"] for d in overlays.etat()["attente"]] == [1, 2]


def test_urgent_dabord(bureau):
    overlays.ajouter("normale", 4)
    overlays.ajouter("urgente", 4, priorite="urgent")
    assert [d["texte"] for d in overlays.etat()["attente"]] == ["urgente", "normale"]
    assert overlays.suivante()["texte"] == "urgente"
    assert overlays.suivante()["texte"] == "normale"
    assert overlays.suivante() is None


def test_bornes_texte_et_duree(bureau):
    overlays.ajouter("x" * 500, 99)
    entree = overlays.etat()["attente"][0]
    assert len(entree["texte"]) == overlays.TEXTE_MAX and entree["duree"] == overlays.DUREE_MAX
    overlays.ajouter("court", 1)
    assert overlays.etat()["attente"][1]["duree"] == overlays.DUREE_MIN
    with pytest.raises(ValueError):
        overlays.ajouter("   ", 5)


def test_ecritures_concurrentes_sans_perte(bureau):
    resultats = []
    barriere = threading.Barrier(2)

    def ecrire(indice):
        barriere.wait()
        resultats.append(overlays.ajouter(f"message {indice}", 5, False, f"session {indice}"))

    fils = [threading.Thread(target=ecrire, args=(i,)) for i in range(2)]
    for fil in fils:
        fil.start()
    for fil in fils:
        fil.join()
    attente = overlays.etat()["attente"]
    assert len(attente) == 2
    assert {d["id"] for d in attente} == {identifiant for identifiant, _ in resultats}
    assert sorted(d["texte"] for d in attente) == ["message 0", "message 1"]


def test_vider(bureau):
    overlays.ajouter("un", 4)
    overlays.ajouter("deux", 4)
    assert overlays.vider() == 2
    assert overlays.etat()["attente"] == []
    assert overlays.vider() == 0


def test_verrou_serveur_mort_repris(bureau):
    bureau.mkdir(parents=True, exist_ok=True)
    overlays.VERROU_SERVEUR.write_text("999999999", encoding="utf-8")
    assert not overlays.pid_vivant(999999999)
    assert overlays.prendre_verrou_serveur()
    assert overlays.VERROU_SERVEUR.read_text(encoding="utf-8") == str(os.getpid())
    overlays.liberer_verrou_serveur()
    assert not overlays.VERROU_SERVEUR.exists()


def test_servir_ordre_ecart_et_journal(bureau, monkeypatch):
    overlays.ajouter("premiere", 4, False, "session A")
    overlays.ajouter("urgente", 6, True, "session B", "urgent")
    horloge = Horloge()
    affichages = []
    attentes = []
    actif = {"nombre": 0}

    def faux_afficher(texte, duree, muet):
        assert actif["nombre"] == 0
        actif["nombre"] += 1
        assert overlays.etat()["en_cours"]["texte"] == texte
        affichages.append((texte, horloge()))
        horloge.avancer(duree)
        actif["nombre"] -= 1

    def faux_attendre(secondes):
        attentes.append(secondes)
        horloge.avancer(secondes)

    monkeypatch.setattr(overlays, "horloge", horloge)
    monkeypatch.setattr(overlays, "afficher", faux_afficher)
    monkeypatch.setattr(overlays, "attendre", faux_attendre)
    overlays.servir(inactivite=0)

    assert [texte for texte, _ in affichages] == ["urgente", "premiere"]
    assert affichages[1][1] - affichages[0][1] >= 6 + overlays.ECART
    assert attentes == [overlays.ECART, overlays.ECART]
    assert overlays.etat()["attente"] == []
    assert overlays.etat()["en_cours"] is None
    journal = overlays.etat()["journal"]
    assert [entree["texte"] for entree in journal] == ["urgente", "premiere"]
    assert not overlays.VERROU_SERVEUR.exists()


def test_annonce_expose_le_style_et_afficher():
    assert callable(annonce.afficher)
    assert annonce.STYLE["fond"] == "#011a37"
    assert annonce.STYLE["texte"] == "#fadba4"
    assert annonce.STYLE["accent"] == "#f8b521"
    assert annonce.STYLE["police"] == "Georgia"


def test_valider_valide_avant_delai(bureau, monkeypatch, capsys):
    overlays.ajouter("copie", 4, False, "session", "normale", valider=True, attente=30)
    horloge = Horloge()
    appels = []

    def faux_afficher(texte, duree, muet, valider=False, attente=0):
        appels.append((texte, valider, attente))
        return True

    monkeypatch.setattr(overlays, "horloge", horloge)
    monkeypatch.setattr(overlays, "afficher", faux_afficher)
    monkeypatch.setattr(overlays, "attendre", lambda secondes: horloge.avancer(secondes))
    overlays.servir(inactivite=0)

    assert appels == [("copie", True, 30)]
    journal = overlays.etat()["journal"]
    assert journal[-1]["valider"] is True
    assert journal[-1]["valide"] is True
    assert journal[-1]["valide_a"] is not None
    assert overlays.etat()["attente"] == []
    overlays._afficher_etat()
    assert "valide: true" in capsys.readouterr().out


def test_valider_delai_depasse_ne_bloque_pas(bureau, monkeypatch, capsys):
    overlays.ajouter("expire", 4, False, "session", "normale", valider=True, attente=10)
    overlays.ajouter("suivante", 4, False, "session")
    horloge = Horloge()

    def faux_afficher(texte, duree, muet, **_):
        return False

    monkeypatch.setattr(overlays, "horloge", horloge)
    monkeypatch.setattr(overlays, "afficher", faux_afficher)
    monkeypatch.setattr(overlays, "attendre", lambda secondes: horloge.avancer(secondes))
    overlays.servir(inactivite=0)

    journal = overlays.etat()["journal"]
    assert [entree["texte"] for entree in journal] == ["expire", "suivante"]
    assert journal[0]["valider"] is True
    assert journal[0]["valide"] is False
    assert journal[0]["valide_a"] is None
    assert journal[1]["valider"] is False
    assert overlays.etat()["attente"] == []
    assert overlays.etat()["en_cours"] is None
    overlays._afficher_etat()
    assert "valide: false" in capsys.readouterr().out


def test_bornes_attente(bureau):
    assert overlays.normaliser_attente(1) == overlays.ATTENTE_MIN
    assert overlays.normaliser_attente(99999) == overlays.ATTENTE_MAX
    assert overlays.normaliser_attente("abc") == overlays.ATTENTE_DEFAUT
    _, options = overlays._options(["texte", "--valider"])
    assert options["attente"] == overlays.ATTENTE_DEFAUT
    with pytest.raises(ValueError):
        overlays._options(["texte", "--auto", "--attendre"])
    overlays.ajouter("court", 4, valider=True, attente=1)
    overlays.ajouter("long", 4, valider=True, attente=99999)
    attente = overlays.etat()["attente"]
    assert attente[0]["attente"] == 10
    assert attente[1]["attente"] == overlays.ATTENTE_MAX


def test_attendre_codes_sortie(bureau, monkeypatch):
    horloge = Horloge()
    monkeypatch.setattr(overlays, "horloge", horloge)
    monkeypatch.setattr(overlays, "demarrer_serveur", lambda: False)

    def faux_attendre(secondes):
        horloge.avancer(secondes)
        entree = overlays.suivante()
        if entree:
            valide = entree["texte"] != "refus"
            overlays.journaliser({**entree, "debut": horloge(), "fin": horloge(),
                                  "valider": True, "valide": valide,
                                  "valide_a": horloge() if valide else None})

    monkeypatch.setattr(overlays, "attendre", faux_attendre)
    assert overlays.main(["demander", "accepte", "--valider", "--attendre"]) == 0
    assert overlays.main(["demander", "refus", "--valider", "--attendre"]) == 1

    monkeypatch.setattr(overlays, "attendre", lambda secondes: horloge.avancer(secondes))
    assert overlays.main(["demander", "seul", "--valider", "--attente", "60", "--attendre"]) == 1


def test_presse_papiers(bureau, monkeypatch):
    monkeypatch.setattr(overlays, "demarrer_serveur", lambda: False)
    assert overlays.main(["presse_papiers", "bonjour", "--origine", "session 7"]) == 0
    entree = overlays.etat()["attente"][0]
    assert entree["texte"] == "Presse-papiers : bonjour"
    assert entree["valider"] is True
    assert entree["attente"] == overlays.ATTENTE_DEFAUT
    assert entree["origine"] == "session 7"
    assert overlays.main(["presse_papiers", "   "]) == 2
