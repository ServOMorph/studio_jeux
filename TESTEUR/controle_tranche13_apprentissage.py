import sys

from playwright.sync_api import sync_playwright

B = "http://127.0.0.1:4199"
FAUSSE = """
window.__pad = null; window.__focus = true;
window.__brancher = (id, mapping, nb = 17, axes = [0,0,0,0]) => { window.__pad = {id, mapping, connected: true, buttons: Array.from({length: nb}, () => ({pressed: false, value: 0})), axes: [...axes]}; };
navigator.getGamepads = () => [window.__pad];
document.hasFocus = () => window.__focus;
"""
# Parcours des voisins : ce que la croix peut réellement atteindre depuis l'onglet actif.
ATTEINTE = """() => { const tous = pad.candidats(), depart = document.querySelector('.side button.active') || document.querySelector('.side button');
  const arcs = new Map(), file = [depart]; arcs.set(depart, []);
  while (file.length) { const n = file.shift(); pad.choisir(n);
    for (const s of ['haut','bas','gauche','droite']) { const v = pad.voisin(n, s); if (!v) continue; arcs.get(n).push(v); if (!arcs.has(v)) { arcs.set(v, []); file.push(v); } } }
  const retour = new Set([depart]); let change = true;
  while (change) { change = false; for (const [n, vs] of arcs) if (!retour.has(n) && vs.some(v => retour.has(v))) { retour.add(n); change = true; } }
  const nom = n => `${n.tagName}${n.id ? '#' + n.id : ''} ${(n.getAttribute('aria-label') || n.textContent || n.type || '').trim().slice(0, 30)} ${JSON.stringify(n.dataset).slice(0, 60)}`;
  const manque = tous.filter(n => n.isConnected && !arcs.has(n)), piege = [...arcs.keys()].filter(n => !retour.has(n));
  return {total: tous.length, atteints: tous.filter(n => arcs.has(n)).length, manque: manque.slice(0, 6).map(nom), nb_manque: manque.length, sans_retour: piege.slice(0, 6).map(nom), nb_sans_retour: piege.length} }"""
MESURE = """() => { const d = document.documentElement, z = parseFloat(document.querySelector('.app').style.zoom) || 1;
  const petits = [...document.querySelectorAll('body *')].filter(e => e.checkVisibility() && e.tagName !== 'OPTION' && [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim()) && parseFloat(getComputedStyle(e).fontSize) * (e.closest('.app') ? z : 1) < 10.95);
  const b = document.querySelector('#manette-bandeau'), a = document.querySelector('.app').getBoundingClientRect(), s = document.querySelector('.side');
  return {page: [d.scrollHeight - innerHeight, d.scrollWidth - innerWidth], petits: petits.slice(0, 3).map(e => e.tagName + ' ' + e.textContent.trim().slice(0, 20)), nb_petits: petits.length,
    bandeau_coupe: b.hidden ? 0 : b.scrollWidth - b.clientWidth, app_sous_bandeau: b.hidden ? 0 : Math.round(a.bottom - b.getBoundingClientRect().top), barre_defile: s.scrollHeight - s.clientHeight} }"""

envois = []


def filtre(route):
    r = route.request
    u = r.url.split(B)[1]
    if r.method == "GET" or u in ("/api/manette", "/api/chat/lu"):
        return route.continue_()
    envois.append((u, (r.post_data or "")[:80]))
    route.fulfill(status=200, json={"ok": True, "id": "x", "tache": {"id": "x"}})


def ouvrir(nav, l, h, ident="Xbox 360 Controller (XInput STANDARD GAMEPAD)", mapping="standard"):
    page = nav.new_page(viewport={"width": l, "height": h})
    page.erreurs = []
    page.on("pageerror", lambda e: page.erreurs.append(str(e)[:200]))
    page.on("console", lambda m: page.erreurs.append(m.text[:150]) if m.type == "error" else None)
    page.add_init_script(FAUSSE)
    page.route("**/api/**", filtre)
    page.goto(B)
    page.wait_for_selector(".card")
    page.evaluate("([i, m]) => __brancher(i, m)", [ident, mapping])
    return page


def appui(page, i, attente=120):
    page.evaluate("i => { __pad.buttons[i] = {pressed: true, value: 1} }", i)
    page.wait_for_timeout(100)
    page.evaluate("i => { __pad.buttons[i] = {pressed: false, value: 0} }", i)
    page.wait_for_timeout(attente)


A, BB, X, Y, LB, RB, LT, RT, SEL, START, HAUT, BAS, GAUCHE, DROITE = 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 12, 13, 14, 15
etat = lambda p: p.evaluate("() => ({ecran: ecranCourant().id, sel: pad.selection() && (pad.selection().id || pad.selection().textContent.trim().slice(0,30) || pad.selection().dataset.page), cadre: !document.querySelector('#manette-cadre').hidden, avis: document.querySelector('#manette-avis').hidden ? '' : document.querySelector('#manette-avis').textContent})")


def aller(page, onglet):
    page.evaluate("o => document.querySelector(`.side [data-page=${o}]`).click()", onglet)
    page.wait_for_timeout(1500)


def couvrir(page, nom):
    page.wait_for_timeout(600)
    print(f"  {nom}: {page.evaluate(ATTEINTE)}")


def reveil(page):
    appui(page, BAS)


with sync_playwright() as pw:
    nav = pw.chromium.launch(channel="msedge")
    page = ouvrir(nav, 1280, 720)
    reveil(page)
    print("-- B")
    aller(page, "jeux")
    page.locator("#content button", has_text="Voir la fiche").first.evaluate("n => n.click()"); page.wait_for_selector("#content [role=tab]"); page.wait_for_timeout(500)
    reveil(page); appui(page, BB, 800); print(" fiche, B:", etat(page)["ecran"], etat(page)["sel"])
    aller(page, "orchestrateur")
    page.locator("[data-orc=tranche]").first.click(); page.wait_for_selector("[data-orc=source]")
    page.locator("[data-orc=source]").first.click(); page.wait_for_selector(".page-doc"); page.wait_for_timeout(500)
    reveil(page)
    for _ in range(3):
        appui(page, BB, 700); print(" orch B:", etat(page)["sel"], "| fil", page.locator(".orc-fil").all_inner_texts())

    print("-- document hors de vue, depuis l'extérieur du cadre après défilement")
    for cible in ("agent", "attente"):
        aller(page, "orchestrateur")
        if page.locator("[data-orc=ensemble]").count():
            page.locator("[data-orc=ensemble]").click(); page.wait_for_timeout(600)
        page.locator(f"[data-orc={cible}]").first.click(); page.wait_for_selector("[data-orc=source]")
        reveil(page)
        page.evaluate("document.querySelector('.orc').scrollTop = 99999")
        print(cible, page.evaluate(ATTEINTE))
        page.evaluate("document.querySelector('.orc').scrollTop = 99999; pad.choisir(document.querySelector('#chat-input'), false)")
        vus = []
        for i in (GAUCHE, GAUCHE, HAUT, GAUCHE):
            appui(page, i); vus.append(etat(page)["sel"])
        print("  champ puis gauche,gauche,haut,gauche:", vus)

    print("-- champ numérique")
    aller(page, "assets")
    champ = page.locator("#content input[type=number]")
    onglets = page.locator("#content [role=tab]")
    for t in range(onglets.count()):
        onglets.nth(t).click(); page.wait_for_timeout(800)
        items = page.locator("#content [data-asset]")
        for i in range(min(items.count(), 25)):
            if champ.count(): break
            try:
                items.nth(i).click(timeout=2000)
            except Exception:
                continue
            page.wait_for_timeout(500)
        if champ.count(): break
    print(" champs numériques:", champ.count())
    if champ.count():
        reveil(page)
        v = champ.first.input_value()
        page.evaluate("pad.choisir(document.querySelector('#content input[type=number]'))")
        appui(page, A); appui(page, HAUT); appui(page, HAUT); w = champ.first.input_value(); appui(page, RB); onglet = etat(page)["ecran"]; appui(page, BB)
        print(" ", v, "-> édition", w, "| RB ignoré:", onglet, "| B", champ.first.input_value())
        appui(page, A); appui(page, HAUT); appui(page, A, 500); print("  validé:", champ.first.input_value() if champ.count() else "champ redessiné")
    print("erreurs", page.erreurs); page.close()

    print("-- manette inconnue, apprentissage")
    page = ouvrir(nav, 1280, 720, "Pad Inconnu (Vendor: 1234 Product: 5678)", "")
    page.evaluate("__brancher('Pad Inconnu (Vendor: 1234 Product: 5678)', '', 17, [0,0,0,0,0,0])")
    page.wait_for_timeout(500)
    consigne = lambda: page.locator("#pad-consigne").inner_text() if page.locator("#pad-consigne").count() else None
    appui(page, 3, 500); print(" après un appui:", etat(page)["ecran"], consigne())
    print("  mesure", page.evaluate(MESURE))
    # boutons : numéros volontairement permutés, croix en boutons, sticks sur les axes.
    ordre = [3, 2, 1, 0, 5, 4, 7, 6, 8, 9, 12, 13, 14, 15]
    for i in ordre:
        appui(page, i, 250)
    for axe in (0, 1, 2, 3):
        page.evaluate("a => { __pad.axes[a] = 1 }", axe); page.wait_for_timeout(150)
        page.evaluate("a => { __pad.axes[a] = 0 }", axe); page.wait_for_timeout(250)
    page.wait_for_timeout(800)
    print(" fin:", consigne(), etat(page)["avis"])
    print(" enregistré:", page.evaluate("fetch('/api/manette').then(r => r.json())"))
    appui(page, 13); e = etat(page)["sel"]; appui(page, 13); print(" navigation avec le profil:", e, "->", etat(page)["sel"])
    appui(page, 3, 500); print(" A appris (bouton 3):", etat(page)["ecran"])
    page.reload(); page.wait_for_selector(".card"); page.evaluate("__brancher('Pad Inconnu (Vendor: 1234 Product: 5678)', '', 17, [0,0,0,0,0,0])"); page.wait_for_timeout(500)
    appui(page, 5, 600); appui(page, 4, 600); print(" après rechargement, profil relu:", etat(page)["ecran"], consigne())
    aller(page, "manette"); page.click("[data-pad=apprendre]"); page.wait_for_timeout(400)
    appui(page, 0, 250); c1 = consigne()
    page.evaluate("__pad.buttons[0] = {pressed: true, value: 1}"); page.wait_for_timeout(1900); page.evaluate("__pad.buttons[0] = {pressed: false, value: 0}"); page.wait_for_timeout(300)
    print(" passer par maintien:", c1, "->", consigne())
    page.keyboard.press("Space"); page.wait_for_timeout(300); print(" Espace:", consigne())
    page.click("[data-pad=passer]"); page.wait_for_timeout(300); print(" bouton Passer:", consigne())
    page.keyboard.press("Escape"); page.wait_for_timeout(300); print(" Echap:", consigne())
    page.click("[data-pad=apprendre]"); page.wait_for_timeout(400); page.evaluate("__pad = null; dispatchEvent(new Event('gamepaddisconnected'))"); page.wait_for_timeout(400)
    print(" débranchement pendant apprentissage:", consigne(), etat(page)["avis"], "| cadre", etat(page)["cadre"])
    print("erreurs", page.erreurs); page.close()
    nav.close()
