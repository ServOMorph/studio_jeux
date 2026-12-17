import json
import sys
import time

reprise = sys.argv[sys.argv.index("--resume") + 1] if "--resume" in sys.argv else "aucune"
sys.stdout.reconfigure(encoding="utf-8")


def emettre(evenement):
    print(json.dumps({**evenement, "session_id": "s1"}), flush=True)


def morceau(texte):
    emettre({"type": "stream_event", "event": {"type": "content_block_delta",
                                               "delta": {"type": "text_delta", "text": texte}}})


if reprise == "perdue":
    sys.exit("session introuvable")

for ligne in sys.stdin.buffer:
    message = json.loads(ligne.decode("utf-8"))["message"]["content"]
    if "meurs" in message and reprise == "aucune":
        sys.exit("mort voulue")
    if "lent" in message:
        time.sleep(30)
    if "attends" in message:
        time.sleep(1)
    texte = f"recu {message} reprise {reprise}"
    if "recherche" in message:
        texte = "[RD] Reformulation R&D."
    elif "relaie" in message:
        texte = "[RELAIS] Reformulation pour la session."
    morceau(texte[:5])
    if "progressif" in message:
        time.sleep(1.5)
    morceau(texte[5:])
    emettre({"type": "result", "is_error": "echec" in message, "result": texte,
             "usage": {"input_tokens": 2, "cache_creation_input_tokens": 3,
                       "cache_read_input_tokens": 4, "output_tokens": 5}})
    reprise = "s1"
