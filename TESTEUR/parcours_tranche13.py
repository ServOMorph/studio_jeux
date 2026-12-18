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
    for l, h in ((1280, 720), (1920, 1040)):
        page = ouvrir(nav, l, h)
        print(f"== {l}x{h}")
        appui(page, BAS)
        for onglet in ("jeux", "tests", "equipe", "studio", "assets", "design", "orchestrateur", "manette"):
            aller(page, onglet)
            appui(page, HAUT)
            couvrir(page, onglet)
            print("    mesure", page.evaluate(MESURE))
            if onglet in ("manette", "jeux"):
                page.screenshot(path=f"TESTEUR/captures/t13_{onglet}_{l}.png")
        aller(page, "jeux")
        page.locator("#content button", has_text="Voir la fiche").first.click()
        couvrir(page, "fiche")
        onglets = page.locator("#content [role=tab]")
        for i in range(onglets.count()):
            onglets.nth(i).click()
            couvrir(page, f"fiche sous-onglet {i}")
        aller(page, "assets")
        onglets = page.locator("#content [role=tab]")
        for i in range(onglets.count()):
            onglets.nth(i).click()
            couvrir(page, f"assets sous-onglet {i}")
        aller(page, "orchestrateur")
        for cible in ("[data-orc=tranche]", "[data-orc=agent]", "[data-orc=attente]"):
            page.locator(cible).first.click()
            couvrir(page, f"orchestrateur {cible}")
            page.locator("[data-orc=source]").first.click()
            couvrir(page, "  document")
            print("    mesure", page.evaluate(MESURE))
            page.locator("[data-orc=ensemble]").click()
            page.wait_for_timeout(500)
        print("  erreurs", page.erreurs)
        page.close()
    nav.close()
