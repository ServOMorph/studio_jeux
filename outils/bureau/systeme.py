"""Releve et relance du systeme de studio_jeux : sessions Claude, appli, position des fenetres.

Usage : systeme.py relever | voir | choisir <numero|tous> oui|non | oublier <numero> | relancer [--essai] [--forcer]
        | obsoletes | fermer <numero,numero|tous>
Le releve ne contient ni jeton ni cle. Une session relancee reprend sa conversation (claude --resume)
sans consigne : elle attend un message, elle ne reprend aucune action seule.
"""
import ctypes
import json
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
import bureau  # noqa: E402

RACINE = ICI.parents[1]
FICHIER = ICI / "donnees" / "systeme_studio_jeux.json"
OBSOLETES = ICI / "donnees" / "fenetres_obsoletes.json"
WM_CLOSE = 0x0010
REGISTRE = RACINE / "_docs" / "agents_permanents.json"
SESSIONS = Path.home() / ".claude" / "sessions"
RYTHME = Path.home() / ".codex" / "etat_rythme.json"
ARRET = RACINE / "_contexte" / "pas_de_relance"
NIVEAUX_BLOQUANTS = {"ARRETER", "RESERVE", "INCONNU"}
TERMINAUX = {"windowsterminal.exe", "powershell.exe", "conhost.exe", "pwsh.exe"}
CHAMPS_SESSION = ("pid", "sessionId", "cwd", "name", "entrypoint", "updatedAt", "startedAt")
ATTENTE_FENETRE = 20
NETTOYAGE = (
    "Get-ChildItem Env: | ? { $_.Name -like 'CLAUDE*' } | % { Remove-Item ('Env:' + $_.Name) }; "
    "foreach ($sc in 'Machine','User') { [Environment]::GetEnvironmentVariables($sc).GetEnumerator() | "
    "? { $_.Key -like 'CLAUDE*' } | % { Set-Item ('Env:' + $_.Key) $_.Value } }; "
)


def dossier_cle(chemin: str) -> str:
    return str(chemin).replace("/", "\\").rstrip("\\").lower()


def lire_registre(chemin: Path = REGISTRE) -> list[dict]:
    try:
        donnees = json.loads(chemin.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    return [a for a in donnees.get("agents", []) if isinstance(a, dict) and a.get("id")]


def perimetre(registre: list[dict], racine: Path = RACINE) -> set[str]:
    return {dossier_cle(racine)} | {dossier_cle(a["dossier"]) for a in registre if a.get("dossier")}


def lire_sessions(dossier: Path = SESSIONS) -> list[dict]:
    """Sessions declarees par Claude Code ; seuls les champs utiles sont gardes (jamais le jeton)."""
    resultat = []
    for fichier in sorted(dossier.glob("*.json")):
        try:
            donnees = json.loads(fichier.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if isinstance(donnees, dict) and donnees.get("sessionId") and donnees.get("cwd"):
            resultat.append({c: donnees.get(c) for c in CHAMPS_SESSION})
    return resultat


def lire_commande(ligne: str) -> dict:
    """Modele, nom et consigne d'une session lancee par run_agents.py, d'apres sa ligne de commande."""
    modele = re.search(r"--model[ =]\"?([\w.\-\[\]]+)", ligne or "")
    nomme = re.search(r"--remote-control \"([^\"]*)\"(?: \"([^\"]*)\")?", ligne or "")
    return {"modele": modele.group(1) if modele else "",
            "nom": nomme.group(1) if nomme else "",
            "consigne": (nomme.group(2) or "") if nomme else ""}


def nettoyer_titre(titre: str) -> str:
    return re.sub(r"^[^\w\[(]+", "", titre or "").strip().lower()


def fenetre_de(session: dict, fenetres: list[dict], prises: set) -> dict | None:
    """Fenetre dont le titre porte le nom de la session : terminal (titre = nom) ou VS Code (titre commence par le nom)."""
    nom = (session.get("name") or "").strip().lower()
    if not nom:
        return None
    vscode = session.get("entrypoint") == "claude-vscode"
    for f in fenetres:
        if f["hwnd"] in prises:
            continue
        titre = nettoyer_titre(f["titre"])
        if vscode and f["programme"] == "code.exe" and titre.startswith(nom):
            return f
        if not vscode and f["programme"] in TERMINAUX and titre == nom:
            return f
    return None


def forme(fenetre: dict | None) -> dict | None:
    if not fenetre:
        return None
    return {"etat": fenetre["etat"], "normal": fenetre["normal"], "cadre": fenetre["cadre"]}


def agent_du_registre(entree: dict, registre: list[dict]) -> dict | None:
    for agent in registre:
        if dossier_cle(agent.get("dossier", "")) != dossier_cle(entree["dossier"]):
            continue
        if entree.get("nom_lancement") == agent.get("nom") or entree.get("nom") == agent.get("nom"):
            return agent
    return None


def composer(sessions: list[dict], processus: dict, fenetres: list[dict], registre: list[dict],
             racine: Path = RACINE, moi: int | None = None) -> list[dict]:
    """Entrees du releve pour les sessions vivantes du perimetre."""
    dossiers = perimetre(registre, racine)
    entrees, prises = [], set()
    for s in sorted(sessions, key=lambda x: int(x.get("startedAt") or 0)):
        if dossier_cle(s["cwd"]) not in dossiers:
            continue
        p = processus.get(int(s["pid"])) if str(s.get("pid", "")).isdigit() else None
        if not p or "claude" not in (p.get("Name") or "").lower():
            continue
        lu = lire_commande(p.get("CommandLine") or "")
        entree = {"genre": "session", "id": s["sessionId"], "nom": s.get("name") or "",
                  "nom_lancement": lu["nom"], "dossier": s["cwd"], "modele": lu["modele"],
                  "consigne": lu["consigne"], "origine": s.get("entrypoint") or "",
                  "principale": moi is not None and int(s["pid"]) == moi,
                  "vue_le": datetime.now().isoformat(timespec="seconds"), "rouvrir": True}
        agent = agent_du_registre(entree, registre)
        if agent:
            entree["agent"] = agent["id"]
            entree["modele"] = entree["modele"] or agent.get("modele", "")
            entree["consigne"] = entree["consigne"] or agent.get("consigne", "")
        trouvee = fenetre_de(s, fenetres, prises)
        if trouvee:
            prises.add(trouvee["hwnd"])
        entree["fenetre"] = forme(trouvee)
        entrees.append(entree)
    for f in fenetres:
        if "--app=http://127.0.0.1:4100" in (f.get("commande") or ""):
            entrees.append({"genre": "appli", "id": "c-studio", "nom": f["titre"], "dossier": str(racine),
                            "lancer": f'"{sys.executable}" run_studio.py', "programme": f["programme"],
                            "vue_le": datetime.now().isoformat(timespec="seconds"), "rouvrir": True,
                            "fenetre": forme(f)})
    return entrees


def fusionner(anciennes: list[dict], nouvelles: list[dict], actifs: set[str] | None = None) -> list[dict]:
    """Les entrees vues sont mises a jour, les absentes gardees ; le choix « rouvrir » de l'utilisateur est conserve.

    Une session jamais vue n'est a rouvrir que si elle tient un agent actif du registre qu'aucune autre
    entree a rouvrir ne tient deja. Une ancienne session principale disparue est oubliee.
    """
    par_id = {e["id"]: e for e in anciennes}
    tenus = {e.get("agent") for e in anciennes if e.get("rouvrir") and e.get("agent")}
    resultat, vues = [], set()
    for e in nouvelles:
        ancienne = par_id.get(e["id"])
        if ancienne is None and e["genre"] == "session" and not e.get("principale") and actifs is not None:
            e["rouvrir"] = bool(e.get("agent")) and e["agent"] in actifs and e["agent"] not in tenus
            if e["rouvrir"]:
                tenus.add(e["agent"])
        if ancienne:
            e["rouvrir"] = ancienne.get("rouvrir", True)
            if e.get("fenetre") is None:
                e["fenetre"] = ancienne.get("fenetre")
            for champ in ("modele", "consigne", "nom_lancement", "agent"):
                if not e.get(champ) and ancienne.get(champ):
                    e[champ] = ancienne[champ]
        resultat.append(e)
        vues.add(e["id"])
    gardees = [e for e in anciennes if e["id"] not in vues and not e.get("principale")]
    return resultat + gardees


def charger(fichier: Path = FICHIER) -> list[dict]:
    try:
        donnees = json.loads(fichier.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    return donnees.get("entrees", []) if isinstance(donnees, dict) else []


def sauver(entrees: list[dict], fichier: Path = FICHIER) -> None:
    fichier.parent.mkdir(parents=True, exist_ok=True)
    contenu = {"projet": "studio_jeux", "releve_le": datetime.now().isoformat(timespec="seconds"), "entrees": entrees}
    temporaire = fichier.with_suffix(".tmp")
    temporaire.write_text(json.dumps(contenu, ensure_ascii=False, indent="\t"), encoding="utf-8")
    temporaire.replace(fichier)


def session_parente(processus: dict, sessions: list[dict]) -> int | None:
    """Pid de la session Claude dont ce programme descend, s'il y en a une."""
    pids = {int(s["pid"]) for s in sessions if str(s.get("pid", "")).isdigit()}
    courant, vus = _pid_courant(), set()
    while courant and courant not in vus:
        if courant in pids:
            return courant
        vus.add(courant)
        courant = (processus.get(courant) or {}).get("ParentProcessId")
    return None


def _pid_courant() -> int:
    import os
    return os.getpid()


def processus_complets() -> dict[int, dict]:
    script = ("Get-CimInstance Win32_Process | Select-Object ProcessId,ParentProcessId,Name,ExecutablePath,CommandLine "
              "| ConvertTo-Json -Compress")
    sortie = subprocess.run(["powershell", "-NoProfile", "-Command",
                             "[Console]::OutputEncoding=[Text.Encoding]::UTF8; " + script],
                            capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
    return {p["ProcessId"]: p for p in json.loads(sortie)}


def relever(fichier: Path = FICHIER) -> list[dict]:
    processus = processus_complets()
    sessions = lire_sessions()
    fenetres = []
    for f in bureau.fenetres():
        p = processus.get(f["pid"], {})
        fenetres.append({**f, "programme": (p.get("Name") or "").lower(), "commande": p.get("CommandLine") or ""})
    registre = lire_registre()
    nouvelles = composer(sessions, processus, fenetres, registre, moi=session_parente(processus, sessions))
    entrees = fusionner(charger(fichier), nouvelles, {a["id"] for a in registre if a.get("actif")})
    sauver(entrees, fichier)
    return entrees


def niveau_claude(chemin: Path = RYTHME, maintenant: datetime | None = None) -> str:
    try:
        etat = json.loads(chemin.read_text(encoding="utf-8"))
        genere = datetime.fromisoformat(str(etat["genere_le"]).replace("Z", "+00:00"))
        age = ((maintenant or datetime.now(timezone.utc)) - genere).total_seconds()
        if age > float(etat.get("valide_s", 1200)):
            return "INCONNU"
        return str(etat["niveaux"]["claude"]).upper()
    except (OSError, ValueError, KeyError, TypeError):
        return "INCONNU"


def apostrophes(texte: str) -> str:
    return texte.replace("'", "''")


def commande_session(entree: dict) -> str:
    """Reprise de la conversation, sans consigne et sans option d'autorisation : la session attend un message."""
    if not re.fullmatch(r"[0-9a-fA-F\-]{36}", entree["id"]):
        raise ValueError(f"identifiant de conversation invalide : {entree['id']}")
    modele = f"--model {entree['modele']} " if re.fullmatch(r"[\w.\-\[\]]+", entree.get("modele") or "") else ""
    nom = entree.get("nom_lancement") or entree.get("nom") or "Agent studio_jeux"
    return (NETTOYAGE + f"Set-Location '{apostrophes(entree['dossier'])}'; "
            + f"claude {modele}--resume {entree['id']} --remote-control '{apostrophes(nom)}'")


def a_relancer(entrees: list[dict], vivantes: set[str], appli_presente: bool) -> list[dict]:
    retenues = []
    for e in entrees:
        if not e.get("rouvrir") or e.get("principale"):
            continue
        if e["genre"] == "session" and e["id"] in vivantes:
            continue
        if e["genre"] == "appli" and appli_presente:
            continue
        retenues.append(e)
    return retenues


def _terminaux() -> dict[int, dict]:
    connus = bureau.processus()
    return {f["hwnd"]: f for f in bureau.fenetres()
            if (connus.get(f["pid"], {}).get("Name") or "").lower() in TERMINAUX}


def ouvrir_session(entree: dict) -> bool:
    avant = set(_terminaux())
    subprocess.Popen(["powershell", "-NoProfile", "-Command",
                      "Start-Process powershell -ArgumentList '-NoExit','-Command','"
                      + apostrophes(commande_session(entree)) + "'"])
    fin = time.time() + ATTENTE_FENETRE
    while time.time() < fin:
        time.sleep(1)
        nouvelles = [h for h in _terminaux() if h not in avant]
        if nouvelles:
            if entree.get("fenetre"):
                time.sleep(1)
                bureau.placer(nouvelles[0], entree["fenetre"])
            return True
    return False


def ouvrir_appli(entree: dict) -> bool:
    subprocess.Popen(entree["lancer"], cwd=entree["dossier"])
    fin = time.time() + ATTENTE_FENETRE + 10
    while time.time() < fin:
        time.sleep(1)
        for f in bureau.releve():
            if "--app=http://127.0.0.1:4100" in f["commande"]:
                if entree.get("fenetre"):
                    bureau.placer(f["hwnd"], entree["fenetre"])
                return True
    return False


def replacer(entrees: list[dict]) -> int:
    """Replace les fenetres deja ouvertes des entrees choisies."""
    processus = processus_complets()
    fenetres = [{**f, "programme": (processus.get(f["pid"], {}).get("Name") or "").lower(),
                 "commande": processus.get(f["pid"], {}).get("CommandLine") or ""} for f in bureau.fenetres()]
    vivantes = {s["sessionId"]: s for s in lire_sessions()
                if str(s.get("pid", "")).isdigit() and int(s["pid"]) in processus}
    prises, placees = set(), 0
    for e in entrees:
        if not e.get("rouvrir") or not e.get("fenetre"):
            continue
        if e["genre"] == "appli":
            trouvee = next((f for f in fenetres if "--app=http://127.0.0.1:4100" in f["commande"]), None)
        else:
            trouvee = fenetre_de(vivantes[e["id"]], fenetres, prises) if e["id"] in vivantes else None
        if trouvee:
            prises.add(trouvee["hwnd"])
            bureau.placer(trouvee["hwnd"], e["fenetre"])
            placees += 1
    return placees


def relancer(essai: bool = False, forcer: bool = False, fichier: Path = FICHIER) -> int:
    entrees = charger(fichier)
    if not entrees:
        print("Aucun releve. Lancer d'abord : python run_systeme.py relever")
        return 1
    if ARRET.exists() and not essai:
        print(f"Relance interdite : le fichier d'arret {ARRET} existe.")
        return 3
    processus = processus_complets()
    vivantes = {s["sessionId"] for s in lire_sessions()
                if str(s.get("pid", "")).isdigit() and int(s["pid"]) in processus}
    appli = any("--app=http://127.0.0.1:4100" in (p.get("CommandLine") or "") for p in processus.values())
    liste = a_relancer(entrees, vivantes, appli)
    niveau = niveau_claude()
    sessions = [e for e in liste if e["genre"] == "session"]
    if sessions and niveau in NIVEAUX_BLOQUANTS and not forcer:
        print(f"Niveau Claude {niveau} : les {len(sessions)} sessions ne sont pas relancees (--forcer pour passer outre).")
        liste = [e for e in liste if e["genre"] != "session"]
    if essai:
        for e in liste:
            print(f"A relancer : {e['genre']} {e['nom']}")
            print("  " + (commande_session(e) if e["genre"] == "session" else e["lancer"]))
        print(f"{len(liste)} a relancer, niveau Claude {niveau}")
        return 0
    ouvertes = 0
    for e in liste:
        reussi = ouvrir_session(e) if e["genre"] == "session" else ouvrir_appli(e)
        ouvertes += reussi
        print(f"{'ouverte' if reussi else 'fenetre non vue'} : {e['genre']} {e['nom']}")
    placees = replacer(entrees)
    print(f"{ouvertes} relancees sur {len(liste)}, {placees} fenetres deja ouvertes replacees")
    return 0


def candidats_obsoletes(sessions: list[dict], processus: dict, fenetres: list[dict], entrees: list[dict],
                        registre: list[dict], racine: Path = RACINE) -> list[dict]:
    """Fenetres du perimetre qu'aucune session a rouvrir n'utilise, reconnues par leur titre.

    Jamais la fenetre de la session principale, d'une session d'un autre projet ou a rouvrir ; jamais une
    fenetre dont le titre est partage par deux fenetres ou deux sessions vivantes : le titre ne dit plus laquelle.
    """
    dossiers = perimetre(registre, racine)
    vivantes = [s for s in sessions if str(s.get("pid", "")).isdigit() and int(s["pid"]) in processus]
    choix = {e["id"]: e for e in entrees if e["genre"] == "session"}
    noms = {(n or "").strip().lower() for e in choix.values() for n in (e.get("nom"), e.get("nom_lancement")) if n}

    def sessions_nommees(nom: str) -> list[dict]:
        return [s for s in vivantes if (s.get("name") or "").strip().lower() == nom]

    def a_fermer(s: dict) -> bool:
        e = choix.get(s["sessionId"])
        return dossier_cle(s["cwd"]) in dossiers and bool(e) and not e.get("rouvrir") and not e.get("principale")

    resultat = []
    for f in fenetres:
        titre = nettoyer_titre(f["titre"])
        if f["programme"] in TERMINAUX:
            nom = titre
            if sum(1 for g in fenetres if g["programme"] in TERMINAUX and nettoyer_titre(g["titre"]) == nom) > 1:
                continue
            genre = "terminal"
        elif f["programme"] == "code.exe":
            nom = next((n for n in sorted(noms, key=len, reverse=True) if titre.startswith(n)), None)
            if nom is None:
                continue
            genre = "vscode"
        else:
            continue
        ici = sessions_nommees(nom)
        if not ici and nom in noms:
            resultat.append({"hwnd": f["hwnd"], "titre": f["titre"], "genre": genre, "raison": "session terminee"})
        elif len(ici) == 1 and a_fermer(ici[0]):
            resultat.append({"hwnd": f["hwnd"], "titre": f["titre"], "genre": genre,
                             "raison": "session a ne pas rouvrir : " + (ici[0].get("name") or nom)})
    return resultat


def releve_vivant() -> tuple[list[dict], dict, list[dict]]:
    processus = processus_complets()
    fenetres = []
    for f in bureau.fenetres():
        p = processus.get(f["pid"], {})
        fenetres.append({**f, "programme": (p.get("Name") or "").lower(), "commande": p.get("CommandLine") or ""})
    return lire_sessions(), processus, fenetres


def lister_obsoletes(fichier: Path = OBSOLETES) -> list[dict]:
    sessions, processus, fenetres = releve_vivant()
    liste = candidats_obsoletes(sessions, processus, fenetres, charger(), lire_registre())
    fichier.parent.mkdir(parents=True, exist_ok=True)
    fichier.write_text(json.dumps(liste, ensure_ascii=False, indent="\t"), encoding="utf-8")
    return liste


def fermer(numeros: list[int], fichier: Path = OBSOLETES) -> int:
    """Ferme poliment (WM_CLOSE) les fenetres de la derniere liste, si elles portent encore le meme titre."""
    try:
        liste = json.loads(fichier.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        print("Aucune liste. Lancer d'abord : python run_systeme.py obsoletes")
        return 1
    _, _, courantes = releve_vivant()
    titres = {f["hwnd"]: f["titre"] for f in courantes}
    fermees = 0
    for n in numeros:
        if n < 1 or n > len(liste):
            print(f"numero hors liste : {n}")
            continue
        voulue = liste[n - 1]
        if titres.get(voulue["hwnd"]) != voulue["titre"]:
            print(f"{n} : la fenetre a change ou n'existe plus, rien fait ({voulue['titre'][:50]})")
            continue
        ctypes.windll.user32.PostMessageW(voulue["hwnd"], WM_CLOSE, 0, 0)
        time.sleep(3)
        reste = any(f["hwnd"] == voulue["hwnd"] for f in bureau.fenetres())
        print(f"{n} : {'encore ouverte (une confirmation attend peut-etre)' if reste else 'fermee'} : {voulue['titre'][:60]}")
        fermees += 0 if reste else 1
    print(f"{fermees} fenetre(s) fermee(s)")
    return 0


def afficher(entrees: list[dict]) -> None:
    for i, e in enumerate(entrees, 1):
        f = e.get("fenetre")
        place = "sans fenetre" if not f else ("reduite" if f["etat"] == 2 else str(f["cadre"]))
        role = "principale" if e.get("principale") else (e.get("agent") or e.get("origine") or e["genre"])
        print(f"{i:>2} {'oui' if e.get('rouvrir') else 'non'} | {role:<14} | {e['nom'][:44]:<44} | "
              f"{Path(e['dossier']).name:<12} | {e.get('modele') or '-':<16} | {place}")


def main(arguments: list[str]) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
    action = arguments[0] if arguments else "voir"
    if action == "relever":
        afficher(relever())
        return 0
    if action == "voir":
        afficher(charger())
        return 0
    if action in ("choisir", "oublier"):
        entrees = charger()
        attendu = 3 if action == "choisir" else 2
        if len(arguments) != attendu or (action == "choisir" and arguments[2] not in ("oui", "non")):
            print("usage : choisir <numero|tous> oui|non ; oublier <numero>")
            return 2
        cibles = range(len(entrees)) if arguments[1] == "tous" else [int(n) - 1 for n in arguments[1].split(",")]
        if any(i < 0 or i >= len(entrees) for i in cibles):
            print("numero hors du releve")
            return 2
        if action == "choisir":
            for i in cibles:
                entrees[i]["rouvrir"] = arguments[2] == "oui"
        else:
            entrees = [e for i, e in enumerate(entrees) if i not in set(cibles)]
        sauver(entrees)
        afficher(entrees)
        return 0
    if action == "relancer":
        return relancer(essai="--essai" in arguments, forcer="--forcer" in arguments)
    if action == "obsoletes":
        liste = lister_obsoletes()
        for i, c in enumerate(liste, 1):
            print(f"{i:>2} | {c['genre']:<8} | {c['titre'][:50]:<50} | {c['raison'][:70]}")
        print(f"{len(liste)} fenetre(s) obsolete(s) proposee(s)")
        return 0
    if action == "fermer":
        if len(arguments) != 2:
            print("usage : fermer <numero,numero|tous>")
            return 2
        try:
            total = len(json.loads(OBSOLETES.read_text(encoding="utf-8")))
            numeros = list(range(1, total + 1)) if arguments[1] == "tous" else [int(n) for n in arguments[1].split(",")]
        except (OSError, ValueError):
            print("usage : fermer <numero,numero|tous> apres obsoletes")
            return 2
        return fermer(numeros)
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
