from pathlib import Path

ICI = Path(__file__).resolve().parent

MODIFICATIONS = {
    "serveur.py": [
        ("from retours import STATUTS, FichierIllisible, Retours, RetourInconnu\n",
         "from retours import STATUTS, FichierIllisible, Retours, RetourInconnu\nfrom phases import modes_projet\nfrom routes_tranche4 import brancher\n"),
        ('            "retours_jeu": bool(projet.get("retours")),\n',
         '            "retours_jeu": bool(projet.get("retours")),\n            "modes": modes_projet(projet),\n'),
        ("        return jsonify(lire_equipe(racine, donnees))\n\n    return app\n",
         "        return jsonify(lire_equipe(racine, donnees))\n\n    brancher(app, projets)\n    return app\n"),
    ],
    "web/index.html": [
        ('<button class="tab" data-page="equipe">Équipe</button>\n',
         '<button class="tab" data-page="equipe">Équipe</button>\n<button class="tab" data-page="studio">Studio</button>\n'),
        ('<button data-page="equipe" aria-label="Équipe"><img src="/img/equipe.png" alt=""></button>\n',
         '<button data-page="equipe" aria-label="Équipe"><img src="/img/equipe.png" alt=""></button>\n<button data-page="studio" aria-label="Studio"><img src="/img/crayon.png" alt=""></button>\n'),
        ('<script src="/web/chat.js"></script>',
         '<script src="/web/studio.js"></script>\n<script src="/web/voix.js"></script>\n<script src="/web/chat.js"></script>'),
    ],
    "web/app.js": [
        ("  else if (vue.page === 'equipe') contenu.innerHTML = pageEquipe();\n",
         "  else if (vue.page === 'equipe') contenu.innerHTML = pageEquipe();\n  else if (vue.page === 'studio') contenu.innerHTML = pageStudio();\n"),
        ("  if (vue.page === 'equipe') chargerEquipe();\n",
         "  if (vue.page === 'equipe') chargerEquipe();\n  if (vue.page === 'studio') chargerStudio();\n"),
        ("""    + '<h2>Modes de jeu</h2><div class="box">Solo : à définir &#183; Écran scindé : à définir &#183; À distance (ZeroTier) : à définir &#183; Plus de joueurs : à définir</div>'\n""",
         """    + `<h2>Modes de jeu</h2><div class="box"><ol>${p.modes.map(m => `<li>${esc(m.nom)} : ${esc(m.valeur)}</li>`).join('')}</ol></div>`\n"""),
    ],
    "web/chat.js": [
        ("      dessiner(messages, erreur);\n",
         "      dessiner(messages, erreur);\n      window.dispatchEvent(new CustomEvent('chat:messages', { detail: messages }));\n"),
    ],
}


def appliquer(dossier: Path = ICI) -> None:
    nouveaux = {}
    for nom, paires in MODIFICATIONS.items():
        texte = (dossier / nom).read_text(encoding="utf-8")
        for ancien, nouveau in paires:
            if texte.count(ancien) != 1:
                raise SystemExit(f"Rien n'est modifié : ancrage introuvable ou multiple dans {nom} : {ancien!r}")
            texte = texte.replace(ancien, nouveau)
        nouveaux[nom] = texte
    for nom, texte in nouveaux.items():
        (dossier / nom).write_text(texte, encoding="utf-8")


if __name__ == "__main__":
    appliquer()
    print("Integration de la tranche 4 appliquee.")
