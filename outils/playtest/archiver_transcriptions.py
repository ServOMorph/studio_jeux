import argparse
import json
import re
import sys
import unicodedata
from datetime import datetime, timedelta
from difflib import SequenceMatcher
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config
import transcrire_playtest as tp

HALLUCINATIONS = [re.compile(m) for m in (
    r"merci( a tous| beaucoup| bien)?",
    r"(sous titrage|sous titres)\b.*",
    r".*\bamara org\b.*",
    r".*merci d avoir regarde.*",
    r".*\babonnez vous\b.*",
    r"(c est parti ?)+",
    r"(a )?(la )?prochaine( video| fois)?",
    r"a bientot",
    r"musique|applaudissements|fin|bye|silence",
)]
LETTRES_FRANCAISES = set("abcdefghijklmnopqrstuvwxyzàâäçéèêëîïôöùûüÿœæñ")

BUG = re.compile(r"\b(probleme|bug|bugs|debug|debugs|debogu\w*|plante|crash|saccad\w*)\b|(ne |n )?\b(va|vont|fonctionne|marche|vois) pas\b|peux pas|pas (tres )?clair|mal place|pas assez|pas tres( tres)? bien|pas (du tout )?realiste")
DEMANDE = re.compile(r"\b(je veux|je voudrais|j aimerais|je t aimerais|il faut|il faudrait|il nous faut|il me faut|tu vas|tu mets|tu lances|tu debug\w*|tu arretes|tu fais|tu ajoutes|tu modifies|tu changes|tu peux|que tu|je te laisse|cette idee|on peut faire mieux|quand c est pret|fais le)\b|^(ok )?(fais|lance|mets|ajoute|cree|arrete|ecris|change|supprime|enleve|demande)\b")
RESSENTI = re.compile(r"\b(j aime|j adore|impression|fonctionne|marche bien|super|genial|c est bien|triste|beau|belle|rapide|lent|lente|realistes?)\b")
SUITE = re.compile(r"^(et|avec|de facon|sans|pour que|c est que|beaucoup)\b")

NON_CONTEXTE = ("ecran", "segment", "annonce_debut", "annonce_fin", "micro", "micro_echec", "enregistrement_debut", "enregistrement_fin")
FENETRE_CONTEXTE = 60
LIGNE = re.compile(r"^- `(\d\d):(\d\d):(\d\d)` (.*)$")
VOIX = re.compile(r"^\*\*Voix(?: \([^)]*(?:\([^)]*\))?[^)]*, sans horodatage\))?\*\*(?: \(pendant une annonce de l'IA\))? : (.*)$")
ENTREE = re.compile(r"^- `([\d:]+)` \[(\w+)\] (.*?) \((?:contexte : )(.*)\)$")


def normaliser(texte):
    texte = unicodedata.normalize("NFD", texte.lower())
    texte = "".join(c for c in texte if not unicodedata.combining(c))
    return " ".join(re.findall(r"[a-z0-9]+", texte))


def reduire_boucles(texte):
    precedent = None
    while texte != precedent:
        precedent = texte
        texte = re.sub(r"(?i)\b(\w+(?:\W+\w+){0,11}?)(?:[.!?,]*\s+\1(?!\w)){2,}", r"\1", texte)
    return texte


def est_bruit(phrase):
    lettres = [c for c in phrase.lower() if c.isalpha()]
    if not lettres:
        return not re.search(r"\d", phrase)
    if any(c not in LETTRES_FRANCAISES for c in lettres):
        return True
    norme = normaliser(phrase)
    if any(m.fullmatch(norme) for m in HALLUCINATIONS):
        return True
    mots = norme.split()
    return len(mots) >= 8 and len(set(mots)) <= len(mots) / 4


def phrases_utiles(texte):
    morceaux = re.split(r"(?<=[.!?…])\s+", reduire_boucles(texte.strip()))
    return [m.strip() for m in morceaux if m.strip() and not est_bruit(m)]


def meme_passage(nouveau, ancien):
    a, b = (normaliser(x).removeprefix("et ").split() for x in (nouveau, ancien))
    if a == b:
        return True
    if min(len(a), len(b)) < 3:
        return False
    communs = sum(bloc.size for bloc in SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks())
    return communs >= 0.85 * len(a)


def assembler(voix):
    phrases = []
    for t, texte in voix:
        for morceau in phrases_utiles(texte):
            if phrases and t - phrases[-1][1] <= 6 and not re.search(r"[.!?]$", phrases[-1][2]):
                phrases[-1][1] = t
                phrases[-1][2] += " " + morceau
            else:
                phrases.append([t, t, morceau])
    return phrases


def dedoublonner(phrases, fenetre=120):
    gardees = []
    for debut, fin, texte in phrases:
        for ancienne in gardees:
            if debut - ancienne[1] > fenetre:
                continue
            if meme_passage(texte, ancienne[2]):
                ancienne[1] = fin
                break
            if len(ancienne[2].split()) >= 3 and meme_passage(ancienne[2], texte):
                ancienne[1], ancienne[2] = fin, texte
                break
        else:
            gardees.append([debut, fin, texte])
    return gardees


def categorie(phrase):
    norme = normaliser(phrase)
    if BUG.search(norme):
        return "bug"
    if DEMANDE.search(norme):
        return "demande"
    if RESSENTI.search(norme) and not phrase.rstrip().endswith("?"):
        return "ressenti"
    return None


def extraire(voix):
    entrees = []
    for debut, fin, texte in dedoublonner(assembler(voix)):
        genre = categorie(texte)
        norme = normaliser(texte)
        taille = len(norme.split())
        precedente = entrees[-1] if entrees else None
        proche = precedente is not None and debut - precedente["fin"] <= 10 and len(precedente["texte"]) < 320
        suite = proche and not texte.endswith("?") and (SUITE.search(norme) or (genre is None and debut - precedente["fin"] <= 6))
        if suite:
            precedente["texte"] += " " + texte
            precedente["fin"] = fin
        elif genre:
            entrees.append({"t": debut, "fin": fin, "genre": genre, "texte": texte})
    return entrees


def lire_transcription(chemin):
    voix, evenements, en_voix = [], [], False
    for ligne in chemin.read_text(encoding="utf-8").splitlines():
        trouve = LIGNE.match(ligne)
        if not trouve:
            if en_voix and ligne.strip():
                voix.append((voix[-1][0], ligne.strip()))
            continue
        t = int(trouve[1]) * 3600 + int(trouve[2]) * 60 + int(trouve[3])
        reste = trouve[4]
        dit = VOIX.match(reste)
        en_voix = dit is not None
        if dit:
            voix.append((t, dit[1]))
        elif reste.startswith("_Jeu_ : "):
            nom, _, details = reste[len("_Jeu_ : "):].partition(" (")
            evenement = {"t": t, "evenement": nom}
            evenement.update(re.findall(r"(\w+)=([^,)]*)", details))
            evenements.append(evenement)
    return voix, evenements


def resultats_portail(outbox, prefixe):
    resultats = {}
    if not outbox.exists():
        return resultats
    for meta in outbox.glob("*/*.json"):
        try:
            donnees = json.loads(meta.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if not isinstance(donnees, dict) or donnees.get("capacite") != "voix.transcrire":
            continue
        source = str(donnees.get("params", {}).get("source", "")).removeprefix(prefixe)
        date = str(donnees.get("horodatage", ""))
        if source not in resultats or date > resultats[source][0]:
            resultats[source] = (date, [Path(c) for c in donnees.get("chemins", [])])
    return {source: chemins for source, (_, chemins) in resultats.items()}


def charger_themes(chemin):
    if chemin is None or not Path(chemin).is_file():
        return {}
    try:
        donnees = json.loads(Path(chemin).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    if not isinstance(donnees, dict):
        return {}
    return {str(nom): tuple(normaliser(str(c)) for c in cles) for nom, cles in donnees.items() if isinstance(cles, list)}


def contexte(evenements, t):
    ecran, dernier = None, None
    for e in evenements:
        if float(e["t"]) > t + 1:
            break
        nom = e.get("evenement")
        if nom == "ecran" and e.get("scene"):
            ecran = str(e["scene"])
        elif nom not in NON_CONTEXTE and t - float(e["t"]) <= FENETRE_CONTEXTE:
            dernier = e
    parties = ["écran " + ecran if ecran else "écran inconnu"]
    if dernier is not None:
        details = ", ".join("%s=%s" % (k, v) for k, v in dernier.items() if k not in ("t", "evenement"))
        parties.append("dernier événement : " + str(dernier["evenement"]) + (" (" + details + ")" if details else ""))
    return " ; ".join(parties)


def heure(session, t):
    try:
        depart = datetime.strptime(session, "%Y-%m-%d_%Hh%M")
    except ValueError:
        return tp.format_temps(t)
    return (depart + timedelta(seconds=int(t))).strftime("%H:%M:%S")


def rediger_archive(session, voix, evenements, source):
    lignes = ["# Archive " + session, "", "Source : " + source, ""]
    entrees = extraire(voix)
    for e in entrees:
        texte = " ".join(e["texte"].split())
        lignes.append("- `%s` [%s] %s (contexte : %s)" % (heure(session, e["t"]), e["genre"], texte, contexte(evenements, e["t"])))
    if not entrees:
        lignes.append("Aucune demande, aucun bug ni ressenti retenu.")
    return "\n".join(lignes) + "\n"


def lire_roadmap(chemin):
    taches, section = [], ""
    if not chemin.exists():
        return taches
    for ligne in chemin.read_text(encoding="utf-8").splitlines():
        if ligne.startswith("## "):
            section = ligne[3:].strip()
        elif ligne.startswith("- "):
            fait = section == "Terminé" or ligne.startswith("- [x]")
            taches.append((normaliser(ligne), fait))
    return taches


def contient(norme, cles):
    return any(re.search(r"\b" + cle, norme) for cle in cles)


def statut(texte, taches, themes=None):
    norme = normaliser(texte)
    etats = []
    for cles in (themes or {}).values():
        if contient(norme, cles):
            trouves = [fait for tache, fait in taches if contient(tache, cles)]
            if trouves:
                etats.append(all(trouves))
    return "fait" if etats and all(etats) else "à traiter"


def rediger_index(archives, taches, themes=None):
    lignes = ["# Index des transcriptions archivées", "", "Statut déduit par mots-clés (thèmes du projet) de `roadmap_dynamique.md` : indicatif.", "",
              "| Date | Session | Heure | Type | Demande | Statut |", "|---|---|---|---|---|---|"]
    for chemin in sorted(archives.glob("????-??-??_*.md")):
        session = chemin.stem
        for ligne in chemin.read_text(encoding="utf-8").splitlines():
            trouve = ENTREE.match(ligne)
            if not trouve:
                continue
            h, genre, texte, _ = trouve.groups()
            etat = "-" if genre == "ressenti" else statut(texte, taches, themes)
            court = texte if len(texte) <= 160 else texte[:157].rsplit(" ", 1)[0] + "..."
            lignes.append("| %s | [%s](%s) | %s | %s | %s | %s |" % (session[:10], session[11:], chemin.name, h, genre, court.replace("|", "/"), etat))
    return "\n".join(lignes) + "\n"


def archiver(cfg, session=None, date=None, transcriptions=None, journaux=None, outbox=None, archives=None, roadmap=None, direct=None, themes=None):
    transcriptions = transcriptions or cfg.sortie
    journaux = journaux or cfg.sessions
    outbox = outbox or cfg.outbox
    archives = archives or cfg.archives
    roadmap = roadmap or cfg.roadmap
    direct = direct or cfg.direct
    themes = charger_themes(cfg.themes) if themes is None else themes
    sessions = {c.name.removesuffix("_transcription.md") for c in transcriptions.glob("*_transcription.md")}
    sessions |= {c.stem for c in journaux.glob("*.jsonl")}
    if session:
        sessions &= {session}
    if date:
        sessions = {s for s in sessions if s.startswith(date)}
    archives.mkdir(parents=True, exist_ok=True)
    portail = None
    ecrits, ignorees = [], []
    for nom in sorted(sessions):
        brute = transcriptions / (nom + "_transcription.md")
        journal = tp.lire_journal(journaux / (nom + ".jsonl"))
        if brute.exists():
            voix, evenements = lire_transcription(brute)
            source = brute.name
        else:
            portail = {**resultats_portail(outbox, cfg.prefixe_portail), **resultats_portail(direct, cfg.prefixe_portail)} if portail is None else portail
            connus = {f: tp.lire_resultat(c) for f, c in portail.items() if f.startswith(nom + "_")}
            if not connus:
                ignorees.append(nom)
                continue
            debuts = tp.debuts_segments(journal)
            annonces = tp.intervalles_annonces(journal)
            voix = sorted((debuts.get(f, 0.0) + (d or 0.0), texte) for f, segments in connus.items()
                          for d, texte in tp.sans_echo(segments, debuts.get(f, 0.0), annonces))
            evenements = journal
            source = "résultats du portail VertIA (%d segments, sans fichier de transcription)" % len(connus)
        cible = archives / (nom + ".md")
        cible.write_text(rediger_archive(nom, voix, journal or evenements, source), encoding="utf-8")
        ecrits.append(cible)
    (archives / "index.md").write_text(rediger_index(archives, lire_roadmap(roadmap), themes), encoding="utf-8")
    return ecrits, ignorees


def main():
    parser = argparse.ArgumentParser(description="Archive les passages pertinents des transcriptions (filtrage local).")
    parser.add_argument("--session")
    parser.add_argument("--date")
    parser.add_argument("--dossier", type=Path, help="dossier des enregistrements (defaut : <userdata>/studio_playtest/sessions)")
    cfg, args = config.analyser(parser)
    ecrits, ignorees = archiver(cfg, args.session, args.date, journaux=args.dossier)
    for chemin in ecrits:
        print(chemin)
    if ignorees:
        print("Sessions sans transcription : " + ", ".join(ignorees))
    print(cfg.archives / "index.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
