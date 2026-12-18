"""Sauvegarde de reprise automatique de l'equipe."""
import argparse
import http.client
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit

SOURCE_QUOTAS = "http://127.0.0.1:4000/api/quotas"
DELAI_QUOTAS = 3
GARDER = 30
LIGNES_STATUT = 60
LIGNES_ROADMAP = 40
LIGNES_AGENTS = 5
RUNS_AFFICHES = 8


class _SansRedirection(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def maintenant() -> datetime:
    return datetime.now()


def racine_defaut() -> Path:
    return Path(__file__).resolve().parents[2]


def _url_locale(url: str) -> bool:
    try:
        morceaux = urlsplit(url)
        morceaux.port
    except ValueError:
        return False
    return morceaux.scheme == "http" and morceaux.hostname == "127.0.0.1"


def lire_quotas() -> dict | None:
    if not _url_locale(SOURCE_QUOTAS):
        return None
    ouvreur = urllib.request.build_opener(urllib.request.ProxyHandler({}), _SansRedirection())
    requete = urllib.request.Request(SOURCE_QUOTAS, method="GET", headers={"Accept": "application/json"})
    try:
        with ouvreur.open(requete, timeout=DELAI_QUOTAS) as reponse:
            if getattr(reponse, "status", 200) != 200:
                return None
            brut = reponse.read(512 * 1024 + 1)
    except (OSError, ValueError, http.client.HTTPException, urllib.error.URLError):
        return None
    if len(brut) > 512 * 1024:
        return None
    try:
        valeur = json.loads(brut.decode("utf-8-sig"))
    except (UnicodeDecodeError, ValueError):
        return None
    return valeur if isinstance(valeur, dict) else None


def _services(donnees: dict) -> list[dict]:
    source = donnees.get("services")
    if isinstance(source, list):
        return [element for element in source if isinstance(element, dict)]
    if isinstance(source, dict):
        return [{"nom": nom, **element} for nom, element in source.items() if isinstance(element, dict)]
    return []


def resumer_quotas() -> str:
    donnees = lire_quotas()
    if not isinstance(donnees, dict):
        return "quotas indisponibles"
    services = _services(donnees)
    if not services:
        return "quotas indisponibles"
    lignes = []
    for service in services:
        nom = str(service.get("nom") or "inconnu")
        niveau = str(service.get("niveau") or "inconnu")
        mesures = service.get("mesures")
        pourcentages = []
        if isinstance(mesures, dict):
            for cle, mesure in mesures.items():
                if isinstance(mesure, dict):
                    valeur = mesure.get("pourcent")
                    if isinstance(valeur, (int, float)) and not isinstance(valeur, bool):
                        pourcentages.append(f"{cle} {valeur:g} %")
                elif isinstance(mesure, (int, float)) and not isinstance(mesure, bool):
                    pourcentages.append(f"{cle} {mesure:g} %")
        morceaux = [f"{nom} : {niveau}"]
        if pourcentages:
            morceaux.append(" ; ".join(pourcentages))
        erreur = service.get("erreur")
        if erreur:
            morceaux.append(f"erreur {erreur}")
        lignes.append("- " + " ; ".join(morceaux))
    return "\n".join(lignes)


def _git(racine: Path, arguments: list[str]) -> tuple[int, str]:
    try:
        resultat = subprocess.run(
            ["git", "-C", str(racine), *arguments],
            capture_output=True,
            timeout=10,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return 1, ""
    sortie = resultat.stdout.decode("utf-8", errors="replace")
    if resultat.returncode != 0:
        sortie = sortie or resultat.stderr.decode("utf-8", errors="replace")
    return resultat.returncode, sortie.strip("\r\n")


def _section_quotas() -> list[str]:
    lignes = ["## Quotas", ""]
    try:
        texte = resumer_quotas()
    except Exception:
        texte = "quotas indisponibles"
    lignes.append(texte if texte else "quotas indisponibles")
    lignes.append("")
    return lignes


def _section_git(racine: Path) -> list[str]:
    lignes = ["## Git", ""]
    code, branche = _git(racine, ["rev-parse", "--abbrev-ref", "HEAD"])
    lignes.append(f"- Branche : {branche}" if code == 0 and branche else "- Branche : indisponible")
    code, commit = _git(racine, ["log", "-1", "--oneline"])
    lignes.append(f"- Dernier commit : {commit}" if code == 0 and commit else "- Dernier commit : indisponible")
    code, statut = _git(racine, ["status", "--short"])
    if code != 0:
        lignes.append("- Statut : indisponible")
    else:
        entrees = [ligne for ligne in statut.splitlines() if ligne]
        if not entrees:
            lignes.append("- Statut : propre")
        else:
            lignes.append("- Statut :")
            for ligne in entrees[:LIGNES_STATUT]:
                lignes.append(f"  {ligne}")
            omises = len(entrees) - LIGNES_STATUT
            if omises > 0:
                lignes.append(f"  ... {omises} lignes omises")
    lignes.append("")
    return lignes


def _sections_roadmap(texte: str) -> list[str]:
    lignes = texte.splitlines()
    resultat = []
    motifs = (("En cours", re.compile(r"\ben cours\b", re.IGNORECASE)),
              ("À faire", re.compile(r"\b[àa] faire\b", re.IGNORECASE)))
    for intitule, motif in motifs:
        depart = None
        for index, ligne in enumerate(lignes):
            if ligne.startswith("## ") and motif.search(ligne[3:]):
                depart = index
                break
        if depart is None:
            resultat.append(f"Section « {intitule} » absente.")
            continue
        fin = len(lignes)
        for index in range(depart + 1, len(lignes)):
            if lignes[index].startswith("## "):
                fin = index
                break
        bloc = lignes[depart:fin]
        while bloc and not bloc[-1].strip():
            bloc.pop()
        resultat.extend(bloc[:LIGNES_ROADMAP])
        if len(bloc) > LIGNES_ROADMAP:
            resultat.append(f"... {len(bloc) - LIGNES_ROADMAP} lignes omises")
    return resultat


def _section_roadmap(racine: Path) -> list[str]:
    lignes = ["## Roadmap", ""]
    chemin = racine / "roadmap_dynamique.md"
    try:
        texte = chemin.read_text(encoding="utf-8", errors="replace")
    except FileNotFoundError:
        lignes.append("roadmap_dynamique.md absent.")
    except OSError as erreur:
        lignes.append(f"roadmap_dynamique.md illisible : {erreur}.")
    else:
        lignes.extend(_sections_roadmap(texte))
    lignes.append("")
    return lignes


def _texte_journal(chemin: Path) -> str | None:
    try:
        return chemin.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None


def _section_agents(racine: Path) -> list[str]:
    lignes = ["## Agents", ""]
    chemin = racine / "_docs" / "agents_permanents.json"
    try:
        brut = chemin.read_text(encoding="utf-8", errors="replace")
        donnees = json.loads(brut)
    except FileNotFoundError:
        lignes.append("agents_permanents.json absent.")
        lignes.append("")
        return lignes
    except (OSError, ValueError) as erreur:
        lignes.append(f"agents_permanents.json illisible : {erreur}.")
        lignes.append("")
        return lignes
    if isinstance(donnees, dict):
        entrees = donnees.get("agents")
    else:
        entrees = donnees
    if not isinstance(entrees, list):
        lignes.append("agents_permanents.json : liste d'agents absente.")
        lignes.append("")
        return lignes
    if not entrees:
        lignes.append("Aucun agent enregistré.")
        lignes.append("")
        return lignes
    for entree in entrees:
        if not isinstance(entree, dict):
            continue
        identifiant = str(entree.get("id") or "inconnu")
        nom = str(entree.get("nom") or identifiant)
        dossier = entree.get("dossier")
        actif = entree.get("actif")
        etat = "actif" if actif else "inactif"
        lignes.append(f"### {nom} ({identifiant}) — {etat}")
        if not isinstance(dossier, str) or not dossier:
            lignes.append("- pas de journal")
            continue
        texte = _texte_journal(Path(dossier) / "_contexte" / "journal_session.md")
        if texte is None:
            lignes.append("- pas de journal")
            continue
        contenu = texte.splitlines()
        reprise = None
        for ligne in contenu:
            if "REPRISE" in ligne:
                reprise = ligne
        if reprise is not None:
            lignes.append(f"- REPRISE : {reprise}")
        for ligne in contenu[-LIGNES_AGENTS:]:
            lignes.append(f"- {ligne}")
    lignes.append("")
    return lignes


def _section_delegations(racine: Path) -> list[str]:
    lignes = ["## Délégations", ""]
    dossier = racine / "_codex" / "runs"
    try:
        sous_dossiers = [entree for entree in dossier.iterdir() if entree.is_dir()]
    except FileNotFoundError:
        lignes.append("_codex/runs absent.")
    except OSError as erreur:
        lignes.append(f"_codex/runs illisible : {erreur}.")
    else:
        if not sous_dossiers:
            lignes.append("Aucun run.")
        for sous_dossier in sorted(sous_dossiers, key=lambda p: p.name, reverse=True)[:RUNS_AFFICHES]:
            rapport = "rapport présent" if (sous_dossier / "rapport.md").is_file() else "rapport absent"
            lignes.append(f"- {sous_dossier.name} : {rapport}")
    lignes.append("")
    return lignes


def _section_reprise_generale(racine: Path) -> list[str]:
    lignes = ["## Point de reprise général", ""]
    chemin = racine / "_contexte" / "reprise_equipe.md"
    try:
        texte = chemin.read_text(encoding="utf-8", errors="replace")
    except FileNotFoundError:
        lignes.append("reprise_equipe.md absent.")
    except OSError as erreur:
        lignes.append(f"reprise_equipe.md illisible : {erreur}.")
    else:
        lignes.extend(texte.splitlines())
    lignes.append("")
    return lignes


def composer(racine: Path, instant: datetime) -> str:
    lignes = [f"# Reprise du {instant.strftime('%Y-%m-%d %H:%M:%S')}", ""]
    lignes.extend(_section_quotas())
    lignes.extend(_section_git(racine))
    lignes.extend(_section_roadmap(racine))
    lignes.extend(_section_agents(racine))
    lignes.extend(_section_delegations(racine))
    lignes.extend(_section_reprise_generale(racine))
    return "\n".join(lignes).rstrip("\n") + "\n"


def _ecrire_atomique(chemin: Path, contenu: str) -> None:
    chemin.parent.mkdir(parents=True, exist_ok=True)
    descripteur, temporaire = tempfile.mkstemp(dir=str(chemin.parent), prefix=".tmp_", suffix=".md")
    try:
        with os.fdopen(descripteur, "w", encoding="utf-8", errors="replace", newline="\n") as fichier:
            fichier.write(contenu)
            fichier.flush()
            os.fsync(fichier.fileno())
        os.replace(temporaire, chemin)
    except BaseException:
        try:
            os.unlink(temporaire)
        except OSError:
            pass
        raise


def _rotation(dossier: Path) -> None:
    instantanes = sorted(dossier.glob("reprise_*.md"), key=lambda p: p.name, reverse=True)
    for ancien in instantanes[GARDER:]:
        try:
            ancien.unlink()
        except OSError:
            pass


def ecrire(racine: Path) -> Path:
    racine = Path(racine)
    instant = maintenant()
    contenu = composer(racine, instant)
    dossier = racine / "_contexte" / "reprises"
    chemin = dossier / f"reprise_{instant.strftime('%Y%m%d_%H%M%S')}.md"
    _ecrire_atomique(chemin, contenu)
    _ecrire_atomique(dossier / "derniere.md", contenu)
    _rotation(dossier)
    return chemin


def relever_systeme(racine: Path) -> None:
    """Releve des sessions et des fenetres, s'il existe ; un echec ne casse pas la boucle."""
    script = Path(racine) / "run_systeme.py"
    if not script.is_file():
        return
    try:
        subprocess.run([sys.executable, "-X", "utf8", str(script), "relever"], cwd=str(racine),
                       capture_output=True, timeout=120, check=False)
    except (OSError, subprocess.SubprocessError):
        pass


def lire(racine: Path) -> str | None:
    chemin = Path(racine) / "_contexte" / "reprises" / "derniere.md"
    try:
        return chemin.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None


def _analyser(arguments: list[str] | None) -> argparse.Namespace:
    parent = argparse.ArgumentParser(add_help=False)
    parent.add_argument("--racine", default=None)
    analyseur = argparse.ArgumentParser(prog="reprise.py")
    analyseur.add_argument("--racine", dest="racine_globale", default=None)
    sous = analyseur.add_subparsers(dest="commande", required=True)
    ecrire_cmd = sous.add_parser("ecrire", parents=[parent])
    ecrire_cmd.set_defaults(action="ecrire")
    boucle_cmd = sous.add_parser("boucle", parents=[parent])
    boucle_cmd.add_argument("--minutes", type=int, default=15)
    boucle_cmd.set_defaults(action="boucle")
    lire_cmd = sous.add_parser("lire", parents=[parent])
    lire_cmd.set_defaults(action="lire")
    return analyseur.parse_args(arguments)


def main(arguments: list[str] | None = None) -> int:
    options = _analyser(arguments)
    racine_option = options.racine or options.racine_globale
    racine = Path(racine_option) if racine_option else racine_defaut()
    action = getattr(options, "action", None) or options.commande
    if action == "ecrire":
        chemin = ecrire(racine)
        print(chemin)
        return 0
    if action == "lire":
        contenu = lire(racine)
        if contenu is None:
            print("Aucune reprise enregistrée.")
        else:
            sys.stdout.write(contenu)
        return 0
    if action == "boucle":
        minutes = options.minutes
        if minutes is None or minutes < 5:
            print("Intervalle minimal : 5 minutes.", file=sys.stderr)
            return 2
        try:
            while True:
                chemin = ecrire(racine)
                print(chemin, flush=True)
                relever_systeme(racine)
                time.sleep(minutes * 60)
        except KeyboardInterrupt:
            return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
