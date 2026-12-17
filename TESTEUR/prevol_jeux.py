import argparse
import json
import shutil
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
PROJETS = RACINE / "outils" / "studio" / "projets.json"
WEB = RACINE / "outils" / "studio" / "web"
PREVOL = Path(__file__).resolve().parent / "prevol"
CRITIQUES = ("nuit_cendree", "coredive_3d", "ponganoid_v6", "nino_2d")
EXTENSIONS_FICHIER = (".py", ".exe", ".godot")


def est_python(mot: str) -> bool:
    nom = Path(mot).name.lower()
    return nom.startswith("python") or nom in ("py", "py.exe")


def executable_trouve(mot: str) -> bool:
    if not mot:
        return False
    chemin = Path(mot)
    if chemin.is_absolute():
        return chemin.is_file()
    return shutil.which(mot) is not None


def est_argument_fichier(arg: str) -> bool:
    if arg.startswith("-"):
        return False
    if Path(arg).suffix.lower() in EXTENSIONS_FICHIER:
        return True
    return "/" in arg or "\\" in arg


def chemin_argument(arg: str, dossier: Path) -> Path:
    chemin = Path(arg)
    if chemin.is_absolute():
        return chemin
    return dossier / chemin


def compiler_script(chemin: Path, libelle: str) -> str | None:
    try:
        with open(chemin, "rb") as fichier:
            source = fichier.read()
    except OSError as erreur:
        return f"lecture impossible de {libelle} ({erreur})"
    try:
        compile(source, libelle, "exec")
    except (SyntaxError, ValueError) as erreur:
        ligne = getattr(erreur, "lineno", None)
        detail = f" ligne {ligne}" if ligne else ""
        return f"erreur de syntaxe dans {libelle}{detail}"
    return None


def trouver_image(nom: str, web: Path) -> Path | None:
    if not nom:
        return None
    direct = web / "img" / nom
    if direct.is_file():
        return direct
    maquette = web.parents[2] / "DESIGN" / "appli_studio" / "maquette" / "img" / nom
    if maquette.is_file():
        return maquette
    if web.is_dir():
        for chemin in web.rglob(Path(nom).name):
            if chemin.is_file():
                return chemin
    return None


def verifier_projet(projet: dict, web: Path | None = None) -> dict:
    if web is None:
        web = WEB
    identifiant = projet.get("id", "")
    nom = projet.get("nom", "")
    note = projet.get("note", "") or ""
    raisons: list[str] = []
    avertissements: list[str] = []
    dossier_brut = projet.get("dossier") or ""
    dossier = Path(dossier_brut)
    dossier_ok = bool(dossier_brut) and dossier.is_dir()
    if not dossier_ok:
        raisons.append(f"dossier absent: {dossier_brut or '(vide)'}")
    lancer = projet.get("lancer") or []
    if not lancer:
        if not dossier_ok:
            statut = "en défaut"
        else:
            statut = "non lançable (voulu)"
    else:
        premier = str(lancer[0])
        if not executable_trouve(premier):
            raisons.append(f"exécutable introuvable: {premier}")
        scripts: list[tuple[Path, str]] = []
        if dossier_ok:
            index = 1
            while index < len(lancer):
                arg = str(lancer[index])
                if arg == "--path":
                    if index + 1 >= len(lancer):
                        raisons.append("argument --path sans dossier")
                        index += 1
                        continue
                    valeur = str(lancer[index + 1])
                    dossier_godot = Path(valeur) if Path(valeur).is_absolute() else dossier / valeur
                    if not (dossier_godot / "project.godot").is_file():
                        raisons.append(f"project.godot absent dans {valeur}")
                    index += 2
                    continue
                if arg.startswith("--path="):
                    valeur = arg[len("--path="):]
                    dossier_godot = Path(valeur) if Path(valeur).is_absolute() else dossier / valeur
                    if not (dossier_godot / "project.godot").is_file():
                        raisons.append(f"project.godot absent dans {valeur}")
                    index += 1
                    continue
                if est_argument_fichier(arg):
                    chemin = chemin_argument(arg, dossier)
                    if not chemin.is_file():
                        raisons.append(f"fichier absent: {arg}")
                    elif est_python(premier) and arg.lower().endswith(".py"):
                        scripts.append((chemin, arg))
                    elif Path(arg).suffix.lower() == ".py" and index == 0:
                        scripts.append((chemin, arg))
                index += 1
        if dossier_ok and len(lancer) >= 1 and str(lancer[0]).lower().endswith(".py"):
            chemin = chemin_argument(str(lancer[0]), dossier)
            if chemin.is_file() and (chemin, str(lancer[0])) not in scripts:
                scripts.append((chemin, str(lancer[0])))
        for chemin, libelle in scripts:
            erreur = compiler_script(chemin, libelle)
            if erreur:
                raisons.append(erreur)
        statut = "en défaut" if raisons else "prêt"
    image = projet.get("image") or ""
    if image and trouver_image(image, web) is None:
        message = f"image absente: {image}"
        if statut == "en défaut":
            raisons.append(message)
        elif statut == "non lançable (voulu)":
            avertissements.append(message)
        else:
            raisons.append(message)
            statut = "en défaut"
    detail = note if statut == "non lançable (voulu)" else "; ".join(raisons + avertissements)
    if statut == "non lançable (voulu)" and not detail:
        detail = "commande de lancement vide"
    if statut == "non lançable (voulu)" and avertissements and detail:
        detail = f"{detail} | " + "; ".join(avertissements)
    return {"id": identifiant, "nom": nom, "statut": statut, "detail": detail}


def construire_tableau(resultats: list[dict]) -> str:
    entetes = ("ID", "NOM", "STATUT", "DÉTAIL")
    lignes = [(r["id"], r["nom"], r["statut"], r["detail"]) for r in resultats]
    largeurs = [max(len(entetes[i]), *(len(str(ligne[i])) for ligne in lignes)) if lignes else len(entetes[i])
                for i in range(4)]
    def formater(ligne: tuple) -> str:
        return " | ".join(str(ligne[i]).ljust(largeurs[i]) for i in range(4))
    morceaux = [formater(entetes), "-+-".join("-" * largeur for largeur in largeurs)]
    morceaux.extend(formater(ligne) for ligne in lignes)
    return "\n".join(morceaux)


def construire_markdown(resultats: list[dict]) -> str:
    lignes = [
        "# Contrôle de pré-vol des jeux",
        "",
        "| ID | Nom | Statut | Détail |",
        "|---|---|---|---|",
    ]
    for r in resultats:
        detail = str(r["detail"]).replace("|", "\\|").replace("\n", " ")
        lignes.append(f"| {r['id']} | {r['nom']} | {r['statut']} | {detail} |")
    return "\n".join(lignes) + "\n"


def main(argv: list[str] | None = None) -> int:
    analyseur = argparse.ArgumentParser(description="Contrôle de pré-vol du lancement des jeux")
    analyseur.add_argument("--projets", default=str(PROJETS), help="Chemin du fichier projets.json")
    arguments = analyseur.parse_args(argv)
    registre = json.loads(Path(arguments.projets).read_text(encoding="utf-8"))
    resultats = [verifier_projet(projet) for projet in registre.get("projets", [])]
    print(construire_tableau(resultats))
    PREVOL.mkdir(parents=True, exist_ok=True)
    (PREVOL / "dernier.md").write_text(construire_markdown(resultats), encoding="utf-8")
    return 1 if any(r["id"] in CRITIQUES and r["statut"] == "en défaut" for r in resultats) else 0


if __name__ == "__main__":
    sys.exit(main())
