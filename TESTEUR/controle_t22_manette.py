exec(open("TESTEUR/controle_tranche13_gestes.py", encoding="utf-8").read().split("MESURE =")[0].split("ATTEINTE =")[0])
exec("envois = []\n" + open("TESTEUR/controle_tranche13_gestes.py", encoding="utf-8").read().split("envois = []", 1)[1].split("\ndef ouvrir", 1)[0])
exec("def ouvrir" + open("TESTEUR/controle_tranche13_gestes.py", encoding="utf-8").read().split("\ndef ouvrir", 1)[1].split("\nwith sync_playwright")[0].split("\ndef test")[0])
ACTIF = "() => { const e = document.querySelector('.pad-choix, .pad-focus, [data-pad-choix]') || document.activeElement; return [vue.page, e.tagName, (e.textContent || e.getAttribute('aria-label') || '').trim().slice(0, 30), e.className] }"

with sync_playwright() as pw:
    nav = pw.chromium.launch(channel="msedge")
    p = ouvrir(nav, 1280, 720)
    print("== 1 aide ouverte")
    appui(p, HAUT)
    for b in (SEL, Y, X):
        appui(p, b, 400)
        aide = p.evaluate("() => [...document.querySelectorAll('[id*=aide], .pad-aide, dialog[open]')].filter(e => e.checkVisibility()).map(e => e.id || e.className)")
        if aide:
            print("  aide par bouton", b, aide)
            avant = p.evaluate("vue.page"); n = len(envois)
            appui(p, BAS, 300); appui(p, BAS, 300); appui(p, A, 500); appui(p, START, 500)
            print("  page avant/après", avant, p.evaluate("vue.page"), "| envois", envois[n:], "| aide encore là", p.evaluate("() => [...document.querySelectorAll('[id*=aide], .pad-aide, dialog[open]')].filter(e => e.checkVisibility()).length"))
            break
    else:
        print("  aide non ouverte ; boutons:", p.evaluate("Object.keys(pad)"))
    p.close()
    print("== 2 atteinte au bas")
    p = ouvrir(nav, 1280, 720)
    for o in ("equipe", "orchestrateur", "rd"):
        p.click(f".side [data-page={o}]"); p.wait_for_timeout(2500)
        if o == "orchestrateur" and p.locator("[data-monde=classique]").count():
            p.click("[data-monde=classique]"); p.wait_for_timeout(1500)
        p.wait_for_timeout(200)
        appui(p, BAS)
        src = open("TESTEUR/controle_tranche13_gestes.py", encoding="utf-8").read().split('ATTEINTE = """')[1].split('"""')[0]
        print(" ", o, p.evaluate(src))
        if o == "orchestrateur":
            if p.locator("[data-orc=vitesses]").count():
                p.click("[data-orc=vitesses]"); p.wait_for_timeout(1200)
                print("  vitesses ouvert", p.evaluate(src))
    print("== 3 premier clic après manette")
    p.click(".side [data-page=jeux]"); p.wait_for_timeout(800)
    appui(p, BAS, 500)
    y1 = p.locator(".side [data-page=equipe]").bounding_box()
    r = p.locator(".side [data-page=equipe]").bounding_box()
    p.mouse.move(r["x"] + r["width"] / 2, r["y"] + 3); p.mouse.down(); p.wait_for_timeout(120); p.mouse.up(); p.wait_for_timeout(600)
    r2 = p.locator(".side [data-page=equipe]").bounding_box()
    print("  page après un clic:", p.evaluate("vue.page"), "| décalage", round(r2["y"] - r["y"]), "px | bandeau", p.evaluate("() => { const b = document.querySelector('#manette-bandeau'); return b && !b.hidden }"))
    print("  erreurs", p.erreurs[:5])
    nav.close()
