import os
import re
import subprocess
from pathlib import Path

PUCE = re.compile(r"^(?:[-*]|\d+\.)\s+(.*)")


def lire(chemin: Path) -> str:
    try:
        return chemin.read_text(encoding="utf-8-sig", errors="replace")
    except OSError:
        return ""


def elements(texte: str, titre: str) -> list[str]:
    trouves, dedans = [], False
    for ligne in texte.splitlines():
        if ligne.startswith("## "):
            dedans = ligne[3:].strip().lower().startswith(titre.lower())
        elif dedans:
            puce = PUCE.match(ligne)
            if puce:
                trouves.append(puce.group(1).strip())
    return trouves


def sections(texte: str, filtre: str = "") -> list[dict]:
    resultat, courante = [], None
    for ligne in texte.splitlines():
        if ligne.startswith("## "):
            titre = ligne[3:].strip()
            courante = {"titre": titre, "texte": []} if filtre.lower() in titre.lower() else None
            if courante:
                resultat.append(courante)
        elif courante:
            courante["texte"].append(ligne)
    return [{"titre": s["titre"], "texte": "\n".join(s["texte"]).strip()} for s in resultat]


def dernier_commit(dossier: Path) -> str:
    if not dossier.is_dir():
        return ""
    try:
        sortie = subprocess.run(
            ["git", "-C", str(dossier), "log", "-1", "--format=%cI", "--", "."],
            capture_output=True, text=True, timeout=10,
            env={**os.environ, "GIT_OPTIONAL_LOCKS": "0"},
        )
    except (OSError, subprocess.TimeoutExpired):
        return ""
    return sortie.stdout.strip() if sortie.returncode == 0 else ""


def version(dossier: Path) -> dict:
    try:
        sortie = subprocess.run(
            ["git", "-C", str(dossier), "log", "-1", "--format=%cI %h", "--", "."],
            capture_output=True, text=True, timeout=10,
            env={**os.environ, "GIT_OPTIONAL_LOCKS": "0"},
        )
    except (OSError, subprocess.TimeoutExpired):
        return {}
    champs = sortie.stdout.split()
    return {"date": champs[0], "commit": champs[1]} if sortie.returncode == 0 and len(champs) == 2 else {}


def etat_projet(projet: dict, avec_commit: bool = True) -> dict:
    dossier = Path(projet["dossier"])
    fichiers = projet.get("etat", {})

    def contenu(nom: str) -> str:
        return lire(dossier / nom) if nom else ""

    a_faire = []
    for nom in fichiers.get("roadmaps", []):
        texte = contenu(nom)
        if texte:
            a_faire = elements(texte, "À faire")
            break
    return {
        "dossier_present": dossier.is_dir(),
        "dernier_commit": dernier_commit(dossier) if avec_commit else "",
        "actions": elements(contenu(fichiers.get("signals", "")), "Actions ouvertes"),
        "a_faire": a_faire,
        "tests_manuels": sections(contenu(fichiers.get("tests_manuels", "")), fichiers.get("filtre_tests_manuels", "")),
    }
