from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    nav = pw.chromium.launch(channel="msedge")
    for l, h in ((1280, 720), (1920, 1040)):
        page = nav.new_page(viewport={"width": l, "height": h})
        err = []
        page.on("pageerror", lambda e: err.append(str(e)[:200]))
        page.on("console", lambda m: err.append(m.text[:150]) if m.type == "error" else None)
        page.goto("http://127.0.0.1:4199")
        page.wait_for_selector(".card")
        page.click(".side [data-page=assets]")
        page.wait_for_selector(".at-carte", timeout=60000)
        page.click("[data-categorie='2d']")
        page.wait_for_selector(".at-carte[data-at=ouvrir]")
        page.wait_for_timeout(1500)
        page.locator(".at-carte[data-at=ouvrir]").first.click()
        page.wait_for_timeout(8000)
        print(l, page.locator(".at-barre h2").inner_text(), page.locator("[data-section]").all_inner_texts(), repr(page.locator("#at-message").all_inner_texts()), err[:3])
        page.screenshot(path=f"TESTEUR/captures/t19_editeur2d_{l}.png")
        page.close()
    nav.close()
