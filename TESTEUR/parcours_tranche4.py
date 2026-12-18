import json

from playwright.sync_api import sync_playwright

C = "TESTEUR/captures/t4_"
MESURES = """() => ({sw: document.documentElement.scrollWidth,
    coupes: [...document.querySelectorAll('.card,.paper,.box,pre,button,h1,h2,h3,#chat,#chat-micro,#voix-info,label')].filter(e => {
        const r = e.getBoundingClientRect(); return r.width && (r.right > innerWidth + 1 || e.scrollWidth > e.clientWidth + 2) && getComputedStyle(e).display !== 'inline';
    }).map(e => e.tagName + '.' + e.className + ' ' + e.textContent.slice(0, 30)).slice(0, 8),
    chat: (r => [Math.round(r.top), Math.round(r.bottom), innerHeight])(document.getElementById('chat').getBoundingClientRect())})"""
SILENCE = """async () => {
    const n = 8000, v = new DataView(new ArrayBuffer(44 + n * 2));
    const t = (p, s) => [...s].forEach((c, i) => v.setUint8(p + i, c.charCodeAt(0)));
    t(0, 'RIFF'); v.setUint32(4, 36 + n * 2, true); t(8, 'WAVEfmt '); v.setUint32(16, 16, true); v.setUint16(20, 1, true);
    v.setUint16(22, 1, true); v.setUint32(24, 16000, true); v.setUint32(28, 32000, true); v.setUint16(32, 2, true);
    v.setUint16(34, 16, true); t(36, 'data'); v.setUint32(40, n * 2, true);
    const r = await fetch('/api/voix/transcrire', {method: 'POST', headers: {'Content-Type': 'audio/wav'}, body: v.buffer});
    return [r.status, await r.json()];
}"""

with sync_playwright() as p:
    navigateur = p.chromium.launch()
    page = navigateur.new_page(viewport={"width": 1920, "height": 1001})
    appels = []
    page.on("request", lambda r: appels.append(r.url.split("4100")[1]) if "/api/voix" in r.url else None)
    page.on("console", lambda m: print("console", m.type, m.text) if m.type in ("error", "warning") else None)
    page.on("pageerror", lambda e: print("pageerror", e))
    page.on("response", lambda r: print("reponse", r.status, r.url) if r.status >= 400 else None)
    page.goto("http://127.0.0.1:4100/", wait_until="networkidle")

    def image(nom, entiere=False):
        page.wait_for_timeout(700)
        page.screenshot(path=C + nom + ".png", full_page=entiere)
        print("mesures", nom, page.evaluate(MESURES))

    image("liste")
    print("cartes", page.locator(".card").count())
    page.click(".tab[data-page=studio]")
    page.wait_for_selector(".paper .notice")
    texte = page.inner_text(".paper")
    print("statut", page.inner_text(".paper .notice"))
    print(texte[:900].replace("\n\n", "\n"))
    print("jeux listes", page.locator(".paper h3").count(), "a creer", page.locator(".paper em").count())
    image("studio")
    image("studio_entiere", True)
    page.click(".tab[data-page=jeux]")
    page.click(".card [data-detail='nuit_cendree']")
    print("modes fiche", page.locator(".paper .box").first.inner_text().replace("\n", " | "))
    image("fiche")
    page.click("[data-onglet=retours]")
    page.wait_for_timeout(800)
    print("retours", page.locator(".retour").count(), page.locator(".paper .notice").first.inner_text())
    page.click(".tab[data-page=tests]")
    print("tests titres", page.locator(".paper h2").count())
    page.click(".tab[data-page=equipe]")
    page.wait_for_selector(".paper .box")
    print("equipe", page.locator(".paper .box").count())

    print("etat voix", page.evaluate("fetch('/api/voix/etat').then(r => r.json())"))
    appels.clear()
    page.click("#chat-micro")
    page.wait_for_timeout(1500)
    print("ecran apres micro :", page.inner_text("#voix-info"), "| bouton", page.inner_text("#chat-micro"), "| appels", appels)
    image("micro_refuse")
    print("appel unique au portail", json.dumps(page.evaluate(SILENCE), ensure_ascii=False))
    print("etat voix apres", page.evaluate("fetch('/api/voix/etat').then(r => r.json())"))
    page.fill("#chat-input", "Essai du testeur : réponds seulement « reçu ».")
    page.click("#chat-envoyer")
    page.wait_for_timeout(1500)
    page.wait_for_function("!document.querySelector('#messages').innerText.includes('réponse en cours')", timeout=320000)
    page.wait_for_timeout(800)
    print("chat ecrit", repr(page.inner_text("#messages")), "lire coche", page.is_checked("#chat-lire"))
    image("chat_apres_micro")
    navigateur.close()
