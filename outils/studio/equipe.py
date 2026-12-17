import json
import re
from pathlib import Path

from etat import elements, lire

LIGNE_ZONE = re.compile(r"^\|\s*([\w-]+)\s*\|\s*(.+?)\s*\|\s*$")


def section(texte: str, titre: str) -> str:
    lignes, dedans = [], False
    for ligne in texte.splitlines():
        if ligne.startswith("## "):
            dedans = ligne[3:].strip().lower() == titre.lower()
        elif dedans:
            lignes.append(ligne)
    return "\n".join(lignes).strip()


def activites(donnees: Path) -> dict:
    try:
        valeur = json.loads((Path(donnees) / "activite.json").read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return {}
    return valeur if isinstance(valeur, dict) else {}


def lire_equipe(racine: Path, donnees: Path) -> list[dict]:
    declarees = activites(donnees)
    agents = []
    for ligne in lire(Path(racine) / ".claude" / "zones.md").splitlines():
        zone = LIGNE_ZONE.match(ligne)
        if not zone or zone.group(1).lower() == "alias":
            continue
        alias, chemin = zone.group(1), zone.group(2)
        dossier = Path(chemin) if Path(chemin).is_absolute() else Path(racine) / chemin
        role = lire(dossier / "agent_role.md")
        if not role:
            continue
        activite = declarees.get(alias)
        agents.append({
            "agent": alias,
            "role": section(role, "Rôle"),
            "actions": elements(lire(dossier / "_contexte" / "signals.md"), "Actions ouvertes"),
            "activite": activite if isinstance(activite, dict) else None,
        })
    return agents
