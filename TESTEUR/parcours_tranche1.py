import sys
import time

from playwright.sync_api import sync_playwright

C = "TESTEUR/captures/"
phase = sys.argv[1]


def mesures(page, nom):
    m = page.evaluate("""() => ({sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth,
        sh: document.documentElement.scrollHeight,
        deborde: [...document.querySelectorAll('.card,.paper,.box,pre,button')].filter(e => {
            const r = e.getBoundingClientRect(); return r.right > innerWidth + 1 || e.scrollWidth > e.clientWidth + 2;
        }).length})""")
    print("mesures", nom, m)


with sync_playwright() as p:
    navigateur = p.chromium.launch()
    page = navigateur.new_page(viewport={"width": 1920, "height": 1080})
    page.on("console", lambda m: print("console", m.type, m.text) if m.type in ("error", "warning") else None)
    page.on("pageerror", lambda e: print("pageerror", e))
    page.on("response", lambda r: print("reponse", r.status, r.url) if r.status >= 400 else None)
    page.goto("http://127.0.0.1:4100/", wait_until="networkidle")
    fiche = lambda i: page.click(f".card [data-detail='{i}']")

    if phase == "ecrans":
        page.screenshot(path=C + "01_liste.png", full_page=True)
        mesures(page, "liste")
        fiche("nuit_cendree")
        page.screenshot(path=C + "02_fiche.png")
        page.screenshot(path=C + "02b_fiche_entiere.png", full_page=True)
        mesures(page, "fiche")
        page.click(".back")
        fiche("coredive_3d")
        page.screenshot(path=C + "02c_fiche_coredive.png")
        page.click(".back")
        fiche("ia_life")
        page.screenshot(path=C + "02d_fiche_ialife.png")
        page.click(".tab[data-page=tests]")
        page.screenshot(path=C + "07_onglet_tests.png")
        mesures(page, "tests")

    if phase == "tester":
        fiche("nuit_cendree")
        debut = time.time()
        page.click("[data-action=tester]")
        time.sleep(2)
        print("bouton Tester desactive", page.is_disabled("[data-action=tester]"))
        print("second POST", page.evaluate("fetch('/api/projets/nuit_cendree/tester',{method:'POST'}).then(r=>r.status)"))
        page.screenshot(path=C + "03_tester_en_cours.png")
        page.click(".back")
        print("liste, encart", page.locator(".card").first.locator(".result").inner_text()[:80])
        fiche("nuit_cendree")
        page.wait_for_function("!document.querySelector('.result strong').textContent.includes('en cours')", timeout=600000)
        time.sleep(1)
        print("duree", round(time.time() - debut), "s")
        print(page.inner_text(".result")[-1500:])
        page.locator(".result").scroll_into_view_if_needed()
        page.screenshot(path=C + "04_resultat_test.png")
        mesures(page, "resultat")
        page.reload(wait_until="networkidle")
        fiche("nuit_cendree")
        print("encart apres rechargement", page.locator(".result").count())

    if phase == "lancer":
        fiche("nuit_cendree")
        page.click("[data-action=lancer]")
        time.sleep(4)
        print(page.inner_text(".result"))
        print("Lancer desactive pendant le jeu", page.is_disabled("[data-action=lancer]"))
        page.locator(".result").scroll_into_view_if_needed()
        page.screenshot(path=C + "05_lancer.png")

    navigateur.close()
