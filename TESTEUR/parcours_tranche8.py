import json
import re
import urllib.request

from playwright.sync_api import sync_playwright

B = "http://127.0.0.1:4199"
C = "TESTEUR/captures/t8_"


def lire(url):
    return json.load(urllib.request.urlopen(B + url, timeout=300))


print("== licences")
for p in lire("/api/assets")["projets"]:
    libres, comptes = {}, {}
    for cat in ("3d", "2d", "son"):
        page = 1
        while True:
            d = lire(f"/api/assets/{p['id']}?categorie={cat}&page={page}&tout=1")
            for a in d["elements"]:
                s = a["licence"]["statut"]
                comptes[s] = comptes.get(s, 0) + 1
                if s == "libre":
                    libres.setdefault((a["dossier"], a["licence"]["fichier"], a["licence"]["extrait"][:130]), []).append(a["nom"])
            if page >= d["pages"]:
                break
            page += 1
    print(p["id"], comptes)
    for (dos, fic, ex), noms in libres.items():
        print(f"   LIBRE {dos} [{len(noms)}] {noms[0]} <{fic}> {ex}")

print("== noms a regarder")
for p in [x["id"] for x in lire("/api/assets")["projets"]] + ["design"]:
    a = lire(f"/api/documents/{p}?tout=1")
    noms = [d["chemin"] for g in a["groupes"] for d in g["documents"]]
    print(p, len(noms), "suspects", [n for n in noms if re.search(r"secret|credential|token|jeton|passw|api.?key|mot.?de.?passe|mdp|\.env|cle_|_key", n, re.I)][:8])

with sync_playwright() as pw:
    nav = pw.chromium.launch(channel="msedge")
    page = nav.new_page(viewport={"width": 1600, "height": 950})
    page.on("pageerror", lambda e: print("pageerror", e))
    page.goto(B)
    page.wait_for_selector(".card")

    def pause():
        page.wait_for_timeout(1800)

    def etat(nom):
        pause()
        print("==", nom, "debordement", page.evaluate("document.documentElement.scrollWidth - innerWidth"))
        page.screenshot(path=C + nom + ".png")

    for projet in ("nuit_cendree", "nino_2d"):
        page.click(".tab[data-page=jeux]")
        page.click(f".card [data-detail='{projet}']")
        pause()
        print(projet, "boutons ref", page.locator(".paper [data-ouvrir]:not([data-section])").count(),
              "sections", page.locator(".paper [data-section]").count(), "actions", page.locator(".columns .box li").count())
        if page.locator("[data-section]").count():
            titre = page.locator("[data-section]").last.inner_text()
            page.locator("[data-section]").last.click()
            etat(projet + "_section")
            haut = page.evaluate("""t => { const h=[...document.querySelectorAll('.page-doc h2,.page-doc h3,.page-doc h4')].find(e=>e.textContent.includes(t.slice(0,20)));
                return h ? Math.round(h.getBoundingClientRect().top) : null }""", titre)
            print("section", titre[:60], "titre a", haut, "px")
            page.click("[data-onglet=apercu]")
        if page.locator(".paper [data-ouvrir]:not([data-section])").count():
            r = page.locator(".paper [data-ouvrir]:not([data-section])").first
            attendu = r.inner_text()
            r.click()
            pause()
            print("ref", attendu, "-> ouvert", page.locator(".page-doc > p").first.inner_text())

    page.click("[data-onglet=apercu]")
    page.click("[data-onglet=documents]")
    pause()
    print("groupes", page.locator(".arbre summary").all_inner_texts(), page.locator(".arbre > p").all_inner_texts())
    page.check("#documents-tout")
    pause()
    print("tout", page.locator(".arbre summary").all_inner_texts(), page.locator(".arbre > p").all_inner_texts())
    page.uncheck("#documents-tout")
    page.fill("#documents-question", "ennemi")
    page.click(".recherche .action")
    etat("recherche")
    print("resultats", page.locator(".resultat").count())
    page.click("[data-effacer]")
    pause()

    page.click(".tab[data-page=jeux]")
    page.click(".card [data-detail='nuit_cendree']")
    page.click("[data-onglet=documents]")
    pause()
    for cible in ("assets/LICENCES.md", "tests_manuels.md", "README.md"):
        b = page.locator(f".arbre button >> text=/^{re.escape(cible)}$/")
        if b.count():
            b.first.evaluate("e => { e.closest('details').open = true }")
            b.first.click()
            pause()
            d = page.locator(".page-doc")
            print(cible, "tableaux", d.locator("table").count(), "cases", d.locator("input.case").count(), "titres", d.locator("h2,h3,h4").count(),
                  "liens", d.locator("a[data-doc]").count(), "images", d.locator("img").evaluate_all("i => i.map(e => e.naturalWidth)"))
            etat("doc_" + cible.replace("/", "_"))

    page.click(".tab[data-page=design]")
    pause()
    print("design groupes", page.locator(".arbre summary").all_inner_texts())
    page.locator(".arbre details").evaluate_all("d => d.forEach(e => e.open = true)")
    etat("design")
    lignes = page.locator(".arbre li").all_inner_texts()
    print(lignes[:40])
    maquette = page.locator(".arbre [data-genre=maquette]")
    print("maquettes", maquette.count())
    maquette.first.click()
    etat("maquette")
    print("sandbox", page.locator("iframe").get_attribute("sandbox"))
    cadre = page.locator("iframe").element_handle().content_frame()
    print("rendu", cadre.evaluate("() => [location.pathname.slice(0, 40), origin, document.body.innerText.length, document.styleSheets.length, [...document.images].map(i => i.naturalWidth).slice(0, 8)]"))
    page.on("request", lambda r: print("   requete", r.method, r.url.replace(B, ""), r.headers.get("origin")) if "/api/" in r.url and "maquette" not in r.url else None)
    page.on("response", lambda r: print("   reponse", r.status, r.url.replace(B, "")) if "/api/" in r.url and "maquette" not in r.url else None)
    essais = {
        "fetch": "() => fetch('/api/chat').then(r => 'LU ' + r.status, e => 'refuse ' + e.message)",
        "post": "() => fetch('http://127.0.0.1:4199/api/chat/nouvelle', {method: 'POST', mode: 'no-cors'}).then(r => 'PARTI', e => 'refuse ' + e.message)",
        "beacon": "() => { try { return navigator.sendBeacon('http://127.0.0.1:4199/api/chat/nouvelle', 'x') } catch (e) { return 'refuse' } }",
        "parent": "() => { try { return 'LU ' + parent.document.title } catch (e) { return 'refuse' } }",
        "formulaire": "() => { const f = document.createElement('form'); f.method = 'post'; f.action = 'http://127.0.0.1:4199/api/chat/nouvelle'; document.body.append(f); f.submit(); return 'tente' }",
        "fenetre": "() => String(window.open('http://127.0.0.1:4199/api/chat'))",
        "sommet": "() => { try { top.location = '/'; return 'PARTI' } catch (e) { return 'refuse' } }",
    }
    for nom, script in essais.items():
        print(nom, cadre.evaluate(script))
        page.wait_for_timeout(700)
    print("-- apres auto-navigation du cadre vers l'application")
    cadre.evaluate("() => { location.href = 'http://127.0.0.1:4199/' }")
    page.wait_for_timeout(3000)
    cadre = page.locator("iframe").element_handle().content_frame()
    print("cadre", cadre.url.replace(B, ""), cadre.evaluate("origin"), "cartes dans le cadre", cadre.locator(".card").count())
    print("post depuis le cadre", cadre.evaluate("() => fetch('/api/chat/nouvelle', {method: 'POST'}).then(r => 'statut ' + r.status, e => 'refuse ' + e.message)"))
    print("post no-cors", cadre.evaluate("() => fetch('/api/chat/nouvelle', {method: 'POST', mode: 'no-cors'}).then(r => r.type + ' ' + r.status, e => 'refuse ' + e.message)"))
    page.wait_for_timeout(800)
    page.set_viewport_size({"width": 1280, "height": 900})
    page.click(".tab[data-page=jeux]")
    page.click(".card [data-detail='nuit_cendree']")
    page.click("[data-onglet=documents]")
    etat("1280")
    print("onglets", page.locator(".tab").evaluate_all("t => [...new Set(t.map(e => Math.round(e.getBoundingClientRect().top)))]"))
    nav.close()
