"""Essais des gardes du lanceur OpenCode (plafond, delai sans sortie) avec un faux executant."""
import ctypes
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import pytest

LANCEUR = Path(__file__).resolve().parents[1] / "_codex" / "run_opencode.ps1"
DEFAUT = "opencode-go/deepseek-v4.1-flash"
GRATUIT = "opencode/deepseek-v4.1-flash-free"
pytestmark = pytest.mark.skipif(os.name != "nt", reason="lanceur PowerShell de Windows")

FAUX = r'''import json, os, sys, time
mode = os.environ.get("FAUX_MODE", "ok")
journal = os.environ.get("FAUX_JOURNAL", "")
with open(os.environ["FAUX_PID"], "w") as trace:
    trace.write(str(os.getpid()))


def evenement(texte):
    print(json.dumps({"type": "text", "part": {"messageID": "m1", "text": texte}}), flush=True)


def plafond(fournisseur, modele, texte):
    with open(journal, "a", encoding="utf-8") as sortie:
        sortie.write('timestamp=2026-12-17T18:22:30.240Z level=ERROR run=abc message="stream error" '
                     'providerID=%s modelID=%s session.id=s small=false agent=build mode=primary '
                     'error.error="AI_APICallError: %s"\n' % (fournisseur, modele, texte))


recu = sys.stdin.read()
if mode == "ok":
    evenement("STATUT: OK\nENTREE: %d\nARGS: %s" % (len(recu), " ".join(sys.argv[1:])))
elif mode == "plafond":
    plafond("opencode", "deepseek-v4.1-flash-free", "Free usage limit reached. Free models work in OpenCode")
    time.sleep(120)
elif mode == "plafond_go":
    plafond("opencode-go", "deepseek-v4.1-flash", "OpenCode Go usage limit reached (5-hour, resets in 42m).")
    time.sleep(120)
elif mode == "plafond_puis_sortie":
    plafond("opencode", "deepseek-v4.1-flash-free", "Free usage limit reached.")
    sys.exit(0)
elif mode == "plafond_autre_modele":
    plafond("opencode-go", "glm-5.4", "OpenCode Go usage limit reached (5-hour, resets in 42m).")
    time.sleep(3)
    evenement("STATUT: OK")
elif mode == "muet":
    time.sleep(120)
elif mode == "lent":
    for numero in range(6):
        print(json.dumps({"type": "step_start", "numero": numero}), flush=True)
        time.sleep(1)
    evenement("STATUT: OK")
'''


def pid_vivant(pid: int) -> bool:
    poignee = ctypes.windll.kernel32.OpenProcess(0x1000, False, pid)
    if not poignee:
        return False
    try:
        code = ctypes.c_ulong()
        return bool(ctypes.windll.kernel32.GetExitCodeProcess(poignee, ctypes.byref(code))) and code.value == 259
    finally:
        ctypes.windll.kernel32.CloseHandle(poignee)


@pytest.fixture
def milieu(tmp_path):
    """Racine, profil et faux opencode isoles dans tmp_path ; le lanceur reel est lance avec -Root."""
    racine = tmp_path / "projet"
    racine.mkdir()
    profil = tmp_path / "profil"
    journal = profil / ".local" / "share" / "opencode" / "log" / "opencode.log"
    journal.parent.mkdir(parents=True)
    journal.write_text('timestamp=x level=ERROR message="stream error" providerID=opencode '
                       'modelID=deepseek-v4.1-flash-free error.error="AI_APICallError: Free usage limit reached."\n',
                       encoding="utf-8")
    outils = tmp_path / "outils"
    outils.mkdir()
    (outils / "faux_opencode.py").write_text(FAUX, encoding="utf-8")
    (outils / "opencode.cmd").write_text(f'@"{sys.executable}" "%~dp0faux_opencode.py" %*\r\n', encoding="ascii")
    environnement = dict(os.environ)
    environnement.update({"PATH": str(outils) + os.pathsep + environnement["PATH"], "USERPROFILE": str(profil),
                          "FAUX_JOURNAL": str(journal), "FAUX_PID": str(tmp_path / "pid.txt")})
    environnement["PSModuleAnalysisCachePath"] = str(tmp_path / "cache_modules")
    return {"script": LANCEUR, "racine": racine, "profil": profil, "journal": journal,
            "env": environnement, "pid": tmp_path / "pid.txt", "travail": tmp_path}


def lancer(milieu, mode="ok", *options, delai=90):
    """Entree laissee ouverte : sans fermeture par le lanceur, le faux executant bloquerait en la lisant."""
    environnement = dict(milieu["env"], FAUX_MODE=mode)
    processus = subprocess.Popen(
        ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(milieu["script"]),
         "-Brief", "Brief d'essai", "-Name", "essai", "-Root", str(milieu["racine"]), *options],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=environnement,
        cwd=str(milieu["travail"]))
    debut = time.monotonic()
    try:
        processus.wait(timeout=delai)
    except subprocess.TimeoutExpired:
        subprocess.run(["taskkill", "/PID", str(processus.pid), "/T", "/F"], capture_output=True)
        pytest.fail(f"lanceur encore en cours apres {delai} s")
    rapports = list(milieu["racine"].rglob("rapport.md"))
    return {"code": processus.returncode, "duree": time.monotonic() - debut,
            "sortie": processus.stdout.read().decode("utf-8", "replace"),
            "erreurs": processus.stderr.read().decode("utf-8", "replace"),
            "rapport": rapports[0].read_text(encoding="utf-8") if len(rapports) == 1 else None}


def executant_arrete(milieu) -> bool:
    pid = int(milieu["pid"].read_text())
    for _ in range(50):
        if not pid_vivant(pid):
            return True
        time.sleep(0.1)
    return False


def test_entree_fermee_et_rapport(milieu):
    resultat = lancer(milieu)
    assert resultat["code"] == 0, resultat
    assert "STATUT: OK" in resultat["rapport"] and "ENTREE: 0" in resultat["rapport"]
    assert f"-m {DEFAUT}" in resultat["rapport"]


def test_plafond_lu_dans_le_journal_par_defaut(milieu):
    resultat = lancer(milieu, "plafond", "-Model", GRATUIT)
    assert resultat["code"] == 6, resultat
    assert resultat["duree"] < 30
    assert "STATUT: ECHEC" in resultat["rapport"] and "plafond d'usage atteint" in resultat["rapport"]
    assert "Free usage limit reached" in resultat["rapport"]
    assert "plafond" in resultat["erreurs"]
    assert executant_arrete(milieu)


def test_plafond_du_modele_go(milieu):
    resultat = lancer(milieu, "plafond_go")
    assert resultat["code"] == 6, resultat
    assert "OpenCode Go usage limit reached" in resultat["rapport"]
    assert executant_arrete(milieu)


def test_plafond_dans_un_journal_designe(milieu, tmp_path):
    journal = tmp_path / "autre.log"
    journal.write_text("", encoding="utf-8")
    milieu["env"]["FAUX_JOURNAL"] = str(journal)
    resultat = lancer(milieu, "plafond_go", "-JournalOpenCode", str(journal))
    assert resultat["code"] == 6, resultat


def test_plafond_puis_sortie_sans_rapport(milieu):
    resultat = lancer(milieu, "plafond_puis_sortie", "-Model", GRATUIT)
    assert resultat["code"] == 6, resultat
    assert "plafond d'usage atteint" in resultat["rapport"]


def test_plafond_ancien_ou_d_un_autre_modele_ignore(milieu):
    resultat = lancer(milieu, "plafond_autre_modele")
    assert resultat["code"] == 0, resultat
    assert "STATUT: OK" in resultat["rapport"]


def test_delai_sans_sortie(milieu):
    resultat = lancer(milieu, "muet", "-DelaiSansSortie", "4")
    assert resultat["code"] == 7, resultat
    assert resultat["duree"] < 40
    assert "aucune sortie pendant 4 s" in resultat["rapport"]
    assert executant_arrete(milieu)


def test_sortie_reguliere_ne_declenche_pas_le_delai(milieu):
    resultat = lancer(milieu, "lent", "-DelaiSansSortie", "4")
    assert resultat["code"] == 0, resultat
    assert "STATUT: OK" in resultat["rapport"]


def test_journal_absent_n_empeche_pas_le_lancement(milieu):
    milieu["journal"].unlink()
    resultat = lancer(milieu)
    assert resultat["code"] == 0, resultat


def test_essai_a_blanc(milieu):
    resultat = lancer(milieu, "ok", "-DryRun")
    assert resultat["code"] == 0, resultat
    assert resultat["sortie"].lstrip().startswith("@() | & ")
    assert f"'-m' '{DEFAUT}'" in resultat["sortie"]
    assert not milieu["pid"].exists()
    assert list(milieu["racine"].iterdir()) == []
