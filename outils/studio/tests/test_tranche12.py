import json
import subprocess
from pathlib import Path

import pytest

import orchestrateur as orc
from serveur import creer_app

ROADMAP = """# Roadmap
## Boîte d'entrée
- 2026-12-17 · moi · demande
## En cours
- **Appli** (mission). Critère : six.
## À faire (par priorité)
1. **Duel.** Corriger.
## En attente de moi
Décisions :
- Valider A.

- Valider B.

Essais / validations :
- Sept contrôles.

Demandes d'autres sessions (jamais un accord) :
- (aucune)

## Terminé
- autre chose
"""


@pytest.fixture
def studio(tmp_path):
    for dossier in ("CODEUR", "TESTEUR", "_contexte"):
        (tmp_path / dossier).mkdir()
    ecrire = lambda chemin, texte: (tmp_path / chemin).write_text(texte, encoding="utf-8")
    ecrire("roadmap_dynamique.md", ROADMAP)
    ecrire("tests_manuels.md", "## Duel\n- essai\n## Son\n- essai\n")
    ecrire("_contexte/journal_session.md", "".join(f"2026-12-17 10:{i:02d} | fichier | codeur {i}\n" for i in range(40))
           + "2026-12-17 11:00 | décision | autre\nligne libre\n")
    for n in (1, 2, 12):
        ecrire(f"CODEUR/brief_tranche{n}.md", f"# Tranche {n} : titre\n\nPremiere ligne.\n## Suite\n- puce\n")
    ecrire("TESTEUR/bilan_tranche1_2.md", "# Bilan\n## Défauts\n1. Image écrasée.\n2. Texte.\n")
    ecrire("projets.json", '{"projets": []}')
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty",
                    "-m", "feat: tranche 12 — onglet"], cwd=tmp_path, check=True)
    app = creer_app(registre=tmp_path / "projets.json", donnees=tmp_path / "donnees",
                    commande_chat=["commande_absente"], racine=tmp_path)
    client = app.test_client()
    client.environ_base["HTTP_HOST"] = "127.0.0.1:4100"
    return client, tmp_path


def test_roadmap_et_journal():
    points = orc.attente(ROADMAP)
    assert points == {"decisions": ["Valider A.", "Valider B."], "essais": ["Sept contrôles."], "demandes": []}
    assert orc.attente("# rien") is None
    lignes = orc.journal("2026-12-17 10:00 | action | a | b\nrien")
    assert lignes == [{"date": "2026-12-17 10:00", "type": "action", "texte": "a | b"}]


def test_vue_d_ensemble_et_statuts(studio):
    client, racine = studio
    vue = client.get("/api/orchestrateur").get_json()
    assert vue["tache"] == {"texte": "Appli (mission). Critère : six.", "depuis": ""}
    assert [a["alias"] for a in vue["agents"]] == list(orc.AGENTS)
    assert vue["attente"] == {"decisions": 2, "essais": 1, "demandes": 0}
    assert [(t["numero"], t["statut"]) for t in vue["tranches"]] == [(12, "integree"), (2, "controlee"), (1, "controlee")]
    assert orc.main(["tache", "Relire"], racine / "donnees") == 0
    assert orc.main(["tranche", "12", "livrée"], racine / "donnees") == 0
    assert orc.main(["tranche", "12", "finie"], racine / "donnees") == 2
    vue = client.get("/api/orchestrateur").get_json()
    assert vue["tache"]["texte"] == "Relire" and vue["tache"]["depuis"]
    assert vue["tranches"][0]["libelle"] == "livrée"


def test_details(studio):
    client, _ = studio
    tranche = client.get("/api/orchestrateur/tranches/2").get_json()
    assert tranche["titre"] == "Tranche 2 : titre" and tranche["resume"] == ["Premiere ligne.", "Suite", "puce"]
    assert tranche["controle"] == "Signalé (Défauts) : Image écrasée. Voir le bilan." and tranche["commit"] is None
    assert [d["cle"] for d in tranche["documents"]] == ["brief-2", "bilan-2"]
    assert client.get("/api/orchestrateur/tranches/12").get_json()["commit"]["message"].startswith("feat: tranche 12")
    assert client.get("/api/orchestrateur/attente").get_json()["controles"] == ["Duel", "Son"]
    codeur = client.get("/api/orchestrateur/agents/codeur").get_json()
    assert len(codeur["journal"]) == 30 and codeur["journal"][-1]["texte"] == "codeur 39"
    chef = client.get("/api/orchestrateur/agents/orchestrateur").get_json()
    assert chef["journal"][-1]["texte"] == "autre" and [s["titre"] for s in chef["sections"]][0] == "En cours"


@pytest.mark.parametrize("texte, attendu", [
    ("## Constaté conforme\n- a\n", "voir le bilan"),
    ("## Défaut mineur\n\nÀ 1100x560 les cartes débordent.\n",
     "Signalé (Défaut mineur) : À 1100x560 les cartes débordent. Voir le bilan."),
    ("## Gênant\n- **G1. Lancer** ment.\n## Réussi\n- ok\n", "Signalé (Gênant) : G1. Lancer ment. Voir le bilan."),
    ("## Défauts restants\n| Point | Constat |\n|---|---|\n| Avis | faux |\n",
     "Signalé (Défauts restants) : Avis faux. Voir le bilan."),
    ("Constaté :\n- ok\n\nMineur :\n- Trois cartes.\n", "Signalé (Mineur) : Trois cartes. Voir le bilan."),
    ("## Les défauts de la tranche 6 : corrigés\n- a\n", "voir le bilan"),
])
def test_controle_en_une_ligne(tmp_path, texte, attendu):
    bilan = tmp_path / "bilan_tranche7.md"
    bilan.write_text("# Bilan\n\n" + texte, encoding="utf-8")
    assert orc.controle([bilan], 7) == attendu


def test_bilan_commun_a_plusieurs_tranches(studio):
    client, racine = studio
    (racine / "CODEUR" / "brief_tranche3.md").write_text("# Tranche 3\n", encoding="utf-8")
    (racine / "TESTEUR" / "bilan_tranche1_2.md").write_text(
        "# Bilan\n## Gênant\n- un\n## Tranche 3 (12:30)\nMineur :\n- trois\n", encoding="utf-8")
    trois = client.get("/api/orchestrateur/tranches/3").get_json()
    assert trois["statut"] == "controlee" and trois["controle"] == "Signalé (Mineur) : trois. Voir le bilan."
    assert client.get("/api/orchestrateur/tranches/2").get_json()["controle"] == "Signalé (Gênant) : un. Voir le bilan."
    assert "trois" in client.get("/api/orchestrateur/documents/bilan-3").get_json()["texte"]


@pytest.mark.parametrize("statut", [["livree"], {"a": 1}, 3, None])
def test_statut_mal_forme_ignore(studio, statut):
    client, racine = studio
    (racine / "donnees").mkdir(exist_ok=True)
    (racine / "donnees" / "orchestrateur.json").write_text(json.dumps({"tranches": {"12": statut}}), encoding="utf-8")
    assert client.get("/api/orchestrateur").get_json()["tranches"][0]["statut"] == "integree"
    assert client.get("/api/orchestrateur/tranches/12").status_code == 200


def test_documents_et_refus(studio):
    client, _ = studio
    assert "Premiere ligne." in client.get("/api/orchestrateur/documents/brief-1").get_json()["texte"]
    assert client.get("/api/orchestrateur/documents/journal").get_json()["texte"].count("\n") == 40
    for chemin in ("documents/brief-99", "documents/projets.json", "documents/..%2Fprojets", "tranches/99", "agents/x"):
        assert client.get(f"/api/orchestrateur/{chemin}").status_code == 404
    assert client.post("/api/orchestrateur").status_code == 405
    assert client.get("/api/orchestrateur", headers={"Origin": "http://exemple.invalid"}).status_code == 403


def test_fichiers_absents_ou_mal_formes(tmp_path):
    (tmp_path / "donnees").mkdir()
    (tmp_path / "donnees" / "orchestrateur.json").write_text("{abime", encoding="utf-8")
    vue = orc.vue_ensemble(tmp_path, tmp_path / "donnees")
    assert vue["tache"] is None and vue["attente"] is None and vue["tranches"] is None
    assert orc.detail_attente(tmp_path)["controles"] is None


def test_contexte_du_chat(studio):
    client, _ = studio
    client.get("/api/chat/attente")
    ecran = {"id": "orchestrateur/tranche-2", "titre": "Orchestrateur : Tranche 2"}
    assert client.post("/api/chat", json={"message": "a", "ecran": ecran, "session": True}).status_code == 202
    assert client.post("/api/chat/ecrire", json={"ecran": "orchestrateur/tranche-2", "texte": "ok"}).status_code == 201
    assert client.get("/api/chat").get_json()[-1]["ecran"] == ecran


def test_agents_des_zones(tmp_path):
    (tmp_path / '.claude').mkdir()
    (tmp_path / '.claude' / 'zones.md').write_text(
        '| Alias | Dossier |\n|---|---|\n| studio_jeux | . |\n| recherche | RECHERCHE |\n', encoding='utf-8')
    noms = orc.noms_agents(tmp_path, tmp_path)
    assert noms['recherche'] == 'RECHERCHE'
    assert list(noms) == list(orc.AGENTS) + ['recherche']
