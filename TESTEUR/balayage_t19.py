from playwright.sync_api import sync_playwright

B = "http://127.0.0.1:4199"
MESURE = """() => { const d = document.documentElement, z = parseFloat(document.querySelector('.app').style.zoom) || 1;
  const nom = e => e.tagName + (e.id ? '#' + e.id : '') + '.' + [...e.classList].join('.');
  const defile = [...document.querySelectorAll('.app *')].filter(e => e.checkVisibility() && e.clientHeight > 20 && /(auto|scroll)/.test(getComputedStyle(e).overflowY) && e.scrollHeight - e.clientHeight > 3).map(e => nom(e) + ' +' + (e.scrollHeight - e.clientHeight));
  const app = document.querySelector('.app').getBoundingClientRect();
  const coupes = [...document.querySelectorAll('#content button, #content input, #content select, #content canvas, #content video, #content img')].filter(e => { if (!e.checkVisibility()) return false; const r = e.getBoundingClientRect(), p = (e.closest('.paper') || document.querySelector('#content')).getBoundingClientRect(); return r.width && (r.bottom > Math.min(p.bottom, app.bottom) + 2 || r.right > p.right + 2) }).map(e => nom(e) + ' ' + (e.textContent || e.alt || '').trim().slice(0, 20));
  const petits = [...document.querySelectorAll('.app *')].filter(e => e.checkVisibility() && e.tagName !== 'OPTION' && [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim()) && parseFloat(getComputedStyle(e).fontSize) * z < 10.95).length;
  return {page: d.scrollHeight - innerHeight, defile: defile.slice(0, 4), coupes: [coupes.length, coupes.slice(0, 3)], petits} }"""


def bloquer(route):
    r = route.request
    route.continue_()


with sync_playwright() as pw:
    nav = pw.chromium.launch(channel="msedge")
    for l, h in ((1280, 720), (1920, 1040)):
        page = nav.new_page(viewport={"width": l, "height": h})
        err = []
        page.on("pageerror", lambda e: err.append(str(e)[:200]))
        page.on("console", lambda m: err.append(m.text[:150] + " " + str(m.location.get("url", ""))[-60:]) if m.type == "error" else None)
        page.goto(B)
        page.wait_for_selector(".card")
        print(f"== {l}x{h}")
        onglets = page.evaluate("[...document.querySelectorAll('.side button')].map(b => b.dataset.page)")
        for o in onglets:
            page.click(f".side [data-page={o}]")
            page.wait_for_timeout(2500)
            print(" ", o, page.evaluate(MESURE))
            page.screenshot(path=f"TESTEUR/captures/t19_{o}_{l}.png")
        print("  erreurs", err[:5])
        page.close()
    nav.close()
