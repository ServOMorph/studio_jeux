import argparse
import re
import sys
from datetime import datetime
from pathlib import Path

from playwright.sync_api import sync_playwright

RACINE = Path(__file__).resolve().parent
DOSSIER = RACINE / "parcours"
ATTENTE = 1500

SCROLL_JS = """() => ({ sw: document.documentElement.scrollWidth, iw: innerWidth, sh: document.documentElement.scrollHeight, ih: innerHeight })"""
TEXTE_JS = """() => (document.getElementById('content')?.innerText || '').trim().length"""
IMAGES_JS = """() => [...document.images].filter(i => i.getAttribute('src') && i.complete && i.naturalWidth === 0).map(i => ({ src: i.getAttribute('src'), repli: !!i.closest('.sans-icone'), alt: i.alt }))"""
DEBORD_JS = r"""() => {
  const vis = e => { if (e.checkVisibility && !e.checkVisibility()) return false; const s = getComputedStyle(e); if (s.visibility === 'hidden' || s.display === 'none' || s.opacity === '0') return false; const r = e.getBoundingClientRect(); return r.width > 1 && r.height > 1; };
  const nom = e => e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') + (typeof e.className === 'string' && e.className.trim() ? '.' + e.className.trim().split(/\s+/)[0] : '');
  const racine = document.querySelector('.app');
  if (!racine) return [];
  const app = racine.getBoundingClientRect();
  const rogne = e => {
    const r = e.getBoundingClientRect();
    const c = { left: r.left, right: r.right, top: r.top, bottom: r.bottom };
    for (let n = e.parentElement; n && n !== racine && n !== document.body; n = n.parentElement) {
      const s = getComputedStyle(n);
      const b = n.getBoundingClientRect();
      if (s.overflowX !== 'visible') { c.left = Math.max(c.left, b.left); c.right = Math.min(c.right, b.right); }
      if (s.overflowY !== 'visible') { c.top = Math.max(c.top, b.top); c.bottom = Math.min(c.bottom, b.bottom); }
    }
    return c;
  };
  const liste = [];
  for (const e of document.querySelectorAll('.app *')) {
    if (!vis(e) || e.closest('.pager')) continue;
    const c = rogne(e);
    if (c.right - c.left <= 1 || c.bottom - c.top <= 1) continue;
    if (c.right > app.right + 2 || c.left < app.left - 2 || c.bottom > app.bottom + 2 || c.top < app.top - 2) liste.push(nom(e));
    if (liste.length >= 8) break;
  }
  return liste;
}"""
VISIBLE_CADRE_JS = r"""(i) => {
  const p = document.querySelectorAll('.pager')[i];
  if (!p) return -1;
  const cadre = p.parentElement;
  const vis = e => { const s = getComputedStyle(e); const r = e.getBoundingClientRect(); return s.display !== 'none' && s.visibility !== 'hidden' && r.width > 1 && r.height > 1; };
  const enfants = [...cadre.children].filter(e => !e.classList.contains('pager') && vis(e)).length;
  const texte = (cadre.innerText || '').trim().length;
  return enfants || texte;
}"""


def lecture_interrompue(type_ressource, echec):
    return type_ressource == "media" and "ERR_ABORTED" in str(echec or "")


def ajouter(accrocs, classe, portee, texte):
    accrocs[classe].append(f"{portee} : {texte}")


def parcourir_pagination(page, portee, accrocs):
    pages_tournees = 0
    pagers = page.locator(".pager").count()
    i = 0
    while i < pagers and i < 50:
        try:
            texte = page.locator(".pager").nth(i).inner_text()
            m = re.search(r"Page\s+(\d+)\s*/\s*(\d+)", texte)
            total = int(m.group(2)) if m else 1
        except Exception:
            total = 1
        for p in range(1, total):
            try:
                suivant = page.locator(".pager").nth(i).locator('[data-tourner="1"]')
                if suivant.is_disabled():
                    break
                suivant.click(timeout=3000)
            except Exception:
                break
            page.wait_for_timeout(350)
            pages_tournees += 1
            visible = page.evaluate(VISIBLE_CADRE_JS, i)
            if visible == 0:
                ajouter(accrocs, "gênant", portee, f"pagination {i + 1}, page {p + 1}/{total} sans élément visible")
        i += 1
    return pagers, pages_tournees


def analyser_passe(p, url, largeur, hauteur, suffixe, dossier, accrocs):
    navigateur = p.chromium.launch()
    page = navigateur.new_page(viewport={"width": largeur, "height": hauteur})
    erreurs_console = []
    page_erreurs = []
    requetes = []
    page.on("console", lambda m: erreurs_console.append(m.text) if m.type == "error" else None)
    page.on("pageerror", lambda e: page_erreurs.append(str(e)))
    page.on("response", lambda r: requetes.append((r.status, r.url)) if r.status >= 400 else None)
    page.on("requestfailed", lambda r: None if lecture_interrompue(r.resource_type, r.failure) else requetes.append(("échec", r.url)))

    resultat = {"viewport": f"{largeur}x{hauteur}", "suffixe": suffixe, "onglets": []}
    try:
        page.goto(url, wait_until="domcontentloaded", timeout=15000)
        page.wait_for_selector("button[data-page]", state="attached", timeout=15000)
        page.wait_for_selector("#content .card, #content .paper", timeout=15000)
        page.wait_for_timeout(ATTENTE)
    except Exception as erreur:
        resultat["erreur"] = f"application injoignable : {erreur}"
        navigateur.close()
        return resultat

    onglets = page.evaluate("() => [...document.querySelectorAll('button[data-page]')].map(b => ({cle: b.dataset.page, titre: b.title || b.getAttribute('aria-label') || b.dataset.page}))")

    for onglet in onglets:
        cle = onglet["cle"]
        titre = onglet["titre"]
        portee = f"{titre} ({largeur}x{hauteur})"
        erreurs_console.clear()
        page_erreurs.clear()
        requetes.clear()
        entree = {"cle": cle, "titre": titre, "capture": f"{cle}{suffixe}.png", "console": [], "pageerror": [], "requetes": [], "defilement": False, "vide": False, "debord": [], "images": [], "pagers": 0, "pages_tournees": 0}
        try:
            # Menu en groupes : ouvrir d'abord le groupe du sous-onglet, s'il y en a un.
            page.evaluate("cle => { const b = document.querySelector(`button[data-page=\"${cle}\"]`); const g = b && b.dataset.groupe && document.querySelector(`.side button[data-groupe=\"${b.dataset.groupe}\"]`); if (g && b.hidden) g.click(); }", cle)
            page.click(f'button[data-page="{cle}"]', timeout=5000)
            page.wait_for_timeout(ATTENTE)
            page.screenshot(path=str(dossier / entree["capture"]))

            entree["console"] = list(erreurs_console)
            entree["pageerror"] = list(page_erreurs)
            entree["requetes"] = list(requetes)
            scroll = page.evaluate(SCROLL_JS)
            entree["defilement"] = scroll["sw"] > scroll["iw"] + 2 or scroll["sh"] > scroll["ih"] + 2
            entree["texte"] = page.evaluate(TEXTE_JS)
            entree["vide"] = entree["texte"] == 0
            entree["debord"] = page.evaluate(DEBORD_JS)
            entree["images"] = page.evaluate(IMAGES_JS)
            entree["pagers"], entree["pages_tournees"] = parcourir_pagination(page, portee, accrocs)

            if entree["pageerror"]:
                for e in entree["pageerror"]:
                    ajouter(accrocs, "bloquant", portee, f"erreur JS : {e[:200]}")
            if entree["console"]:
                for e in entree["console"]:
                    ajouter(accrocs, "bloquant", portee, f"erreur console : {e[:200]}")
            for code, u in entree["requetes"]:
                if code == "échec":
                    ajouter(accrocs, "gênant", portee, f"requête échouée : {u}")
                elif code >= 500:
                    ajouter(accrocs, "bloquant", portee, f"requête {code} : {u}")
                else:
                    ajouter(accrocs, "gênant", portee, f"requête {code} : {u}")
            if entree["vide"]:
                ajouter(accrocs, "bloquant", portee, "onglet vide (#content sans texte visible)")
            if entree["defilement"]:
                ajouter(accrocs, "gênant", portee, f"défilement de page ({scroll['sw']}x{scroll['sh']} pour {scroll['iw']}x{scroll['ih']})")
            for e in entree["debord"]:
                ajouter(accrocs, "gênant", portee, f"élément visible qui déborde : {e}")
            for img in entree["images"]:
                classe = "mineur" if img["repli"] else "gênant"
                ajouter(accrocs, classe, portee, f"image cassée : {img['src']}")
        except Exception as erreur:
            ajouter(accrocs, "gênant", portee, f"contrôle interrompu : {erreur}")
        resultat["onglets"].append(entree)
    page.close()
    navigateur.close()
    return resultat


def tableau_onglet(entree):
    lignes = [
        ("Capture", f"`{entree['capture']}`"),
        ("Erreurs de console", str(len(entree["console"]))),
        ("Erreurs JS (pageerror)", str(len(entree["pageerror"]))),
        ("Requêtes en échec", str(len(entree["requetes"]))),
        ("Défilement de page", "oui" if entree["defilement"] else "non"),
        ("Contenu vide", "oui" if entree["vide"] else "non"),
        ("Éléments qui débordent", str(len(entree["debord"]))),
        ("Images cassées", str(len(entree["images"]))),
        ("Pagination", "aucune" if not entree["pagers"] else f"{entree['pagers']} pagination(s), {entree['pages_tournees']} page(s) tournée(s)"),
    ]
    return f"### {entree['titre']}\n\n| Contrôle | Résultat |\n|---|---|\n" + "\n".join(f"| {c} | {r} |" for c, r in lignes) + "\n"


def rediger(url, passes, accrocs, horodatage):
    morceaux = [f"# Parcours automatique de C-Studio\n", f"- URL : {url}", f"- Horodatage : {horodatage}", f"- Passes : {', '.join(x['viewport'] for x in passes)}", ""]
    for passe in passes:
        morceaux.append(f"## Passe {passe['viewport']}\n")
        if passe.get("erreur"):
            morceaux.append(f"Application injoignable : {passe['erreur']}\n")
            continue
        for entree in passe["onglets"]:
            morceaux.append(tableau_onglet(entree))
    morceaux.append("## Accrocs\n")
    for classe in ("bloquant", "gênant", "mineur"):
        morceaux.append(f"### {classe.capitalize()} ({len(accrocs[classe])})\n")
        if accrocs[classe]:
            morceaux.extend(f"- {x}" for x in accrocs[classe])
        else:
            morceaux.append("- aucun")
        morceaux.append("")
    morceaux.append("## Non contrôlé\n")
    morceaux.append("- Actions (Lancer, Tester, Valider, Invalider, Envoyer, Urgent, Enregistrer, Réinitialiser, Micro, Capture, sélecteur d'écran) : non cliquées, script en lecture seule.")
    morceaux.append("- Formulaires et champs : non remplis.")
    morceaux.append("- Requêtes POST/PUT/DELETE : non envoyées.")
    morceaux.append("- Pagination : contrôlée seulement si `.pager` est présent ; un seul passage par pagination, contenu vérifié par présence d'un enfant visible ou de texte.")
    morceaux.append("- Contenu dynamique asynchrone : attendu environ 1,5 s par onglet, pas de validation de l'exactitude métier.")
    morceaux.append("")
    return "\n".join(morceaux)


def main():
    parseur = argparse.ArgumentParser(description="Parcours automatique en lecture seule de C-Studio")
    parseur.add_argument("--url", default="http://127.0.0.1:4100/")
    parseur.add_argument("--largeur", type=int, default=1920)
    parseur.add_argument("--hauteur", type=int, default=1080)
    args = parseur.parse_args()

    horodatage = datetime.now().strftime("%Y%m%d_%H%M%S")
    dossier = DOSSIER / horodatage
    dossier.mkdir(parents=True, exist_ok=True)

    passes_config = [(args.largeur, args.hauteur, "")]
    if (args.largeur, args.hauteur) != (1280, 800):
        passes_config.append((1280, 800, "_1280"))

    accrocs = {"bloquant": [], "gênant": [], "mineur": []}
    passes = []
    with sync_playwright() as p:
        for largeur, hauteur, suffixe in passes_config:
            res = analyser_passe(p, args.url, largeur, hauteur, suffixe, dossier, accrocs)
            passes.append(res)
            if res.get("erreur"):
                print(res["erreur"])
                return 2

    rapport = rediger(args.url, passes, accrocs, horodatage)
    chemin = dossier / "rapport.md"
    chemin.write_text(rapport, encoding="utf-8")
    (DOSSIER / "dernier.md").write_text(rapport, encoding="utf-8")

    onglets = sum(len(x["onglets"]) for x in passes if not x.get("erreur"))
    print(f"onglets visites: {onglets}")
    print("accrocs: " + ", ".join(f"{k}={len(v)}" for k, v in accrocs.items()))
    print(f"rapport: {chemin.relative_to(RACINE.parent)}")
    return 1 if accrocs["bloquant"] else 0


if __name__ == "__main__":
    sys.exit(main())
