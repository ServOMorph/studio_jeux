from playwright.sync_api import sync_playwright

C = "TESTEUR/captures/t5_"
MESURES = """() => ({h: document.documentElement.scrollHeight, fenetre: innerHeight, w: document.documentElement.scrollWidth,
    cartes: document.querySelectorAll('.card').length,
    basCartes: Math.max(0, ...[...document.querySelectorAll('.card')].map(e => Math.round(e.getBoundingClientRect().bottom))),
    coupes: [...document.querySelectorAll('.card,.card h2,.card button,.card p,.paper,.box,#chat')].filter(e =>
        e.getBoundingClientRect().right > innerWidth + 1 || e.scrollWidth > e.clientWidth + 2
        || (e.classList.contains('card') && e.scrollHeight > e.clientHeight + 2)
    ).map(e => e.tagName + ' ' + e.textContent.slice(0, 30)).slice(0, 8)})"""

with sync_playwright() as p:
    navigateur = p.chromium.launch()
    for hauteur in (1040, 1001):
        page = navigateur.new_page(viewport={"width": 1920, "height": hauteur})
        ecritures = []
        page.on("request", lambda r: ecritures.append(r.url) if r.method != "GET" else None)
        page.on("console", lambda m: print("console", m.type, m.text) if m.type in ("error", "warning") else None)
        page.on("pageerror", lambda e: print("pageerror", e))
        page.goto("http://127.0.0.1:4199/", wait_until="networkidle")

        def image(nom):
            page.wait_for_timeout(600)
            page.screenshot(path=f"{C}{nom}_{hauteur}.png")
            print("mesures", nom, hauteur, page.evaluate(MESURES))

        image("liste_chat_ouvert")
        page.click("#chat-replier")
        image("liste_chat_replie")
        page.click("#chat-replier")
        print("version", page.inner_text("#version"), "| visible", page.is_visible("#version"),
              page.eval_on_selector("#version", "e => Math.round(e.getBoundingClientRect().bottom)"))
        page.click(".card [data-detail='nuit_cendree']")
        image("fiche")
        texte = page.inner_text(".paper")
        print("marqueurs bruts", [m for m in ("[P1|", "[P2|", "[ ]", "[x]", "|ouvert]") if m in texte])
        print("cases", page.locator(".paper input[type=checkbox]").count(), "toutes desactivees",
              page.eval_on_selector_all(".paper input[type=checkbox]", "l => l.every(e => e.disabled)"))
        print("debut actions", repr(page.locator(".paper .columns li").first.inner_text()[:80]))
        page.click("[data-onglet=retours]")
        image("retours")
        page.click(".tab[data-page=equipe]")
        page.wait_for_selector(".paper .box")
        image("equipe")
        t = page.inner_text(".paper")
        print("etats", [m for m in ("termine ", "terminé", "en cours", "en attente", "[P1|") if m in t])
        print("requetes non GET", ecritures)
        page.close()
    navigateur.close()
