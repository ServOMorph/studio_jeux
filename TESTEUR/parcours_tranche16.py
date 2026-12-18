from playwright.sync_api import sync_playwright

B = "http://127.0.0.1:4199"
MESURE = """() => { const d = document.documentElement, p = document.querySelector('.monde');
  return {page: [d.scrollHeight - innerHeight, d.scrollWidth - innerWidth], monde: p.scrollHeight - p.clientHeight, agents: document.querySelectorAll('.monde-agent').length} }"""
with sync_playwright() as pw:
    nav = pw.chromium.launch(channel="msedge")
    for l, h in ((1280, 720), (1920, 1040)):
        page = nav.new_page(viewport={"width": l, "height": h})
        err = []
        page.on("pageerror", lambda e: err.append(str(e)[:200]))
        page.route("**/api/**", lambda r: r.continue_() if r.request.method == "GET" else r.fulfill(json={"ok": True}))
        page.goto(B)
        page.wait_for_selector(".card")
        page.click(".side [data-page=orchestrateur]")
        page.wait_for_selector(".monde-agent")
        page.wait_for_timeout(1500)
        print(l, "monde", page.evaluate(MESURE))
        page.screenshot(path=f"TESTEUR/captures/t16_monde_{l}.png")
        page.click(".monde-agent[data-cle=testeur]")
        page.wait_for_timeout(800)
        print(l, "fiche", page.evaluate(MESURE))
        if l == 1280:
            page.screenshot(path="TESTEUR/captures/t16_fiche_1280.png")
        page.click("[data-monde=classique]")
        page.wait_for_selector("#orc-tranches")
        page.click("[data-monde=ouvrir]")
        page.wait_for_selector(".monde canvas")
        print(l, "aller-retour ok, erreurs", err)
        page.close()
    nav.close()
