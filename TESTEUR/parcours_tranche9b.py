from playwright.sync_api import sync_playwright

B = "http://127.0.0.1:4199"
C = "TESTEUR/captures/t10_"
ATTEINTE = """() => { const k = parseFloat(document.querySelector('.app').style.zoom) || 1; const perdus = []; let n = 0, mini = 99, texte = '';
 const vus = [...document.querySelectorAll('.app button, .app a, .app input, .app select, .app textarea, .app summary')];
 for (const e of vus) { if (!e.checkVisibility()) continue; e.scrollIntoView({block: 'center', inline: 'nearest'});
   const r = e.getClientRects()[0]; if (!r || !r.width) continue; n++;
   const h = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
   if (!h || !(e === h || e.contains(h) || h.closest('label')?.contains(e))) perdus.push((e.innerText || e.id || e.tagName).slice(0, 30) + ' <- ' + (h ? h.tagName + '.' + h.className : 'hors ecran')); }
 const marche = document.createTreeWalker(document.querySelector('.app'), NodeFilter.SHOW_TEXT);
 while (marche.nextNode()) { const t = marche.currentNode, p = t.parentElement; if (!t.textContent.trim() || !p.checkVisibility() || p.closest('option')) continue;
   const taille = parseFloat(getComputedStyle(p).fontSize) * k; if (taille < mini) { mini = taille; texte = t.textContent.trim().slice(0, 40); } }
 document.querySelectorAll('.app *').forEach(e => { if (e.scrollTop) e.scrollTop = 0 });
 const d = document.documentElement;
 return {n, perdus: perdus.slice(0, 6), np: perdus.length, mini: Math.round(mini * 10) / 10, texte, page: [d.scrollHeight - innerHeight, d.scrollWidth - innerWidth], echelle: Math.round(k * 100) / 100} }"""

with sync_playwright() as pw:
    nav = pw.chromium.launch(channel="msedge")
    erreurs = []
    for l, h in ((1280, 720), (1366, 768), (1600, 900), (1920, 1040), (2560, 1400), (1190, 640)):
        page = nav.new_page(viewport={"width": l, "height": h})
        page.on("pageerror", lambda e: erreurs.append(str(e)))
        page.on("console", lambda m: erreurs.append(m.text[:150]) if m.type == "error" else None)
        page.goto(B)
        page.wait_for_selector(".card")
        print(f"######## {l}x{h}")

        def mesure(nom, image=True):
            page.wait_for_timeout(1500)
            if image:
                page.screenshot(path=f"{C}{nom}_{l}.png")
            r = page.evaluate(ATTEINTE)
            print(nom, r["echelle"], "page+", r["page"], "cibles", r["n"], "perdues", r["np"], r["perdus"], "texte mini", r["mini"], repr(r["texte"]))

        def aller(nom):
            page.click(f".side button[data-page={nom}]")
            page.wait_for_timeout(700)
            print("  titre", page.locator("#titre-page").inner_text(), "| courant", page.locator(".side [aria-current]").get_attribute("title"))

        mesure("jeux")
        v = page.locator("#version")
        print("version", repr(v.inner_text()), v.evaluate("e => { const r = e.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.right), Math.round(r.top), getComputedStyle(e).display] }"))
        print("cartes visibles", page.evaluate("[...document.querySelectorAll('.card')].filter(c => c.getBoundingClientRect().bottom <= innerHeight).length"),
              "cartes qui defilent", page.evaluate("[...document.querySelectorAll('.card')].filter(c => c.scrollHeight > c.clientHeight + 2).map(c => c.querySelector('h2').textContent + ' ' + (c.scrollHeight - c.clientHeight))"))
        page.click("#chat-replier")
        mesure("chat_replie", False)
        page.click("#chat-replier")
        print("chat rouvert", page.locator("#chat-input").is_visible())
        page.click(".card [data-detail='nuit_cendree']")
        mesure("fiche")
        page.click("[data-onglet=documents]")
        page.wait_for_timeout(1500)
        page.locator(".arbre button").get_by_text("tests_manuels.md", exact=True).click()
        mesure("documents")
        page.click("[data-onglet=retours]")
        mesure("retours")
        page.click("[data-onglet=apercu]")
        page.click(".back")
        page.wait_for_timeout(500)
        print("retour aux jeux", page.locator(".card").count())
        for nom in ("tests", "equipe", "studio", "assets"):
            aller(nom)
            mesure(nom, nom == "assets")
        aller("design")
        page.wait_for_timeout(1500)
        page.locator(".arbre details").evaluate_all("d => d.forEach(e => e.open = true)")
        page.locator(".arbre [data-genre=maquette]").first.click()
        page.wait_for_timeout(2000)
        mesure("design")
        cadre = page.locator("iframe").element_handle().content_frame()
        boite = page.locator("iframe").bounding_box()
        justes, faux = 0, []
        cibles = cadre.locator("button, a, [role=button]")
        print("maquette : cibles", cibles.count(), "fenetre interne", cadre.evaluate("[innerWidth, innerHeight, document.documentElement.scrollWidth, document.documentElement.scrollHeight]"))
        for i in range(cibles.count()):
            e = cibles.nth(i)
            if not e.is_visible():
                continue
            e.scroll_into_view_if_needed()
            e.evaluate("""x => { window.__ok = null; addEventListener('click', v => { window.__ok = x === v.target || x.contains(v.target); v.preventDefault(); v.stopImmediatePropagation() }, {capture: true, once: true}) }""")
            bo = e.bounding_box()
            page.mouse.click(bo["x"] + bo["width"] / 2, bo["y"] + bo["height"] / 2)
            ok = cadre.evaluate("window.__ok")
            if ok:
                justes += 1
            else:
                faux.append((e.inner_text()[:20], ok))
        print("maquette cadre", [round(boite[k]) for k in ("x", "y", "width", "height")], "clics justes", justes, "faux", faux[:6])
        page.locator("iframe").screenshot(path=f"{C}maquette_{l}.png")
        aller("jeux")
        page.focus(".side button[data-page=jeux]")
        page.keyboard.press("Tab")
        page.keyboard.press("Enter")
        page.wait_for_timeout(500)
        print("clavier Tab+Entree ->", page.locator("#titre-page").inner_text(),
              "contour", page.evaluate("getComputedStyle(document.activeElement).outlineStyle"))
        page.close()
    print("ERREURS", erreurs)
    nav.close()
