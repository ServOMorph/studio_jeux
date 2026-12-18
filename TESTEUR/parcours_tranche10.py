import base64

from playwright.sync_api import sync_playwright

B = "http://127.0.0.1:4199"
C = "TESTEUR/captures/t11_"
PETITS = """() => { const k = parseFloat(document.querySelector('.app').style.zoom) || 1; const petits = {}; let mini = 99;
 const voir = (p, t, pseudo) => { const v = parseFloat(getComputedStyle(p, pseudo).fontSize) * k; if (v < mini) mini = v; if (v < 10.95) petits[t.slice(0, 30)] = Math.round(v * 10) / 10 };
 const w = document.createTreeWalker(document.querySelector('.app'), NodeFilter.SHOW_TEXT);
 while (w.nextNode()) { const t = w.currentNode, p = t.parentElement; if (t.textContent.trim() && p.checkVisibility() && !p.closest('option')) voir(p, t.textContent.trim()) }
 document.querySelectorAll('.side button.nouveau').forEach(b => voir(b, 'pastille', '::after'));
 return [Math.round(mini * 10) / 10, Object.entries(petits).slice(0, 5)] }"""

with sync_playwright() as pw:
    nav = pw.chromium.launch(channel="msedge")
    page = nav.new_page(viewport={"width": 1280, "height": 720})
    erreurs = []
    page.on("pageerror", lambda e: erreurs.append(str(e)))
    page.on("console", lambda m: erreurs.append(m.text[:150]) if m.type == "error" else None)
    page.on("dialog", lambda d: d.accept())
    page.goto(B)
    page.wait_for_selector(".card")
    champ = page.locator("#chat-input")

    def aller(p):
        page.click(f".side button[data-page={p}]")
        page.wait_for_timeout(600)

    def ecran():
        return page.locator("#chat-ecran").inner_text()

    def fil():
        return [t.replace("\n", " ")[:70] for t in page.locator("#messages .message").all_inner_texts()]

    def pastilles():
        return page.locator(".side button.nouveau").evaluate_all("b => b.map(e => [e.dataset.page, e.dataset.nouveau, e.title])")

    # brouillons
    champ.fill("brouillon jeux")
    aller("tests")
    print("tests:", ecran(), "| champ", repr(champ.input_value()))
    champ.fill("brouillon tests")
    aller("jeux")
    print("retour jeux: champ", repr(champ.input_value()))
    page.click(".card [data-detail='nuit_cendree']")
    page.wait_for_timeout(600)
    print("fiche:", ecran(), "| champ", repr(champ.input_value()))
    champ.fill("question fiche")
    champ.press("Enter")
    page.wait_for_timeout(800)
    print("fiche fil", fil(), "| envoyer desactive", page.locator("#chat-envoyer").is_disabled())
    aller("tests")
    print("tests: champ", repr(champ.input_value()), "fil", fil(), "envoyer desactive", page.locator("#chat-envoyer").is_disabled())
    champ.press("Enter")
    page.wait_for_timeout(9000)
    print("tests fil", fil())
    print("pastilles", pastilles())
    page.screenshot(path=C + "pastille.png")
    print("petits avec pastille", page.evaluate(PETITS))
    page.reload()
    page.wait_for_selector(".card")
    page.wait_for_timeout(1500)
    print("apres rechargement pastilles", pastilles())
    aller("jeux")
    print("page jeux, pastille reste", pastilles())
    page.click(".card [data-detail='nuit_cendree']")
    page.wait_for_timeout(2000)
    print("fiche fil", fil(), "| pastilles", pastilles())
    # panneau replie
    aller("equipe")
    champ.fill("question equipe")
    champ.press("Enter")
    page.wait_for_timeout(500)
    page.click("#chat-replier")
    page.wait_for_timeout(9000)
    print("replie: pastilles", pastilles())
    page.click("#chat-replier")
    page.wait_for_timeout(1500)
    print("rouvert: pastilles", pastilles())
    # nouvelle conversation limitee a l'ecran
    page.click("#chat-nouvelle")
    page.wait_for_timeout(1500)
    print("equipe apres nouvelle", fil())
    aller("tests")
    print("tests conserve", len(fil()))
    page.click(".card [data-detail='nuit_cendree']") if page.locator(".card").count() else None
    aller("jeux")
    page.click(".card [data-detail='nuit_cendree']")
    page.wait_for_timeout(800)
    print("fiche conserve", len(fil()))
    # assets : un fil par projet
    aller("assets")
    page.wait_for_selector("#assets-projet")
    page.wait_for_timeout(1500)
    print(ecran())
    champ.fill("brouillon assets nuit")
    page.select_option("#assets-projet", "nino_2d")
    page.wait_for_timeout(1500)
    print(ecran(), "| champ", repr(champ.input_value()))
    # collage d'une image (evenement simule, sans toucher au presse-papiers)
    png = base64.b64encode(open("TESTEUR/captures/t11_pastille.png", "rb").read()).decode()
    coller = """([b, n]) => { const o = Uint8Array.from(atob(b), c => c.charCodeAt(0)); const d = new DataTransfer();
      for (let i = 0; i < n; i++) d.items.add(new File([o], i + '.png', {type: 'image/png'}));
      document.getElementById('chat-input').dispatchEvent(new ClipboardEvent('paste', {clipboardData: d, bubbles: true, cancelable: true})) }"""
    page.evaluate(coller, [png, 5])
    page.wait_for_timeout(3000)
    print("vignettes", page.locator("#chat-captures img").count(), "|", page.locator("#capture-info").inner_text())
    aller("tests")
    print("tests vignettes", page.locator("#chat-captures img").count())
    aller("assets")
    page.wait_for_timeout(1500)
    page.select_option("#assets-projet", "nino_2d")
    page.wait_for_timeout(1500)
    print("retour assets/nino vignettes", page.locator("#chat-captures img").count())
    page.screenshot(path=C + "captures.png")
    page.locator("#chat-captures button").first.click()
    print("apres retrait", page.locator("#chat-captures img").count())
    champ.fill("")
    champ.press("Enter")
    page.wait_for_timeout(8000)
    print("envoi sans texte, fil", len(fil()), "images dans le fil", page.locator("#messages img").count(), "vignettes restantes", page.locator("#chat-captures img").count())
    # carte avec resultats
    aller("jeux")
    carte = page.locator(".card").filter(has_text="Nuit Cendr")
    carte.locator("[data-action=lancer]").click()
    page.wait_for_timeout(2500)
    carte.locator("[data-action=tester]").click()
    page.wait_for_timeout(4000)
    for l, h in ((1280, 720), (1366, 768), (1100, 560), (1920, 1040)):
        page.set_viewport_size({"width": l, "height": h})
        page.wait_for_timeout(800)
        print(f"{l}x{h} cartes qui defilent", page.evaluate("[...document.querySelectorAll('.card')].filter(c => c.scrollHeight > c.clientHeight + 2).map(c => c.scrollHeight - c.clientHeight)"),
              "lien fiche visible", carte.locator("[data-detail]").is_visible() and page.evaluate("(() => { const c=[...document.querySelectorAll('.card')][0], a=c.querySelector('[data-detail]').getBoundingClientRect(); return a.bottom <= c.getBoundingClientRect().bottom + 1 })()"),
              "page+", page.evaluate("document.documentElement.scrollHeight - innerHeight"))
        page.screenshot(path=f"{C}carte_{l}.png")
    for l, h in ((1280, 720), (1100, 560)):
        page.set_viewport_size({"width": l, "height": h})
        for p in ("jeux", "tests", "equipe", "studio", "assets", "design"):
            aller(p)
            page.wait_for_timeout(1500)
            print(l, p, "mini", page.evaluate(PETITS), "page+", page.evaluate("document.documentElement.scrollHeight - innerHeight"))
        aller("jeux")
        page.click(".card [data-detail='nuit_cendree']")
        page.wait_for_timeout(1000)
        print(l, "fiche", "mini", page.evaluate(PETITS))
        page.click("[data-onglet=documents]")
        page.wait_for_timeout(1500)
        print(l, "documents", "mini", page.evaluate(PETITS))
    print("ERREURS", erreurs)
    nav.close()
