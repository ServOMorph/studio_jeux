from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config

STATUSES = ("new", "in_analysis", "waiting_validation", "resolved", "blocked")
TITLE_LENGTH = 64


def load_notes(path: Path) -> list[dict]:
    if not path.exists():
        return []
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        raise SystemExit(f"Fichier de retours illisible : {path}")
    if not isinstance(raw, list):
        return []
    notes: list[dict] = []
    for index, item in enumerate(raw):
        if not isinstance(item, dict):
            continue
        content = str(item.get("content", "")).strip()
        if not content:
            continue
        if not item.get("id"):
            item["id"] = f"ancien_{index}"
        if not str(item.get("title", "")).strip():
            item["title"] = content[:TITLE_LENGTH]
        if item.get("status") not in STATUSES:
            item["status"] = "new"
        if not isinstance(item.get("messages"), list) or not item["messages"]:
            item["messages"] = [{"role": "user", "created_at": item.get("created_at", ""), "content": content}]
        notes.append(item)
    return notes


def save_notes(path: Path, notes: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(notes, ensure_ascii=False, indent="\t"), encoding="utf-8")


def find_note(notes: list[dict], note_id: str) -> dict:
    for note in notes:
        if note["id"] == note_id:
            return note
    raise SystemExit(f"Retour introuvable : {note_id}")


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Lit et répond aux retours saisis en jeu (panneau de retours du composant studio_playtest).")
    parser.add_argument("--fichier", type=Path, help="fichier de retours (defaut : <userdata>/studio_playtest/retours.json)")
    config.ajouter_arguments(parser)
    subparsers = parser.add_subparsers(dest="action", required=True)
    listing = subparsers.add_parser("list")
    listing.add_argument("--actifs", action="store_true")
    reply = subparsers.add_parser("reply")
    reply.add_argument("id")
    reply.add_argument("message")
    reply.add_argument("--status", choices=STATUSES, default="waiting_validation")
    status = subparsers.add_parser("status")
    status.add_argument("id")
    status.add_argument("value", choices=STATUSES)
    rename = subparsers.add_parser("rename")
    rename.add_argument("id")
    rename.add_argument("title")
    args = parser.parse_args()
    fichier = args.fichier or config.depuis_arguments(args).retours
    notes = load_notes(fichier)
    if args.action == "list":
        shown = [note for note in notes if note["status"] != "resolved"] if args.actifs else notes
        print(json.dumps(shown, ensure_ascii=False, indent=2))
        return 0
    note = find_note(notes, args.id)
    if args.action == "reply":
        message = args.message.strip()
        if not message:
            raise SystemExit("Message vide.")
        note["messages"].append({"role": "assistant", "created_at": datetime.now().isoformat(timespec="seconds"), "content": message})
        note["status"] = args.status
    elif args.action == "status":
        note["status"] = args.value
    else:
        title = args.title.strip()
        if not title:
            raise SystemExit("Titre vide.")
        note["title"] = title[:TITLE_LENGTH]
    save_notes(fichier, notes)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
