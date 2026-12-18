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


with sync_playwright() as pw:
    nav = pw.chromium.launch(channel="msedge")
    page = ouvrir(nav, 1280, 720)
    appui(page, BAS)
    aller(page, "jeux")
    page.locator("#content button", has_text="Voir la fiche").first.click()
    page.wait_for_selector("#content [role=tab]")
    onglets = page.locator("#content [role=tab]")
    for i in range(onglets.count()):
        onglets.nth(i).click()
        couvrir(page, f"fiche sous-onglet {i}")
        print("    mesure", page.evaluate(MESURE))
    print("B depuis la fiche:", appui(page, BB, 600), etat(page))

    print("-- boutons de document hors de vue")
    for cible in ("agent", "attente"):
        aller(page, "orchestrateur")
        if page.locator("[data-orc=ensemble]").count():
            page.locator("[data-orc=ensemble]").click(); page.wait_for_timeout(600)
        page.locator(f"[data-orc={cible}]").first.click()
        page.wait_for_selector("[data-orc=source]")
        page.evaluate("pad.choisir(document.querySelector('[data-orc=ensemble]'))")
        appui(page, DROITE); appui(page, GAUCHE)
        vus = []
        for _ in range(12):
            appui(page, BAS)
            vus.append(etat(page)["sel"])
        print(cible, "croix bas x12:", vus)
        page.evaluate("pad.choisir(document.querySelector('[data-orc=ensemble]'))")
        page.evaluate("__pad.axes[3] = 1"); page.wait_for_timeout(3000); page.evaluate("__pad.axes[3] = 0")
        print("  apres stick droit:", page.evaluate("[document.querySelector('.orc').scrollTop, document.querySelector('.orc').scrollHeight - document.querySelector('.orc').clientHeight]"), etat(page)["sel"])
        vus = []
        for _ in range(3):
            appui(page, BAS)
            vus.append(etat(page)["sel"])
        print("  puis croix bas:", vus)

    print("-- sans focus")
    aller(page, "jeux")
    avant = etat(page)
    page.evaluate("__focus = false")
    for i in (RB, BAS, BAS, A, SEL, START, Y):
        appui(page, i)
    page.evaluate("__pad.axes[1] = 1; __pad.axes[3] = 1"); page.wait_for_timeout(1000); page.evaluate("__pad.axes[1] = 0; __pad.axes[3] = 0")
    print(" identique:", avant == etat(page), avant, "| envois", len(envois))
    page.evaluate("__pad.buttons[5] = {pressed: true, value: 1}"); page.wait_for_timeout(200)
    page.evaluate("__focus = true"); page.wait_for_timeout(400)
    print(" bouton tenu au retour du focus, rien:", etat(page)["ecran"] == avant["ecran"])
    page.evaluate("__pad.buttons[5] = {pressed: false, value: 0}"); page.wait_for_timeout(200)

    print("-- onglets et zone morte")
    vus = []
    for _ in range(8):
        appui(page, RB, 500); vus.append(etat(page)["ecran"])
    print(" RB:", vus)
    appui(page, LB, 500); print(" LB:", etat(page)["ecran"])
    a = etat(page)["sel"]
    page.evaluate("__pad.axes[1] = 0.19; __pad.axes[0] = -0.19"); page.wait_for_timeout(800); print(" stick 0,19 immobile:", etat(page)["sel"] == a)
    page.evaluate("__pad.axes[1] = 0; __pad.axes[0] = 0")

    print("-- premier geste et souris")
    aller(page, "jeux")
    page.mouse.move(300, 300); page.mouse.move(400, 320); page.wait_for_timeout(300)
    print(" apres souris, cadre:", etat(page)["cadre"])
    appui(page, BAS); e1 = etat(page); appui(page, BAS)
    print(" premier geste:", e1["sel"], e1["cadre"], "| second:", etat(page)["sel"])

    print("-- aide ouverte")
    aller(page, "jeux")
    page.evaluate("pad.choisir(document.querySelector('.side [data-page=jeux]'))")
    appui(page, SEL)
    print(" aide visible:", page.is_visible("#manette-aide"))
    appui(page, BAS); appui(page, A, 600)
    print(" croix puis A avec l'aide ouverte ->", etat(page)["ecran"], "aide toujours visible:", page.is_visible("#manette-aide"))
    page.screenshot(path="TESTEUR/captures/t13_aide.png")
    appui(page, BB); print(" B ferme l'aide:", not page.is_visible("#manette-aide"))

    print("-- desactive, chat, saisie")
    aller(page, "jeux")
    page.evaluate("pad.choisir(document.querySelector('#chat-session'))"); appui(page, A)
    print(" A sur desactive:", etat(page)["avis"])
    appui(page, Y, 300); print(" Y ->", etat(page)["sel"])
    appui(page, A); print(" A sur le champ -> focus:", page.evaluate("document.activeElement.id"))
    page.keyboard.type("bonjour au clavier"); print(" saisi:", page.input_value("#chat-input"))
    n = len(envois); appui(page, START, 500); print(" Start ->", envois[n:])
    appui(page, HAUT); print(" croix depuis le champ: sel", etat(page)["sel"], "focus", page.evaluate("document.activeElement.id || document.activeElement.tagName"))
    appui(page, Y); appui(page, Y, 300); print(" Y deux fois: chat replie", page.evaluate("document.querySelector('#chat').classList.contains('replie')"), etat(page)["sel"])
    appui(page, Y, 300); print(" Y: chat replie", page.evaluate("document.querySelector('#chat').classList.contains('replie')"), etat(page)["sel"])

    print("-- selection apres rafraichissement")
    aller(page, "tests")
    appui(page, BAS); appui(page, BAS); appui(page, BAS)
    s1 = etat(page)["sel"]; page.evaluate("afficher()"); page.wait_for_timeout(500); print(" ", s1, "->", etat(page)["sel"])

    print("-- reglage numerique (assets)")
    aller(page, "assets")
    nombre = page.locator("#content input[type=number], #content select")
    for i in range(page.locator("#content [data-asset]").count()):
        page.locator("#content [data-asset]").nth(i).click(); page.wait_for_timeout(700)
        if nombre.count(): break
    print(" champs:", nombre.count())
    if nombre.count():
        v = nombre.first.input_value()
        page.evaluate("pad.choisir(document.querySelector('#content input[type=number], #content select'))")
        appui(page, A); appui(page, HAUT); appui(page, HAUT); w = nombre.first.input_value(); appui(page, BB)
        print(" ", v, "-> en edition", w, "-> apres B", nombre.first.input_value())
        appui(page, A); appui(page, HAUT); appui(page, A)
        print("  validé:", nombre.first.input_value())
    print("erreurs", page.erreurs)
    page.close()

    print("-- souris et clavier sans manette")
    page = nav.new_page(viewport={"width": 1280, "height": 720}); err = []
    page.on("pageerror", lambda e: err.append(str(e))); page.route("**/api/**", filtre)
    page.goto(B); page.wait_for_selector(".card")
    for o in ("tests", "equipe", "manette", "jeux"):
        page.click(f".side [data-page={o}]"); page.wait_for_timeout(500)
    page.fill("#chat-input", "a b"); page.keyboard.press("Space")
    print(" clic et espace ok:", repr(page.input_value("#chat-input")), "cadre", page.is_visible("#manette-cadre"), "bandeau", page.is_visible("#manette-bandeau"), err)
    page.click(".side [data-page=manette]"); page.wait_for_timeout(300)
    print(" page manette sans pad:", page.locator("#content").inner_text()[:80].replace("\n", " | "))
    nav.close()
