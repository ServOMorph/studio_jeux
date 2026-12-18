import json, sys
exec(open("TESTEUR/balayage_t19.py", encoding="utf-8").read().split("def bloquer")[0])
POINTS = "() => [...document.querySelectorAll('.repere-point')].filter(p => p.parentElement.checkVisibility()).map(p => (p.parentElement.id || p.parentElement.dataset.page || p.parentElement.dataset.monde || p.parentElement.dataset.repere || p.parentElement.className.split(' ')[0]))"
TEXTE = "s => [...document.querySelectorAll(s)].map(e => e.innerText.replace(/\\s+/g, ' ')).join(' | ')"

with sync_playwright() as pw:
    nav = pw.chromium.launch(channel="msedge")
    page = nav.new_page(viewport={"width": 1280, "height": 720})
    err = []
    page.on("pageerror", lambda e: err.append(str(e)[:200]))
    page.on("console", lambda m: err.append(m.text[:150] + " " + str(m.location.get("url", ""))[-50:]) if m.type == "error" else None)
    rep = ["Essai groupe"]
    page.on("dialog", lambda d: d.accept(rep[0]) if d.type == "prompt" else d.accept())
    def mesure(nom):
        m = page.evaluate(MESURE)
        print("   mesure", nom, {k: v for k, v in m.items() if v and v != [0, []]} or "ok")
        page.screenshot(path=f"TESTEUR/captures/t22_{nom}.png")
    page.goto(B); page.wait_for_selector(".card"); page.wait_for_timeout(1500)
    print("repères accueil", page.evaluate(POINTS))
    page.screenshot(path="TESTEUR/captures/t22_reperes_accueil.png")
    page.click(".side [data-page=orchestrateur]"); page.wait_for_timeout(1000)
    print("repères orchestrateur t+1", page.evaluate(POINTS)); mesure("monde")
    page.wait_for_timeout(2500)
    print("repères t+3.5", page.evaluate(POINTS))
    page.click("[data-monde=classique]"); page.wait_for_timeout(1500)
    print("repères classique", page.evaluate(POINTS)); mesure("classique")
    print("demandes:", page.evaluate(TEXTE, "[data-orc=demandes]")[:300])
    print("quotas:", page.evaluate(TEXTE, "[data-orc=quotas]")[:400])
    print("vitesses replié:", page.evaluate(TEXTE, "[data-orc=vitesses]")[:200])
    page.click("[data-orc=vitesses]"); page.wait_for_timeout(1200)
    print("vitesses ouvert:", page.evaluate(TEXTE, ".orc-vit-general, .orc-vit-groupe")[:600]); mesure("vitesses")
    ids = page.locator("[data-orc=vitgroupe]").evaluate_all("l => l.map(b => b.dataset.cle)")
    for i in ids:
        b = page.locator(f"[data-orc=vitgroupe][data-cle='{i}']")
        b.click(); page.wait_for_timeout(500); mesure("vit_" + i)
        b.click(); page.wait_for_timeout(300)
    for i in ids:
        page.locator(f"[data-orc=vitgroupe][data-cle='{i}']").click(); page.wait_for_timeout(200)
    mesure("vit_tout_ouvert")
    for i in ids[:-1]:
        page.locator(f"[data-orc=vitgroupe][data-cle='{i}']").click(); page.wait_for_timeout(200)
    page.click("[data-orc=vitesse][data-cible=general][data-valeur=stop]"); page.wait_for_timeout(1500)
    print("général stop:", page.evaluate(TEXTE, ".orc-vit-heritee")[:250]); mesure("vit_stop")
    n = page.locator("[data-orc=vitesse][data-cible=general]").first
    print("boutons généraux:", page.locator("[data-orc=vitesse][data-cible=general]").evaluate_all("l => l.map(b => [b.textContent, b.getAttribute('aria-pressed'), getComputedStyle(b).backgroundColor])"))
    page.locator("[data-orc=vitesse][data-cible=general]").nth(2).click(); page.wait_for_timeout(1000)
    creer = page.locator("[data-orc=vitcreer]")
    creer.click(); page.wait_for_timeout(1200)
    print("après création:", page.evaluate(TEXTE, ".orc-vit-groupe-tete")[:400]); mesure("vit_groupe_cree")
    page.reload(); page.wait_for_selector(".side button"); page.wait_for_timeout(1500)
    print("après rechargement repères", page.evaluate(POINTS))

    print("== R&D")
    page.click(".side [data-page=rd]"); page.wait_for_timeout(2500)
    print("  ", page.evaluate(TEXTE, "#rd-page")[:300])
    page.fill("#rd-input", "message essai R&D"); page.click("#rd-envoyer"); page.wait_for_timeout(2500)
    print("  après envoi:", page.evaluate(TEXTE, "#rd-etat, #rd-info, #rd-messages")[:300]); mesure("rd_message")
    print("== Chat")
    if page.locator("#chat-replier").get_attribute("aria-expanded") != "true":
        page.click("#chat-replier")
    page.fill("#chat-input", "il faudrait une recherche sur des assets forêt"); page.click("#chat-envoyer"); page.wait_for_timeout(5000)
    page.fill("#chat-input", "relaie : corrige le bouton jouer"); page.click("#chat-envoyer"); page.wait_for_timeout(5000)
    page.fill("#chat-input", "le jeu plante, c'est urgent, corrige"); page.click("#chat-urgent"); page.wait_for_timeout(5000)
    print("  messages:", page.evaluate(TEXTE, "#chat-messages")[-700:]); mesure("chat")
    page.click(".side [data-page=rd]"); page.wait_for_timeout(2500)
    print("  file R&D:", page.evaluate(TEXTE, "#rd-file")[:500]); mesure("rd_file")
    page.click(".side [data-page=orchestrateur]"); page.wait_for_timeout(2500)
    print("  orchestrateur demandes:", page.evaluate(TEXTE, "[data-orc=demandes]")[:500]); mesure("orc_demandes")

    print("== Plier / déplier")
    for o in ("equipe", "studio", "tests"):
        page.click(f".side [data-page={o}]"); page.wait_for_timeout(2000)
        ouverts = lambda: page.evaluate("[...document.querySelectorAll('#content [data-pli] , #content [aria-expanded]')].map(e => e.getAttribute('aria-expanded')).join('')")
        print("  ", o, "défaut", ouverts(), "tout-plier", page.locator("[data-pli-tout]").count())
        if page.locator("[data-pli-tout]").count():
            page.click("[data-pli-tout='']"); page.wait_for_timeout(700); mesure(o + "_deplie")
            page.click("[data-pli-tout='1']"); page.wait_for_timeout(700)
            avant = ouverts()
            page.reload(); page.wait_for_selector(".side button"); page.click(f".side [data-page={o}]"); page.wait_for_timeout(2000)
            print("     replié mémorisé", avant == ouverts(), ouverts()); mesure(o + "_replie")
    print("== Écran")
    print("  ", page.evaluate(TEXTE, "#ecrans button"), page.locator("#ecrans button").count())
    if page.locator("#ecrans button").count() > 1:
        page.locator("#ecrans button").nth(1).click(); page.wait_for_timeout(1500)
        print("   pressé:", page.locator("#ecrans button").evaluate_all("l => l.map(b => b.getAttribute('aria-pressed'))"))
    print("repères finaux", page.evaluate(POINTS))
    print("erreurs", err[:8])
    nav.close()
