from playwright.sync_api import sync_playwright

B = "http://127.0.0.1:4199"

with sync_playwright() as pw:
    nav = pw.chromium.launch(channel="msedge")
    for l, h in ((1280, 720), (1920, 1040)):
        page = nav.new_page(viewport={"width": l, "height": h})
        erreurs = []
        page.on("pageerror", lambda e: erreurs.append(str(e)))
        page.on("console", lambda m: erreurs.append(m.text[:150]) if m.type == "error" else None)
        page.goto(B)
        page.wait_for_selector(".card")

        def mesure(nom, image=False):
            page.wait_for_timeout(700)
            r = page.evaluate("""() => { const d = document.documentElement, p = document.querySelector('.orc');
              const petits = [...p.querySelectorAll('*')].filter(e => e.checkVisibility() && [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim()) && parseFloat(getComputedStyle(e).fontSize) * (parseFloat(document.querySelector('.app').style.zoom) || 1) < 11).length;
              return {page: [d.scrollHeight - innerHeight, d.scrollWidth - innerWidth], panneau: p.scrollHeight - p.clientHeight, panneau_h: p.scrollWidth - p.clientWidth, petits} }""")
            print(f"{l}x{h} {nom}", r, "| fil:", page.locator(".orc-fil").all_inner_texts())
            if image:
                page.screenshot(path=f"TESTEUR/captures/t12o_{nom}_{l}.png")

        page.click(".side button[data-page=orchestrateur]")
        page.wait_for_selector("#orc-tranches")
        mesure("ensemble", True)
        page.evaluate("document.querySelector('#orc-tranches').scrollTop = 9999")
        avant = page.evaluate("document.querySelector('#orc-tranches').scrollTop")
        page.wait_for_timeout(6000)
        print("défilement de la liste après actualisation", avant, page.evaluate("document.querySelector('#orc-tranches').scrollTop"))
        cibles = [("tranche", str(n)) for n in (12, 10, 3)] + [("agent", a) for a in ("orchestrateur", "design", "codeur", "testeur", "documentation")] + [("attente", None)]
        for type_, cle in cibles:
            page.click(f"[data-orc={type_}]" + (f"[data-cle='{cle}']" if cle else ""))
            page.wait_for_selector(".orc-fil")
            mesure(f"{type_}_{cle}", cle in ("10", "orchestrateur") or cle is None)
            sources = page.locator("[data-orc=source]")
            for i in range(sources.count()):
                nom = sources.nth(i).inner_text()
                sources.nth(i).click()
                page.wait_for_selector(".orc .page-doc", timeout=5000)
                mesure(f"doc_{type_}_{cle}_{i}", type_ == "tranche" and cle == "10" and i == 1)
                page.click("[data-orc=detail]")
                page.wait_for_selector("[data-orc=source]")
            page.click("[data-orc=ensemble]")
            page.wait_for_selector("#orc-tranches")
        print("contexte chat:", page.evaluate("JSON.stringify(ecranCourant())"))
        print("ERREURS", erreurs)
        page.close()
    nav.close()
