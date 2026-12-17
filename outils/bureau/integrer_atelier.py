"""Integre dans un dossier suivi par git le travail fait dans une copie (atelier).

Usage :
    python integrer_atelier.py --atelier <copie> --cible <dossier suivi> [--base <commit>]
                               [--essai] [--json] [--exclure <motif> ...]

Sans --base, le commit est lu dans le fichier .base_atelier pose a la racine de la copie
(une ligne). --base l'emporte s'il est donne ; sans l'un ni l'autre, refus (code 1).

Codes : 0 = integre (ou essai sans obstacle), 1 = erreur d'appel, 2 = conflit (rien d'ecrit),
3 = modification non commitee dans la cible sur un fichier concerne (rien d'ecrit).
Le script ne fait ni commit, ni git add, ni suppression dans la cible.
"""
import argparse
import fnmatch
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

EXCLUS = ["donnees/", "captures/", "__pycache__", ".pytest_cache", "*.pyc"]
SUFFIXE = ".integrer_tmp"
FICHIER_BASE = ".base_atelier"


class Erreur(Exception):
    pass


def git(dossier, *arguments, entree=None, codes=(0,)):
    fait = subprocess.run(["git", "-C", str(dossier), *arguments], input=entree, capture_output=True,
                          env={**os.environ, "GIT_OPTIONAL_LOCKS": "0"})
    if fait.returncode not in codes:
        raise Erreur("git " + " ".join(arguments[:2]) + " : " + fait.stderr.decode("utf-8", "replace").strip())
    return fait.stdout


def exclu(rel, motifs):
    parties = rel.split("/")
    if ".git" in parties or rel.endswith(SUFFIXE) or rel == FICHIER_BASE:
        return True
    for motif in motifs:
        motif = motif.replace("\\", "/").rstrip("/")
        if not motif:
            continue
        if fnmatch.fnmatch(rel, motif) or rel.startswith(motif + "/"):
            return True
        if any(fnmatch.fnmatch(partie, motif) for partie in parties):
            return True
    return False


def binaire(octets):
    return b"\0" in octets[:8000]


def en_lf(octets):
    return octets.replace(b"\r\n", b"\n")


def fin_de_ligne(octets):
    crlf = octets.count(b"\r\n")
    return b"\r\n" if crlf > octets.count(b"\n") - crlf else b"\n"


def avec_fin(octets_lf, fin):
    return octets_lf.replace(b"\n", b"\r\n") if fin == b"\r\n" else octets_lf


def pareil(a, b):
    if a is None or b is None:
        return a is b
    if a == b:
        return True
    if binaire(a) or binaire(b):
        return False
    return en_lf(a) == en_lf(b)


def fichiers_atelier(atelier, motifs):
    trouves = {}
    for racine, dossiers, noms in os.walk(atelier):
        rel_dossier = Path(racine).relative_to(atelier).as_posix()
        rel_dossier = "" if rel_dossier == "." else rel_dossier + "/"
        dossiers[:] = [d for d in dossiers if not exclu(rel_dossier + d, motifs)]
        for nom in noms:
            rel = rel_dossier + nom
            if not exclu(rel, motifs):
                trouves[rel] = Path(racine) / nom
    return trouves


def fichiers_base(cible, base, prefixe, motifs):
    sortie = git(cible, "ls-tree", "-r", "-z", "--name-only", "--full-name", base, "--", ".")
    rels = []
    for chemin in sortie.decode("utf-8").split("\0"):
        if chemin.startswith(prefixe):
            rel = chemin[len(prefixe):]
            if rel and not exclu(rel, motifs):
                rels.append(rel)
    return rels


def contenus_base(cible, base, prefixe, rels):
    if not rels:
        return {}
    demande = "".join(f"{base}:{prefixe}{rel}\n" for rel in rels).encode("utf-8")
    sortie = git(cible, "cat-file", "--batch", entree=demande)
    contenus, position = {}, 0
    for rel in rels:
        fin = sortie.index(b"\n", position)
        entete = sortie[position:fin].split()
        position = fin + 1
        if entete[-1] == b"missing" or entete[1] != b"blob":
            if entete[-1] != b"missing":
                position += int(entete[2]) + 1
            continue
        taille = int(entete[2])
        contenus[rel] = sortie[position:position + taille]
        position += taille + 1
    return contenus


def non_commites(cible, prefixe):
    sortie = git(cible, "status", "--porcelain=v1", "-z", "--untracked-files=all", "--", ".")
    champs = sortie.decode("utf-8").split("\0")
    sales, i = set(), 0
    while i < len(champs):
        champ = champs[i]
        i += 1
        if len(champ) < 4:
            continue
        chemins = [champ[3:]]
        if champ[0] in "RC":
            chemins.append(champs[i])
            i += 1
        for chemin in chemins:
            if chemin.startswith(prefixe):
                sales.add(chemin[len(prefixe):])
    return sales


def fusionner(travail, rel, cible_o, base_o, atelier_o):
    dossier = Path(tempfile.mkdtemp(dir=travail, prefix="f_"))
    noms = {"cible": cible_o, "base": base_o, "atelier": atelier_o}
    for nom, octets in noms.items():
        (dossier / nom).write_bytes(en_lf(octets))
    fait = subprocess.run(
        ["git", "merge-file", "-p", "-L", "cible", "-L", "base", "-L", "atelier", "cible", "base", "atelier"],
        cwd=dossier, capture_output=True)
    shutil.rmtree(dossier, ignore_errors=True)
    if fait.returncode < 0 or fait.returncode > 127:
        return None, "fusion impossible : " + fait.stderr.decode("utf-8", "replace").strip()
    resultat = avec_fin(fait.stdout, fin_de_ligne(cible_o))
    return resultat, (f"{fait.returncode} zone(s) en conflit" if fait.returncode else "")


def analyser(atelier, cible, base, motifs, travail):
    racine = Path(git(cible, "rev-parse", "--show-toplevel").decode("utf-8").strip())
    prefixe = git(cible, "rev-parse", "--show-prefix").decode("utf-8").strip()
    git(cible, "rev-parse", "--verify", "--quiet", base + "^{commit}")
    dans_atelier = fichiers_atelier(atelier, motifs)
    rels_base = fichiers_base(cible, base, prefixe, motifs)
    bases = contenus_base(cible, base, prefixe, rels_base)
    bilan = {"copies": [], "fusionnes": [], "nouveaux": [], "conflits": [], "suppressions": [],
             "identiques": 0, "non_commites": []}
    a_ecrire = {}
    for rel in sorted(set(dans_atelier) | set(bases)):
        chemin_cible = cible / rel
        a = dans_atelier[rel].read_bytes() if rel in dans_atelier else None
        b = bases.get(rel)
        c = chemin_cible.read_bytes() if chemin_cible.is_file() else None
        if a is None:
            if c is not None:
                bilan["suppressions"].append(rel)
            continue
        if pareil(a, b) or pareil(a, c):
            bilan["identiques"] += 1
            continue
        if b is None and c is None:
            bilan["nouveaux"].append(rel)
            a_ecrire[rel] = a
            continue
        if c is None:
            bilan["conflits"].append({"fichier": rel, "raison": "modifié dans l'atelier, supprimé dans la cible"})
            continue
        if pareil(c, b):
            bilan["copies"].append(rel)
            a_ecrire[rel] = a if binaire(a) else avec_fin(en_lf(a), fin_de_ligne(c))
            continue
        if binaire(a) or binaire(c) or (b is not None and binaire(b)):
            bilan["conflits"].append({"fichier": rel, "raison": "fichier binaire changé des deux côtés"})
            continue
        resultat, souci = fusionner(travail, rel, c, b if b is not None else b"", a)
        if resultat is not None:
            a_ecrire[rel] = resultat
        if souci:
            bilan["conflits"].append({"fichier": rel, "raison": souci})
        else:
            bilan["fusionnes"].append(rel)
    concernes = set(a_ecrire) | {conflit["fichier"] for conflit in bilan["conflits"]}
    bilan["non_commites"] = sorted(concernes & non_commites(cible, prefixe))
    bilan["depot"] = str(racine)
    return bilan, a_ecrire


def lire_base(atelier):
    fichier = Path(atelier) / FICHIER_BASE
    if not fichier.is_file():
        raise Erreur(f"base inconnue : ni --base ni fichier {FICHIER_BASE} dans {atelier}")
    lignes = [l.strip() for l in fichier.read_text(encoding="utf-8-sig", errors="replace").splitlines() if l.strip()]
    if len(lignes) != 1 or " " in lignes[0] or lignes[0].startswith("-"):
        raise Erreur(f"{fichier} doit contenir une seule ligne : le commit de la copie")
    return lignes[0]


def integrer(atelier, cible, base=None, motifs=None, essai=False):
    atelier, cible = Path(atelier).resolve(), Path(cible).resolve()
    if not atelier.is_dir():
        raise Erreur(f"atelier introuvable : {atelier}")
    if not cible.is_dir():
        raise Erreur(f"cible introuvable : {cible}")
    motifs = EXCLUS if motifs is None else motifs
    origine_base = "--base" if base else FICHIER_BASE
    base = base or lire_base(atelier)
    if base.startswith("-"):
        raise Erreur(f"base invalide : {base}")
    travail = Path(tempfile.mkdtemp(prefix="integrer_atelier_"))
    garder = False
    try:
        bilan, a_ecrire = analyser(atelier, cible, base, motifs, travail)
        fusion = travail / "fusion"
        for rel, octets in a_ecrire.items():
            (fusion / rel).parent.mkdir(parents=True, exist_ok=True)
            (fusion / rel).write_bytes(octets)
        bilan.update(atelier=str(atelier), cible=str(cible), base=base, origine_base=origine_base,
                     essai=essai, ecrit=False,
                     dossier_fusion=None)
        if bilan["non_commites"]:
            bilan["code"] = 3
        elif bilan["conflits"]:
            bilan["code"] = 2
            bilan["dossier_fusion"] = str(fusion)
            garder = True
        else:
            bilan["code"] = 0
            if not essai:
                for rel in sorted(a_ecrire):
                    destination = cible / rel
                    destination.parent.mkdir(parents=True, exist_ok=True)
                    provisoire = destination.with_name(destination.name + SUFFIXE)
                    shutil.copyfile(fusion / rel, provisoire)
                    os.replace(provisoire, destination)
                bilan["ecrit"] = True
        return bilan
    finally:
        if not garder:
            shutil.rmtree(travail, ignore_errors=True)


def resume(bilan):
    lignes = [f"Atelier : {bilan['atelier']}", f"Cible   : {bilan['cible']} (base {bilan['base']}, lue dans {bilan['origine_base']})"]
    for cle, titre in (("copies", "Copiés"), ("fusionnes", "Fusionnés"), ("nouveaux", "Nouveaux"),
                       ("suppressions", "Supprimés dans l'atelier (signalés, non supprimés)")):
        lignes.append(f"{titre} : {len(bilan[cle])}")
        lignes += [f"  {rel}" for rel in bilan[cle]]
    lignes.append(f"Conflits : {len(bilan['conflits'])}")
    lignes += [f"  {c['fichier']} — {c['raison']}" for c in bilan["conflits"]]
    lignes.append(f"Sans changement à reporter : {bilan['identiques']}")
    if bilan["code"] == 3:
        lignes.append("REFUS (code 3) : modifications non commitées dans la cible, rien n'est écrit :")
        lignes += [f"  {rel}" for rel in bilan["non_commites"]]
    elif bilan["code"] == 2:
        lignes.append("CONFLIT (code 2) : rien n'est écrit dans la cible. Versions fusionnées à relire :")
        lignes.append(f"  {bilan['dossier_fusion']}")
    elif bilan["essai"]:
        lignes.append("ESSAI : aucun obstacle, rien n'est écrit.")
    else:
        lignes.append("ÉCRIT dans la cible. Aucun commit ni git add n'a été fait.")
    return "\n".join(lignes)


def main(arguments=None):
    analyse = argparse.ArgumentParser(description="Intègre un atelier dans un dossier suivi par git.")
    analyse.add_argument("--atelier", required=True)
    analyse.add_argument("--cible", required=True)
    analyse.add_argument("--base", default=None)
    analyse.add_argument("--essai", action="store_true")
    analyse.add_argument("--json", action="store_true")
    analyse.add_argument("--exclure", nargs="*", default=None)
    choix = analyse.parse_args(arguments)
    for flux in (sys.stdout, sys.stderr):
        if hasattr(flux, "reconfigure"):
            flux.reconfigure(encoding="utf-8", errors="replace")
    try:
        bilan = integrer(choix.atelier, choix.cible, choix.base, choix.exclure, choix.essai)
    except Erreur as erreur:
        if choix.json:
            print(json.dumps({"code": 1, "erreur": str(erreur)}, ensure_ascii=False))
        else:
            print(f"ERREUR (code 1) : {erreur}", file=sys.stderr)
        return 1
    print(json.dumps(bilan, ensure_ascii=False, indent=2) if choix.json else resume(bilan))
    return bilan["code"]


if __name__ == "__main__":
    sys.exit(main())
