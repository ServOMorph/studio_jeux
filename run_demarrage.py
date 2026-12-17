"""Relance du studio a l'ouverture de Windows (mission Com SV).

N'ouvre que la session principale « Studio Jeux » : c'est elle qui, par /start et
_contexte/on_start.md, relance les autres agents selon les quotas et les consignes.
Usage : python run_demarrage.py [--attente 90] [--essai]
"""
import argparse
import json
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

RACINE = Path(__file__).resolve().parent
JOURNAL = RACINE / "_contexte" / "demarrage.log"
RYTHME = Path.home() / ".codex" / "etat_rythme.json"
NIVEAUX_BLOQUANTS = {"ARRETER"}


def noter(texte: str) -> None:
    JOURNAL.parent.mkdir(parents=True, exist_ok=True)
    with JOURNAL.open("a", encoding="utf-8") as sortie:
        sortie.write(f"{datetime.now():%Y-%m-%d %H:%M} | {texte}\n")
    print(texte)


def niveau_claude(chemin: Path = RYTHME, maintenant: datetime | None = None) -> str:
    """Niveau du service claude, ou « INCONNU » si le fichier manque ou est perime."""
    try:
        etat = json.loads(chemin.read_text(encoding="utf-8"))
        genere = datetime.fromisoformat(str(etat["genere_le"]).replace("Z", "+00:00"))
        age = ((maintenant or datetime.now(timezone.utc)) - genere).total_seconds()
        if age > float(etat.get("valide_s", 1200)):
            return "INCONNU"
        return str(etat["niveaux"]["claude"]).upper()
    except (OSError, ValueError, KeyError, TypeError):
        return "INCONNU"


def session_presente() -> bool:
    """Vrai si une session lancee par run_agents.py porte deja le nom « Studio Jeux »."""
    commande = ("Get-CimInstance Win32_Process -Filter \"Name='claude.exe' or Name='node.exe' or Name='powershell.exe'\" "
                "| ? { $_.CommandLine -match \"--remote-control 'Studio Jeux'\" -and $_.CommandLine -notmatch 'Get-CimInstance' } "
                "| measure | % Count")
    try:
        sortie = subprocess.run(["powershell", "-NoProfile", "-Command", commande],
                                capture_output=True, text=True, timeout=30).stdout.strip()
        return sortie.isdigit() and int(sortie) > 0
    except (OSError, subprocess.SubprocessError):
        return False


def main() -> int:
    analyse = argparse.ArgumentParser(description="Relance du studio a l'ouverture de Windows.")
    analyse.add_argument("--attente", type=int, default=90)
    analyse.add_argument("--essai", action="store_true")
    options = analyse.parse_args()
    if not options.essai:
        time.sleep(max(0, options.attente))
    niveau = niveau_claude()
    if niveau in NIVEAUX_BLOQUANTS:
        noter(f"non relance : niveau Claude {niveau}")
        return 0
    if session_presente():
        noter("non relance : une session « Studio Jeux » est deja ouverte")
        return 0
    commande = [sys.executable, str(RACINE / "run_agents.py"), "--seulement", "fable"]
    if options.essai:
        commande.append("--essai")
    resultat = subprocess.run(commande, cwd=str(RACINE), capture_output=True, text=True)
    noter(f"relance de la session « Studio Jeux » (niveau Claude {niveau}) : code {resultat.returncode}")
    if options.essai:
        print(resultat.stdout.strip()[-400:])
    return resultat.returncode


if __name__ == "__main__":
    sys.exit(main())
