"""Bloc court joint a chaque message du Claude permanent : ce qui est affiche a l'ecran."""

CONTEXTE_MAX = 1500
ELEMENTS = 5
LARGEUR = 110


def court(texte: str) -> str:
    texte = " ".join(str(texte).split())
    return texte if len(texte) <= LARGEUR else texte[:LARGEUR - 3] + "..."


def serie(titre: str, elements: list) -> list[str]:
    if not elements:
        return []
    montres = elements[:ELEMENTS]
    reste = len(elements) - len(montres)
    note = f", {reste} autres non montrés ici" if reste else ""
    return [f"{titre} ({len(elements)}{note}) :"] + [f"- {court(e)}" for e in montres]


def bloc_projet(fiche: dict, taches: list[dict]) -> list[str]:
    etat = fiche["etat"]
    lignes = [f"Projet : {fiche['nom']} ({fiche['moteur']}), dossier {fiche['dossier']}",
              f"Dernier commit : {etat['dernier_commit'] or 'inconnu'}",
              "Modes : " + ", ".join(f"{m['nom']}={m['valeur']}" for m in fiche["modes"])]
    for t in taches:
        issue = "en cours" if t["etat"] == "en_cours" else f"terminée, code {t['code_retour']}"
        lignes.append(f"Dernière tâche {t['action']} : {issue}")
    return (lignes + serie("Actions ouvertes", etat["actions"]) + serie("À faire", etat["a_faire"])
            + serie("Tests manuels", [s["titre"] for s in etat["tests_manuels"]]))


def assembler(ecran: dict, lignes: list[str]) -> str:
    bloc = "\n".join([f"[Écran : {ecran['titre']} ({ecran['id']})]"] + lignes)
    return bloc if len(bloc) <= CONTEXTE_MAX else bloc[:CONTEXTE_MAX - 3] + "..."
