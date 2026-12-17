import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import run_agents


def agent(**champs):
    base = {"id": "a", "nom": "A", "consigne": "c", "dossier": "D:\\x", "modele": "sonnet", "actif": True}
    base.update(champs)
    return base


def test_lire_registre_ecarte_les_entrees_sans_id(tmp_path):
    chemin = tmp_path / "registre.json"
    chemin.write_text(json.dumps({"agents": [agent(), {"nom": "sans id"}, "texte", agent(id="b")]}), encoding="utf-8")
    assert [a["id"] for a in run_agents.lire_registre(chemin)] == ["a", "b"]


def test_lire_registre_sans_liste(tmp_path):
    chemin = tmp_path / "registre.json"
    chemin.write_text("{}", encoding="utf-8")
    assert run_agents.lire_registre(chemin) == []


def test_registre_reel_complet():
    agents = run_agents.lire_registre()
    assert agents
    for a in agents:
        assert a.get("nom") and a.get("consigne") and a.get("dossier"), a["id"]
    assert len({a["id"] for a in agents}) == len(agents)


def test_commande_double_les_apostrophes():
    texte = run_agents.commande(agent(nom="L'agent", consigne="Lis l'aide", dossier="D:\\l'atelier"))
    assert "Set-Location 'D:\\l''atelier'; " in texte
    assert texte.endswith("claude --model sonnet --remote-control 'L''agent' 'Lis l''aide'")


def test_commande_sans_modele():
    assert "claude --remote-control 'A' 'c'" in run_agents.commande(agent(modele=""))


def test_choisir_actifs_par_defaut():
    agents = [agent(id="a"), agent(id="b", actif=False), agent(id="c")]
    assert [a["id"] for a in run_agents.choisir(agents, set(), set())] == ["a", "c"]


def test_choisir_sauf():
    agents = [agent(id="a"), agent(id="c")]
    assert [a["id"] for a in run_agents.choisir(agents, {"a"}, set())] == ["c"]


def test_choisir_seulement_prend_un_agent_en_reserve():
    agents = [agent(id="a"), agent(id="b", actif=False)]
    assert [a["id"] for a in run_agents.choisir(agents, {"b"}, {"b"})] == ["b"]


def test_ensemble():
    assert run_agents.ensemble(" a, b ,,") == {"a", "b"}
    assert run_agents.ensemble("") == set()


def test_creer_atelier_copie_sans_caches_puis_refuse(tmp_path, monkeypatch):
    source = tmp_path / "outils" / "studio"
    (source / "__pycache__").mkdir(parents=True)
    (source / "captures").mkdir()
    (source / "app.py").write_text("x = 1\n", encoding="utf-8")
    monkeypatch.setattr(run_agents, "__file__", str(tmp_path / "run_agents.py"))
    cible = run_agents.creer_atelier("essai")
    assert cible == tmp_path / "CODEUR" / "atelier_essai" / "studio"
    assert sorted(p.name for p in cible.iterdir()) == ["app.py"]
    with pytest.raises(FileExistsError):
        run_agents.creer_atelier("essai")


@pytest.mark.parametrize("arguments", [
    ["--nom", "X"],
    ["--consigne", "c"],
    ["--nom", "X", "--consigne", "c", "--atelier", "a-b"],
    ["--nom", "X", "--consigne", "c", "--dossier", "Z:\\absent_epicier"],
    ["--seulement", "inconnu_epicier"],
])
def test_main_refuse(monkeypatch, arguments):
    monkeypatch.setattr(sys, "argv", ["run_agents.py", *arguments])
    monkeypatch.setattr(run_agents, "ouvrir", lambda agent: pytest.fail("lancement interdit"))
    assert run_agents.main() == 2


def test_main_essai_ne_lance_rien(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["run_agents.py", "--essai"])
    monkeypatch.setattr(run_agents, "ouvrir", lambda agent: pytest.fail("lancement interdit"))
    assert run_agents.main() == 0
    assert "--remote-control" in capsys.readouterr().out
