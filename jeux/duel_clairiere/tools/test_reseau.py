import subprocess
import sys
import time
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
GODOT = "D:/Godot/godot_console.exe"
DELAI = 120
JOURNAUX = RACINE / "build" / "journaux"


def lancer(nom, arguments):
    JOURNAUX.mkdir(parents=True, exist_ok=True)
    fichier = open(JOURNAUX / (nom + ".log"), "w", encoding="utf-8", errors="replace")
    processus = subprocess.Popen([GODOT, "--headless", "--path", RACINE.as_posix(), "--"] + arguments,
                                 stdout=fichier, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, cwd=RACINE.as_posix())
    return processus, fichier


def main():
    vitesse = sys.argv[1] if len(sys.argv) > 1 else "3"
    perso_hote = sys.argv[2] if len(sys.argv) > 2 else "paladin"
    perso_client = sys.argv[3] if len(sys.argv) > 3 else "erika"
    commun = ["--bot", "--quitter-fin", "--jauge-pleine", "--vitesse=" + vitesse]
    debut = time.time()
    hote, fichier_hote = lancer("hote", ["--heberger", "--perso=" + perso_hote] + commun)
    time.sleep(2.0)
    client, fichier_client = lancer("client", ["--rejoindre=127.0.0.1", "--perso=" + perso_client] + commun)
    depasse = False
    while hote.poll() is None or client.poll() is None:
        if time.time() - debut > DELAI:
            depasse = True
            hote.kill()
            client.kill()
            break
        time.sleep(0.5)
    hote.wait()
    client.wait()
    fichier_hote.close()
    fichier_client.close()
    resultats = {}
    erreurs = False
    for nom, processus in (("hote", hote), ("client", client)):
        texte = (JOURNAUX / (nom + ".log")).read_text(encoding="utf-8", errors="replace")
        lignes = texte.splitlines()
        utiles = [l for l in lignes if l.startswith(("RESULTAT_MATCH", "MANCHE_FIN", "STATS", "ERREUR", "RETOUR_ACCUEIL")) or "SCRIPT ERROR" in l]
        print("--- " + nom + " (code " + str(processus.returncode) + ")")
        print("\n".join(utiles[:20]))
        erreurs = erreurs or "SCRIPT ERROR" in texte
        finales = [l for l in lignes if l.startswith("RESULTAT_MATCH")]
        resultats[nom] = finales[-1].split(" moi=")[0] if finales else ""
    ok = (not depasse and resultats["hote"] != "" and resultats["hote"] == resultats["client"]
          and not erreurs and hote.returncode == 0 and client.returncode == 0)
    print("TEST_RESEAU " + ("REUSSI" if ok else "ECHEC") + (" DELAI_DEPASSE" if depasse else "") + " duree=%.0fs" % (time.time() - debut))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
