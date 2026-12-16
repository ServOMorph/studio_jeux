import argparse
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config

GODOT = Path(os.environ.get("GODOT_BIN", "D:/Godot/godot.exe"))


def commande_jeu(cfg, dev, godot=GODOT, exe=None):
    exe = exe or cfg.exe
    if exe.exists() and not dev:
        return [str(exe)]
    if godot.exists():
        return [str(godot), "--path", str(cfg.projet)]
    return None


def main(arguments=None):
    parser = argparse.ArgumentParser(description="Lance le jeu avec -- --playtest : micro enregistre jusqu'a la fermeture, journal des evenements.")
    parser.add_argument("--micro", default="", help="fragment du nom du micro (defaut : micro par defaut de Windows)")
    parser.add_argument("--segment", type=float, default=0.0, help="duree maximale d'un segment audio en secondes (defaut 6, minimum 4)")
    parser.add_argument("--dev", action="store_true", help="lancer via Godot meme si l'executable existe")
    parser.add_argument("--exe", type=Path, help="executable du jeu (defaut : <projet>/build/<nom_du_jeu>.exe)")
    parser.add_argument("--position", help="position de la fenetre passee a Godot (--position x,y)")
    cfg, args = config.analyser(parser, arguments)
    commande = commande_jeu(cfg, args.dev, exe=args.exe)
    if commande is None:
        print("Introuvable : %s (jeu exporte) ni %s" % (args.exe or cfg.exe, GODOT))
        return 1
    if args.position:
        commande += ["--position", args.position]
    extra = []
    if args.micro:
        extra.append("--micro=" + args.micro)
    if args.segment:
        extra.append("--segment=%g" % args.segment)
    subprocess.Popen(commande + ["--", "--playtest"] + extra, cwd=str(cfg.projet))
    print("Partie commentee lancee : micro enregistre jusqu'a la fermeture du jeu.")
    print("F9 change de micro si l'onde de l'indicateur reste plate quand vous parlez.")
    print("Ensuite : python transcrire_playtest.py --projet <projet>, ou l'interface python run_tout.py --projet <projet>")
    return 0


if __name__ == "__main__":
    sys.exit(main())
