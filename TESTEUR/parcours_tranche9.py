import json
import urllib.request

from playwright.sync_api import sync_playwright

B = "http://127.0.0.1:4199"
C = "TESTEUR/captures/t9_"
noms = [d["chemin"] for g in json.load(urllib.request.urlopen(B + "/api/documents/nino_2d?tout=1", timeout=200))["groupes"] for d in g["documents"]]
passe = [n for n in noms if "pass" in n.lower()]
print("nino, documents avec 'pass'", passe)

with sync_playwright() as pw:
    nav = pw.chromium.launch(channel="msedge")
    page = nav.new_page(viewport={"width": 1600, "height": 950})
    erreurs = []
    page.on("pageerror", lambda e: erreurs.append(str(e)))
    page.on("console", lambda m: erreurs.append(m.type + " " + m.text[:150]) if m.type in ("error", "warning") else None)
    page.on("response", lambda r: erreurs.append(f"{r.status} {r.url}") if r.status >= 400 else None)
    page.goto(B)
    page.wait_for_selector(".card")

    def etat(nom, image=True):
        page.wait_for_timeout(1800)
        print("==", nom, "debordement", page.evaluate("document.documentElement.scrollWidth - innerWidth"), "erreurs", len(erreurs))
        if image:
            page.screenshot(path=C + nom + ".png")

    etat("jeux")
    lignes = {}
    for largeur in range(1280, 1921, 16):
        page.set_viewport_size({"width": largeur, "height": 950})
        r = page.evaluate("""() => { const t=[...document.querySelectorAll('.tab')]; const d=t.at(-1).getBoundingClientRect(), n=document.querySelector('.tabs').getBoundingClientRect(), v=document.querySelector('#version').getBoundingClientRect();
            return [new Set(t.map(e=>Math.round(e.getBoundingClientRect().top))).size, t.length, Math.round(d.right), Math.round(v.left), document.documentElement.scrollWidth-innerWidth, Math.round(v.right)] }""")
        if r[0] != 1 or r[2] > r[3] or r[4] > 0 or r[5] > largeur:
            lignes[largeur] = r
    print("largeurs en defaut", lignes, "(41 largeurs essayees)")
    for largeur in (1280, 1600):
        page.set_viewport_size({"width": largeur, "height": 950})
        etat(f"onglets_{largeur}")
    page.click(".card [data-detail='nuit_cendree']")
    etat("fiche")
    page.click("[data-onglet=documents]")
    etat("documents")
    case = page.locator("#documents-tout")
    case.scroll_into_view_if_needed()
    page.locator(".recherche").screenshot(path=C + "case_vide.png")
    case.check()
    page.wait_for_timeout(1000)
    page.locator(".recherche").screenshot(path=C + "case_cochee.png")
    case.uncheck()
    page.wait_for_timeout(1000)
    page.locator(".arbre button").get_by_text("tests_manuels.md", exact=True).click()
    page.wait_for_timeout(1500)
    page.locator(".page-doc").screenshot(path=C + "cases_tests.png")
    page.click("[data-onglet=retours]")
    etat("retours")
    for nom in ("tests", "equipe", "studio"):
        page.click(f".tab[data-page={nom}]")
        etat(nom)
    page.click(".tab[data-page=assets]")
    etat("assets")
    page.click("[data-categorie='2d']")
    page.wait_for_timeout(3000)
    for filtre in ("", "cinematique", "titres", "zzz", ""):
        page.fill("#assets-filtre", filtre)
        page.wait_for_timeout(1800)
        texte = page.locator("#assets-liste > p").all_inner_texts()
        print("filtre", repr(filtre), [t[:60] for t in texte if "fichier" in t.lower()])
    page.check("#assets-tout")
    page.wait_for_timeout(2000)
    page.locator("#assets-page .reglage").first.screenshot(path=C + "case_assets.png")
    page.click(".tab[data-page=design]")
    etat("design")
    print("chat visible", page.locator("#chat-input").is_visible(), "case lire", page.locator("#chat-lire").is_checked())
    page.check("#chat-lire")
    page.locator("#chat-lire").locator("xpath=..").screenshot(path=C + "case_chat.png")
    page.uncheck("#chat-lire")
    page.click("#chat-replier")
    etat("chat_replie", False)
    print("ERREURS", erreurs)
    nav.close()
