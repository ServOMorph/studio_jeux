import argparse
import json
import re
import threading
from pathlib import Path
from urllib.parse import urlsplit

from flask import Flask, abort, jsonify, request, send_from_directory

from captures import PAR_MESSAGE, brancher_captures, dossier_captures, existe
from chat import ACCUEIL, Chat, ReponseEnCours, SessionAbsente
from consoles import brancher_consoles
from contexte import assembler, bloc_projet
from equipe import lire_equipe
from etat import etat_projet, version
from manette import brancher_manette
from mise_en_page import brancher_mise_en_page
from monde import brancher_monde
from guidage import brancher_guidage
from nouveautes import brancher_nouveautes
from orchestrateur import brancher_orchestrateur, detail_tranche, vue_ensemble
from permanents import brancher_permanents
from vram import brancher_vram
from retours import STATUTS, FichierIllisible, Retours, RetourInconnu
from phases import modes_projet
from quotas import brancher_quotas
from rd import ChatRecherche, brancher_rd
from routes_tranche4 import brancher
from radio import brancher_radio
from routes_assets import brancher_assets
from versions_assets import brancher_versions
from atelier import brancher_atelier
from routes_documents import brancher_documents
from ecrans import brancher_ecrans
from videos import brancher_videos
from planning import brancher_planning
from prompts import brancher_prompts
from titrages import brancher_titrages
from vitesses import brancher_vitesses
from taches import TacheEnCours, Taches

ICI = Path(__file__).resolve().parent


def _dossier_images(ici: Path) -> Path:
    for parent in (ici.parents[1], *ici.parents):
        candidat = parent / "DESIGN" / "appli_studio" / "maquette" / "img"
        if candidat.is_dir():
            return candidat
    return ici.parents[1] / "DESIGN" / "appli_studio" / "maquette" / "img"


IMAGES = _dossier_images(ICI)
PORT = 4100
TEXTE_MAX = 8000
ECRAN_ID = re.compile(r"[a-z]{1,20}(/[A-Za-z0-9_.-]{1,64})?")
PAGES = {"jeux": "Jeux", "tests": "Tests", "equipe": "Équipe", "studio": "Studio", "assets": "Assets",
         "design": "Design", "orchestrateur": "Orchestrateur", "manette": "Manette", "videos": "Vidéos", "radio": "Radio",
         "rd": "R&D", "consoles": "Consoles", "titrage": "Titrage", "prompts": "Prompts", "planning": "Planning",
         "miseenpage": "Mise en page"}


def charger_registre(chemin: Path) -> dict[str, dict]:
    projets = json.loads(chemin.read_text(encoding="utf-8"))["projets"]
    return {p["id"]: p for p in projets}


def image_presente(nom: str) -> str:
    return nom if nom and (IMAGES / nom).is_file() else ""


def creer_app(registre: Path = ICI / "projets.json", dossier_sorties: Path | None = None,
              donnees: Path = ICI / "donnees", commande_chat: list[str] | None = None,
              racine: Path = ICI.parents[1], port: int = PORT, quotas_url: str | None = None,
              quotas_chemin: Path | str | None = None) -> Flask:
    app = Flask(__name__, static_folder=None)
    projets = charger_registre(Path(registre))
    taches = Taches(dossier_sorties)
    retours = Retours(donnees)
    chat = Chat(donnees, racine, commande_chat, contexte=lambda ecran: contexte_ecran(ecran))
    recherche = ChatRecherche(donnees)
    hotes = {"127.0.0.1", "localhost", f"127.0.0.1:{port}", f"localhost:{port}"}
    app.config["MAX_CONTENT_LENGTH"] = 64 * 1024

    @app.before_request
    def refuser_origine_externe():
        if request.headers.get("Host", "") not in hotes:
            abort(403)
        origine = request.headers.get("Origin")
        if origine is not None and urlsplit(origine).netloc != request.headers["Host"]:
            abort(403)

    def trouver(identifiant: str) -> dict:
        projet = projets.get(identifiant)
        if projet is None:
            abort(404)
        return projet

    def agent_chat(valeur) -> str | None:
        if valeur is not None and valeur not in ("recherche", "consoles"):
            abort(400)
        return valeur

    def saisie(cle: str, obligatoire: bool = True) -> str:
        corps = request.get_json(silent=True)
        valeur = corps.get(cle, "") if isinstance(corps, dict) else None
        if not isinstance(valeur, str) or len(valeur) > TEXTE_MAX or (obligatoire and not valeur.strip()):
            abort(400)
        return valeur.strip()

    def ecran_valide(identifiant) -> str:
        if not isinstance(identifiant, str) or not ECRAN_ID.fullmatch(identifiant):
            abort(400)
        if identifiant.split("/")[0] not in PAGES:
            abort(400)
        return identifiant

    def ecran_recu(ecran) -> dict | None:
        if ecran is None:
            return None
        if not isinstance(ecran, dict) or not isinstance(ecran.get("titre"), str):
            abort(400)
        return {"id": ecran_valide(ecran.get("id")), "titre": " ".join(ecran["titre"].split())[:120]}

    def ecran_designe(identifiant) -> dict:
        page, _, element = ecran_valide(identifiant).partition("/")
        nom = projets.get(element, {}).get("nom", element.replace("tranche-", "Tranche "))
        return {"id": identifiant, "titre": f"{PAGES[page]} : {nom}" if element else PAGES[page]}

    etats: dict[str, dict] = {}
    verrou_etats = threading.Lock()
    for identifiant, projet in projets.items():
        etats[identifiant] = etat_projet(projet, avec_commit=False)

    def rafraichir_etat(identifiant: str) -> None:
        try:
            etat = etat_projet(projets[identifiant])
        except Exception:
            return
        with verrou_etats:
            etats[identifiant] = etat

    for identifiant in projets:
        threading.Thread(target=rafraichir_etat, args=(identifiant,), daemon=True).start()

    def fiche(projet: dict) -> dict:
        with verrou_etats:
            etat = etats.get(projet["id"]) or etat_projet(projet, avec_commit=False)
        return {
            **{c: projet.get(c, "") for c in ("id", "nom", "dossier", "moteur", "note")},
            "image": image_presente(projet.get("image", "")),
            "peut_lancer": bool(projet.get("lancer")),
            "reserve_vram": bool(projet.get("lancer")),
            "peut_tester": bool(projet.get("tester")),
            "retours_jeu": bool(projet.get("retours")),
            "en_dev": projet.get("en_dev") is True,
            "modes": modes_projet(projet),
            "etat": etat,
        }

    def contexte_orchestrateur(element: str) -> list[str]:
        numero = element.removeprefix("tranche-")
        if numero.isdigit():
            t = detail_tranche(Path(racine), donnees, int(numero))
            if t:
                commit = t["commit"]["message"] if t["commit"] else "aucun"
                return ([f"{t['titre']} : {t['libelle']}", f"Commit : {commit}",
                         f"Contrôle : {t['controle'] or 'pas de bilan'}",
                         f"Fichiers : CODEUR/brief_tranche{numero}.md, TESTEUR/bilan_tranche{numero}*.md"] + t["resume"])
        vue = vue_ensemble(Path(racine), donnees)
        lignes = [f"Tâche en cours : {vue['tache']['texte']}"] if vue["tache"] else []
        lignes += [f"- {a['nom']} : {a['etat'] or 'non déclaré'} {a['tache']}" for a in vue["agents"]]
        lignes += [f"Tranche {t['numero']} : {t['libelle']}" for t in (vue["tranches"] or [])[:8]]
        return lignes + ["Fichiers : roadmap_dynamique.md, _contexte/journal_session.md"]

    def contexte_ecran(ecran: dict) -> str:
        page, _, element = ecran["id"].partition("/")
        if element in projets:
            recentes = [t for t in taches.recentes() if t["projet"] == element]
            return assembler(ecran, bloc_projet(fiche(projets[element]), recentes))
        if page == "orchestrateur":
            return assembler(ecran, contexte_orchestrateur(element))
        lignes = []
        if page in ("jeux", "tests") and not element:
            lignes = [f"- {p.get('nom', i)} : {p.get('dossier', '')}" for i, p in projets.items()]
        return assembler(ecran, lignes)

    @app.get("/")
    def accueil():
        return send_from_directory(ICI / "web", "index.html")

    @app.get("/web/<path:nom>")
    def fichiers_web(nom):
        return send_from_directory(ICI / "web", nom)

    @app.get("/img/<path:nom>")
    def images(nom):
        return send_from_directory(IMAGES, nom)

    @app.get("/api/version")
    def version_studio():
        return jsonify(version(ICI))

    @app.get("/api/projets")
    def liste():
        return jsonify([fiche(p) for p in projets.values()])

    @app.get("/api/projets/<identifiant>")
    def detail(identifiant):
        return jsonify(fiche(trouver(identifiant)))

    @app.post("/api/projets/<identifiant>/<any(lancer, tester):action>")
    def executer(identifiant, action):
        projet = trouver(identifiant)
        commande = projet.get(action)
        if not commande:
            return jsonify(erreur="Aucune commande enregistrée pour ce projet."), 409
        try:
            tache = taches.demarrer(identifiant, action, commande, projet["dossier"])
        except TacheEnCours:
            message = "Des tests sont déjà en cours" if action == "tester" else "Le jeu est déjà en cours d'exécution"
            return jsonify(erreur=f"{message} pour ce projet."), 409
        except OSError as erreur:
            return jsonify(erreur=f"Démarrage impossible : {erreur}"), 500
        return jsonify(tache=tache), 202

    @app.get("/api/taches")
    def taches_recentes():
        return jsonify(taches.recentes())

    @app.get("/api/taches/<identifiant>")
    def tache(identifiant):
        etat = taches.etat(identifiant)
        if etat is None:
            abort(404)
        return jsonify(etat)

    @app.get("/api/projets/<identifiant>/retours")
    def liste_retours(identifiant):
        projet = trouver(identifiant)
        try:
            return jsonify(retours.lister(projet))
        except FichierIllisible:
            return jsonify(erreur="Le fichier des retours est illisible."), 409

    @app.post("/api/projets/<identifiant>/retours")
    def ajouter_retour(identifiant):
        projet = trouver(identifiant)
        titre, texte = saisie("titre", obligatoire=False), saisie("texte")
        try:
            return jsonify(id=retours.ajouter(projet, titre, texte)), 201
        except FichierIllisible:
            return jsonify(erreur="Le fichier des retours est illisible : rien n'a été écrit."), 409
        except OSError as erreur:
            return jsonify(erreur=f"Enregistrement impossible : {erreur}"), 500

    def modifier_retour(identifiant, operation):
        projet = trouver(identifiant)
        try:
            operation(projet)
        except RetourInconnu:
            abort(404)
        except FichierIllisible:
            return jsonify(erreur="Le fichier des retours est illisible : rien n'a été écrit."), 409
        except OSError as erreur:
            return jsonify(erreur=f"Enregistrement impossible : {erreur}"), 500
        return jsonify(ok=True)

    @app.post("/api/projets/<identifiant>/retours/<retour>/statut")
    def statut_retour(identifiant, retour):
        statut = saisie("statut")
        if statut not in STATUTS:
            abort(400)
        return modifier_retour(identifiant, lambda projet: retours.changer_statut(projet, retour, statut))

    @app.post("/api/projets/<identifiant>/retours/<retour>/reponses")
    def repondre_retour(identifiant, retour):
        texte = saisie("texte")
        return modifier_retour(identifiant, lambda projet: retours.repondre(projet, retour, texte))

    @app.post("/api/chat/nouvelle")
    def nouvelle_conversation():
        corps = request.get_json(silent=True)
        ecran = ecran_recu(corps.get("ecran") if isinstance(corps, dict) else None)
        try:
            chat.nouvelle((ecran or ACCUEIL)["id"])
        except ReponseEnCours:
            return jsonify(erreur="Une réponse est en cours."), 409
        return jsonify(ok=True)

    @app.get("/api/chat")
    def historique_chat():
        agent = agent_chat(request.args.get("agent"))
        if agent == "recherche":
            return jsonify(recherche.lire())
        if agent == "consoles":
            return jsonify([m for m in chat.lire() if (m.get("ecran") or {}).get("id") == "consoles"])
        return jsonify(chat.lire())

    @app.post("/api/chat")
    def envoyer_chat():
        corps = request.get_json(silent=True)
        corps = corps if isinstance(corps, dict) else {}
        agent = agent_chat(corps.get("agent"))
        captures = corps.get("captures", [])
        dossier = dossier_captures(donnees)
        if not isinstance(captures, list) or len(captures) > PAR_MESSAGE or not all(existe(dossier, n) for n in captures):
            abort(400)
        message = saisie("message", obligatoire=not captures)
        if agent == "recherche":
            identifiant, statut = recherche.envoyer(message, captures)
            return jsonify(id=identifiant, statut=statut), 202
        if corps.get("urgent") is True:
            return jsonify(id=chat.signaler(message, ecran_recu(corps.get("ecran")), captures)), 202
        try:
            return jsonify(id=chat.envoyer(message, ecran_recu(corps.get("ecran")), captures,
                                           corps.get("session") is True)), 202
        except SessionAbsente:
            return jsonify(erreur="La session Claude Code n'écoute pas."), 409
        except ReponseEnCours:
            return jsonify(erreur="Une réponse est déjà en cours."), 409

    @app.post("/api/chat/ecrire")
    def ecrire_chat():
        texte = saisie("texte")
        ecran = ecran_designe(request.get_json(silent=True).get("ecran"))
        return jsonify(id=chat.ecrire(ecran, texte)), 201

    @app.post("/api/chat/lu")
    def lire_chat():
        chat.marquer_lu(ecran_valide(saisie("ecran")))
        return jsonify(ok=True)

    @app.get("/api/chat/etat")
    def etat_chat():
        agent = agent_chat(request.args.get("agent"))
        if agent == "recherche":
            return jsonify(session=recherche.a_l_ecoute())
        return jsonify(session=chat.session_a_l_ecoute())

    @app.get("/api/chat/demandes")
    def demandes_chat():
        return jsonify(chat.demandes_en_attente())

    @app.get("/api/chat/mesures")
    def mesures_chat():
        return jsonify(chat.mesures())

    @app.get("/api/chat/attente")
    def attente_chat():
        agent = agent_chat(request.args.get("agent"))
        if agent == "recherche":
            return jsonify(recherche.attente())
        messages = chat.attente()
        if agent == "consoles":
            messages = [m for m in messages if (m.get("ecran") or {}).get("id") == "consoles"]
        return jsonify(messages)

    @app.post("/api/chat/<identifiant>/reponse")
    def repondre_chat(identifiant):
        corps = request.get_json(silent=True)
        texte = corps.get("texte") if isinstance(corps, dict) else None
        if not isinstance(texte, str) or not texte.strip():
            abort(400)
        if not (chat.repondre_session(identifiant, texte.strip()) or recherche.repondre(identifiant, texte.strip())):
            abort(404)
        return jsonify(ok=True)

    @app.get("/api/chat/<identifiant>")
    def reponse_chat(identifiant):
        reponse = chat.reponse(identifiant) or recherche.reponse(identifiant)
        if reponse is None:
            abort(404)
        return jsonify(reponse)

    @app.get("/api/equipe")
    def equipe():
        return jsonify(lire_equipe(racine, donnees))

    brancher(app, projets)
    brancher_quotas(app, donnees, quotas_url, quotas_chemin)
    brancher_vitesses(app, donnees)
    brancher_rd(app, chat.rd)
    brancher_consoles(app, donnees)
    brancher_captures(app, donnees)
    brancher_manette(app, donnees)
    brancher_videos(app, racine)
    brancher_radio(app, donnees, projets)
    brancher_titrages(app, donnees)
    brancher_prompts(app, donnees)
    brancher_planning(app, racine)
    brancher_mise_en_page(app, donnees)
    brancher_ecrans(app, donnees)
    brancher_orchestrateur(app, racine, donnees)
    brancher_permanents(app, donnees, racine)
    brancher_vram(app, projets, taches)
    brancher_monde(app, racine, donnees, chat)
    brancher_nouveautes(app, donnees)
    brancher_guidage(app, donnees, projets, racine)
    brancher_assets(app, projets, donnees, Path(racine) / "jeux")
    brancher_versions(app, Path(racine) / "DESIGN" / "appli_studio" / "assets_versions.json")
    brancher_atelier(app, projets, donnees, precharger=True)
    brancher_documents(app, projets, racine)
    return app


if __name__ == "__main__":
    analyseur = argparse.ArgumentParser()
    analyseur.add_argument("--port", type=int, default=PORT)
    port = analyseur.parse_args().port
    creer_app(port=port).run(host="127.0.0.1", port=port, threaded=True)
