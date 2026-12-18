import json
import urllib.request

from playwright.sync_api import sync_playwright

B = "http://127.0.0.1:4199"


def lire(u):
    return json.load(urllib.request.urlopen(B + u, timeout=300))


trouve = {}
for p in ["nuit_cendree", "nino_2d", "ia_life", "jeux_2d_auto", "ponganoid_v6", "loomkeeper_v3", "pixelart", "design"]:
    for g in lire(f"/api/documents/{p}")["groupes"]:
        for d in g["documents"]:
            if d["genre"] != "texte":
                continue
            x = lire(f"/api/documents/{p}/{d['id']}")
            for c in x["cibles"].values():
                trouve.setdefault("image" if c["image"] else "lien", (p, d["chemin"]))
    if len(trouve) == 2:
        break
print(trouve)
with sync_playwright() as pw:
    nav = pw.chromium.launch(channel="msedge")
    page = nav.new_page(viewport={"width": 1920, "height": 1001})
    page.goto(B)
    page.wait_for_selector(".card")
    for largeur in (1920, 1600, 1501, 1500, 1040):
        page.set_viewport_size({"width": largeur, "height": 1001})
        print("largeur", largeur, "lignes d'onglets", len(page.locator(".tab").evaluate_all("t => [...new Set(t.map(e => Math.round(e.getBoundingClientRect().top)))]")))
    page.set_viewport_size({"width": 1920, "height": 1001})
    for genre, (projet, chemin) in trouve.items():
        page.click(".tab[data-page=jeux]")
        if projet == "design":
            page.click(".tab[data-page=design]")
        else:
            page.click(f".card [data-detail='{projet}']")
            page.click("[data-onglet=documents]")
        page.wait_for_timeout(2000)
        b = page.locator(".arbre button").get_by_text(chemin, exact=True)
        b.evaluate("e => { e.closest('details').open = true }")
        b.click()
        page.wait_for_timeout(1500)
        if genre == "lien":
            a = page.locator(".page-doc a[data-doc]").first
            texte = a.inner_text()
            a.click()
            page.wait_for_timeout(1500)
            print("lien", chemin, ":", texte, "-> ouvert", page.locator(".page-doc > p").first.inner_text())
        else:
            print("images dans", chemin, page.locator(".page-doc img").evaluate_all("i => i.map(e => e.naturalWidth)"))
    nav.close()
