import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import integrer_atelier as ia  # noqa: E402


def git(depot, *arguments):
    fait = subprocess.run(["git", "-C", str(depot), *arguments], capture_output=True)
    assert fait.returncode == 0, fait.stderr.decode("utf-8", "replace")
    return fait.stdout.decode("utf-8").strip()


@pytest.fixture
def monde(tmp_path):
    depot = tmp_path / "depot"
    cible = depot / "outils" / "studio"
    (cible / "web").mkdir(parents=True)
    (cible / "donnees").mkdir()
    git(tmp_path, "init", "-q", str(depot))
    for cle, valeur in (("user.name", "essai"), ("user.email", "essai@exemple.invalid"),
                        ("core.autocrlf", "false"), ("commit.gpgsign", "false")):
        git(depot, "config", cle, valeur)
    (depot / ".gitignore").write_bytes(b"donnees/\n__pycache__/\n")
    (cible / "serveur.py").write_bytes(b"a = 1\r\nb = 2\r\nc = 3\r\nd = 4\r\ne = 5\r\n")
    (cible / "web" / "app.js").write_bytes(b"un();\ndeux();\ntrois();\n")
    (cible / "web" / "mon fichier.css").write_bytes(b"body{}\n")
    (cible / "ancien.py").write_bytes(b"vieux = True\n")
    (cible / "logo.png").write_bytes(b"\x89PNG\0\0base")
    (cible / "donnees" / "etat.json").write_bytes(b'{"n": 1}\n')
    git(depot, "add", "-A")
    git(depot, "commit", "-q", "-m", "base")
    base = git(depot, "rev-parse", "HEAD")
    atelier = tmp_path / "atelier copie"
    shutil.copytree(cible, atelier)
    return {"depot": depot, "cible": cible, "atelier": atelier, "base": base}


def commiter(monde, message="cible"):
    git(monde["depot"], "add", "-A")
    git(monde["depot"], "commit", "-q", "-m", message)


def lancer(monde, **options):
    return ia.integrer(monde["atelier"], monde["cible"], monde["base"], **options)


def test_rien_a_faire(monde):
    bilan = lancer(monde)
    assert bilan["code"] == 0 and bilan["ecrit"]
    assert bilan["copies"] == bilan["fusionnes"] == bilan["nouveaux"] == bilan["conflits"] == []
    assert git(monde["depot"], "status", "--porcelain") == ""


def test_copie_simple_garde_les_fins_de_ligne_de_la_cible(monde):
    (monde["atelier"] / "serveur.py").write_bytes(b"a = 1\nb = 22\nc = 3\nd = 4\ne = 5\n")
    bilan = lancer(monde)
    assert bilan["copies"] == ["serveur.py"] and bilan["code"] == 0
    assert (monde["cible"] / "serveur.py").read_bytes() == b"a = 1\r\nb = 22\r\nc = 3\r\nd = 4\r\ne = 5\r\n"


def test_fins_de_ligne_seules_ne_sont_pas_un_changement(monde):
    (monde["atelier"] / "serveur.py").write_bytes(b"a = 1\nb = 2\nc = 3\nd = 4\ne = 5\n")
    (monde["atelier"] / "web" / "app.js").write_bytes(b"un();\r\ndeux();\r\ntrois();\r\n")
    bilan = lancer(monde)
    assert bilan["copies"] == [] and bilan["identiques"] >= 2
    assert git(monde["depot"], "status", "--porcelain") == ""


def test_fusion_crlf_d_un_cote_lf_de_l_autre(monde):
    (monde["cible"] / "serveur.py").write_bytes(b"a = 10\r\nb = 2\r\nc = 3\r\nd = 4\r\ne = 5\r\n")
    commiter(monde)
    (monde["atelier"] / "serveur.py").write_bytes(b"a = 1\nb = 2\nc = 3\nd = 4\ne = 50\n")
    bilan = lancer(monde)
    assert bilan["fusionnes"] == ["serveur.py"] and bilan["conflits"] == []
    fusion = (monde["cible"] / "serveur.py").read_bytes()
    assert fusion == b"a = 10\r\nb = 2\r\nc = 3\r\nd = 4\r\ne = 50\r\n"
    assert b"<<<<<<<" not in fusion


def test_conflit_rien_n_est_ecrit(monde):
    (monde["cible"] / "serveur.py").write_bytes(b"a = 10\r\nb = 2\r\nc = 3\r\nd = 4\r\ne = 5\r\n")
    commiter(monde)
    (monde["atelier"] / "serveur.py").write_bytes(b"a = 99\nb = 2\nc = 3\nd = 4\ne = 5\n")
    (monde["atelier"] / "web" / "app.js").write_bytes(b"un();\ndeux();\ntrois();\nquatre();\n")
    bilan = lancer(monde)
    assert bilan["code"] == 2 and not bilan["ecrit"]
    assert [c["fichier"] for c in bilan["conflits"]] == ["serveur.py"]
    assert (monde["cible"] / "web" / "app.js").read_bytes() == b"un();\ndeux();\ntrois();\n"
    assert git(monde["depot"], "status", "--porcelain") == ""
    relire = Path(bilan["dossier_fusion"]) / "serveur.py"
    assert b"<<<<<<< cible" in relire.read_bytes() and b"\r\n" in relire.read_bytes()
    shutil.rmtree(Path(bilan["dossier_fusion"]).parent)


def test_binaire_copie_si_cible_inchangee_conflit_sinon(monde):
    (monde["atelier"] / "logo.png").write_bytes(b"\x89PNG\0\0atelier\r\n")
    bilan = lancer(monde, essai=True)
    assert bilan["copies"] == ["logo.png"] and bilan["code"] == 0
    (monde["cible"] / "logo.png").write_bytes(b"\x89PNG\0\0cible")
    commiter(monde)
    bilan = lancer(monde)
    assert bilan["code"] == 2 and "binaire" in bilan["conflits"][0]["raison"]
    assert (monde["cible"] / "logo.png").read_bytes() == b"\x89PNG\0\0cible"
    shutil.rmtree(Path(bilan["dossier_fusion"]).parent)


def test_binaire_copie_a_l_octet_pres(monde):
    (monde["atelier"] / "logo.png").write_bytes(b"\x89PNG\0\0atelier\r\n\n")
    assert lancer(monde)["copies"] == ["logo.png"]
    assert (monde["cible"] / "logo.png").read_bytes() == b"\x89PNG\0\0atelier\r\n\n"


def test_donnees_et_caches_exclus(monde):
    (monde["atelier"] / "donnees" / "etat.json").write_bytes(b'{"n": 2}\n')
    (monde["atelier"] / "__pycache__").mkdir()
    (monde["atelier"] / "__pycache__" / "serveur.cpython-313.pyc").write_bytes(b"\0pyc")
    (monde["atelier"] / "web" / ".pytest_cache").mkdir()
    (monde["atelier"] / "web" / ".pytest_cache" / "v").write_bytes(b"x")
    bilan = lancer(monde)
    assert bilan["nouveaux"] == [] and bilan["copies"] == []
    assert (monde["cible"] / "donnees" / "etat.json").read_bytes() == b'{"n": 1}\n'
    assert not (monde["cible"] / "__pycache__").exists()


def test_exclusion_au_choix(monde):
    (monde["atelier"] / "web" / "app.js").write_bytes(b"change();\n")
    (monde["atelier"] / "serveur.py").write_bytes(b"a = 2\n")
    bilan = lancer(monde, motifs=["web/"])
    assert bilan["copies"] == ["serveur.py"]


def test_chemin_avec_espace_et_nouveau_fichier(monde):
    (monde["atelier"] / "web" / "mon fichier.css").write_bytes(b"body{color:red}\n")
    (monde["atelier"] / "nouveau dossier").mkdir()
    (monde["atelier"] / "nouveau dossier" / "plan ning.py").write_bytes(b"x = 1\r\n")
    bilan = lancer(monde)
    assert bilan["copies"] == ["web/mon fichier.css"]
    assert bilan["nouveaux"] == ["nouveau dossier/plan ning.py"]
    assert (monde["cible"] / "nouveau dossier" / "plan ning.py").read_bytes() == b"x = 1\r\n"
    statut = git(monde["depot"], "status", "--porcelain")
    assert "??" in statut and "A " not in statut


def test_suppression_signalee_jamais_faite(monde):
    (monde["atelier"] / "ancien.py").unlink()
    bilan = lancer(monde)
    assert bilan["suppressions"] == ["ancien.py"] and bilan["code"] == 0
    assert (monde["cible"] / "ancien.py").is_file()


def test_refus_si_cible_non_commitee_sur_fichier_concerne(monde):
    (monde["cible"] / "serveur.py").write_bytes(b"a = 7\r\n")
    (monde["cible"] / "ancien.py").write_bytes(b"vieux = False\n")
    (monde["atelier"] / "web" / "app.js").write_bytes(b"un();\n")
    bilan = lancer(monde)
    assert bilan["code"] == 0 and bilan["copies"] == ["web/app.js"]
    (monde["atelier"] / "serveur.py").write_bytes(b"a = 1\nb = 2\nc = 3\nd = 4\ne = 6\n")
    bilan = lancer(monde)
    assert bilan["code"] == 3 and bilan["non_commites"] == ["serveur.py"] and not bilan["ecrit"]
    assert (monde["cible"] / "serveur.py").read_bytes() == b"a = 7\r\n"


def test_refus_si_nouveau_fichier_deja_present_non_suivi(monde):
    (monde["atelier"] / "neuf.py").write_bytes(b"x = 1\n")
    (monde["cible"] / "neuf.py").write_bytes(b"x = 2\n")
    bilan = lancer(monde)
    assert bilan["code"] == 3 and bilan["non_commites"] == ["neuf.py"]
    assert (monde["cible"] / "neuf.py").read_bytes() == b"x = 2\n"


def test_modifie_dans_l_atelier_supprime_dans_la_cible(monde):
    (monde["cible"] / "ancien.py").unlink()
    commiter(monde)
    (monde["atelier"] / "ancien.py").write_bytes(b"vieux = None\n")
    bilan = lancer(monde)
    assert bilan["code"] == 2 and bilan["conflits"][0]["fichier"] == "ancien.py"
    assert not (monde["cible"] / "ancien.py").exists()


def test_deja_integre_ne_refait_rien(monde):
    (monde["atelier"] / "web" / "app.js").write_bytes(b"un();\ndeux();\n")
    assert lancer(monde)["copies"] == ["web/app.js"]
    commiter(monde)
    bilan = lancer(monde)
    assert bilan["copies"] == [] and bilan["code"] == 0


def test_essai_n_ecrit_rien(monde):
    (monde["atelier"] / "web" / "app.js").write_bytes(b"un();\n")
    (monde["atelier"] / "neuf.py").write_bytes(b"x = 1\n")
    bilan = lancer(monde, essai=True)
    assert bilan["code"] == 0 and not bilan["ecrit"]
    assert bilan["copies"] == ["web/app.js"] and bilan["nouveaux"] == ["neuf.py"]
    assert git(monde["depot"], "status", "--porcelain") == ""


def test_aucun_fichier_provisoire_ni_index_touche(monde):
    (monde["atelier"] / "web" / "app.js").write_bytes(b"un();\n")
    lancer(monde)
    assert not list(monde["cible"].rglob("*" + ia.SUFFIXE))
    assert git(monde["depot"], "diff", "--cached", "--name-only") == ""
    assert git(monde["depot"], "rev-parse", "HEAD") == monde["base"]


def test_ligne_de_commande_json_et_codes(monde, capsys):
    (monde["atelier"] / "web" / "app.js").write_bytes(b"un();\n")
    arguments = ["--atelier", str(monde["atelier"]), "--cible", str(monde["cible"]), "--base", monde["base"]]
    assert ia.main(arguments + ["--essai", "--json"]) == 0
    lu = json.loads(capsys.readouterr().out)
    assert lu["copies"] == ["web/app.js"] and lu["essai"] is True and lu["ecrit"] is False
    assert ia.main(arguments) == 0
    assert "Copiés : 1" in capsys.readouterr().out
    assert ia.main(arguments[:-1] + ["inconnu123"]) == 1
    assert ia.main(["--atelier", str(monde["atelier"] / "absent"), "--cible", str(monde["cible"]),
                    "--base", monde["base"], "--json"]) == 1
    assert json.loads(capsys.readouterr().out)["code"] == 1


def test_base_lue_dans_le_fichier_de_l_atelier(monde):
    (monde["atelier"] / ia.FICHIER_BASE).write_text(monde["base"] + "\n", encoding="utf-8")
    (monde["atelier"] / "web" / "app.js").write_bytes(b"un();\n")
    bilan = ia.integrer(monde["atelier"], monde["cible"])
    assert bilan["code"] == 0 and bilan["copies"] == ["web/app.js"] and bilan["nouveaux"] == []
    assert bilan["base"] == monde["base"] and bilan["origine_base"] == ia.FICHIER_BASE
    assert not (monde["cible"] / ia.FICHIER_BASE).exists()


def test_base_donnee_l_emporte_sur_le_fichier(monde):
    (monde["atelier"] / ia.FICHIER_BASE).write_text("inconnu123\n", encoding="utf-8")
    bilan = lancer(monde)
    assert bilan["code"] == 0 and bilan["origine_base"] == "--base"


def test_refus_sans_base_ni_fichier(monde, capsys):
    arguments = ["--atelier", str(monde["atelier"]), "--cible", str(monde["cible"])]
    assert ia.main(arguments) == 1
    assert ia.FICHIER_BASE in capsys.readouterr().err
    for contenu in ("", "abc def\n", "abc\ndef\n", "--option\n"):
        (monde["atelier"] / ia.FICHIER_BASE).write_text(contenu, encoding="utf-8")
        assert ia.main(arguments) == 1
    (monde["atelier"] / ia.FICHIER_BASE).write_text("inconnu123\n", encoding="utf-8")
    assert ia.main(arguments) == 1
    assert git(monde["depot"], "status", "--porcelain") == ""


def test_captures_exclues_par_defaut(monde):
    (monde["cible"] / "captures").mkdir()
    (monde["cible"] / "captures" / "ecran.png").write_bytes(b"\x89PNG\0")
    commiter(monde)
    base = git(monde["depot"], "rev-parse", "HEAD")
    bilan = ia.integrer(monde["atelier"], monde["cible"], base)
    assert bilan["suppressions"] == [] and bilan["code"] == 0
    assert ia.integrer(monde["atelier"], monde["cible"], base, motifs=[])["suppressions"] == [
        "captures/ecran.png"]
