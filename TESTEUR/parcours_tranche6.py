from pathlib import Path
from playwright.sync_api import sync_playwright

CAPTURES = Path(__file__).parent / "captures"
with sync_playwright() as p:
    navigateur = p.chromium.launch(channel="msedge", headless=True)
    page = navigateur.new_page(viewport={"width": 1280, "height": 900})
    erreurs = []
    page.on("pageerror", lambda e: erreurs.append(str(e)))
    page.goto("http://127.0.0.1:4199")
    page.click(".tab[data-page=assets]")
    page.wait_for_selector("article.asset", timeout=60000)

    def etat(titre):
        print("==", titre)
        print("cartes", page.locator("article.asset").count(),
              "| " + " | ".join(page.locator("#assets-liste > p").all_inner_texts()))

    projets = page.locator("#assets-projet option").evaluate_all("o => o.map(e => [e.value, e.textContent])")
    print(projets)
    page.select_option("#assets-projet", "nuit_cendree")
    page.wait_for_selector("article.asset", timeout=60000)
    etat("nuit_cendree")
    print("boutons import", page.locator("[data-asset=import]").count())
    print("absence", page.locator("text=aucun jeu du studio").count())
    page.screenshot(path=str(CAPTURES / "t6_page.png"))
    for filtre in ("grave", "zombie_mixamo", "gdquest", "polyhaven_labo/ammo", "zzz", ""):
        page.fill("#assets-filtre", filtre)
        etat("filtre " + filtre)
        if filtre in ("grave", "zombie_mixamo", "gdquest"):
            for texte in page.locator("article.asset").all_inner_texts()[:3]:
                print("  ", " / ".join(texte.split("\n"))[:260])
            page.screenshot(path=str(CAPTURES / f"t6_filtre_{filtre}.png"))
    page.fill("#assets-filtre", "berline_bleue")
    page.click("[data-asset=vignette]")
    page.wait_for_selector("text=Vignette créée", timeout=90000)
    page.wait_for_timeout(800)
    page.screenshot(path=str(CAPTURES / "t6_vignette.png"))
    print("vignette", page.locator("article.asset img").evaluate_all("i => i.map(e => e.naturalWidth)"))
    for largeur in (1040, 800):
        page.set_viewport_size({"width": largeur, "height": 700})
        print("largeur", largeur, "débordement", page.evaluate("document.documentElement.scrollWidth - innerWidth"))
        page.screenshot(path=str(CAPTURES / f"t6_largeur_{largeur}.png"))
    page.set_viewport_size({"width": 1280, "height": 900})
    page.click("[data-asset=voir]")
    page.wait_for_selector("text=Visionneuse ouverte", timeout=30000)
    print("ouvert 1")
    page.click("[data-asset=voir]")
    page.wait_for_selector("p[role=status]:has-text('déjà ouverte')", timeout=30000)
    print("second refusé :", page.locator("p[role=status]").inner_text())
    print("erreurs page", erreurs)
    navigateur.close()
