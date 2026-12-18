import time

from playwright.sync_api import sync_playwright

exec(open("TESTEUR/balayage_t19.py", encoding="utf-8").read().split("def bloquer")[0])

PIXELS = """() => { const t = document.querySelector('#at-scene canvas'); if (!t) return 0; const c = document.createElement('canvas'); c.width = 64; c.height = 64; const x = c.getContext('2d'); x.drawImage(t, 0, 0, 64, 64);
  const d = x.getImageData(0, 0, 64, 64).data, s = new Set(); for (let i = 0; i < d.length; i += 4) s.add((d[i] >> 4) + ',' + (d[i+1] >> 4) + ',' + (d[i+2] >> 4)); return s.size }"""

def ouvrir_section(page, s):
    b = page.locator(f"[data-section={s}]")
    if b.get_attribute("aria-expanded") != "true":
        b.click()


with sync_playwright() as pw:
    nav = pw.chromium.launch(channel="msedge")
    for l, h in ((1280, 720), (1920, 1040)):
        page = nav.new_page(viewport={"width": l, "height": h}, accept_downloads=True)
        err = []
        page.on("pageerror", lambda e: err.append(str(e)[:200]))
        page.on("console", lambda m: err.append(m.text[:150]) if m.type == "error" else None)
        page.goto(B)
        page.wait_for_selector(".card")
        print(f"== {l}x{h}")
        t = time.time()
        page.click(".side [data-page=assets]")
        page.wait_for_selector(".at-carte", timeout=90000)
        print(f"  liste en {time.time() - t:.1f} s", page.locator(".at-carte").count(), "cartes", page.locator("#at-pages span").inner_text())
        page.wait_for_timeout(6000)
        print("  miniatures visibles", page.locator("#assets-liste img:not([hidden])").count(), "| mesure", page.evaluate(MESURE))
        print("  petits:", page.evaluate("() => { const z = parseFloat(document.querySelector('.app').style.zoom) || 1; return [...document.querySelectorAll('.app *')].filter(e => e.checkVisibility() && e.tagName !== 'OPTION' && [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim()) && parseFloat(getComputedStyle(e).fontSize) * z < 10.95).slice(0, 3).map(e => [e.className, e.textContent.trim(), +(parseFloat(getComputedStyle(e).fontSize) * z).toFixed(1)]) }"))
        page.screenshot(path=f"TESTEUR/captures/t19_assets3d_{l}.png")
        page.locator(".at-carte[data-at=ouvrir]").first.click()
        page.wait_for_selector("#at-scene canvas", timeout=30000)
        page.wait_for_timeout(1500)
        print("  3D ouvert:", page.locator(".at-barre h2").inner_text(), "| couleurs dans la scène", page.evaluate(PIXELS), page.locator("#at-message").inner_text(), page.evaluate(MESURE))
        page.screenshot(path=f"TESTEUR/captures/t19_editeur3d_{l}.png")
        for s in ("animation", "taille", "teinte", "fichier"):
            ouvrir_section(page, s)
            page.wait_for_timeout(500)
            m = page.evaluate(MESURE)
            titre = page.locator(f"[data-section={s}]").inner_text()
            print("    section", titre, {k: v for k, v in m.items() if v and v != [0, []]})
            if s == "animation" and page.locator("#at-animation option").count() > 1:
                page.select_option("#at-animation", index=1)
                page.wait_for_timeout(800)
            if s == "taille":
                page.fill("#at-echelle", "1.5"); page.dispatch_event("#at-echelle", "change")
            if s == "teinte":
                page.click("[data-teinte='#82b1ff']")
            page.wait_for_timeout(300)
        page.screenshot(path=f"TESTEUR/captures/t19_editeur3d_fichier_{l}.png")
        page.fill("#at-nom", f"essai 3D {l}")
        page.click("[data-at=enregistrer]")
        page.wait_for_timeout(1500)
        print("  enregistré:", page.locator("#at-message").inner_text())
        page.click("[data-at=fermer]")
        page.wait_for_timeout(500)
        page.click("[data-categorie=variantes]")
        page.wait_for_timeout(3000)
        print("  variantes:", page.locator(".at-carte").all_inner_texts())
        page.locator(".at-carte").first.click()
        page.wait_for_selector("#at-scene canvas", timeout=30000)
        page.wait_for_timeout(1000)
        ouvrir_section(page, "teinte")
        print("  rouverte: teinte bleue", page.locator("[data-teinte='#82b1ff']").get_attribute("aria-pressed"), "| nom", page.input_value("#at-nom"), "| pixels", page.evaluate(PIXELS))
        page.click("[data-at=fermer]")
        page.click("[data-categorie='2d']")
        page.wait_for_selector(".at-carte[data-at=ouvrir]", timeout=60000)
        page.wait_for_timeout(2000)
        print("  2D liste", page.locator("#at-pages span").inner_text(), page.evaluate(MESURE))
        page.screenshot(path=f"TESTEUR/captures/t19_assets2d_{l}.png")
        page.locator(".at-carte[data-at=ouvrir]").first.click()
        page.wait_for_selector("#at-resultat", timeout=30000)
        page.wait_for_timeout(1500)
        print("  2D ouvert:", page.locator(".at-barre h2").inner_text(), page.evaluate(MESURE))
        for s in ("recadrage", "taille", "teinte", "planche", "fichier"):
            ouvrir_section(page, s)
            page.wait_for_timeout(400)
            m = page.evaluate(MESURE)
            print("    section", s, {k: v for k, v in m.items() if v and v != [0, []]})
            if s == "recadrage":
                page.fill("#at-recadrage-l", "32"); page.dispatch_event("#at-recadrage-l", "change")
                page.fill("#at-recadrage-h", "24"); page.dispatch_event("#at-recadrage-h", "change")
            if s == "taille":
                page.click("[data-facteur='2']")
            if s == "teinte":
                page.click("[data-teinte='#ff8a80']")
        page.screenshot(path=f"TESTEUR/captures/t19_editeur2d_{l}.png")
        page.fill("#at-nom", f"essai 2D {l}")
        page.click("[data-at=enregistrer]")
        page.wait_for_timeout(1500)
        print("  export:", page.locator("#at-message").inner_text())
        with page.expect_download() as d:
            page.click("a[download]")
        from PIL import Image
        print("  PNG téléchargé", d.value.suggested_filename, Image.open(d.value.path()).size)
        print("  erreurs", err[:5])
        page.close()
    nav.close()
