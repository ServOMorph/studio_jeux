import json, time, urllib.request
from playwright.sync_api import sync_playwright

for _ in range(60):
    try:
        urllib.request.urlopen("http://127.0.0.1:4199/api/version", timeout=2); break
    except OSError:
        time.sleep(0.5)
with sync_playwright() as pw:
    nav = pw.chromium.launch(channel="msedge")
    page = nav.new_page(viewport={"width": 1280, "height": 720})
    t = time.time()
    page.goto("http://127.0.0.1:4199")
    page.wait_for_selector(".card", timeout=120000)
    print(f"accueil {time.time() - t:.1f} s")
    t = time.time()
    page.click(".side [data-page=assets]")
    page.wait_for_selector(".at-carte", timeout=240000)
    print(f"liste 3D a froid {time.time() - t:.1f} s")
    page.click("[data-categorie='2d']")
    t = time.time()
    page.wait_for_selector(".at-carte[data-at=ouvrir]", timeout=120000)
    print(f"liste 2D {time.time() - t:.1f} s")
    t = time.time()
    page.locator(".at-carte[data-at=ouvrir]").first.click()
    page.wait_for_selector("[data-section=recadrage]", timeout=120000)
    print(f"editeur 2D aussitot {time.time() - t:.1f} s")
    print(page.evaluate("() => performance.getEntriesByType('resource').filter(r => /atelier|media|asset/.test(r.name)).sort((a,b) => b.duration - a.duration).slice(0,4).map(r => [r.name.split('/api/')[1]?.slice(0,90), Math.round(r.duration), Math.round(r.decodedBodySize/1024)])"))
    nav.close()
