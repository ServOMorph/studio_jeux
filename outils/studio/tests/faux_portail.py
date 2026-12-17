import json
import os
import sys
from pathlib import Path

arguments = sys.argv[1:]
dossier = Path(os.environ["FAUX_PORTAIL"])
(dossier / "appel.json").write_text(json.dumps(arguments), encoding="utf-8")
if (dossier / "refus").exists():
    print("id=", file=sys.stderr)
    print((dossier / "refus").read_text(encoding="utf-8"), file=sys.stderr)
    raise SystemExit(8)
if arguments[0] == "voix.transcrire":
    sortie = dossier / "resultat.json"
    sortie.write_text(json.dumps({"segments": [{"texte": "bonjour"}, {"text": "le studio"}]}), encoding="utf-8")
else:
    sortie = dossier / "resultat.wav"
    sortie.write_bytes(b"RIFF....WAVEfaux")
print("id=abc", file=sys.stderr)
print(sortie)
