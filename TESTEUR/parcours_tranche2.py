import sys
import time

from playwright.sync_api import sync_playwright

C = "TESTEUR/captures/"
TITRE = "Essai Studio Jeux (à supprimer)"
MESSAGE = "Essai du testeur : réponds seulement « reçu »."
phase = sys.argv[1]


def mesures(page, nom):
    m = page.evaluate("""() => ({sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth,
        sh: document.documentElement.scrollHeight,
        coupes: [...document.querySelectorAll('.card,.paper,.box,pre,button,h2,#chat')].filter(e => {
            const r = e.getBoundingClientRect(); return r.right > innerWidth + 1 || e.scrollWidth > e.clientWidth + 2;
        }).map(e => (e.tagName + '.' + e.className + ' ' + e.textContent.slice(0, 30))).slice(0, 8),
        chat: (r => [Math.round(r.left), Math.round(r.top), Math.round(r.width), Math.round(r.height), getComputedStyle(document.getElementById('chat')).position])(document.getElementById('chat').getBoundingClientRect())})""")
    print("mesures", nom, m)


with sync_playwright() as p:
    navigateur = p.chromium.launch()
    page = navigateur.new_page(viewport={"width": 1920, "height": 1032 - 31})
    page.on("console", lambda m: print("console", m.type, m.text) if m.type in ("error", "warning") else None)
    page.on("pageerror", lambda e: print("pageerror", e))
    page.on("response", lambda r: print("reponse", r.status, r.url) if r.status >= 400 else None)
    page.goto("http://127.0.0.1:4100/", wait_until="networkidle")
    fiche = lambda i: page.click(f".card [data-detail='{i}']")

    if phase == "ecrans":
        page.screenshot(path=C + "11_liste.png")
        mesures(page, "liste")
        page.click("#chat-replier")
        page.screenshot(path=C + "12_liste_chat_replie.png")
        mesures(page, "liste chat replié")
        page.click("#chat-replier")
        page.click(".tab[data-page=equipe]")
        page.wait_for_selector(".paper .box")
        page.screenshot(path=C + "13_equipe.png")
        page.screenshot(path=C + "13b_equipe_entiere.png", full_page=True)
        mesures(page, "equipe")
        for bloc in page.locator(".paper .box").all():
            print("EQUIPE", " | ".join(bloc.inner_text().split("\n")[:8])[:420])
        page.click(".tab[data-page=jeux]")
        fiche("nuit_cendree")
        page.screenshot(path=C + "14_fiche.png")
        mesures(page, "fiche")
        page.evaluate("window.scrollTo(0, 3000)")
        page.screenshot(path=C + "15_fiche_defilee.png")

    if phase == "retours":
        for ident, num in (("nuit_cendree", "16"), ("pixelart", "17")):
            page.click(".tab[data-page=jeux]")
            fiche(ident)
            page.click("[data-onglet=retours]")
            page.wait_for_timeout(800)
            print(ident, "avant", page.locator(".retour").count())
            page.click("#retour-form button")
            print(ident, "vide : retours", page.locator(".retour").count(), "message",
                  page.eval_on_selector("#retour-texte", "e => e.validationMessage"))
            page.fill("#retour-titre", TITRE)
            page.fill("#retour-texte", "Essai du testeur, accents é à ç <b>non interprété</b>.\nDeuxième ligne.")
            page.click("[data-onglet=apercu]")
            page.click("[data-onglet=retours]")
            page.wait_for_timeout(500)
            print(ident, "brouillon conserve", page.input_value("#retour-titre") == TITRE)
            page.click("#retour-form button")
            page.wait_for_selector(".retour")
            page.wait_for_timeout(500)
            print(ident, "apres", page.locator(".retour").count(), repr(page.locator(".retour").first.inner_text()))
            page.screenshot(path=C + num + "_retour_" + ident + ".png")
        page.reload(wait_until="networkidle")
        fiche("nuit_cendree")
        page.click("[data-onglet=retours]")
        page.wait_for_selector(".retour")
        print("apres rechargement", page.locator(".retour").count())

    if phase == "chat":
        page.fill("#chat-input", MESSAGE)
        debut = time.time()
        page.click("#chat-envoyer")
        page.wait_for_timeout(1500)
        page.screenshot(path=C + "18_chat_attente.png")
        print("bouton desactive", page.is_disabled("#chat-envoyer"))
        page.wait_for_function("!document.querySelector('#messages').innerText.includes('réponse en cours')", timeout=320000)
        page.wait_for_timeout(500)
        print("duree", round(time.time() - debut), "s")
        print(page.inner_text("#messages"))
        page.screenshot(path=C + "19_chat_reponse.png")
        page.reload(wait_until="networkidle")
        page.wait_for_timeout(800)
        print("historique apres rechargement", page.locator("#messages p").count())

    navigateur.close()
