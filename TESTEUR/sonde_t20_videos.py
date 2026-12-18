from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    nav = pw.chromium.launch(channel="msedge"); page = nav.new_page(viewport={"width": 1280, "height": 720})
    page.goto("http://127.0.0.1:4199"); page.wait_for_selector(".card")
    n = "() => [...document.querySelectorAll('.repere-point')].length"
    print("avant", page.evaluate(n)); page.click(".side [data-page=videos]"); page.wait_for_timeout(4000)
    print("après visite", page.evaluate(n), page.evaluate("fetch('/api/nouveautes').then(r => r.text())"))
    nav.close()
