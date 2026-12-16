import argparse
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config
import moteur_voix as mv

ICI = Path(__file__).resolve().parent


def derniere_session(dossier):
    journaux = sorted(dossier.glob("*.jsonl"))
    return journaux[-1].stem if journaux else None


def lire_journal(chemin):
    evenements = []
    if not chemin.exists():
        return evenements
    for ligne in chemin.read_text(encoding="utf-8").splitlines():
        ligne = ligne.strip()
        if not ligne:
            continue
        try:
            entree = json.loads(ligne)
        except json.JSONDecodeError:
            continue
        if isinstance(entree, dict) and "t" in entree:
            evenements.append(entree)
    return evenements


def debuts_segments(evenements):
    return {e.get("fichier"): float(e["t"]) for e in evenements if e.get("evenement") == "segment"}


def lire_resultat(chemins):
    for chemin in chemins:
        if chemin.suffix == ".json" and chemin.exists():
            try:
                donnees = json.loads(chemin.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                continue
            segments = donnees.get("segments") if isinstance(donnees, dict) else None
            if isinstance(segments, list) and segments:
                resultat = []
                for s in segments:
                    texte = str(s.get("texte", s.get("text", ""))).strip()
                    if texte:
                        resultat.append((float(s.get("debut", s.get("start", 0.0))), texte))
                return resultat
    for chemin in chemins:
        if chemin.suffix == ".txt" and chemin.exists():
            texte = chemin.read_text(encoding="utf-8").strip()
            return [(None, texte)] if texte else []
    return []


class ErreurPortail(Exception):
    pass


def client_portail(cfg):
    ecriture = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        specification = importlib.util.spec_from_file_location("vertia_gen", cfg.portail)
        module = importlib.util.module_from_spec(specification)
        specification.loader.exec_module(module)
    finally:
        sys.dont_write_bytecode = ecriture
    client = module.Client(int(os.environ.get("VERTIA_PORT", "4310")))
    client.assurer_serveur(module.lancer_serveur)
    return client


def annuler_demande(client, identifiant):
    try:
        client.requete("/demandes/" + identifiant + "/annuler", {}, timeout=60)
        return True
    except Exception:
        return False


def demander_portail(cfg, nom, arret=None, delai=300.0, client=None):
    arret = arret or threading.Event()
    identifiant, terminee = None, False
    try:
        client = client or client_portail(cfg)
        identifiant = client.requete("/demandes", {"session": cfg.session_gpu, "capacite": "voix.transcrire", "params": {"source": nom, "langue": "fr"},
                                                   "critere": "", "essais_max": 1}, timeout=120)["id"]
        limite = time.monotonic() + delai
        while not arret.is_set():
            if time.monotonic() > limite:
                raise ErreurPortail("sans réponse après %.0f s, demande annulée" % delai)
            try:
                demande = client.requete("/demandes/" + identifiant, timeout=30)
            except OSError:
                arret.wait(1.0)
                continue
            if demande["etat"] in ("livre", "valide"):
                terminee = True
                return [Path(c) for c in demande.get("chemins", [])]
            if demande["etat"] in ("echec", "annule", "plafond"):
                terminee = True
                raise ErreurPortail(str(demande.get("motif_code") or demande.get("erreur") or demande["etat"]))
            arret.wait(0.5)
        return None
    except ErreurPortail:
        raise
    except Exception as error:
        raise ErreurPortail("%s: %s" % (type(error).__name__, error))
    finally:
        if identifiant is not None and not terminee:
            annuler_demande(client, identifiant)


def transcrire(cfg, wav):
    nom = cfg.prefixe_portail + wav.name
    cfg.inbox.mkdir(parents=True, exist_ok=True)
    ffmpeg = shutil.which("ffmpeg") or "D:/ServOMorph/ffmpeg/bin/ffmpeg.exe"
    normalise = subprocess.run([ffmpeg, "-y", "-loglevel", "error", "-i", str(wav), "-af", "highpass=f=80,dynaudnorm=f=200:g=15:m=30", "-ac", "1", "-ar", "16000", str(cfg.inbox / nom)])
    if normalise.returncode != 0:
        shutil.copy2(wav, cfg.inbox / nom)
    try:
        chemins = demander_portail(cfg, nom)
    except ErreurPortail as error:
        print("Echec transcription " + wav.name + " : " + str(error), file=sys.stderr)
        return None
    return lire_resultat(chemins)


def ecrire_direct(cfg, session, wav, segments, origine, calcul, racine=None):
    if not segments:
        return None
    dossier = (racine or cfg.direct) / session
    dossier.mkdir(parents=True, exist_ok=True)
    cible = dossier / (Path(wav).stem + ".json")
    document = {"capacite": "voix.transcrire", "params": {"source": cfg.prefixe_portail + Path(wav).name},
                "horodatage": datetime.now(timezone.utc).isoformat(), "origine": origine, "calcul_s": round(calcul, 2),
                "texte": " ".join(t for _, t in segments),
                "segments": [{"debut": d or 0.0, "texte": t} for d, t in segments], "chemins": [str(cible)]}
    partiel = cible.with_suffix(".tmp")
    partiel.write_text(json.dumps(document, ensure_ascii=False), encoding="utf-8")
    os.replace(partiel, cible)
    return cible


def transcrire_tout(cfg, wavs, journal=None):
    moteur = None
    if mv.disponible():
        moteur = mv.Moteur(lambda m: print(m, file=sys.stderr), journal=journal, session=cfg.session_gpu).demarrer()
        while moteur.vivant() and not moteur.pret.wait(0.5):
            pass
    resultats = {}
    try:
        for wav in wavs:
            if mv.est_muet(wav):
                resultats[wav.name] = []
                continue
            if moteur is not None and moteur.vivant() and moteur.pret.is_set():
                try:
                    resultats[wav.name] = moteur.transcrire(wav)[0]
                    continue
                except mv.MoteurIndisponible as error:
                    print("Moteur local indisponible (%s), repli sur le portail." % error, file=sys.stderr)
            if moteur is not None:
                moteur.arreter()
                moteur = None
            resultats[wav.name] = transcrire(cfg, wav)
    finally:
        if moteur is not None:
            moteur.arreter()
    return resultats


def format_temps(secondes):
    secondes = int(secondes)
    return "%02d:%02d:%02d" % (secondes // 3600, secondes % 3600 // 60, secondes % 60)


def decrire(evenement):
    details = ", ".join("%s=%s" % (k, v) for k, v in evenement.items() if k not in ("t", "evenement"))
    return evenement.get("evenement", "?") + (" (" + details + ")" if details else "")


def intervalles_annonces(evenements):
    fins = {e.get("id"): float(e["t"]) for e in evenements if e.get("evenement") == "annonce_fin"}
    intervalles = []
    for e in evenements:
        if e.get("evenement") == "annonce_debut":
            debut = float(e["t"])
            fin = fins.get(e.get("id"), debut + float(e.get("duree", 10.0)))
            intervalles.append((debut, fin, str(e.get("texte", ""))))
    return intervalles


def mots(texte):
    return re.findall(r"\w+", texte.lower())


def classer_voix(t, texte, intervalles):
    classe = "libre"
    dits = mots(texte)
    for debut, fin, annonce in intervalles:
        if debut - 6.0 <= t <= fin + 1.0 and len(dits) >= 3:
            reference = set(mots(annonce))
            if sum(mot in reference for mot in dits) >= 0.6 * len(dits):
                return "echo"
        if debut - 0.5 <= t <= fin + 0.5:
            classe = "pendant"
    return classe


def sans_echo(segments, debut_fichier, intervalles):
    return [(depart, texte) for depart, texte in segments if depart is None or classer_voix(debut_fichier + depart, texte, intervalles) != "echo"]


def fusionner(session, evenements, transcriptions):
    debuts = debuts_segments(evenements)
    annonces = intervalles_annonces(evenements)
    lignes = []
    for ordre, (fichier, segments) in enumerate(sorted(transcriptions.items())):
        debut = debuts.get(fichier, 0.0)
        if segments is None:
            lignes.append((debut, 1, ordre, "**Transcription indisponible** pour " + fichier))
            continue
        for rang, (depart, texte) in enumerate(segments):
            if depart is None:
                lignes.append((debut, 1, ordre * 100000 + rang, "**Voix (" + fichier + ", sans horodatage)** : " + texte))
            else:
                classe = classer_voix(debut + depart, texte, annonces)
                if classe == "echo":
                    continue
                libelle = "**Voix** (pendant une annonce de l'IA) : " if classe == "pendant" else "**Voix** : "
                lignes.append((debut + depart, 1, ordre * 100000 + rang, libelle + texte))
    for rang, evenement in enumerate(evenements):
        if evenement.get("evenement") in ("segment", "annonce_fin"):
            continue
        if evenement.get("evenement") == "annonce_debut":
            lignes.append((float(evenement["t"]), 0, rang, "**IA (annonce en jeu)** : " + str(evenement.get("texte", ""))))
            continue
        lignes.append((float(evenement["t"]), 0, rang, "_Jeu_ : " + decrire(evenement)))
    lignes.sort(key=lambda l: (l[0], l[1], l[2]))
    sortie = ["# Partie commentée " + session, ""]
    sortie += ["- `" + format_temps(t) + "` " + texte for t, _, _, texte in lignes]
    return "\n".join(sortie) + "\n"


def main():
    parser = argparse.ArgumentParser(description="Transcrit la derniere partie commentee et la fusionne au journal du jeu.")
    parser.add_argument("--dossier", type=Path, help="dossier des enregistrements (defaut : <userdata>/studio_playtest/sessions)")
    parser.add_argument("--session")
    parser.add_argument("--sans-transcription", action="store_true")
    cfg, args = config.analyser(parser)
    dossier = args.dossier or cfg.sessions
    session = args.session or derniere_session(dossier)
    if session is None:
        print("Aucune session dans " + str(dossier))
        return 1
    evenements = lire_journal(dossier / (session + ".jsonl"))
    wavs = sorted(dossier.glob(session + "_*.wav"))
    transcriptions = {w.name: [] for w in wavs} if args.sans_transcription else transcrire_tout(cfg, wavs, cfg.direct / "moteur.log")
    cfg.sortie.mkdir(parents=True, exist_ok=True)
    cible = cfg.sortie / (session + "_transcription.md")
    cible.write_text(fusionner(session, evenements, transcriptions), encoding="utf-8")
    print(cible)
    subprocess.run([sys.executable, str(ICI / "archiver_transcriptions.py"), "--session", session, "--dossier", str(dossier)] + cfg.arguments())
    return 0


if __name__ == "__main__":
    sys.exit(main())
