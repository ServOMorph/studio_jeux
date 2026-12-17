"""Tests des lanceurs _codex/run_opencode.ps1 et _codex/run_codex.ps1, avec de faux executants."""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

CODEX = Path(__file__).resolve().parents[1] / "_codex"
pytestmark = pytest.mark.skipif(os.name != "nt", reason="lanceurs PowerShell de Windows")

FAUX_OPENCODE = '''import json, sys
recu = sys.stdin.read()
print(json.dumps({"type": "text", "part": {"messageID": "m1", "text": "STATUT: OK\\nENTREE: %d\\nARGS: %s" % (len(recu), " ".join(sys.argv[1:]))}}))
'''
FAUX_CODEX = '''import sys
recu = sys.stdin.read()
arguments = sys.argv[1:]
with open(arguments[arguments.index("-o") + 1], "w", encoding="utf-8") as sortie:
    sortie.write("STATUT: OK\\nENTREE: %d\\nARGS: %s\\n" % (len(recu), " ".join(arguments)))
'''


def faux_executant(dossier: Path, nom: str, source: str) -> None:
    dossier.mkdir(parents=True, exist_ok=True)
    (dossier / f"faux_{nom}.py").write_text(source, encoding="utf-8")
    (dossier / f"{nom}.cmd").write_text(f'@"{sys.executable}" "%~dp0faux_{nom}.py" %*\r\n', encoding="ascii")


@pytest.fixture
def milieu(tmp_path):
    """Racine, profil et PATH isoles : rien n'est lu ni ecrit hors de tmp_path."""
    racine = tmp_path / "racine"
    racine.mkdir()
    profil = tmp_path / "profil"
    (profil / ".codex").mkdir(parents=True)
    (profil / ".codex" / "politique_delegation.json").write_text(
        json.dumps({"quota_inconnu": "laisser", "attente_verrou_s": 5}), encoding="utf-8")
    outils = tmp_path / "outils"
    faux_executant(outils, "opencode", FAUX_OPENCODE)
    faux_executant(outils, "codex", FAUX_CODEX)
    environnement = dict(os.environ)
    environnement["PATH"] = str(outils) + os.pathsep + environnement["PATH"]
    environnement["USERPROFILE"] = str(profil)
    environnement["LOCALAPPDATA"] = str(tmp_path / "local")
    environnement["PSModuleAnalysisCachePath"] = str(tmp_path / "cache_modules")
    return racine, profil, environnement


def lancer(script: str, racine: Path, environnement: dict, *options: str) -> subprocess.CompletedProcess:
    """Entree laissee ouverte : un executant qui la lirait sans fermeture bloquerait jusqu'au delai."""
    processus = subprocess.Popen(
        ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(CODEX / script),
         "-Brief", "Brief d'essai", "-Name", "essai", "-Root", str(racine), *options],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=environnement,
        cwd=str(racine.parent))
    try:
        sortie, erreurs = _attendre(processus)
    finally:
        if processus.poll() is None:
            processus.kill()
    return subprocess.CompletedProcess(processus.args, processus.returncode,
                                       sortie.decode("utf-8", "replace"), erreurs.decode("utf-8", "replace"))


def _attendre(processus: subprocess.Popen) -> tuple[bytes, bytes]:
    try:
        processus.wait(timeout=60)
    except subprocess.TimeoutExpired:
        processus.kill()
        pytest.fail("lanceur bloque : l'entree de l'executant n'est pas fermee")
    return processus.stdout.read(), processus.stderr.read()


def fichiers(racine: Path) -> list[Path]:
    return [p for p in racine.rglob("*") if p.is_file()]


@pytest.mark.parametrize("script", ["run_opencode.ps1", "run_codex.ps1"])
def test_essai_a_blanc_n_ecrit_rien(milieu, script):
    racine, profil, environnement = milieu
    resultat = lancer(script, racine, environnement, "-DryRun")
    assert resultat.returncode == 0, resultat.stderr
    assert resultat.stdout.lstrip().startswith("@() | & ")
    assert list(racine.iterdir()) == []
    assert not (profil / ".codex" / "journal_demandes.jsonl").exists()


def test_opencode_modele_par_defaut(milieu):
    racine, _, environnement = milieu
    resultat = lancer("run_opencode.ps1", racine, environnement, "-DryRun")
    assert "'-m' 'opencode-go/deepseek-v4.1-flash'" in resultat.stdout


def test_opencode_modele_choisi(milieu):
    racine, _, environnement = milieu
    resultat = lancer("run_opencode.ps1", racine, environnement, "-DryRun", "-Model", "autre/modele")
    assert "'-m' 'autre/modele'" in resultat.stdout


def test_opencode_entree_fermee_et_rapport(milieu):
    racine, _, environnement = milieu
    resultat = lancer("run_opencode.ps1", racine, environnement)
    assert resultat.returncode == 0, resultat.stdout + resultat.stderr
    rapports = [p for p in fichiers(racine) if p.name == "rapport.md"]
    assert len(rapports) == 1
    texte = rapports[0].read_text(encoding="utf-8")
    assert "STATUT: OK" in texte and "ENTREE: 0" in texte
    assert "opencode-go/deepseek-v4.1-flash" in texte
    brief = (rapports[0].parent / "brief.md").read_text(encoding="utf-8")
    assert brief.rstrip().endswith("Brief d'essai")
    assert (rapports[0].parent / "log.txt").is_file()


def test_codex_entree_fermee_rapport_et_journal(milieu):
    racine, profil, environnement = milieu
    resultat = lancer("run_codex.ps1", racine, environnement)
    assert resultat.returncode == 0, resultat.stdout + resultat.stderr
    rapports = [p for p in fichiers(racine) if p.name == "rapport.md"]
    assert len(rapports) == 1
    texte = rapports[0].read_text(encoding="utf-8")
    assert "STATUT: OK" in texte and "ENTREE: 0" in texte
    assert "--sandbox workspace-write" in texte
    ligne = json.loads((profil / ".codex" / "journal_demandes.jsonl").read_text(encoding="utf-8").strip())
    assert ligne["nom"] == "essai" and ligne["code"] == 0 and ligne["projet"] == "racine"


def test_codex_bloque_par_le_drapeau(milieu):
    racine, profil, environnement = milieu
    (profil / ".codex" / "delegation_bloquee.flag").write_text("", encoding="utf-8")
    resultat = lancer("run_codex.ps1", racine, environnement)
    assert resultat.returncode == 3
    assert list(racine.iterdir()) == []


def test_codex_quota_inconnu_bloque_par_defaut(milieu):
    racine, profil, environnement = milieu
    (profil / ".codex" / "politique_delegation.json").unlink()
    resultat = lancer("run_codex.ps1", racine, environnement)
    assert resultat.returncode == 5
    assert list(racine.iterdir()) == []


def test_codex_modele_non_autorise(milieu):
    racine, _, environnement = milieu
    resultat = lancer("run_codex.ps1", racine, environnement, "-Model", "modele-inconnu")
    assert resultat.returncode == 4
    assert list(racine.iterdir()) == []
