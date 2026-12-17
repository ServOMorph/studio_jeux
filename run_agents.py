"""Relance les agents permanents du studio, chacun dans une nouvelle fenêtre PowerShell.

Usage :
  python run_agents.py --liste
  python run_agents.py [--sauf id1,id2] [--seulement id1,id2] [--essai]
  python run_agents.py --nom "<nom>" --consigne "<consigne>" [--modele sonnet] [--dossier <dossier>]
                       [--atelier <nom>] [--essai]
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

REGISTRE = Path(__file__).resolve().parent / "_docs" / "agents_permanents.json"
NETTOYAGE = (
    "Get-ChildItem Env: | ? { $_.Name -like 'CLAUDE*' } | % { Remove-Item ('Env:' + $_.Name) }; "
    "foreach ($sc in 'Machine','User') { [Environment]::GetEnvironmentVariables($sc).GetEnumerator() | "
    "? { $_.Key -like 'CLAUDE*' } | % { Set-Item ('Env:' + $_.Key) $_.Value } }; "
)


def lire_registre(chemin: Path = REGISTRE) -> list[dict]:
    donnees = json.loads(chemin.read_text(encoding="utf-8"))
    return [a for a in donnees.get("agents", []) if isinstance(a, dict) and a.get("id")]


def apostrophes(texte: str) -> str:
    return texte.replace("'", "''")


def commande(agent: dict) -> str:
    modele = f"--model {agent['modele']} " if agent.get("modele") else ""
    return (
        NETTOYAGE
        + f"Set-Location '{apostrophes(agent['dossier'])}'; "
        + f"claude {modele}--remote-control '{apostrophes(agent['nom'])}' '{apostrophes(agent['consigne'])}'"
    )


def choisir(agents: list[dict], sauf: set[str], seulement: set[str]) -> list[dict]:
    retenus = []
    for agent in agents:
        if seulement:
            if agent["id"] in seulement:
                retenus.append(agent)
        elif agent.get("actif") and agent["id"] not in sauf:
            retenus.append(agent)
    return retenus


class AtelierRefuse(RuntimeError):
    pass


def creer_atelier(nom: str) -> Path:
    """Copie outils/studio dans CODEUR/atelier_<nom>/studio, sans caches ni captures."""
    racine = Path(__file__).resolve().parent
    cible = racine / "CODEUR" / f"atelier_{nom}" / "studio"
    if cible.exists():
        raise FileExistsError(f"atelier déjà présent : {cible}")
    etat = subprocess.run(["git", "-C", str(racine), "status", "--porcelain", "--untracked-files=all",
                           "--", "outils/studio"], capture_output=True, text=True, encoding="utf-8",
                          errors="replace", check=False, env={**os.environ, "GIT_OPTIONAL_LOCKS": "0"})
    if etat.returncode == 0 and etat.stdout.strip():
        raise AtelierRefuse("outils/studio a des modifications non commitées : commiter avant de créer "
                            "l'atelier, sinon elles passeraient pour son travail\n" + etat.stdout.rstrip())
    shutil.copytree(racine / "outils" / "studio", cible,
                    ignore=shutil.ignore_patterns("__pycache__", "captures", ".pytest_cache"))
    base = subprocess.run(["git", "-C", str(racine), "rev-parse", "HEAD"], capture_output=True, text=True, check=False)
    if base.returncode == 0 and base.stdout.strip():
        (cible / ".base_atelier").write_text(base.stdout.strip() + "\n", encoding="utf-8")
    return cible


def ouvrir(agent: dict) -> None:
    subprocess.Popen(
        ["powershell", "-NoProfile", "-Command",
         "Start-Process powershell -ArgumentList '-NoExit','-Command','"
         + apostrophes(commande(agent)) + "'"],
    )


def ensemble(valeur: str) -> set[str]:
    return {v.strip() for v in valeur.split(",") if v.strip()}


def main() -> int:
    analyse = argparse.ArgumentParser(description="Relance les agents permanents du studio.")
    analyse.add_argument("--liste", action="store_true")
    analyse.add_argument("--sauf", default="")
    analyse.add_argument("--seulement", default="")
    analyse.add_argument("--essai", action="store_true")
    analyse.add_argument("--nom", default="")
    analyse.add_argument("--consigne", default="")
    analyse.add_argument("--modele", default="sonnet")
    analyse.add_argument("--dossier", default=str(Path(__file__).resolve().parent))
    analyse.add_argument("--atelier", default="")
    options = analyse.parse_args()
    if options.nom or options.consigne:
        if not (options.nom and options.consigne):
            print("--nom et --consigne vont ensemble", file=sys.stderr)
            return 2
        if options.atelier and not options.atelier.replace("_", "").isalnum():
            print("--atelier : lettres, chiffres et tirets bas seulement", file=sys.stderr)
            return 2
        if not Path(options.dossier).is_dir():
            print(f"dossier introuvable : {options.dossier}", file=sys.stderr)
            return 2
        libre = {"id": "libre", "nom": options.nom, "consigne": options.consigne,
                 "modele": options.modele, "dossier": options.dossier}
        if options.essai:
            print(commande(libre))
            return 0
        if options.atelier:
            try:
                print(f"atelier : {creer_atelier(options.atelier)}")
            except (FileExistsError, AtelierRefuse) as erreur:
                print(str(erreur), file=sys.stderr)
                return 2
        ouvrir(libre)
        print(f"lancé ({options.nom}, {options.modele})")
        return 0
    agents = lire_registre()
    if options.liste:
        for agent in agents:
            etat = "actif" if agent.get("actif") else "en réserve"
            print(f"{agent['id']:<14} {etat:<11} {agent['nom']} ({agent['dossier']})")
        return 0
    connus = {a["id"] for a in agents}
    inconnus = (ensemble(options.sauf) | ensemble(options.seulement)) - connus
    if inconnus:
        print("Identifiants inconnus : " + ", ".join(sorted(inconnus)), file=sys.stderr)
        return 2
    for agent in choisir(agents, ensemble(options.sauf), ensemble(options.seulement)):
        if not Path(agent["dossier"]).is_dir():
            print(f"{agent['id']} : dossier introuvable, non lancé ({agent['dossier']})")
            continue
        if options.essai:
            print(f"{agent['id']} : {commande(agent)}")
            continue
        ouvrir(agent)
        print(f"{agent['id']} : lancé ({agent['nom']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
