import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.request
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config

ANNONCE_DUREE_VIE = 1800.0
ATTENTE_VOIX = 600.0
PORTAIL_API = "http://127.0.0.1:4310/api/v1"
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def ecrire_demande(dossier, nom, donnees):
    dossier.mkdir(parents=True, exist_ok=True)
    temporaire = dossier / (nom + ".tmp")
    temporaire.write_text(json.dumps(donnees, ensure_ascii=False), encoding="utf-8")
    temporaire.replace(dossier / nom)


def python_console():
    courant = Path(sys.executable)
    return str(courant.with_name("python.exe") if os.name == "nt" else courant)


def annuler_synthese(erreurs):
    trouve = re.search(r"^id=(\w+)$", erreurs, re.MULTILINE)
    if trouve is None:
        return
    try:
        urllib.request.urlopen(urllib.request.Request(PORTAIL_API + "/demandes/" + trouve.group(1) + "/annuler", data=b"", method="POST"), timeout=10).close()
    except (OSError, ValueError):
        pass


def synthetiser(cfg, texte, destination, attente=ATTENTE_VOIX, pause=10.0):
    commande = [python_console(), str(cfg.portail), "voix.generer", "--session", cfg.session_gpu, "--prompt", texte, "--param", "moteur=piper"]
    limite = time.monotonic() + attente
    try:
        while True:
            restant = max(10, int(limite - time.monotonic()))
            resultat = subprocess.run(commande + ["--timeout", str(restant)], stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8", errors="replace",
                                      env=dict(os.environ, PYTHONIOENCODING="utf-8"), timeout=restant + 90, creationflags=NO_WINDOW)
            non_soumis = resultat.returncode in (1, 9) and re.search(r"^id=$", resultat.stderr, re.MULTILINE)
            if not non_soumis or time.monotonic() + pause >= limite:
                break
            time.sleep(pause)
        if resultat.returncode != 0:
            print("Synthese vocale en echec (code %d) : %s" % (resultat.returncode, resultat.stderr.strip()[-400:]), file=sys.stderr)
            if resultat.returncode == 5:
                annuler_synthese(resultat.stderr)
            return False
        for ligne in resultat.stdout.splitlines():
            if ligne.strip().lower().endswith(".wav"):
                shutil.copyfile(ligne.strip(), destination)
                return True
    except (OSError, subprocess.TimeoutExpired) as erreur:
        print("Synthese vocale impossible : " + str(erreur), file=sys.stderr)
        return False
    print("Synthese vocale sans fichier audio.", file=sys.stderr)
    return False


def annoncer(file_attente, texte, synthetiseur, attente=ATTENTE_VOIX):
    texte = " ".join(texte.split())
    if not texte:
        print("Annonce vide.", file=sys.stderr)
        return 1
    file_attente.mkdir(parents=True, exist_ok=True)
    identifiant = "%020d_%s" % (time.time_ns(), uuid.uuid4().hex[:8])
    audio = file_attente / (identifiant + ".wav")
    dite = synthetiseur(texte, audio, attente)
    ecrire_demande(file_attente, identifiant + ".json", {"id": identifiant, "texte": texte, "audio": audio.name if dite else "", "expire": time.time() + ANNONCE_DUREE_VIE})
    print("Annonce deposee%s ; jouee par le jeu lance avec --playtest (valable %d min)." % ("" if dite else " sans voix (sous-titre seul)", ANNONCE_DUREE_VIE // 60))
    return 0 if dite else 1


def main():
    parser = argparse.ArgumentParser(description="Depose une annonce vocale (voix Piper via le portail VertIA) que le jeu lance avec --playtest joue.")
    parser.add_argument("texte")
    parser.add_argument("--delai", type=float, default=ATTENTE_VOIX, help="attente maximale de la voix, en secondes")
    parser.add_argument("--sans-voix", action="store_true", help="sous-titre seul, aucun appel au portail")
    cfg, args = config.analyser(parser)
    if args.sans_voix:
        return annoncer(cfg.annonces, args.texte, lambda texte, audio, attente: False)
    return annoncer(cfg.annonces, args.texte, lambda texte, audio, attente: synthetiser(cfg, texte, audio, attente), args.delai)


if __name__ == "__main__":
    sys.exit(main())
