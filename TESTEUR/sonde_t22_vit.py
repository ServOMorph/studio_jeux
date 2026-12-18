from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    nav = pw.chromium.launch(channel="msedge")
    for l, h in ((1280, 720), (1920, 1040)):
        page = nav.new_page(viewport={"width": l, "height": h})
        page.goto("http://127.0.0.1:4199"); page.wait_for_selector(".card")
        page.click(".side [data-page=orchestrateur]"); page.wait_for_timeout(1500)
        page.click("[data-monde=classique]"); page.wait_for_timeout(1500)
        page.click("[data-orc=vitesses]"); page.wait_for_timeout(1500)
        page.locator("[data-orc=vitgroupe][data-cle='appli'], [data-orc=vitgroupe]").first.click(); page.wait_for_timeout(2500)
        etat = "() => ({boutons: [...document.querySelectorAll('#content button')].filter(b => /Suivant|Précédent/.test(b.textContent)).map(b => { const r = b.getBoundingClientRect(); const t = document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2); return [Math.round(r.y), Math.round(r.height), t === b, b.disabled, b.closest('[class]').parentElement.className.slice(0, 40)] }), pager: [...document.querySelectorAll('.paper button, .pages button, #content button')].filter(b => /Suivant|Précédent/.test(b.textContent) && b.checkVisibility()).map(b => b.textContent.trim()), pageInfo: (document.querySelector('.paper').innerText.match(/Page \\d+ \\/ \\d+/)||[''])[0], papier: (p => [p.scrollHeight - p.clientHeight, getComputedStyle(p).overflowY])(document.querySelector('.paper')), plus: (e => e && [Math.round(e.getBoundingClientRect().bottom), Math.round(document.querySelector('.paper').getBoundingClientRect().bottom)])(document.querySelector('[data-orc=vitcreer]'))})"
        print(l, page.evaluate(etat))
        page.mouse.move(l / 3, h / 2); page.mouse.wheel(0, 600); page.wait_for_timeout(800)
        print(l, "après molette", page.evaluate(etat))
        page.screenshot(path=f"TESTEUR/captures/t22_vit_appli_{l}.png")
        page.close()
    nav.close()
