import ctypes
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

DOSSIER = Path(__file__).resolve().parent / "donnees"
FILE = DOSSIER / "overlays_file.json"
JOURNAL = DOSSIER / "overlays_journal.json"
COURANT = DOSSIER / "overlays_courant.json"
VERROU = DOSSIER / ".lock"
VERROU_SERVEUR = DOSSIER / "overlays_serveur.lock"
SCRIPT_ANNONCE = Path(__file__).resolve().with_name("annonce.py")

TEXTE_MAX = 200
DUREE_MIN = 2
DUREE_MAX = 30
ATTENTE_MIN = 10
ATTENTE_MAX = 28800
ATTENTE_DEFAUT = 28800
ECART = 3.0
INACTIVITE = 600.0
JOURNAL_MAX = 200
DELAI_VERROU = 10.0
PEREMPTION_VERROU = 15.0
PREFIXE_PRESSE_PAPIERS = "Presse-papiers : "

USAGE = """Usage :
  overlays.py demander "<texte>" [--duree 6] [--origine <session>] [--muet] [--priorite normale|urgent]
                     [--auto] [--attente 28800] [--attendre]
  overlays.py presse_papiers "<texte>" [--origine <session>]
  overlays.py servir
  overlays.py etat
  overlays.py vider"""


def horloge() -> float:
    return time.time()


def attendre(secondes: float) -> None:
    time.sleep(secondes)


class Verrou:
    """Verrou exclusif par fichier, repris si son détenteur a disparu."""

    def __init__(self, chemin: Path, delai: float = DELAI_VERROU, peremption: float = PEREMPTION_VERROU):
        self.chemin = chemin
        self.delai = delai
        self.peremption = peremption

    def __enter__(self):
        self.chemin.parent.mkdir(parents=True, exist_ok=True)
        debut = time.monotonic()
        while True:
            try:
                descripteur = os.open(self.chemin, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                try:
                    os.write(descripteur, str(os.getpid()).encode("ascii"))
                finally:
                    os.close(descripteur)
                return self
            except FileExistsError:
                try:
                    age = time.time() - self.chemin.stat().st_mtime
                except FileNotFoundError:
                    continue
                if age > self.peremption:
                    self.chemin.unlink(missing_ok=True)
                    continue
                if time.monotonic() - debut > self.delai:
                    raise TimeoutError(f"verrou occupé : {self.chemin}")
                time.sleep(0.02)

    def __exit__(self, *_):
        self.chemin.unlink(missing_ok=True)
        return False


def _lire(chemin: Path, defaut):
    try:
        return json.loads(chemin.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return defaut


def _ecrire(chemin: Path, donnees) -> None:
    chemin.parent.mkdir(parents=True, exist_ok=True)
    descripteur, nom = tempfile.mkstemp(dir=str(chemin.parent), prefix=chemin.name + ".", suffix=".tmp")
    try:
        with os.fdopen(descripteur, "w", encoding="utf-8") as flux:
            json.dump(donnees, flux, ensure_ascii=False, indent=2)
        os.replace(nom, chemin)
    except BaseException:
        try:
            os.unlink(nom)
        except OSError:
            pass
        raise


def _file() -> dict:
    donnees = _lire(FILE, {})
    demandes = donnees.get("demandes") if isinstance(donnees, dict) else None
    if not isinstance(demandes, list):
        demandes = []
    prochain = donnees.get("prochain_id") if isinstance(donnees, dict) else None
    if not isinstance(prochain, int) or prochain < 1:
        maximum = max((d.get("id", 0) for d in demandes
                       if isinstance(d, dict) and isinstance(d.get("id"), int)), default=0)
        prochain = maximum + 1
    return {"prochain_id": prochain, "demandes": [d for d in demandes if isinstance(d, dict)]}


def _journal() -> list:
    donnees = _lire(JOURNAL, [])
    return [d for d in donnees if isinstance(d, dict)] if isinstance(donnees, list) else []


def ordonner(demandes: list) -> list:
    return ([d for d in demandes if d.get("priorite") == "urgent"]
            + [d for d in demandes if d.get("priorite") != "urgent"])


def normaliser(texte, duree, priorite) -> tuple[str, int, str]:
    texte = " ".join(str(texte or "").split())[:TEXTE_MAX]
    if not texte:
        raise ValueError("texte vide")
    try:
        duree = int(duree)
    except (TypeError, ValueError):
        duree = 6
    duree = max(DUREE_MIN, min(DUREE_MAX, duree))
    priorite = "urgent" if str(priorite or "").strip().lower() == "urgent" else "normale"
    return texte, duree, priorite


def normaliser_attente(attente) -> int:
    try:
        attente = int(attente)
    except (TypeError, ValueError):
        attente = ATTENTE_DEFAUT
    return max(ATTENTE_MIN, min(ATTENTE_MAX, attente))


def ajouter(texte, duree=6, muet=False, origine="", priorite="normale",
            valider=False, attente=ATTENTE_DEFAUT) -> tuple[int, int]:
    texte, duree, priorite = normaliser(texte, duree, priorite)
    origine = " ".join(str(origine or "").split())[:80]
    with Verrou(VERROU):
        donnees = _file()
        identifiant = donnees["prochain_id"]
        entree = {"id": identifiant, "texte": texte, "duree": duree, "muet": bool(muet),
                  "origine": origine, "priorite": priorite, "cree": horloge(),
                  "valider": bool(valider), "attente": normaliser_attente(attente)}
        donnees["demandes"].append(entree)
        donnees["prochain_id"] = identifiant + 1
        _ecrire(FILE, donnees)
        position = next(i + 1 for i, d in enumerate(ordonner(donnees["demandes"])) if d is entree)
    return identifiant, position


def suivante():
    with Verrou(VERROU):
        donnees = _file()
        if not donnees["demandes"]:
            return None
        entree = ordonner(donnees["demandes"])[0]
        donnees["demandes"] = [d for d in donnees["demandes"] if d is not entree]
        _ecrire(FILE, donnees)
    return entree


def vider() -> int:
    with Verrou(VERROU):
        donnees = _file()
        nombre = len(donnees["demandes"])
        donnees["demandes"] = []
        _ecrire(FILE, donnees)
    return nombre


def journaliser(entree: dict) -> None:
    with Verrou(VERROU):
        journal = _journal()
        enregistrement = {cle: entree.get(cle) for cle in
                          ("id", "texte", "origine", "priorite", "duree", "debut", "fin")}
        a_valider = bool(entree.get("valider"))
        enregistrement["valider"] = a_valider
        enregistrement["valide"] = bool(entree.get("valide")) if a_valider else None
        enregistrement["valide_a"] = entree.get("valide_a") if a_valider else None
        journal.append(enregistrement)
        _ecrire(JOURNAL, journal[-JOURNAL_MAX:])


def etat() -> dict:
    donnees = _file()
    attente = [{**d, "position": i + 1} for i, d in enumerate(ordonner(donnees["demandes"]))]
    courant = _lire(COURANT, None)
    if not isinstance(courant, dict):
        courant = None
    return {"attente": attente, "en_cours": courant, "journal": _journal()[-10:]}


def _marquer_courant(entree: dict, debut: float) -> None:
    _ecrire(COURANT, {"id": entree["id"], "texte": entree["texte"], "duree": entree["duree"],
                      "origine": entree.get("origine", ""), "debut": debut,
                      "valider": bool(entree.get("valider")),
                      "attente": entree.get("attente", ATTENTE_DEFAUT)})


def _effacer_courant() -> None:
    COURANT.unlink(missing_ok=True)


def pid_vivant(pid: int) -> bool:
    if not isinstance(pid, int) or pid <= 0:
        return False
    if os.name == "nt":
        noyau = ctypes.windll.kernel32
        poignee = noyau.OpenProcess(0x1000, False, pid)
        if not poignee:
            return False
        try:
            code = ctypes.c_ulong()
            if not noyau.GetExitCodeProcess(poignee, ctypes.byref(code)):
                return False
            return code.value == 259
        finally:
            noyau.CloseHandle(poignee)
    try:
        os.kill(pid, 0)
    except OSError:
        return False
    return True


def serveur_actif():
    try:
        pid = int(VERROU_SERVEUR.read_text(encoding="utf-8").strip())
    except (FileNotFoundError, ValueError, OSError):
        return None
    return pid if pid_vivant(pid) else None


def prendre_verrou_serveur() -> bool:
    VERROU_SERVEUR.parent.mkdir(parents=True, exist_ok=True)
    if VERROU_SERVEUR.exists():
        try:
            pid = int(VERROU_SERVEUR.read_text(encoding="utf-8").strip())
        except (ValueError, OSError):
            pid = 0
        if pid and pid != os.getpid() and pid_vivant(pid):
            return False
        VERROU_SERVEUR.unlink(missing_ok=True)
    try:
        descripteur = os.open(VERROU_SERVEUR, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        return False
    try:
        os.write(descripteur, str(os.getpid()).encode("ascii"))
    finally:
        os.close(descripteur)
    return True


def liberer_verrou_serveur() -> None:
    try:
        pid = int(VERROU_SERVEUR.read_text(encoding="utf-8").strip())
    except (FileNotFoundError, ValueError, OSError):
        return
    if pid == os.getpid():
        VERROU_SERVEUR.unlink(missing_ok=True)


def demarrer_serveur() -> bool:
    if serveur_actif():
        return False
    DOSSIER.mkdir(parents=True, exist_ok=True)
    options = {}
    if os.name == "nt":
        options["creationflags"] = subprocess.DETACHED_PROCESS | subprocess.CREATE_NO_WINDOW
    subprocess.Popen([sys.executable, str(Path(__file__).resolve()), "servir"],
                     stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                     close_fds=True, **options)
    return True


def afficher(texte: str, duree: int, muet: bool,
             valider: bool = False, attente: int = ATTENTE_DEFAUT) -> bool:
    commande = [sys.executable, str(SCRIPT_ANNONCE), texte, str(int(duree))]
    if muet:
        commande.append("--muet")
    if valider:
        commande.extend(["--valider", "--attente", str(normaliser_attente(attente))])
    commande.append("--principal")
    resultat = subprocess.run(commande, check=False, stdin=subprocess.DEVNULL,
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return bool(valider and resultat.returncode == 0)


def servir(intervalle: float = 0.5, ecart: float = ECART, inactivite: float = INACTIVITE) -> None:
    if not prendre_verrou_serveur():
        return
    try:
        dernier = horloge()
        while True:
            entree = suivante()
            if entree is None:
                if horloge() - dernier >= inactivite:
                    break
                attendre(intervalle)
                continue
            debut = horloge()
            _marquer_courant(entree, debut)
            a_valider = bool(entree.get("valider"))
            valide = False
            valide_a = None
            try:
                if a_valider:
                    valide = bool(afficher(entree["texte"], entree["duree"], entree.get("muet", False),
                                           valider=True,
                                           attente=entree.get("attente", ATTENTE_DEFAUT)))
                    if valide:
                        valide_a = horloge()
                else:
                    afficher(entree["texte"], entree["duree"], entree.get("muet", False))
            except Exception:
                pass
            finally:
                fin = horloge()
                _effacer_courant()
            journaliser({**entree, "debut": debut, "fin": fin, "valider": a_valider,
                         "valide": valide if a_valider else None,
                         "valide_a": valide_a if a_valider else None})
            dernier = horloge()
            attendre(ecart)
    finally:
        liberer_verrou_serveur()


def _options(reste: list) -> tuple[str, dict]:
    options = {"duree": 6, "muet": False, "origine": "", "priorite": "normale",
               "valider": True, "attente": ATTENTE_DEFAUT, "attendre": False}
    index = 0
    texte = ""
    if reste and not reste[0].startswith("--"):
        texte = reste[0]
        index = 1
    while index < len(reste):
        option = reste[index]
        if option == "--muet":
            options["muet"] = True
            index += 1
        elif option == "--valider":
            options["valider"] = True
            index += 1
        elif option == "--auto":
            options["valider"] = False
            index += 1
        elif option == "--attendre":
            options["attendre"] = True
            index += 1
        elif option in ("--duree", "--origine", "--priorite", "--attente"):
            if index + 1 >= len(reste):
                raise ValueError(f"valeur manquante pour {option}")
            options[option[2:]] = reste[index + 1]
            index += 2
        else:
            raise ValueError(f"option inconnue : {option}")
    options["attente"] = normaliser_attente(options["attente"])
    if options["attendre"] and not options["valider"]:
        raise ValueError("--attendre exige --valider")
    return texte, options


def _delai_max(identifiant: int, position: int) -> float:
    delai = 0.0
    trouve = False
    for entree in ordonner(_file()["demandes"]):
        duree = entree.get("attente") if entree.get("valider") else entree.get("duree")
        try:
            delai += max(1, int(duree)) + ECART
        except (TypeError, ValueError):
            delai += 6 + ECART
        if entree.get("id") == identifiant:
            trouve = True
            break
    if not trouve:
        delai = max(position, 1) * (ATTENTE_DEFAUT + ECART)
    return delai + ECART


def _attendre_validation(identifiant: int, delai_max: float, intervalle: float = 0.1) -> int:
    echeance = horloge() + max(0.0, delai_max)
    while True:
        for entree in _journal():
            if entree.get("id") == identifiant:
                return 0 if entree.get("valide") else 1
        if horloge() >= echeance:
            return 1
        attendre(intervalle)


def _soumettre(texte: str, options: dict, valider: bool, prefixe: str = "") -> int:
    identifiant, position = ajouter(prefixe + texte, options["duree"], options["muet"],
                                    options["origine"], options["priorite"],
                                    valider, options["attente"])
    demarrer_serveur()
    print(f"Demande {identifiant} enregistrée, position {position} dans la file.")
    if options["attendre"] and valider:
        return _attendre_validation(identifiant, _delai_max(identifiant, position))
    return 0


def _commande_demander(reste: list) -> int:
    try:
        texte, options = _options(reste)
        return _soumettre(texte, options, options["valider"])
    except ValueError as erreur:
        print(f"Erreur : {erreur}", file=sys.stderr)
        return 2


def _commande_presse_papiers(reste: list) -> int:
    try:
        texte, options = _options(reste)
        texte = " ".join(str(texte or "").split())
        if not texte:
            raise ValueError("texte vide")
        return _soumettre(texte, options, True, PREFIXE_PRESSE_PAPIERS)
    except ValueError as erreur:
        print(f"Erreur : {erreur}", file=sys.stderr)
        return 2


def _afficher_etat() -> None:
    actuel = etat()
    print(f"En attente : {len(actuel['attente'])}")
    for demande in actuel["attente"]:
        print(f"  {demande['position']}. [{demande['priorite']}] {demande['texte']}"
              f" ({demande['origine'] or 'inconnue'})")
    courant = actuel["en_cours"]
    if courant:
        suffixe = " [à valider]" if courant.get("valider") else ""
        print(f"En cours : {courant['texte']} ({courant.get('origine') or 'inconnue'}){suffixe}")
    else:
        print("En cours : aucun")
    if actuel["journal"]:
        print("Derniers affichés :")
        for entree in actuel["journal"]:
            print(f"  {entree.get('texte', '')} ({entree.get('origine') or 'inconnue'})")
            if entree.get("valider"):
                if entree.get("valide"):
                    moment = entree.get("valide_a")
                    heure = (time.strftime("%H:%M:%S", time.localtime(moment))
                             if isinstance(moment, (int, float)) else "?")
                    print(f"    valide: true à {heure}")
                else:
                    print("    valide: false")


def main(argv=None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, OSError):
        pass
    arguments = list(sys.argv[1:] if argv is None else argv)
    if not arguments or arguments[0] in ("-h", "--aide", "aide"):
        print(USAGE)
        return 0
    commande, reste = arguments[0], arguments[1:]
    if commande == "demander":
        return _commande_demander(reste)
    if commande == "presse_papiers":
        return _commande_presse_papiers(reste)
    if commande == "servir":
        servir()
        return 0
    if commande == "etat":
        _afficher_etat()
        return 0
    if commande == "vider":
        print(f"{vider()} demande(s) retirée(s).")
        return 0
    print(USAGE)
    return 2


if __name__ == "__main__":
    sys.exit(main())
