import json
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import run_demarrage

INSTANT = datetime(2026, 12, 17, 12, 0, tzinfo=timezone.utc)


def etat(tmp_path, **champs):
    donnees = {"genere_le": "2026-12-17T11:55:00Z", "niveaux": {"claude": "normal"}}
    donnees.update(champs)
    chemin = tmp_path / "etat_rythme.json"
    chemin.write_text(json.dumps(donnees), encoding="utf-8")
    return chemin


def test_racine_est_le_dossier_du_script():
    assert run_demarrage.RACINE == Path(run_demarrage.__file__).resolve().parent
    assert (run_demarrage.RACINE / "run_agents.py").is_file()
    assert run_demarrage.JOURNAL == run_demarrage.RACINE / "_contexte" / "demarrage.log"


def test_niveau_lu_en_majuscules(tmp_path):
    assert run_demarrage.niveau_claude(etat(tmp_path), INSTANT) == "NORMAL"


def test_niveau_perime_par_defaut_apres_20_minutes(tmp_path):
    chemin = etat(tmp_path)
    assert run_demarrage.niveau_claude(chemin, INSTANT + timedelta(minutes=14)) == "NORMAL"
    assert run_demarrage.niveau_claude(chemin, INSTANT + timedelta(minutes=16)) == "INCONNU"


def test_niveau_perime_selon_valide_s(tmp_path):
    assert run_demarrage.niveau_claude(etat(tmp_path, valide_s=60), INSTANT) == "INCONNU"


def test_niveau_avec_decalage_horaire(tmp_path):
    chemin = etat(tmp_path, genere_le="2026-12-17T12:55:00+01:00", niveaux={"claude": "ARRETER"})
    assert run_demarrage.niveau_claude(chemin, INSTANT) == "ARRETER"


@pytest.mark.parametrize("contenu", [
    "", "pas du json", "[]", '{"niveaux": {"claude": "normal"}}',
    '{"genere_le": "hier", "niveaux": {"claude": "normal"}}',
    '{"genere_le": "2026-12-17T11:55:00Z"}',
    '{"genere_le": "2026-12-17T11:55:00Z", "niveaux": {}}',
    '{"genere_le": "2026-12-17T11:55:00", "niveaux": {"claude": "normal"}}',
])
def test_niveau_inconnu_si_fichier_inexploitable(tmp_path, contenu):
    chemin = tmp_path / "etat_rythme.json"
    chemin.write_text(contenu, encoding="utf-8")
    assert run_demarrage.niveau_claude(chemin, INSTANT) == "INCONNU"


def test_niveau_inconnu_si_fichier_absent(tmp_path):
    assert run_demarrage.niveau_claude(tmp_path / "absent.json", INSTANT) == "INCONNU"


@pytest.mark.parametrize("sortie, attendu", [("2\n", True), ("1", True), ("0\n", False), ("", False), ("erreur", False)])
def test_session_presente_selon_le_compte(monkeypatch, sortie, attendu):
    appels = []

    def faux(commande, **options):
        appels.append(commande)
        return subprocess.CompletedProcess(commande, 0, stdout=sortie, stderr="")

    monkeypatch.setattr(run_demarrage.subprocess, "run", faux)
    assert run_demarrage.session_presente() is attendu
    assert "--remote-control 'Studio Jeux'" in appels[0][-1]


@pytest.mark.parametrize("erreur", [OSError("absent"), subprocess.TimeoutExpired("powershell", 30)])
def test_session_presente_fausse_si_powershell_echoue(monkeypatch, erreur):
    def faux(commande, **options):
        raise erreur

    monkeypatch.setattr(run_demarrage.subprocess, "run", faux)
    assert run_demarrage.session_presente() is False


@pytest.fixture
def principal(monkeypatch, tmp_path):
    lances = []

    def faux(commande, **options):
        lances.append(commande)
        return subprocess.CompletedProcess(commande, 0, stdout="fable : essai", stderr="")

    monkeypatch.setattr(run_demarrage, "JOURNAL", tmp_path / "demarrage.log")
    monkeypatch.setattr(run_demarrage.subprocess, "run", faux)
    monkeypatch.setattr(run_demarrage.time, "sleep", lambda secondes: pytest.fail("attente en essai"))
    monkeypatch.setattr(sys, "argv", ["run_demarrage.py", "--essai"])
    return lances, tmp_path / "demarrage.log"


def test_main_ne_relance_pas_au_niveau_arreter(monkeypatch, principal):
    lances, journal = principal
    monkeypatch.setattr(run_demarrage, "niveau_claude", lambda: "ARRETER")
    monkeypatch.setattr(run_demarrage, "session_presente", lambda: pytest.fail("controle inutile"))
    assert run_demarrage.main() == 0
    assert lances == []
    assert "non relance : niveau Claude ARRETER" in journal.read_text(encoding="utf-8")


def test_main_ne_relance_pas_une_session_ouverte(monkeypatch, principal):
    lances, journal = principal
    monkeypatch.setattr(run_demarrage, "niveau_claude", lambda: "NORMAL")
    monkeypatch.setattr(run_demarrage, "session_presente", lambda: True)
    assert run_demarrage.main() == 0
    assert lances == []
    assert "deja ouverte" in journal.read_text(encoding="utf-8")


def test_main_relance_la_seule_session_principale(monkeypatch, principal):
    lances, journal = principal
    monkeypatch.setattr(run_demarrage, "niveau_claude", lambda: "INCONNU")
    monkeypatch.setattr(run_demarrage, "session_presente", lambda: False)
    assert run_demarrage.main() == 0
    assert len(lances) == 1
    assert lances[0][1:] == [str(run_demarrage.RACINE / "run_agents.py"), "--seulement", "fable", "--essai"]
    assert "niveau Claude INCONNU" in journal.read_text(encoding="utf-8")
