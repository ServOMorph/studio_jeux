import subprocess
import sys
import time

from playwright.sync_api import sync_playwright

C = "TESTEUR/captures/t7nr_"
TITRE = "Essai Studio Jeux (à supprimer)"
MESSAGE = "Essai du testeur : réponds uniquement par une liste à puces de deux lignes, la première avec le mot « un » en gras, la seconde avec le mot « deux » en code."
phase = sys.argv[1]


AVANT = []


def jeux():
    s = subprocess.run(["tasklist", "/FI", "IMAGENAME eq NuitCendree.exe", "/FO", "CSV", "/NH"], capture_output=True, text=True).stdout
    return [int(l.split('","')[1]) for l in s.splitlines() if l.startswith('"NuitCendree')]


MESURES = """() => ({sw: document.documentElement.scrollWidth,
    coupes: [...document.querySelectorAll('.card,.paper,.box,pre,button,h1,h2,#chat,select,textarea')].filter(e => {
        const r = e.getBoundingClientRect(); return r.width && (r.right > innerWidth + 1 || e.scrollWidth > e.clientWidth + 2);
    }).map(e => e.tagName + '.' + e.className + ' ' + e.textContent.slice(0, 30)).slice(0, 8),
    paper: (e => e ? Math.round(e.getBoundingClientRect().width) : null)(document.querySelector('.paper'))})"""

with sync_playwright() as p:
    navigateur = p.chromium.launch()
    page = navigateur.new_page(viewport={"width": 1920, "height": 1001})
    page.on("console", lambda m: print("console", m.type, m.text) if m.type in ("error", "warning") else None)
    page.on("pageerror", lambda e: print("pageerror", e))
    page.on("response", lambda r: print("reponse", r.status, r.url) if r.status >= 400 else None)
    page.goto("http://127.0.0.1:4199/", wait_until="networkidle")
    fiche = lambda i: page.click(f".card [data-detail='{i}']")
    bouton = lambda a: page.locator(f".paper [data-action={a}]")
    titres = lambda: page.locator(".result strong").all_inner_texts()

    def image(nom):
        page.wait_for_timeout(700)
        page.screenshot(path=C + nom + ".png")
        print("mesures", nom, page.evaluate(MESURES))

    if phase == "ecrans":
        image("liste")
        page.evaluate("window.scrollTo(0, 9999)")
        image("liste_bas")
        page.click(".tab[data-page=equipe]")
        page.wait_for_selector(".paper .box")
        image("equipe")
        for b in page.locator(".paper .box").all():
            t = b.inner_text()
            print("EQUIPE", t.split("\n")[0], "|", t.split("Tâche déclarée")[1].strip().split("\n")[0])
        page.click(".tab[data-page=tests]")
        image("tests")
        page.click(".tab[data-page=jeux]")
        fiche("nuit_cendree")
        image("fiche")

    if phase == "lancer":
        fiche("nuit_cendree")
        AVANT.extend(jeux())
        print("jeux avant", AVANT)
        bouton("lancer").click()
        page.wait_for_timeout(8000)
        print("jeux", jeux(), titres(), "desactive", bouton("lancer").is_disabled())
        print("second appel", page.evaluate("fetch('/api/projets/nuit_cendree/lancer',{method:'POST'}).then(async r=>[r.status, await r.json()])"))
        page.wait_for_timeout(2000)
        print("exemplaires", len(jeux()))
        image("lancer_en_cours")
        page.reload(wait_until="networkidle")
        print("carte apres rechargement", titres(), "desactive", page.locator(".card [data-action=lancer]").first.is_disabled())
        fiche("nuit_cendree")
        for pid in [j for j in jeux() if j not in AVANT]:
            subprocess.run([sys.executable, "TESTEUR/fenetres.py", str(pid), C + "jeu.png", "fermer"])
        debut = time.time()
        page.wait_for_function("!document.querySelector('.result strong').textContent.includes('en cours')", timeout=40000)
        print("retour a la normale", round(time.time() - debut, 1), "s", jeux(), titres(), "desactive", bouton("lancer").is_disabled())
        image("lancer_ferme")

    if phase == "tester":
        fiche("nuit_cendree")
        debut = time.time()
        bouton("tester").click()
        page.wait_for_timeout(3000)
        print(titres(), "desactive", bouton("tester").is_disabled())
        page.reload(wait_until="networkidle")
        fiche("nuit_cendree")
        print("apres rechargement", titres(), "desactive", bouton("tester").is_disabled())
        page.wait_for_function("![...document.querySelectorAll('.result strong')].some(e => e.textContent.includes('en cours'))", timeout=600000)
        print("duree", round(time.time() - debut), "s", titres())
        print(page.locator(".result").last.inner_text()[-300:])
        page.locator(".result").last.scroll_into_view_if_needed()
        image("resultat")
        page.reload(wait_until="networkidle")
        fiche("nuit_cendree")
        print("apres fin et rechargement", titres())

    if phase == "retours":
        for ident in ("nuit_cendree", "pixelart"):
            page.click(".tab[data-page=jeux]")
            fiche(ident)
            page.click("[data-onglet=retours]")
            page.wait_for_timeout(800)
            print(ident, "destination", page.locator(".paper .notice").first.inner_text(), "| avant", page.locator(".retour").count())
            page.fill("#retour-titre", TITRE)
            page.fill("#retour-texte", "Essai **gras** et `code` <b>brut</b>\n\n- point un\n- point deux")
            page.click("#retour-form button")
            page.wait_for_selector(".retour")
            r = page.locator(".retour").first
            print(ident, "rendu", r.locator("strong").all_inner_texts(), r.locator("code").all_inner_texts(), r.locator("li").count(), r.locator("b").count())
            r.locator("select").select_option("resolved")
            page.wait_for_timeout(1000)
            r.locator("textarea").fill("Réponse d'essai du testeur.")
            r.locator("[data-repondre]").click()
            page.wait_for_selector(".reponse")
            page.reload(wait_until="networkidle")
            fiche(ident)
            page.click("[data-onglet=retours]")
            page.wait_for_selector(".retour")
            r = page.locator(".retour").first
            print(ident, "statut apres rechargement", r.locator("select").input_value(), "| reponses", r.locator(".reponse").all_inner_texts())
            image("retour_" + ident)

    if phase == "chat":
        print("historique initial", page.locator("#messages .message").count())
        page.fill("#chat-input", MESSAGE)
        debut = time.time()
        page.click("#chat-envoyer")
        page.wait_for_timeout(1500)
        page.wait_for_function("!document.querySelector('#messages').innerText.includes('réponse en cours')", timeout=320000)
        page.wait_for_timeout(500)
        r = page.locator("#messages .message").last
        print("duree", round(time.time() - debut), "s", repr(r.inner_text()), "li", r.locator("li").count(),
              "gras", r.locator("li strong").count(), "code", r.locator("li code").count())
        image("chat")
        page.click("#chat-nouvelle")
        page.wait_for_timeout(1500)
        print("apres nouvelle", page.locator("#messages .message").count())
        image("chat_nouveau")
        page.click("#chat-replier")
        image("chat_replie")

    navigateur.close()
