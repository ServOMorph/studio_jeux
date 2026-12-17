import json
import sys
from datetime import datetime, timedelta
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import reprise


@pytest.fixture(autouse=True)
def sans_reseau(monkeypatch):
    monkeypatch.setattr(reprise, "lire_quotas", lambda: None)


def test_ecrire_racine_vide(tmp_path, capsys):
    code = reprise.main(["ecrire", "--racine", str(tmp_path)])
    assert code == 0
    dossier = tmp_path / "_contexte" / "reprises"
    instantanes = list(dossier.glob("reprise_*.md"))
    assert len(instantanes) == 1
    assert (dossier / "derniere.md").exists()
    contenu = instantanes[0].read_text(encoding="utf-8")
    assert contenu == (dossier / "derniere.md").read_text(encoding="utf-8")
    for section in ("## Quotas", "## Git", "## Roadmap", "## Agents", "## Délégations", "## Point de reprise général"):
        assert section in contenu
    assert "quotas indisponibles" in contenu
    assert "roadmap_dynamique.md absent" in contenu
    assert "agents_permanents.json absent" in contenu
    assert "_codex/runs absent" in contenu
    assert "reprise_equipe.md absent" in contenu
    assert str(instantanes[0]) in capsys.readouterr().out


def test_ecrire_racine_garnie(tmp_path):
    (tmp_path / "roadmap_dynamique.md").write_text(
        "# Roadmap\n\n## En cours\n- tache en cours\n\n## À faire (priorite)\n- tache a faire\n\n## Termine\n- vieux\n",
        encoding="utf-8",
    )
    agent_sans = tmp_path / "sans"
    agent_avec = tmp_path / "avec"
    (agent_avec / "_contexte").mkdir(parents=True)
    journal = ["2026-12-17 | ancien | REPRISE ancienne a garder"] + [f"ligne {i}" for i in range(10)]
    (agent_avec / "_contexte" / "journal_session.md").write_text("\n".join(journal) + "\n", encoding="utf-8")
    (tmp_path / "_docs").mkdir()
    (tmp_path / "_docs" / "agents_permanents.json").write_text(
        json.dumps({"agents": [
            {"id": "a", "nom": "Agent A", "dossier": str(agent_sans), "actif": True},
            {"id": "b", "nom": "Agent B", "dossier": str(agent_avec), "actif": False},
        ]}),
        encoding="utf-8",
    )
    runs = tmp_path / "_codex" / "runs"
    for nom in (f"20261217_18{i:02d}" for i in range(10)):
        (runs / nom).mkdir(parents=True)
    (runs / "20261217_1809" / "rapport.md").write_text("ok", encoding="utf-8")
    (tmp_path / "_contexte").mkdir()
    (tmp_path / "_contexte" / "reprise_equipe.md").write_text("# Reprise equipe\ncontenu general\n", encoding="utf-8")

    chemin = reprise.ecrire(tmp_path)
    contenu = chemin.read_text(encoding="utf-8")
    assert "## En cours" in contenu
    assert "- tache en cours" in contenu
    assert "## À faire" in contenu
    assert "- tache a faire" in contenu
    assert "vieux" not in contenu
    assert "REPRISE ancienne a garder" in contenu
    assert "pas de journal" in contenu
    assert "20261217_1809 : rapport présent" in contenu
    assert "20261217_1802 : rapport absent" in contenu
    assert "20261217_1800" not in contenu
    assert contenu.count("20261217_18") == 8
    assert "contenu general" in contenu


def test_quotas_resumes(monkeypatch):
    monkeypatch.setattr(reprise, "lire_quotas", lambda: {
        "services": [
            {"nom": "claude", "niveau": "OK", "mesures": {"5h": {"pourcent": 53}, "semaine": {"pourcent": 94}}},
            {"nom": "codex", "niveau": "ECHEC", "erreur": "injoignable"},
        ]
    })
    lignes = reprise.resumer_quotas().splitlines()
    assert lignes[0] == "- claude : OK ; 5h 53 % ; semaine 94 %"
    assert lignes[1] == "- codex : ECHEC ; erreur injoignable"


def test_rotation_garde_30(tmp_path, monkeypatch):
    depart = datetime(2026, 12, 17, 0, 0, 0)
    for i in range(35):
        instant = depart + timedelta(seconds=i)
        monkeypatch.setattr(reprise, "maintenant", lambda instant=instant: instant)
        reprise.ecrire(tmp_path)
    dossier = tmp_path / "_contexte" / "reprises"
    instantanes = sorted(dossier.glob("reprise_*.md"))
    assert len(instantanes) == 30
    assert (dossier / "derniere.md").exists()
    noms = [p.name for p in instantanes]
    assert noms[0] == "reprise_20261217_000005.md"
    assert noms[-1] == "reprise_20261217_000034.md"


def test_lire_sans_et_avec_fichier(tmp_path, capsys):
    assert reprise.main(["lire", "--racine", str(tmp_path)]) == 0
    assert capsys.readouterr().out.strip() == "Aucune reprise enregistrée."
    chemin = reprise.ecrire(tmp_path)
    assert reprise.main(["lire", "--racine", str(tmp_path)]) == 0
    assert capsys.readouterr().out == chemin.read_text(encoding="utf-8")


def test_boucle_minutes_minimum(tmp_path):
    assert reprise.main(["boucle", "--minutes", "1", "--racine", str(tmp_path)]) != 0
    assert not (tmp_path / "_contexte" / "reprises").exists()
