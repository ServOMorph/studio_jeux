import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config

POLL = 0.5


def latest_session(root):
    sessions = [p for p in root.iterdir() if p.is_dir()] if root.is_dir() else []
    return max(sessions, key=lambda p: p.stat().st_mtime) if sessions else None


def read_text(path):
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return ""
    return " ".join(str(data.get("texte", "")).split()) if isinstance(data, dict) else ""


def listen(root, since, once):
    seen = set()
    current = None
    while True:
        session = latest_session(root)
        if session is not None and (current is None or session != current):
            if current is not None:
                seen = set()
            current = session
            print("SESSION %s" % session.name, flush=True)
        if current is not None:
            for path in sorted(current.glob("*.json")):
                if path.name in seen or path.stat().st_mtime < since:
                    continue
                seen.add(path.name)
                text = read_text(path)
                if text:
                    print("VOIX %s | %s" % (path.stem, text), flush=True)
        if once:
            return 0
        time.sleep(POLL)


def main():
    parser = argparse.ArgumentParser(description="Affiche chaque phrase transcrite en direct, une ligne par segment.")
    parser.add_argument("--racine", type=Path, help="dossier des transcriptions en direct (defaut : <sortie>/direct)")
    parser.add_argument("--depuis", type=float, default=None, help="horodatage minimal ; par defaut, maintenant")
    parser.add_argument("--une-fois", action="store_true")
    cfg, args = config.analyser(parser)
    racine = args.racine or cfg.direct
    since = time.time() if args.depuis is None else args.depuis
    try:
        return listen(racine, since, args.une_fois)
    except KeyboardInterrupt:
        return 0


if __name__ == "__main__":
    sys.exit(main())
