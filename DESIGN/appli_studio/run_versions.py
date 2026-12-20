import ctypes
import hashlib
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import datetime
from pathlib import Path

RACINE = Path(__file__).resolve().parent
TRAVAIL = RACINE / "maquette"
VERSIONS = RACINE / "versions"
ETAT = VERSIONS / "etat.json"
GALERIE = VERSIONS / "index.html"

AIDE = """Versions de la maquette. Lancer : python run_versions.py <commande>

  enregistrer "ma note"   garde une copie de la maquette actuelle (nouvelle version)
  lister                  affiche toutes les versions
  ouvrir                  ouvre la galerie
  ouvrir v002             ouvre une version
  ouvrir copie            ouvre la copie de travail (maquette/)
  garder v002             désigne la version de base (celle que vous gardez)
  repartir                recopie la version gardée dans maquette/
  repartir v002           recopie la version v002 dans maquette/
  aide                    affiche ce texte
"""


class Erreur(Exception):
    pass


def fichiers(dossier):
    return sorted(p.relative_to(dossier).as_posix() for p in dossier.rglob("*") if p.is_file())


def condensat(chemin):
    calcul = hashlib.sha256()
    with chemin.open("rb") as flux:
        for bloc in iter(lambda: flux.read(1 << 20), b""):
            calcul.update(bloc)
    return calcul.hexdigest()


def empreintes(dossier):
    return {nom: condensat(dossier / nom) for nom in fichiers(dossier)}


def ecrire(chemin, texte):
    provisoire = chemin.with_name(chemin.name + ".tmp")
    provisoire.write_text(texte, encoding="utf-8")
    os.replace(provisoire, chemin)


def lire_etat():
    if ETAT.exists():
        return json.loads(ETAT.read_text(encoding="utf-8"))
    return {"gardee": None, "base": None}


def ecrire_etat(etat):
    ecrire(ETAT, json.dumps(etat, ensure_ascii=False, indent=2))


def lire_versions():
    liste = []
    for dossier in VERSIONS.glob("v*"):
        meta = dossier / "version.json"
        if re.fullmatch(r"v\d{3,}", dossier.name) and meta.exists():
            liste.append(json.loads(meta.read_text(encoding="utf-8")))
    return sorted(liste, key=lambda v: int(v["nom"][1:]))


def trouver(saisie):
    trouve = re.fullmatch(r"v?(\d+)", saisie.strip().lower())
    if trouve:
        nom = f"v{int(trouve.group(1)):03d}"
        for version in lire_versions():
            if version["nom"] == nom:
                return version
    raise Erreur(f"Version inconnue : {saisie}. Tapez la commande 'lister'.")


def intacte(version):
    dossier = VERSIONS / version["nom"] / "maquette"
    return dossier.is_dir() and empreintes(dossier) == version["empreintes"]


def chercher_edge():
    for variable in ("PROGRAMFILES(X86)", "PROGRAMFILES", "LOCALAPPDATA"):
        base = os.environ.get(variable)
        if base:
            chemin = Path(base) / "Microsoft" / "Edge" / "Application" / "msedge.exe"
            if chemin.exists():
                return chemin
    trouve = shutil.which("msedge")
    return Path(trouve) if trouve else None


def capturer(page, image):
    edge = chercher_edge()
    if not edge:
        return False
    profil = tempfile.mkdtemp(prefix="versions_edge_")
    processus = None
    try:
        processus = subprocess.Popen(
            [str(edge), "--headless=new", "--disable-gpu", "--no-first-run",
             "--no-default-browser-check", "--hide-scrollbars", f"--user-data-dir={profil}",
             "--window-size=1920,1080", "--virtual-time-budget=5000",
             f"--screenshot={image}", page.as_uri()],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        processus.wait(timeout=60)
        taille = -1
        for _ in range(40):
            actuelle = image.stat().st_size if image.exists() else 0
            if actuelle and actuelle == taille:
                return True
            taille = actuelle
            time.sleep(0.25)
        return False
    except (OSError, subprocess.TimeoutExpired):
        if processus and processus.poll() is None:
            processus.kill()
        return False
    finally:
        for _ in range(20):
            shutil.rmtree(profil, ignore_errors=True)
            if not os.path.exists(profil):
                break
            time.sleep(0.25)


def creer_version(note):
    if not (TRAVAIL / "index.html").is_file():
        raise Erreur("maquette/index.html est introuvable : rien à enregistrer.")
    etat = lire_etat()
    numeros = [int(p.name[1:]) for p in VERSIONS.glob("v*") if re.fullmatch(r"v\d{3,}", p.name)]
    nom = f"v{max(numeros, default=0) + 1:03d}"
    provisoire = Path(tempfile.mkdtemp(prefix=f".{nom}_", dir=VERSIONS))
    try:
        copie = provisoire / "maquette"
        shutil.copytree(TRAVAIL, copie, copy_function=shutil.copyfile)
        meta = {
            "nom": nom,
            "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "note": note,
            "parente": etat["base"],
            "empreintes": empreintes(copie),
        }
        if not capturer(copie / "index.html", provisoire / "apercu.png"):
            (provisoire / "apercu.png").unlink(missing_ok=True)
        (provisoire / "version.json").write_text(
            json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
        os.rename(provisoire, VERSIONS / nom)
    finally:
        shutil.rmtree(provisoire, ignore_errors=True)
    etat["base"] = nom
    ecrire_etat(etat)
    return meta


def enregistrer(note):
    actuelles = empreintes(TRAVAIL)
    for version in lire_versions():
        if version["empreintes"] == actuelles and intacte(version):
            print(f"Rien à enregistrer : la maquette est identique à {version['nom']}.")
            return
    meta = creer_version(note)
    print(f"Version {meta['nom']} enregistrée.")


def lister():
    etat = lire_etat()
    versions = lire_versions()
    if not versions:
        print("Aucune version enregistrée.")
    for v in versions:
        marque = "  [GARDÉE]" if v["nom"] == etat["gardee"] else ""
        alerte = "" if intacte(v) else "  [ATTENTION : fichiers modifiés après enregistrement]"
        parente = f" (issue de {v['parente']})" if v["parente"] else ""
        print(f"{v['nom']}  {v['date']}{parente}  {v['note']}{marque}{alerte}")


def garder(saisie):
    version = trouver(saisie)
    etat = lire_etat()
    etat["gardee"] = version["nom"]
    ecrire_etat(etat)
    print(f"{version['nom']} est maintenant la version gardée.")


def travail_sauvegarde(actuelles):
    saines = [v["empreintes"] for v in lire_versions() if intacte(v)]
    connus = {couple for v in saines for couple in v.items()}
    contient_une_version = any(v.items() <= actuelles.items() for v in saines)
    return contient_une_version and actuelles.items() <= connus


def recopier(source):
    ecrits = 0
    for nom in sorted(fichiers(source), key=lambda n: (n == "index.html", n)):
        arrivee = TRAVAIL / nom
        if arrivee.is_file() and condensat(arrivee) == condensat(source / nom):
            continue
        arrivee.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source / nom, arrivee)
        ecrits += 1
    return ecrits


def repartir(saisie):
    saisie = saisie or lire_etat()["gardee"]
    if not saisie:
        raise Erreur("Aucune version gardée : précisez un numéro, par exemple 'repartir v001'.")
    version = trouver(saisie)
    if not intacte(version):
        raise Erreur(f"{version['nom']} a été modifiée après enregistrement : reprise annulée.")
    actuelles = empreintes(TRAVAIL) if TRAVAIL.is_dir() else {}
    if actuelles and not travail_sauvegarde(actuelles):
        if "index.html" not in actuelles:
            raise Erreur("maquette/ contient des fichiers non enregistrés mais pas d'index.html : "
                         "reprise annulée pour ne rien perdre.")
        secours = creer_version(f"Sauvegarde automatique avant de repartir de {version['nom']}")
        print(f"Travail non enregistré sauvegardé dans {secours['nom']}.")
    try:
        ecrits = recopier(VERSIONS / version["nom"] / "maquette")
    except OSError as souci:
        raise Erreur(f"Recopie interrompue ({souci}). Fermez ce qui utilise maquette/ puis relancez.")
    etat = lire_etat()
    etat["base"] = version["nom"]
    ecrire_etat(etat)
    print(f"maquette/ est repartie de {version['nom']} ({ecrits} fichier(s) recopié(s)).")
    en_plus = len(set(fichiers(TRAVAIL)) - set(version["empreintes"]))
    if en_plus:
        print(f"{en_plus} fichier(s) absent(s) de {version['nom']} restent dans maquette/.")


def fenetres_edge():
    from ctypes import wintypes
    utilisateur = ctypes.WinDLL("user32")
    noyau = ctypes.WinDLL("kernel32")
    utilisateur.IsWindowVisible.argtypes = [wintypes.HWND]
    utilisateur.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
    noyau.OpenProcess.restype = wintypes.HANDLE
    noyau.CloseHandle.argtypes = [wintypes.HANDLE]
    noyau.QueryFullProcessImageNameW.argtypes = [
        wintypes.HANDLE, wintypes.DWORD, wintypes.LPWSTR, ctypes.POINTER(wintypes.DWORD)]
    trouvees = set()

    def visiter(fenetre, _):
        if not utilisateur.IsWindowVisible(fenetre):
            return True
        processus = wintypes.DWORD()
        utilisateur.GetWindowThreadProcessId(fenetre, ctypes.byref(processus))
        poignee = noyau.OpenProcess(0x1000, False, processus.value)
        if poignee:
            chemin = ctypes.create_unicode_buffer(1024)
            longueur = wintypes.DWORD(1024)
            if noyau.QueryFullProcessImageNameW(poignee, 0, chemin, ctypes.byref(longueur)):
                if chemin.value.lower().endswith("msedge.exe"):
                    trouvees.add(fenetre)
            noyau.CloseHandle(poignee)
        return True

    rappel = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)(visiter)
    utilisateur.EnumWindows(rappel, 0)
    return trouvees


def ouvrir_page(page):
    edge = chercher_edge()
    if not edge:
        os.startfile(page)
        return
    avant = fenetres_edge()
    subprocess.Popen([str(edge), f"--app={page.as_uri()}", "--start-maximized"],
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(40):
        time.sleep(0.25)
        nouvelles = fenetres_edge() - avant
        if nouvelles:
            for fenetre in nouvelles:
                ctypes.windll.user32.ShowWindow(ctypes.c_void_p(fenetre), 3)
            return


def ouvrir(saisie):
    if saisie in (None, "galerie"):
        page = GALERIE
    elif saisie == "copie":
        page = TRAVAIL / "index.html"
    else:
        page = VERSIONS / trouver(saisie)["nom"] / "maquette" / "index.html"
    ouvrir_page(page)
    print(f"Ouverture : {page}")


def carte(version, gardee):
    nom = version["nom"]
    lien = f"{nom}/maquette/index.html"
    if (VERSIONS / nom / "apercu.png").is_file():
        apercu = f'<img src="{nom}/apercu.png" alt="Aperçu de {nom}" loading="lazy">'
    else:
        apercu = f'<iframe src="{lien}" title="Aperçu de {nom}" loading="lazy" tabindex="-1"></iframe>'
    classe = "carte gardee" if nom == gardee else "carte"
    ruban = '<span class="ruban">Version gardée</span>' if nom == gardee else ""
    alerte = "" if intacte(version) else '<p class="alerte">Fichiers modifiés après enregistrement</p>'
    return (f'<article class="{classe}"><a class="apercu" href="{lien}" target="_blank">{apercu}</a>'
            f'<h2>{nom} {ruban}</h2><p class="detail">{html.escape(version["date"])} · '
            f'parente : {version["parente"] or "aucune"}</p>'
            f'<p>{html.escape(version["note"]) or "Sans note"}</p>{alerte}'
            f'<a class="bouton" href="{lien}" target="_blank">Ouvrir</a></article>')


def generer_galerie():
    gardee = lire_etat()["gardee"]
    cartes = "".join(carte(v, gardee) for v in reversed(lire_versions()))
    ecrire(GALERIE, f"""<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Versions de la maquette</title><style>
body{{margin:0;padding:24px;background:#011a37;color:#fadba4;font-family:Georgia,serif}}
.grille{{display:grid;grid-template-columns:repeat(auto-fill,minmax(420px,1fr));gap:22px}}
.carte{{border:2px solid #6b5330;border-radius:12px;padding:14px;background:#07294d}}
.gardee{{border:5px solid #f8b521}}
.apercu{{display:block;position:relative;aspect-ratio:16/9;overflow:hidden;container-type:inline-size;background:#000}}
.apercu img{{width:100%;height:100%;object-fit:cover;object-position:top}}
.apercu iframe{{width:1920px;height:1080px;border:0;transform-origin:0 0;transform:scale(calc(100cqw / 1920px));pointer-events:none}}
.ruban{{background:#f8b521;color:#011a37;border-radius:12px;padding:2px 10px;font-size:15px}}
.detail{{opacity:.75;font-size:14px}}.alerte{{color:#ff9a8a}}
.bouton{{display:inline-block;background:#f8b521;color:#011a37;border-radius:18px;padding:8px 22px;font-weight:bold;text-decoration:none}}
</style></head><body><h1>Versions de la maquette</h1><div class="grille">{cartes or "<p>Aucune version.</p>"}</div></body></html>
""")


def executer(arguments):
    VERSIONS.mkdir(exist_ok=True)
    commande = arguments[0].lower() if arguments else "aide"
    reste = arguments[1:]
    cible = reste[0] if reste else None
    try:
        if commande == "enregistrer":
            enregistrer(" ".join(reste).strip())
        elif commande == "lister":
            lister()
        elif commande == "ouvrir":
            generer_galerie()
            ouvrir(cible)
        elif commande == "garder":
            if not cible:
                raise Erreur("Précisez la version, par exemple 'garder v002'.")
            garder(cible)
        elif commande == "repartir":
            repartir(cible)
        elif commande in ("aide", "-h", "--help"):
            print(AIDE)
        else:
            raise Erreur(f"Commande inconnue : {commande}\n\n{AIDE}")
    finally:
        generer_galerie()


if __name__ == "__main__":
    for flux in (sys.stdout, sys.stderr):
        flux.reconfigure(encoding=None if flux.isatty() else "utf-8", errors="replace")
    try:
        executer(sys.argv[1:])
    except Erreur as souci:
        print(souci)
        sys.exit(1)
