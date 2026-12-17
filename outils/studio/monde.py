"""Monde des agents : repertoire de l'architecture agentique et mise en file d'un travail."""
import json
import os
import re
import tempfile
import threading
import time
import unicodedata
from datetime import date, datetime
from pathlib import Path

from flask import Blueprint, Flask, abort, jsonify, request

from chat import modele_configure
from equipe import LIGNE_ZONE, activites, section
from etat import lire
from orchestrateur import AGENTS, journal, tache_courante

TEXTE_MAX = 300
JOURNAL_MAX = 20
LIGNE_MAX = 300
NOMS = {"studio_jeux": "Studio Jeux", "orchestrateur": "PILOTE", "claude_rapide": "Messager"}
# Autres orthographes acceptees dans donnees/activite.json.
SYNONYMES = {"pilote": "orchestrateur", "studio": "studio_jeux", "studio jeux": "studio_jeux",
             "claude rapide": "claude_rapide", "chat": "claude_rapide"}
ROLE_VIBEOBS = ("Projet voisin, « l'épicier » de la mission Com SV : teste les outils créés par le studio, "
                "les verse au kit et propose des correctifs que Studio Jeux relit avant de les appliquer. "
                "Lit ce projet sans y écrire.")
ETAT_VIBEOBS = Path(r"D:\ServOMorph\VibeObs\_docs\com_sv\agents_monde.json")
VIBEOBS_PEREMPTION = 600
VIBEOBS_MAX = 20
ETATS = {"en cours": "travaille", "en attente": "attend", "termine": "attend"}
ZONE_PARENTE = re.compile(r"^-\s*Zone parente\s*:\s*([\w-]+)", re.MULTILINE)
TITRE_BOITE = re.compile(r"^##[ \t]+bo[iî]te d['’]entr[ée]e[ \t]*$", re.IGNORECASE)
verrou = threading.Lock()


class SectionIntrouvable(Exception):
    pass


class EcritureImpossible(Exception):
    pass


def sans_accent(texte: str) -> str:
    return unicodedata.normalize("NFD", texte).encode("ascii", "ignore").decode().strip().lower()


def une_ligne(texte: str) -> str:
    return " ".join("".join(c if c.isprintable() else " " for c in texte).split())


def declarations(donnees: Path) -> dict[str, dict]:
    trouvees = {}
    for cle, valeur in activites(donnees).items():
        if isinstance(valeur, dict):
            propre = une_ligne(str(cle)).lower()
            trouvees[SYNONYMES.get(propre, propre)] = valeur
    return trouvees


def agent(identifiant: str, nom: str, parent: str | None, genre: str, role: str, activite: dict | None) -> dict:
    activite = activite or {}
    declare = str(activite.get("etat", ""))
    return {"id": identifiant, "nom": nom, "parent": parent, "genre": genre, "role": role,
            "etat": ETATS.get(sans_accent(declare), "inconnu"), "etat_declare": declare,
            "tache": str(activite.get("tache", "")), "depuis": str(activite.get("depuis", "")), "journal": []}


def agents_vibeobs(declaree: dict | None, chemin: Path | None = None, maintenant: datetime | None = None) -> list[dict]:
    """VibeObs et ses agents, lus dans le fichier d'etat que VibeObs ecrit chez elle (lecture seule)."""
    racine_vibeobs = agent("vibeobs", "VibeObs", "studio_jeux", "zone", ROLE_VIBEOBS, declaree)
    racine_vibeobs["pont"] = "Com SV"
    try:
        lu = json.loads(Path(chemin or ETAT_VIBEOBS).read_text(encoding="utf-8"))
        maj = datetime.fromisoformat(str(lu["maj"]))
        decrits = [x for x in lu["agents"] if isinstance(x, dict) and isinstance(x.get("id"), str)][:VIBEOBS_MAX]
    except (OSError, ValueError, KeyError, TypeError):
        return [racine_vibeobs]
    perime = abs(((maintenant or datetime.now()) - maj.replace(tzinfo=None)).total_seconds()) > VIBEOBS_PEREMPTION
    ids = {une_ligne(x["id"]).lower()[:40] for x in decrits}
    trouves = [racine_vibeobs]
    for x in decrits:
        ident = une_ligne(x["id"]).lower()[:40]
        activite = None if perime else {c: une_ligne(str(x.get(c, "")))[:LIGNE_MAX] for c in ("etat", "tache", "depuis")}
        if ident == "vibeobs":
            if activite:
                racine_vibeobs.update({c: v for c, v in agent("", "", None, "", "", activite).items()
                                       if c in ("etat", "etat_declare", "tache", "depuis")})
            continue
        parent = une_ligne(str(x.get("parent") or "vibeobs")).lower()[:40]
        parent = "vibeobs" if parent == "vibeobs" or parent not in ids else f"vibeobs/{parent}"
        trouves.append(agent(f"vibeobs/{ident}", une_ligne(str(x.get("nom") or ident))[:40], parent, "sous-agent",
                             une_ligne(str(x.get("role", "")))[:LIGNE_MAX] or "Agent de VibeObs.", activite))
    return trouves


def zones(racine: Path) -> list[tuple[str, Path]]:
    trouvees = []
    for ligne in lire(racine / ".claude" / "zones.md").splitlines():
        lue = LIGNE_ZONE.match(ligne)
        if lue and lue[1].lower() != "alias":
            chemin = Path(lue[2])
            trouvees.append((lue[1].lower(), chemin if chemin.is_absolute() else racine / chemin))
    return trouvees


def activite_chat(chat) -> tuple[dict, str]:
    """Etat observe par le serveur : une reponse rapide en cours, ou aucune."""
    messages = chat.lire() if chat else None
    if messages is None:
        return {}, ""
    en_cours = [m for m in messages if m.get("etat") == "en_cours" and m.get("via") != "session"]
    dates = [str(m.get("date", "")) for m in messages if m.get("role") == "assistant" and m.get("via") != "session"]
    depuis = max(dates, default="").replace("T", " ")[:16]
    ecoute = ("Une session Claude Code écoute aussi le chat." if chat.session_a_l_ecoute()
              else "Aucune session Claude Code n'écoute le chat.")
    activite = {"etat": "en cours" if en_cours else "en attente", "depuis": depuis,
                "tache": "Réponse en cours dans le chat" if en_cours else "Aucune réponse en cours"}
    return activite, ecoute


def repertoire(racine: Path, donnees: Path, chat=None) -> list[dict]:
    racine = Path(racine)
    declarees = declarations(donnees)
    connues = dict(zones(racine))

    pilote = declarees.get("orchestrateur")
    if not pilote:
        tache = tache_courante(racine, donnees)
        pilote = {"tache": tache["texte"], "etat": "en cours", "depuis": tache["depuis"]} if tache else None

    agents = [
        agent("studio_jeux", NOMS["studio_jeux"], None, "session",
              section(lire(connues.get("studio_jeux", racine) / "agent_role.md"), "Rôle")
              or "Zone racine du projet (aucun agent_role.md).", declarees.get("studio_jeux")),
        agent("orchestrateur", NOMS["orchestrateur"], "studio_jeux", "pilote",
              "Session de pilotage : tient la roadmap dynamique et confie les tâches.", pilote),
    ]
    for alias, dossier in connues.items():
        texte = lire(dossier / "agent_role.md")
        if alias == "studio_jeux" or not texte:
            continue
        parente = ZONE_PARENTE.search(texte)
        parent = parente[1].lower() if parente and parente[1].lower() in connues else "studio_jeux"
        agents.append(agent(alias, alias.upper(), parent, "zone", section(texte, "Rôle"), declarees.get(alias)))

    if "vibeobs" not in connues:
        agents.extend(agents_vibeobs(declarees.get("vibeobs")))

    chat_activite, ecoute = activite_chat(chat)
    modele = modele_configure() if chat else ""
    agents.append(agent("claude_rapide", NOMS["claude_rapide"], "studio_jeux", "chat",
                        " ".join(x for x in ("Répond dans le chat de l'application.",
                                             f"Modèle : {modele}." if modele else "", ecoute) if x),
                        declarees.get("claude_rapide") or chat_activite))

    presents = {a["id"] for a in agents}
    for cle in sorted(set(declarees) - presents):
        parent, barre, nom = cle.partition("/")
        parent = SYNONYMES.get(parent, parent)
        rattache = bool(barre) and parent in presents
        agents.append(agent(cle[:60], (nom if rattache else cle)[:40], parent if rattache else "orchestrateur",
                            "sous-agent", "Sous-agent déclaré dans l'activité.", declarees[cle]))

    commun = journal(lire(racine / "_contexte" / "journal_session.md"))
    for a in agents:
        lignes = []
        if a["id"] in ("studio_jeux", "orchestrateur"):
            lignes = commun
        else:
            if a["id"] in connues:
                lignes = journal(lire(connues[a["id"]] / "_contexte" / "journal_session.md"))
            motif = re.compile(rf"(?<!\w){re.escape(a['nom'])}(?!\w)", re.IGNORECASE)
            lignes = lignes + [x for x in commun if motif.search(x["texte"])]
        lignes = sorted(lignes, key=lambda x: x["date"], reverse=True)[:JOURNAL_MAX]
        a["journal"] = [{**x, "texte": x["texte"][:LIGNE_MAX]} for x in lignes]
    for a in agents:
        a["equipe_pilote"] = a["id"] in AGENTS and a["id"] != "orchestrateur"
    return agents


def inserer(texte: str, ligne: str) -> str:
    """Ajoute la ligne a la fin de la section Boite d'entree, sans toucher au reste."""
    lignes = texte.splitlines(keepends=True)
    fin_de_ligne = "\r\n" if "\r\n" in texte else "\n"
    debut = next((i for i, x in enumerate(lignes) if TITRE_BOITE.match(x.rstrip("\r\n").lstrip("﻿"))), None)
    if debut is None:
        raise SectionIntrouvable
    fin = next((i for i in range(debut + 1, len(lignes)) if lignes[i].startswith("## ")), len(lignes))
    place = max(i for i in range(debut, fin) if lignes[i].strip()) + 1
    if not lignes[place - 1].endswith(("\n", "\r")):
        lignes[place - 1] += fin_de_ligne
    lignes.insert(place, ligne + fin_de_ligne)
    return "".join(lignes)


def mettre_en_file(roadmap: Path, nom: str, texte: str, jour: str = "") -> str:
    ligne = f"- {jour or date.today().isoformat()} · moi (monde, agent {nom}) · {texte} · à trier"
    with verrou:
        for _ in range(5):
            try:
                avant = roadmap.read_bytes()
                nouveau = inserer(avant.decode("utf-8"), ligne).encode("utf-8")
            except FileNotFoundError:
                raise SectionIntrouvable from None
            except UnicodeDecodeError:
                raise EcritureImpossible("la roadmap n'est pas en UTF-8") from None
            descripteur, temporaire = tempfile.mkstemp(dir=roadmap.parent, prefix=roadmap.name, suffix=".tmp")
            try:
                with os.fdopen(descripteur, "wb") as f:
                    f.write(nouveau)
                # Relecture : une autre session a pu ecrire entre temps.
                if roadmap.read_bytes() != avant:
                    continue
                os.replace(temporaire, roadmap)
                return ligne
            except PermissionError:
                time.sleep(0.1)
            finally:
                if os.path.exists(temporaire):
                    os.remove(temporaire)
    raise EcritureImpossible("la roadmap est occupée")


def brancher_monde(app: Flask, racine: Path, donnees: Path, chat=None) -> None:
    """A appeler apres la creation de l'application : les controles Host et Origin restent ceux de l'application."""
    routes = Blueprint("monde", __name__, url_prefix="/api/monde")
    racine = Path(racine)

    @routes.get("")
    def lire_monde():
        return jsonify(agents=repertoire(racine, donnees, chat))

    @routes.post("/travail")
    def travail():
        corps = request.get_json(silent=True)
        if not isinstance(corps, dict):
            abort(400)
        identifiant, texte = corps.get("agent"), corps.get("texte")
        if not isinstance(identifiant, str) or not isinstance(texte, str):
            abort(400)
        texte = une_ligne(texte)
        if not texte or len(texte) > TEXTE_MAX:
            return jsonify(erreur=f"Le travail doit tenir en {TEXTE_MAX} caractères, sans être vide."), 400
        cible = next((a for a in repertoire(racine, donnees, chat) if a["id"] == identifiant), None)
        if cible is None:
            abort(404)
        try:
            ligne = mettre_en_file(racine / "roadmap_dynamique.md", cible["nom"], texte)
        except SectionIntrouvable:
            return jsonify(erreur="Section « Boîte d'entrée » introuvable dans roadmap_dynamique.md : "
                                  "rien n'a été écrit."), 409
        except (EcritureImpossible, OSError) as erreur:
            return jsonify(erreur=f"Enregistrement impossible, rien n'a été écrit : {erreur}"), 500
        return jsonify(ligne=ligne), 201

    app.register_blueprint(routes)
