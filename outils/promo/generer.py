"""Génère les images du clip par le portail VertIA puis les détoure (fond uni vert)."""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ICI = Path(__file__).resolve().parent
PORTAIL = "D:/ServOMorph/VertIA_v3/vertia_gen.py"
FOND = "isolated on a perfectly flat uniform pure chroma key green background (#00FF00), no shadow on the background, no text, no watermark"
STYLE = "bold stylized 3D game character render, dramatic rim lighting, vivid colors, sharp details, full body, centered"
IMAGES = {
    "dec_design": f"a cool robot artist holding a glowing paintbrush and a color palette, magenta neon accents, {STYLE}, {FOND}",
    "dec_code": f"a cool robot programmer typing on a floating holographic keyboard, cyan neon accents, hooded cape, {STYLE}, {FOND}",
    "dec_tests": f"a tough robot inspector holding a big magnifying glass and a shield, armor plates, orange neon accents, {STYLE}, {FOND}",
    "dec_doc": f"a wise robot scribe holding a large glowing golden book, golden neon accents, {STYLE}, {FOND}",
    "dec_dev": f"a confident young game developer, hoodie, headphones around the neck, holding a game controller, heroic low angle pose, seen from the knees up, {STYLE}, {FOND}",
    "dec_manette": f"a black and gold game controller wrapped in orange flames and electric sparks, product shot, centered, vivid, sharp details, {FOND}",
    "dec_guitare": f"a black electric guitar with golden lightning bolts, heavy metal style, product shot, centered, vivid, sharp details, {FOND}",
}


def generer(nom: str, prompt: str, seed: int) -> Path | None:
    commande = [sys.executable, PORTAIL, "image.generer", "--session", "studio_jeux", "--prompt", prompt,
                "--param", "largeur=832", "hauteur=1216", f"seed={seed}", "--timeout", "900"]
    resultat = subprocess.run(commande, capture_output=True, text=True, encoding="utf-8", errors="replace")
    sortie = resultat.stdout + resultat.stderr
    chemins = [Path(c) for c in re.findall(r"[A-Za-z]:[\\/][^\s\"']+\.(?:png|jpg|webp)", sortie)]
    chemins = [c for c in chemins if c.is_file()]
    if not chemins:
        print(nom, "ECHEC", sortie[-400:])
        return None
    cible = ICI / "travail" / f"{nom}_brut{chemins[-1].suffix}"
    shutil.copyfile(chemins[-1], cible)
    return cible


def detourer(source: Path, cible: Path) -> float:
    image = np.asarray(Image.open(source).convert("RGB")).astype(np.float32)
    r, v, b = image[..., 0], image[..., 1], image[..., 2]
    exces = v - np.maximum(r, b)
    alpha = 1 - np.clip((exces - 25) / 55, 0, 1)
    v_corrige = np.where(exces > 0, np.maximum(r, b) + exces * 0.1, v)
    rgba = np.dstack([r, v_corrige, b, alpha * 255]).clip(0, 255).astype(np.uint8)
    resultat = Image.fromarray(rgba, "RGBA")
    masque = resultat.getchannel("A").filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1))
    resultat.putalpha(masque)
    boite = masque.point(lambda x: 255 if x > 20 else 0).getbbox()
    if boite:
        resultat = resultat.crop(boite)
    resultat.save(cible)
    return float((alpha < 0.5).mean())


if __name__ == "__main__":
    (ICI / "travail").mkdir(exist_ok=True)
    noms = sys.argv[1:] or list(IMAGES)
    bilan = {}
    for nom in noms:
        base, _, seed = nom.partition(":")
        brut = generer(base, IMAGES[base], int(seed or 1))
        if brut:
            bilan[base] = round(detourer(brut, ICI / "assets" / f"{base}.png"), 3)
            print(base, "fond retiré :", bilan[base], flush=True)
    print(json.dumps(bilan))
