"""Ecoute d'une partie commentee : ne sort une ligne que lorsque le joueur appelle l'IA par son nom.

Chaque phrase transcrite est ajoutee au journal ; seules les phrases qui suivent un appel
(« Roberto ») sont ecrites sur la sortie, regroupees en une ligne par appel.
"""
import argparse
import json
import re
import subprocess
import sys
import time
import unicodedata
from pathlib import Path

DIRECT = Path(r"D:\ServOMorph\Jeux_Claude\_docs\playtests\direct")
NOMS = ("roberto", "oberto", "roberta", "roberte")


def normaliser(texte: str) -> str:
    sans = unicodedata.normalize("NFD", texte.lower())
    return "".join(c for c in sans if unicodedata.category(c) != "Mn")


def appelle(texte: str, noms=NOMS) -> bool:
    mots = re.findall(r"[a-z]+", normaliser(texte))
    return any(m in noms for m in mots)


class Filtre:
    """Ouvre une fenetre a chaque appel ; les phrases recues pendant la fenetre sont gardees."""

    def __init__(self, suite: float = 12.0, maxi: float = 40.0, noms=NOMS):
        self.suite, self.maxi, self.noms = suite, maxi, noms
        self.phrases: list[str] = []
        self.debut = self.dernier = None
        self.appels = self.total = 0

    def recevoir(self, instant: float, texte: str) -> None:
        self.total += 1
        if self.debut is None:
            if not appelle(texte, self.noms):
                return
            self.debut = instant
            self.appels += 1
        self.phrases.append(texte)
        self.dernier = instant

    def vider(self, instant: float, force: bool = False) -> str | None:
        if self.debut is None:
            return None
        if not force and instant - self.dernier < self.suite and instant - self.debut < self.maxi:
            return None
        ligne = " ".join(self.phrases)
        self.phrases, self.debut, self.dernier = [], None, None
        return ligne


def derniere_session(racine: Path) -> Path | None:
    dossiers = [p for p in racine.iterdir() if p.is_dir()] if racine.is_dir() else []
    return max(dossiers, key=lambda p: p.stat().st_mtime) if dossiers else None


def lire(chemin: Path) -> str:
    try:
        donnees = json.loads(chemin.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return ""
    return " ".join(str(donnees.get("texte", "")).split()) if isinstance(donnees, dict) else ""


def tourne(image: str) -> bool:
    try:
        sortie = subprocess.run(["tasklist", "/NH", "/FI", "IMAGENAME eq " + image], capture_output=True).stdout
    except OSError:
        return True
    return image.lower().encode() in sortie.lower()


def main() -> int:
    analyse = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    analyse.add_argument("--racine", type=Path, default=DIRECT)
    analyse.add_argument("--journal", type=Path, required=True, help="toutes les phrases, une par ligne")
    analyse.add_argument("--suite", type=float, default=12.0, help="silence, en secondes, qui clot un appel")
    analyse.add_argument("--processus", default="NuitCendree.exe")
    analyse.add_argument("--depuis", type=float, default=None)
    args = analyse.parse_args()
    depuis = time.time() if args.depuis is None else args.depuis
    filtre, vus, session, vu_jeu, controle = Filtre(args.suite), set(), None, False, 0.0
    args.journal.parent.mkdir(parents=True, exist_ok=True)
    while True:
        courante = derniere_session(args.racine)
        if courante is not None and courante != session:
            session, vus = courante, set()
        if session is not None:
            for chemin in sorted(session.glob("*.json")):
                if chemin.name in vus or chemin.stat().st_mtime < depuis:
                    continue
                vus.add(chemin.name)
                texte = lire(chemin)
                if texte:
                    with args.journal.open("a", encoding="utf-8") as sortie:
                        sortie.write("%s | %s\n" % (time.strftime("%H:%M:%S"), texte))
                    filtre.recevoir(time.time(), texte)
        ligne = filtre.vider(time.time())
        if ligne:
            print("ROBERTO | " + ligne, flush=True)
        if time.time() - controle > 15:
            controle = time.time()
            if tourne(args.processus):
                vu_jeu = True
            elif vu_jeu:
                ligne = filtre.vider(time.time(), force=True)
                if ligne:
                    print("ROBERTO | " + ligne, flush=True)
                print("FIN | jeu ferme ; %d phrases, %d appels ; journal : %s" % (filtre.total, filtre.appels, args.journal), flush=True)
                return 0
        time.sleep(0.5)


if __name__ == "__main__":
    sys.exit(main())
