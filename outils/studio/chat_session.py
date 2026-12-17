import json
import sys
import time
import urllib.request

from vitesses import DONNEES, lire_vitesse

BASE = "http://127.0.0.1:4100/api/chat"


def appeler(url: str, corps: dict | None = None):
    donnees = None if corps is None else json.dumps(corps).encode("utf-8")
    requete = urllib.request.Request(url, donnees, {"Content-Type": "application/json"})
    with urllib.request.urlopen(requete, timeout=10) as reponse:
        return json.load(reponse)


def attendre() -> None:
    while True:
        try:
            messages = appeler(f"{BASE}/attente")
        except OSError:
            messages = []
        if messages:
            print(json.dumps(messages, ensure_ascii=False))
            return
        time.sleep(1)


def main(arguments: list[str], donnees=DONNEES) -> int:
    if len(arguments) == 2 and arguments[0] == "vitesse":
        print(lire_vitesse(donnees, arguments[1].strip().lower()))
        return 0
    sys.exit("usage : chat_session.py attendre | demandes | repondre <id> | ecrire <ecran_id> | vitesse <agent>")


if __name__ == "__main__":
    sys.stdin.reconfigure(encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    if sys.argv[1:] == ["attendre"]:
        attendre()
    elif sys.argv[1:] == ["demandes"]:
        print(json.dumps(appeler(f"{BASE}/demandes"), ensure_ascii=False))
    elif len(sys.argv) == 3 and sys.argv[1] == "repondre":
        appeler(f"{BASE}/{sys.argv[2]}/reponse", {"texte": sys.stdin.read()})
    elif len(sys.argv) == 3 and sys.argv[1] == "ecrire":
        appeler(f"{BASE}/ecrire", {"ecran": sys.argv[2], "texte": sys.stdin.read()})
    else:
        sys.exit(main(sys.argv[1:]))
