import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

from vitesses import DONNEES, lire_vitesse

RACINE = "http://127.0.0.1:4100/api"
BASE = f"{RACINE}/chat"


def appeler(url: str, corps: dict | None = None):
    donnees = None if corps is None else json.dumps(corps).encode("utf-8")
    requete = urllib.request.Request(url, donnees, {"Content-Type": "application/json"})
    with urllib.request.urlopen(requete, timeout=10) as reponse:
        return json.load(reponse)


def attendre(agent: str | None = None) -> None:
    url = f"{BASE}/attente" + (f"?agent={urllib.parse.quote(agent, safe='')}" if agent else "")
    while True:
        try:
            messages = appeler(url)
        except OSError:
            messages = []
        if messages:
            print(json.dumps(messages, ensure_ascii=False))
            return
        time.sleep(1)


def consoles_lire() -> None:
    print(json.dumps(appeler(f"{RACINE}/consoles"), ensure_ascii=False))


def consoles_ecrire(chemin: str) -> None:
    corps = json.loads(Path(chemin).read_text(encoding="utf-8-sig"))
    appeler(f"{RACINE}/consoles/parcours", corps)


def titrages_demandes() -> None:
    print(json.dumps(appeler(f"{RACINE}/titrages/demandes"), ensure_ascii=False))


def titrages_etat(identifiant: str, etat: str) -> None:
    appeler(f"{RACINE}/titrages/demande/etat", {"id": identifiant, "etat": etat})


def main(arguments: list[str], donnees=DONNEES) -> int:
    if len(arguments) == 2 and arguments[0] == "vitesse":
        print(lire_vitesse(donnees, arguments[1].strip().lower()))
        return 0
    if arguments == ["consoles", "lire"]:
        consoles_lire()
        return 0
    if len(arguments) == 3 and arguments[0] == "consoles" and arguments[1] == "ecrire":
        consoles_ecrire(arguments[2])
        return 0
    if arguments == ["titrages", "demandes"]:
        titrages_demandes()
        return 0
    if len(arguments) == 4 and arguments[0] == "titrages" and arguments[1] == "etat":
        titrages_etat(arguments[2], arguments[3])
        return 0
    sys.exit("usage : chat_session.py attendre | demandes | repondre <id> | ecrire <ecran_id> | vitesse <agent>"
             " | rd liste | rd etat <id> <etat> | consoles lire | consoles ecrire <fichier.json>"
             " | titrages demandes | titrages etat <id> <etat>"
             " | attendre --agent recherche | attendre --agent consoles")


def rd_liste() -> None:
    print(json.dumps(appeler(f"{RACINE}/rd"), ensure_ascii=False))


def rd_etat(identifiant: str, etat: str) -> None:
    appeler(f"{RACINE}/rd/{urllib.parse.quote(identifiant, safe='')}/etat", {"etat": etat})


if __name__ == "__main__":
    sys.stdin.reconfigure(encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    arguments = sys.argv[1:]
    if arguments == ["attendre"]:
        attendre()
    elif arguments == ["attendre", "--agent", "recherche"]:
        attendre("recherche")
    elif arguments == ["attendre", "--agent", "consoles"]:
        attendre("consoles")
    elif arguments == ["demandes"]:
        print(json.dumps(appeler(f"{BASE}/demandes"), ensure_ascii=False))
    elif len(sys.argv) == 3 and sys.argv[1] == "repondre":
        appeler(f"{BASE}/{sys.argv[2]}/reponse", {"texte": sys.stdin.read()})
    elif len(sys.argv) == 3 and sys.argv[1] == "ecrire":
        appeler(f"{BASE}/ecrire", {"ecran": sys.argv[2], "texte": sys.stdin.read()})
    elif arguments == ["rd", "liste"]:
        rd_liste()
    elif len(sys.argv) == 5 and sys.argv[1] == "rd" and sys.argv[2] == "etat":
        rd_etat(sys.argv[3], sys.argv[4])
    else:
        sys.exit(main(sys.argv[1:]))
