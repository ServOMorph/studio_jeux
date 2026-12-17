import json
import os
import tempfile
import time
from pathlib import Path


def ecrire_json(chemin: Path, valeur) -> None:
    chemin.parent.mkdir(parents=True, exist_ok=True)
    descripteur, temporaire = tempfile.mkstemp(dir=chemin.parent, prefix=chemin.name, suffix=".tmp")
    try:
        with os.fdopen(descripteur, "w", encoding="utf-8") as f:
            json.dump(valeur, f, ensure_ascii=False, indent="\t")
        for essai in range(10):
            try:
                os.replace(temporaire, chemin)
                return
            except PermissionError:
                if essai == 9:
                    raise
                time.sleep(0.1)
    finally:
        if os.path.exists(temporaire):
            os.remove(temporaire)
