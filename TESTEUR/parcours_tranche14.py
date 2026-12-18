import sys

sys.path.insert(0, "TESTEUR")
from playwright.sync_api import sync_playwright

exec(open("TESTEUR/parcours_tranche13.py", encoding="utf-8").read().split("with sync_playwright() as pw:")[0])

ETAT = """() => { const v = document.querySelector('#video'), r = v.getBoundingClientRect(), p = document.querySelector('#videos-page').getBoundingClientRect(), z = document.documentElement;
  return {src: (v.getAttribute('src') || '').slice(0, 60), cache: v.hidden, t: +v.currentTime.toFixed(1), pause: v.paused, duree: +(v.duration || 0).toFixed(1), video: [v.videoWidth, v.videoHeight], cadre: [Math.round(r.width), Math.round(r.height)],
    entier: r.top >= 0 && r.bottom <= innerHeight && r.bottom <= p.bottom + 1, defile: [z.scrollHeight - innerHeight, z.scrollWidth - innerWidth], page_panneau: document.querySelector('#videos-page').scrollHeight - document.querySelector('#videos-page').clientHeight, erreur: v.error?.code || 0} }"""

import re

def ouvrir(nav, l, h):
    page = nav.new_page(viewport={"width": l, "height": h})
    page.erreurs = []
    page.on("pageerror", lambda e: page.erreurs.append(str(e)[:200]))
    page.on("console", lambda m: page.erreurs.append(m.text[:150]) if m.type == "error" else None)
    page.add_init_script(FAUSSE)
    page.route(re.compile(r"/api/(?!videos)"), filtre)
    page.goto(B)
    page.wait_for_selector(".card")
    page.evaluate("__brancher('Xbox 360 Controller (XInput STANDARD GAMEPAD)', 'standard')")
    return page

with sync_playwright() as pw:
    nav = pw.chromium.launch(channel="msedge")
    for l, h in ((1280, 720), (1920, 1040)):
        page = ouvrir(nav, l, h)
        print(f"== {l}x{h}")
        page.click(".side [data-page=videos]")
        try:
            page.wait_for_function("document.querySelector('#video')?.readyState >= 1", timeout=30000)
        except Exception:
            print("métadonnées non chargées", page.evaluate(ETAT), page.erreurs, page.evaluate("[document.querySelector('#video').readyState, document.querySelector('#video').networkState]"))
        page.wait_for_timeout(1000)
        print(" liste", page.locator(".videos-ligne").all_inner_texts())
        print(" ouverture", page.evaluate(ETAT))
        page.evaluate("() => { const v = document.querySelector('#video'); v.muted = true; return v.play() }")
        page.wait_for_timeout(3000)
        print(" lecture 3 s", page.evaluate(ETAT)["t"])
        page.evaluate("document.querySelector('#video').currentTime = document.querySelector('#video').duration * 0.6")
        page.wait_for_timeout(2500)
        print(" saut à 60 %", page.evaluate(ETAT))
        page.screenshot(path=f"TESTEUR/captures/t14_videos_{l}.png")
        t = page.evaluate(ETAT)["t"]
        page.click("[data-video-actualiser]"); page.wait_for_timeout(800); page.evaluate("afficher()"); page.wait_for_timeout(800)
        e = page.evaluate(ETAT)
        print(" après Actualiser et rendu: continue", e["t"] >= t and not e["pause"])
        print(" mesure", page.evaluate(MESURE))
        appui(page, BAS)
        print(" atteinte", page.evaluate(ATTEINTE))
        print(" mesure manette", page.evaluate(MESURE), "| video entière", page.evaluate(ETAT)["entier"])
        page.evaluate("document.querySelector('#video').pause(); pad.choisir(document.querySelector('#video'))")
        appui(page, A, 800); a = page.evaluate(ETAT)["pause"]; appui(page, A, 500)
        print(" A lance:", not a, "| A de nouveau met en pause:", page.evaluate(ETAT)["pause"], etat(page)["avis"])
        page.evaluate("pad.choisir(document.querySelector('.videos-ligne'))"); appui(page, A, 800)
        print(" A sur une ligne:", etat(page)["sel"], "| src", bool(page.evaluate(ETAT)["src"]))
        appui(page, RB, 500); s = etat(page)["ecran"]; appui(page, LB, 800); print(" RB puis LB:", s, etat(page)["ecran"], "| médias restants", page.evaluate("document.querySelectorAll('video').length"))
        appui(page, BB, 500); print(" B:", etat(page)["sel"], etat(page)["ecran"])
        print(" barre de gauche", page.evaluate("() => { const s = document.querySelector('.side'); return [s.scrollHeight - s.clientHeight, [...s.querySelectorAll('button')].length] }"))
        print(" erreurs", page.erreurs)
        page.close()
    page = nav.new_page(viewport={"width": 1280, "height": 720}); err = []
    page.on("pageerror", lambda e: err.append(str(e)))
    reponse = {"v": []}
    page.route("**/api/videos", lambda r: r.fulfill(status=500, json={}) if reponse["v"] is None else r.fulfill(json=reponse["v"]))
    page.goto(B); page.wait_for_selector(".card")
    page.click(".side [data-page=videos]"); page.wait_for_timeout(800)
    print("liste vide:", page.locator("#videos-liste").inner_text(), "| lecteur caché", page.locator("#video").is_hidden())
    reponse["v"] = None; page.click("[data-video-actualiser]"); page.wait_for_timeout(800)
    print("liste en erreur:", page.locator("#videos-liste").inner_text())
    reponse["v"] = [{"nom": "<img src=x onerror=alert(1)>.mp4", "date": "2026-12-17T10:00", "taille": 1, "duree": None}]
    page.click("[data-video-actualiser]"); page.wait_for_timeout(800)
    print("nom hostile:", page.locator(".videos-ligne").inner_text().replace("\n", " | "), "| image injectée", page.locator(".videos-liste img").count(), err)
    nav.close()
