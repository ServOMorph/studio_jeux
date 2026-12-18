import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import systeme

RACINE = Path("D:/Projets/studio")
REGISTRE = [
    {"id": "recherche", "nom": "RECHERCHE Studio", "modele": "sonnet", "actif": True,
     "dossier": "D:\\Projets\\studio", "consigne": "/start recherche"},
    {"id": "design", "nom": "DESIGN Studio", "modele": "sonnet", "actif": True,
     "dossier": "D:\\Projets\\studio", "consigne": "/start design"},
    {"id": "jeu", "nom": "JEU cap", "modele": "sonnet", "actif": True, "dossier": "D:\\Projets\\jeu",
     "consigne": "Lis le brief"},
]
UN = "11111111-1111-1111-1111-111111111111"
DEUX = "22222222-2222-2222-2222-222222222222"
TROIS = "33333333-3333-3333-3333-333333333333"


def session(pid, ident, dossier="D:\\Projets\\studio", nom="Chargement du contexte", origine="cli", debut=1):
    return {"pid": pid, "sessionId": ident, "cwd": dossier, "name": nom, "entrypoint": origine,
            "startedAt": debut, "updatedAt": debut}


def processus(pid, ligne='"claude.exe" --model sonnet --remote-control "RECHERCHE Studio" "/start recherche"'):
    return {pid: {"ProcessId": pid, "Name": "claude.exe", "CommandLine": ligne}}


def fenetre(hwnd, titre, programme="windowsterminal.exe", etat=2, commande=""):
    return {"hwnd": hwnd, "pid": 1, "titre": titre, "etat": etat, "normal": [0, 0, 800, 600],
            "cadre": [-32000, -32000, -31840, -31972], "programme": programme, "commande": commande}


def test_lecture_des_sessions_sans_jeton(tmp_path):
    (tmp_path / "10.json").write_text(json.dumps({**session(10, UN), "peerToken": "secret",
                                                  "messagingSocketPath": "\\\\.\\pipe\\x"}), encoding="utf-8")
    (tmp_path / "11.json").write_text("{casse", encoding="utf-8")
    (tmp_path / "10.abcd.key").write_text("cle", encoding="utf-8")
    lues = systeme.lire_sessions(tmp_path)
    assert [s["sessionId"] for s in lues] == [UN]
    assert "peerToken" not in lues[0] and "messagingSocketPath" not in lues[0]


def test_ligne_de_commande_d_un_agent():
    lu = systeme.lire_commande('"C:\\bin\\claude.exe" --model sonnet --remote-control "PILOTE Studio" "Lis le brief."')
    assert lu == {"modele": "sonnet", "nom": "PILOTE Studio", "consigne": "Lis le brief."}
    assert systeme.lire_commande("claude.exe --output-format stream-json") == {"modele": "", "nom": "", "consigne": ""}


def test_releve_limite_au_perimetre_et_aux_sessions_vivantes():
    sessions = [session(10, UN), session(11, DEUX, dossier="D:\\Autre"), session(12, TROIS)]
    entrees = systeme.composer(sessions, processus(10), [fenetre(5, "✳ Chargement du contexte")], REGISTRE, RACINE)
    assert [e["id"] for e in entrees] == [UN]
    e = entrees[0]
    assert (e["agent"], e["modele"], e["consigne"]) == ("recherche", "sonnet", "/start recherche")
    assert e["fenetre"] == {"etat": 2, "normal": [0, 0, 800, 600], "cadre": [-32000, -32000, -31840, -31972]}
    assert not e["principale"]


def test_session_vscode_reconnue_par_son_nom_et_son_titre():
    sessions = [session(20, UN, nom="DESIGN Studio", origine="claude-vscode")]
    fenetres = [fenetre(1, "✳ DESIGN Studio"), fenetre(2, "DESIGN Studio - Untitled - Visual Studio Code", "code.exe", 1)]
    entree = systeme.composer(sessions, processus(20, "claude.exe --output-format stream-json"),
                              fenetres, REGISTRE, RACINE, moi=20)[0]
    assert (entree["agent"], entree["modele"], entree["principale"]) == ("design", "sonnet", True)
    assert entree["fenetre"]["etat"] == 1


def test_appli_relevee_avec_sa_commande_de_lancement():
    appli = fenetre(9, "C-Studio", "msedge.exe", 3, "msedge.exe --app=http://127.0.0.1:4100")
    entrees = systeme.composer([], {}, [appli], REGISTRE, RACINE)
    assert [(e["genre"], e["id"]) for e in entrees] == [("appli", "c-studio")]
    assert entrees[0]["lancer"].endswith("run_studio.py")


def entree(ident, agent=None, rouvrir=True, **autres):
    return {"genre": "session", "id": ident, "nom": "n", "dossier": "D:\\Projets\\studio", "agent": agent,
            "rouvrir": rouvrir, "fenetre": None, **autres}


def test_fusion_garde_le_choix_et_les_absentes():
    anciennes = [entree(UN, "recherche", rouvrir=False, fenetre={"etat": 1}), entree(DEUX, "design")]
    resultat = systeme.fusionner(anciennes, [entree(UN, "recherche")], {"recherche", "design"})
    assert [(e["id"], e["rouvrir"]) for e in resultat] == [(UN, False), (DEUX, True)]
    assert resultat[0]["fenetre"] == {"etat": 1}


def test_fusion_nouvelle_session_rouverte_seulement_pour_un_agent_actif_libre():
    anciennes = [entree(UN, "recherche")]
    nouvelles = [entree(DEUX, "recherche"), entree(TROIS, "design"), entree("4" * 36, None)]
    resultat = {e["id"]: e["rouvrir"] for e in systeme.fusionner(anciennes, nouvelles, {"recherche", "design"})}
    assert resultat == {DEUX: False, TROIS: True, "4" * 36: False, UN: True}


def test_fusion_oublie_l_ancienne_session_principale():
    anciennes = [entree(UN, "fable", principale=True), entree(DEUX, "design")]
    resultat = systeme.fusionner(anciennes, [entree(TROIS, "fable", principale=True)], {"fable", "design"})
    assert [e["id"] for e in resultat] == [TROIS, DEUX]


def test_a_relancer_ecarte_vivantes_principale_et_non_choisies():
    appli = {"genre": "appli", "id": "c-studio", "rouvrir": True}
    entrees = [entree(UN, "recherche"), entree(DEUX, "design", rouvrir=False),
               entree(TROIS, "fable", principale=True), entree("4" * 36, "jeu"), appli]
    assert [e["id"] for e in systeme.a_relancer(entrees, {UN}, appli_presente=False)] == ["4" * 36, "c-studio"]
    assert [e["id"] for e in systeme.a_relancer(entrees, {UN}, appli_presente=True)] == ["4" * 36]


def test_commande_de_reprise_sans_consigne_ni_autorisation():
    commande = systeme.commande_session({"id": UN, "modele": "sonnet", "nom": "auto", "nom_lancement": "L'agent",
                                         "dossier": "D:\\Projets\\studio", "consigne": "/start recherche"})
    assert commande.endswith(f"claude --model sonnet --resume {UN} --remote-control 'L''agent'")
    assert "/start recherche" not in commande and "permission" not in commande and "dangerously" not in commande
    assert "Set-Location 'D:\\Projets\\studio'" in commande


@pytest.mark.parametrize("ident", ["", "abc", UN + "; calc", "x" * 36])
def test_identifiant_invalide_refuse(ident):
    with pytest.raises(ValueError):
        systeme.commande_session({"id": ident, "dossier": "D:\\x"})


def test_modele_douteux_ignore():
    commande = systeme.commande_session({"id": UN, "modele": "sonnet; calc", "nom": "n", "dossier": "D:\\x"})
    assert "--model" not in commande


def test_niveau_claude(tmp_path):
    chemin = tmp_path / "etat.json"
    instant = datetime(2026, 12, 18, 12, 0, tzinfo=timezone.utc)
    chemin.write_text(json.dumps({"genere_le": instant.isoformat(), "valide_s": 1200,
                                  "niveaux": {"claude": "normal"}}), encoding="utf-8")
    assert systeme.niveau_claude(chemin, instant + timedelta(minutes=5)) == "NORMAL"
    assert systeme.niveau_claude(chemin, instant + timedelta(minutes=25)) == "INCONNU"
    assert systeme.niveau_claude(tmp_path / "absent.json", instant) == "INCONNU"


def test_sauver_puis_charger(tmp_path):
    fichier = tmp_path / "d" / "systeme.json"
    systeme.sauver([entree(UN, "recherche")], fichier)
    assert systeme.charger(fichier)[0]["id"] == UN
    assert json.loads(fichier.read_text(encoding="utf-8"))["projet"] == "studio_jeux"
    assert systeme.charger(tmp_path / "absent.json") == []


def sess(pid, ident, nom, dossier="D:\\Projets\\studio"):
    return session(pid, ident, dossier=dossier, nom=nom)


def choisies(*lignes):
    return [{"genre": "session", "id": i, "nom": n, "nom_lancement": "", "dossier": "D:\\Projets\\studio",
             "rouvrir": r, "principale": p, "fenetre": None} for i, n, r, p in lignes]


def test_obsoletes_terminal_d_une_session_a_ne_pas_rouvrir():
    entrees = choisies((UN, "Tranche A", False, False), (DEUX, "Agent B", True, False))
    sessions = [sess(10, UN, "Tranche A"), sess(11, DEUX, "Agent B")]
    fenetres = [fenetre(1, "✳ Tranche A"), fenetre(2, "✳ Agent B")]
    liste = systeme.candidats_obsoletes(sessions, {**processus(10), **processus(11)}, fenetres, entrees, REGISTRE, RACINE)
    assert [c["hwnd"] for c in liste] == [1]


def test_obsoletes_jamais_la_session_principale_ni_un_autre_projet():
    entrees = choisies((UN, "Studio", False, True), (DEUX, "Autre", False, False))
    sessions = [sess(10, UN, "Studio"), sess(11, DEUX, "Autre", dossier="D:\\Ailleurs")]
    fenetres = [fenetre(1, "✳ Studio"), fenetre(2, "✳ Autre")]
    assert systeme.candidats_obsoletes(sessions, {**processus(10), **processus(11)}, fenetres, entrees, REGISTRE, RACINE) == []


def test_obsoletes_session_terminee_proposee_titre_partage_ecarte():
    entrees = choisies((UN, "Fini", True, False), (DEUX, "Double", False, False))
    sessions = [sess(10, DEUX, "Double"), sess(11, TROIS, "Double", dossier="D:\\Ailleurs")]
    fenetres = [fenetre(1, "✳ Fini"), fenetre(2, "✳ Double")]
    liste = systeme.candidats_obsoletes(sessions, {**processus(10), **processus(11)}, fenetres, entrees, REGISTRE, RACINE)
    assert [(c["hwnd"], c["raison"]) for c in liste] == [(1, "session terminee")]


def test_obsoletes_deux_fenetres_de_meme_titre_ecartees():
    entrees = choisies((UN, "Fini", True, False))
    fenetres = [fenetre(1, "✳ Fini"), fenetre(2, "✳ Fini")]
    assert systeme.candidats_obsoletes([], {}, fenetres, entrees, REGISTRE, RACINE) == []


def test_obsoletes_fenetre_vscode():
    entrees = choisies((UN, "Codeur", False, False))
    sessions = [sess(10, UN, "Codeur")]
    fenetres = [fenetre(1, "Codeur - Untitled (Workspace) - Visual Studio Code", "code.exe", 1),
                fenetre(2, "Autre projet - Visual Studio Code", "code.exe", 1)]
    liste = systeme.candidats_obsoletes(sessions, processus(10), fenetres, entrees, REGISTRE, RACINE)
    assert [(c["hwnd"], c["genre"]) for c in liste] == [(1, "vscode")]
