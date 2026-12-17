"""Avancement de la session : lecture des fichiers du studio, et declaration par l'orchestrateur.

Usage : python orchestrateur.py tache "<texte>" | tranche <N> <statut>
"""
import json
import os
import re
import subprocess
import sys
import unicodedata
from datetime import datetime
from pathlib import Path

from flask import Blueprint, Flask, abort, jsonify

from demandes import Demandes
from equipe import LIGNE_ZONE, activites
from etat import elements, lire
from stockage import ecrire_json

DONNEES = Path(__file__).resolve().parent / "donnees"
STATUTS = {"a_faire": "à faire", "en_cours": "en cours", "livree": "livrée", "integree": "intégrée",
           "controlee": "contrôlée"}
AGENTS = {"orchestrateur": "Orchestrateur", "design": "DESIGN", "codeur": "CODEUR", "testeur": "TESTEUR",
          "documentation": "DOCUMENTATION"}
LIGNE_JOURNAL = re.compile(r"^(\d{4}-\d{2}-\d{2} \d{2}:\d{2})\s*\|\s*([^|]+?)\s*\|\s*(.*)$")
TRANCHE = re.compile(r"\btranches? (\d+)(?: et (\d+))?\b", re.IGNORECASE)
NIVEAU_DEUX = 30
RESUME = 6
TITRE_TRANCHE = re.compile(r"^##\s+Tranches?\s+([0-9]+)\b")
MOT_DEFAUT = re.compile(r"défaut|gênant|mineur|bloquant|à traiter|à rendre", re.IGNORECASE)
ETIQUETTE = re.compile(r"^(?![-*|#0-9\s])[^.:]{0,60}:\s*$")


# Declaration

def declaration(donnees: Path) -> dict:
    try:
        valeur = json.loads((Path(donnees) / "orchestrateur.json").read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return {}
    return valeur if isinstance(valeur, dict) else {}


def declarer_tache(texte: str, donnees: Path = DONNEES) -> None:
    valeur = declaration(donnees)
    valeur["tache"] = {"texte": texte, "depuis": datetime.now().strftime("%Y-%m-%d %H:%M")}
    ecrire_json(Path(donnees) / "orchestrateur.json", valeur)


def declarer_tranche(numero: str, statut: str, donnees: Path = DONNEES) -> None:
    sans_accent = unicodedata.normalize("NFD", statut.strip().lower()).encode("ascii", "ignore").decode()
    cle = sans_accent.replace(" ", "_")
    if cle not in STATUTS or not numero.isdigit():
        raise ValueError(f"Attendu : tranche <N> <{' | '.join(STATUTS)}>")
    valeur = declaration(donnees)
    tranches = valeur.get("tranches")
    valeur["tranches"] = {**(tranches if isinstance(tranches, dict) else {}), str(int(numero)): cle}
    ecrire_json(Path(donnees) / "orchestrateur.json", valeur)


# Analyse

def journal(texte: str) -> list[dict]:
    lignes = (LIGNE_JOURNAL.match(ligne) for ligne in texte.splitlines())
    return [{"date": m[1], "type": m[2], "texte": m[3]} for m in lignes if m]


def attente(texte: str) -> dict | None:
    """Puces de la section « En attente de moi », rangees par sous-titre."""
    rubriques = {"decisions": [], "essais": [], "demandes": []}
    courante, dedans, trouvee = None, False, False
    for ligne in texte.splitlines():
        if ligne.startswith("## "):
            dedans = ligne[3:].strip().lower().startswith("en attente de moi")
            trouvee = trouvee or dedans
            continue
        if not dedans:
            continue
        puce = re.match(r"^(?:[-*]|\d+\.)\s+(.*)", ligne)
        if puce:
            if courante and puce[1].strip().lower() not in ("(aucune)", "(aucun)"):
                rubriques[courante].append(puce[1].strip())
        elif ligne.strip():
            debut = ligne.strip().lower()
            for prefixe, cle in (("décision", "decisions"), ("essai", "essais"), ("demande", "demandes")):
                if debut.startswith(prefixe):
                    courante = cle
    return rubriques if trouvee else None


def numeros_fichiers(dossier: Path, motif: str) -> dict[int, list[Path]]:
    trouves: dict[int, list[Path]] = {}
    for chemin in sorted(dossier.glob("*.md")) if dossier.is_dir() else []:
        lu = re.fullmatch(motif, chemin.name)
        for numero in (n for n in lu.groups() if n) if lu else ():
            trouves.setdefault(int(numero), []).append(chemin)
    return trouves


def briefs(racine: Path) -> dict[int, list[Path]]:
    return numeros_fichiers(racine / "CODEUR", r"brief_tranche(\d+)\.md")


MOTIF_BILAN = r"bilan_tranche([0-9]+)(?:_([0-9]+))?(?:_[^0-9].*)?\.md"


def bilans(racine: Path) -> dict[int, list[Path]]:
    """Par nom de fichier, et par titre « ## Tranche N » dans un bilan commun. Le bilan nomme vient en dernier."""
    nommes = numeros_fichiers(racine / "TESTEUR", MOTIF_BILAN)
    trouves: dict[int, list[Path]] = {}
    for chemin in sorted({c for liste in nommes.values() for c in liste}):
        for ligne in lire(chemin).splitlines():
            titre = TITRE_TRANCHE.match(ligne)
            if titre:
                numero = int(titre[1])
                if chemin not in trouves.get(numero, []) and chemin not in nommes.get(numero, []):
                    trouves.setdefault(numero, []).append(chemin)
    for numero, liste in nommes.items():
        trouves.setdefault(numero, []).extend(liste)
    return trouves


def commits(racine: Path) -> dict[int, dict]:
    """Dernier commit dont le titre cite la tranche."""
    try:
        sortie = subprocess.run(
            ["git", "-C", str(racine), "log", "--format=%h%x09%cI%x09%s"], capture_output=True, text=True,
            encoding="utf-8", errors="replace", timeout=10, env={**os.environ, "GIT_OPTIONAL_LOCKS": "0"},
        )
    except (OSError, subprocess.TimeoutExpired):
        return {}
    trouves: dict[int, dict] = {}
    for ligne in sortie.stdout.splitlines() if sortie.returncode == 0 else []:
        champs = ligne.split("\t", 2)
        if len(champs) != 3:
            continue
        for lu in TRANCHE.finditer(champs[2]):
            for numero in (n for n in lu.groups() if n):
                trouves.setdefault(int(numero), {"commit": champs[0], "date": champs[1], "message": champs[2]})
    return trouves


def titre_brief(chemin: Path) -> str:
    lignes = lire(chemin).strip().splitlines()
    return lignes[0].lstrip("# ").strip().removeprefix("Brief CODEUR — ") if lignes else ""


def resume_brief(chemin: Path) -> list[str]:
    lignes = [ligne.strip().lstrip("#- ").strip() for ligne in lire(chemin).strip().splitlines()[1:]]
    return [ligne for ligne in lignes if ligne][:RESUME]


def partie(chemin: Path, numero: int) -> str:
    """Ce qui, dans un bilan, concerne la tranche : un bilan commun a des sections « ## Tranche N »."""
    nom = re.fullmatch(MOTIF_BILAN, chemin.name)
    nommes = {int(n) for n in nom.groups() if n} if nom else set()
    gardees, section = [], None
    for ligne in lire(chemin).splitlines():
        if ligne.startswith(("# ", "## ")):
            titre = TITRE_TRANCHE.match(ligne)
            section = int(titre[1]) if titre else None
        if section == numero or (numero in nommes and (section is None or section in nommes)):
            gardees.append(ligne)
    return "\n".join(gardees)


def defauts_signales(texte: str) -> tuple[list[str], str]:
    """Titres des parties qui parlent de defauts (listes, tableaux ou prose), et leur premier element."""
    titres, premier, niveau, entete = [], "", 0, False
    for ligne in texte.splitlines():
        propre = ligne.strip()
        titre = re.match(r"^(#{2,6})\s+(.*)", propre)
        if titre or ETIQUETTE.match(ligne):
            nom = titre[2] if titre else propre.rstrip(" :")
            rang = len(titre[1]) if titre else 7
            if MOT_DEFAUT.search(nom) and "corrig" not in nom.lower() and not nom.lower().startswith("aucun"):
                titres.append(nom)
                niveau, entete = rang, False
            elif rang <= niveau or niveau == 7:
                niveau = 0
        elif niveau and propre and not premier:
            if propre.startswith("|"):
                if set(propre) <= set("|-: "):
                    entete = True
                    continue
                if not entete:
                    continue
                propre = " ".join(c.strip() for c in propre.strip("|").split("|"))
            premier = re.sub(r"^(?:[-*]|[0-9]+\.)\s+", "", propre).replace("**", "")
    return list(dict.fromkeys(titres)), premier


def controle(chemins: list[Path], numero: int) -> str:
    """Le bilan en une ligne. Une absence de defaut n'est jamais affirmee."""
    if not chemins:
        return ""
    titres, premier = defauts_signales(partie(chemins[-1], numero))
    if not titres:
        return "voir le bilan"
    resume = f"Signalé ({', '.join(titres)}) : {premier}" if premier else f"Signalé : {', '.join(titres)}"
    return f"{resume[:180].rstrip(' .')}. Voir le bilan."


def statut(numero: int, declares: dict, en_bilan: dict, en_commit: dict, codeur: dict) -> str:
    declare = declares.get(str(numero))
    if isinstance(declare, str) and declare in STATUTS:
        return declare
    if numero in en_bilan:
        return "controlee"
    if numero in en_commit:
        return "integree"
    travail = TRANCHE.search(str(codeur.get("tache", "")))
    return "en_cours" if travail and int(travail[1]) == numero and codeur.get("etat") == "en cours" else "a_faire"


def tranches(racine: Path, donnees: Path) -> list[dict] | None:
    connues = briefs(racine)
    if not connues:
        return None
    declares = declaration(donnees).get("tranches")
    declares = declares if isinstance(declares, dict) else {}
    en_bilan, en_commit = bilans(racine), commits(racine)
    codeur = activites(donnees).get("codeur")
    codeur = codeur if isinstance(codeur, dict) else {}
    resultat = []
    for numero in sorted(connues, reverse=True):
        cle = statut(numero, declares, en_bilan, en_commit, codeur)
        titre = titre_brief(connues[numero][0]) or f"Tranche {numero}"
        resultat.append({"numero": numero, "titre": titre, "statut": cle, "libelle": STATUTS[cle]})
    return resultat


def tache_courante(racine: Path, donnees: Path) -> dict | None:
    declaree = declaration(donnees).get("tache")
    if isinstance(declaree, dict) and declaree.get("texte"):
        return {"texte": str(declaree["texte"]), "depuis": str(declaree.get("depuis", ""))}
    roadmap = elements(lire(racine / "roadmap_dynamique.md"), "En cours")
    return {"texte": roadmap[0].replace("**", ""), "depuis": ""} if roadmap else None


def noms_agents(racine: Path, donnees: Path) -> dict[str, str]:
    """Agents connus, puis ceux des zones du projet et de l'activite declaree."""
    noms = dict(AGENTS)
    zones = [LIGNE_ZONE.match(x) for x in lire(Path(racine) / ".claude" / "zones.md").splitlines()]
    for alias in [z[1].lower() for z in zones if z] + list(activites(donnees)):
        if alias not in ("alias", "studio_jeux") and re.fullmatch(r"[a-z][\w-]{0,39}", alias):
            noms.setdefault(alias, alias.upper())
    return noms


def agents(racine: Path, donnees: Path) -> list[dict]:
    declarees = activites(donnees)
    resultat = []
    for alias, nom in noms_agents(racine, donnees).items():
        activite = declarees.get(alias)
        activite = activite if isinstance(activite, dict) else {}
        if alias == "orchestrateur" and not activite:
            tache = tache_courante(racine, donnees)
            activite = {"tache": tache["texte"], "etat": "en cours", "depuis": tache["depuis"]} if tache else {}
        resultat.append({"alias": alias, "nom": nom, "etat": str(activite.get("etat", "")),
                         "tache": str(activite.get("tache", "")), "depuis": str(activite.get("depuis", ""))})
    return resultat


def vue_ensemble(racine: Path, donnees: Path) -> dict:
    points = attente(lire(racine / "roadmap_dynamique.md"))
    return {
        "tache": tache_courante(racine, donnees),
        "agents": agents(racine, donnees),
        "attente": None if points is None else {cle: len(valeur) for cle, valeur in points.items()},
        "tranches": tranches(racine, donnees),
        "demandes": compte_demandes(donnees),
    }


def compte_demandes(donnees: Path) -> dict:
    en_attente = Demandes(donnees).en_attente()
    rangees = sum(1 for d in en_attente if d.get("rangee"))
    return {"urgentes": sum(1 for d in en_attente if d.get("priorite") == "urgent"), "rangees": rangees,
            "total": len(en_attente)}


def detail_tranche(racine: Path, donnees: Path, numero: int) -> dict | None:
    ligne = next((t for t in tranches(racine, donnees) or [] if t["numero"] == numero), None)
    if ligne is None:
        return None
    en_bilan = bilans(racine).get(numero, [])
    documents = [{"cle": f"brief-{numero}", "nom": "Brief"}]
    if en_bilan:
        documents.append({"cle": f"bilan-{numero}", "nom": "Bilan du TESTEUR"})
    return {**ligne, "resume": resume_brief(briefs(racine)[numero][0]), "commit": commits(racine).get(numero),
            "controle": controle(en_bilan, numero), "documents": documents}


def detail_attente(racine: Path) -> dict:
    manuels = lire(racine / "tests_manuels.md")
    return {
        "points": attente(lire(racine / "roadmap_dynamique.md")),
        "controles": [ligne[3:].strip() for ligne in manuels.splitlines() if ligne.startswith("## ")] or None,
        "documents": [{"cle": "roadmap", "nom": "Roadmap"}, {"cle": "tests-manuels", "nom": "Tests manuels"}],
    }


def detail_agent(racine: Path, donnees: Path, alias: str) -> dict | None:
    if alias not in noms_agents(racine, donnees):
        return None
    fiche = next(a for a in agents(racine, donnees) if a["alias"] == alias)
    lignes = journal(lire(racine / "_contexte" / "journal_session.md"))
    sections = None
    if alias == "orchestrateur":
        texte = lire(racine / "roadmap_dynamique.md")
        sections = [{"titre": titre, "elements": elements(texte, titre)}
                    for titre in ("En cours", "À faire", "Boîte d'entrée")]
    else:
        nom = re.compile(rf"\b{alias}\b", re.IGNORECASE)
        lignes = [x for x in lignes if nom.search(x["texte"])]
    documents = [{"cle": "journal", "nom": "Journal"}]
    if sections:
        documents.append({"cle": "roadmap", "nom": "Roadmap"})
    return {**fiche, "journal": lignes[-NIVEAU_DEUX:], "sections": sections, "documents": documents}


# Seules ces cles sont servies : aucun chemin n'est fourni par le client.
def document(racine: Path, cle: str) -> dict | None:
    fixes = {"roadmap": ("Roadmap", racine / "roadmap_dynamique.md"),
             "tests-manuels": ("Tests manuels", racine / "tests_manuels.md"),
             "journal": ("Journal de session", racine / "_contexte" / "journal_session.md")}
    if cle in fixes:
        titre, chemins = fixes[cle][0], [fixes[cle][1]]
    else:
        lu = re.fullmatch(r"(brief|bilan)-([0-9]{1,4})", cle)
        if not lu:
            return None
        numero = int(lu[2])
        chemins = (briefs if lu[1] == "brief" else bilans)(racine).get(numero, [])
        titre = f"{'Brief' if lu[1] == 'brief' else 'Bilan du TESTEUR'}, tranche {numero}"
    texte = "\n\n".join(t for t in (lire(c).strip() for c in chemins) if t)
    if not texte:
        return None
    if cle == "journal":
        texte = "\n".join(f"- **{x['date']}** ({x['type']}) {x['texte']}" for x in journal(texte)) or texte
    return {"titre": titre, "texte": texte}


def brancher_orchestrateur(app: Flask, racine: Path, donnees: Path) -> None:
    """A appeler apres la creation de l'application : les controles Host et Origin restent ceux de l'application."""
    routes = Blueprint("orchestrateur", __name__, url_prefix="/api/orchestrateur")
    racine = Path(racine)

    def rendre(valeur):
        if valeur is None:
            abort(404)
        return jsonify(valeur)

    @routes.get("")
    def ensemble():
        return jsonify(vue_ensemble(racine, donnees))

    @routes.get("/attente")
    def points():
        return jsonify(detail_attente(racine))

    @routes.get("/demandes")
    def demandes():
        # La file des urgences garde les repondues ; les autres n'y sont que tant qu'elles attendent.
        champs = ("id", "date", "texte", "resume", "priorite", "rangee", "ecran", "repondue")
        return jsonify([{c: d.get(c) for c in champs} for d in Demandes(donnees).toutes()
                        if d.get("priorite") == "urgent" or not d.get("repondue")])

    @routes.get("/tranches/<int:numero>")
    def tranche(numero):
        return rendre(detail_tranche(racine, donnees, numero))

    @routes.get("/agents/<alias>")
    def agent(alias):
        return rendre(detail_agent(racine, donnees, alias))

    @routes.get("/documents/<cle>")
    def source(cle):
        return rendre(document(racine, cle))

    app.register_blueprint(routes)


def main(arguments: list[str], donnees: Path = DONNEES) -> int:
    if len(arguments) == 2 and arguments[0] == "tache" and arguments[1].strip():
        declarer_tache(arguments[1].strip(), donnees)
        return 0
    if len(arguments) == 3 and arguments[0] == "tranche":
        try:
            declarer_tranche(arguments[1], arguments[2], donnees)
        except ValueError as erreur:
            print(erreur)
            return 2
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
