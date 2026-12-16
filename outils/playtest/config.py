import argparse
import os
import re
import unicodedata
from dataclasses import dataclass
from pathlib import Path

VERTIA = Path("D:/ServOMorph/VertIA_v3")
SESSION_GPU_DEFAUT = "studio_jeux"
DOSSIER_DONNEES = "studio_playtest"


def nom_projet_godot(projet):
    fichier = Path(projet) / "project.godot"
    if not fichier.is_file():
        return ""
    for ligne in fichier.read_text(encoding="utf-8", errors="replace").splitlines():
        trouve = re.match(r'\s*config/name\s*=\s*"(.*)"\s*$', ligne)
        if trouve:
            return trouve.group(1)
    return ""


def identifiant(nom):
    texte = unicodedata.normalize("NFD", nom.lower())
    texte = "".join(c for c in texte if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", "_", texte).strip("_") or "jeu"


def userdata_godot(nom):
    return Path(os.environ.get("APPDATA", "")) / "Godot" / "app_userdata" / nom


@dataclass
class Config:
    jeu: str
    projet: Path
    userdata: Path
    sortie: Path
    session_gpu: str = SESSION_GPU_DEFAUT
    vertia: Path = VERTIA

    @property
    def donnees(self):
        return self.userdata / DOSSIER_DONNEES

    @property
    def sessions(self):
        return self.donnees / "sessions"

    @property
    def annonces(self):
        return self.donnees / "annonces"

    @property
    def retours(self):
        return self.donnees / "retours.json"

    @property
    def direct(self):
        return self.sortie / "direct"

    @property
    def archives(self):
        return self.sortie / "archives"

    @property
    def roadmap(self):
        return self.projet / "roadmap_dynamique.md"

    @property
    def themes(self):
        return self.projet / "playtest_themes.json"

    @property
    def inbox(self):
        return self.vertia / "inbox"

    @property
    def outbox(self):
        return self.vertia / "outbox" / self.session_gpu

    @property
    def portail(self):
        return self.vertia / "vertia_gen.py"

    @property
    def verrou(self):
        return self.vertia / "_orchestration" / "vram_lock.py"

    @property
    def prefixe_portail(self):
        return identifiant(self.jeu) + "_playtest_"

    @property
    def exe(self):
        return self.projet / "build" / (identifiant(self.jeu) + ".exe")

    def arguments(self):
        return ["--jeu", self.jeu, "--projet", str(self.projet), "--userdata", str(self.userdata),
                "--sortie", str(self.sortie), "--session-gpu", self.session_gpu]


def ajouter_arguments(parser):
    parser.add_argument("--projet", type=Path, default=Path.cwd(), help="dossier du projet Godot (defaut : dossier courant)")
    parser.add_argument("--jeu", help="nom du jeu = config/name de project.godot (defaut : lu dans project.godot)")
    parser.add_argument("--userdata", type=Path, help="dossier user:// du jeu (defaut : %%APPDATA%%/Godot/app_userdata/<jeu>)")
    parser.add_argument("--sortie", type=Path, help="dossier des transcriptions (defaut : <projet>/_docs/playtests)")
    parser.add_argument("--session-gpu", default=SESSION_GPU_DEFAUT, help="session declaree dans vram_lock.py (defaut : %s)" % SESSION_GPU_DEFAUT)


def depuis_arguments(args):
    projet = Path(args.projet).resolve()
    jeu = args.jeu or nom_projet_godot(projet)
    if not jeu:
        raise SystemExit("Nom du jeu introuvable : passer --jeu ou --projet vers un dossier contenant project.godot.")
    return Config(jeu=jeu, projet=projet, userdata=Path(args.userdata) if args.userdata else userdata_godot(jeu),
                  sortie=Path(args.sortie) if args.sortie else projet / "_docs" / "playtests", session_gpu=args.session_gpu)


def analyser(parser=None, arguments=None):
    parser = parser or argparse.ArgumentParser()
    ajouter_arguments(parser)
    args = parser.parse_args(arguments)
    return depuis_arguments(args), args
