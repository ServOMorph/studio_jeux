import json
import subprocess
import sys
import time
import urllib.request

from playwright.sync_api import sync_playwright

B = "http://127.0.0.1:4199"
C = "TESTEUR/captures/t12_"


def appel(u, corps=None):
    r = urllib.request.Request(B + u, data=None if corps is None else json.dumps(corps).encode(),
                               headers={} if corps is None else {"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(r, timeout=30))


def descendants():
    s = subprocess.run(["powershell", "-NoProfile", "-Command",
                        "$s=(Get-NetTCPConnection -LocalPort 4199 -State Listen).OwningProcess; $a=Get-CimInstance Win32_Process; $f=@($s); $r=@(); "
                        "while($f){$e=$a|?{$f -contains $_.ParentProcessId -and $_.Name -ne 'conhost.exe'}; $r+=$e; $f=@($e|%{$_.ProcessId})}; "
                        "'serveur ' + $s; $r|%{'{0} {1} {2}' -f $_.ProcessId,$_.ParentProcessId,$_.Name}"], capture_output=True, text=True).stdout.split("\n")
    serveur = int(s[0].split()[1])
    return serveur, [(int(l.split()[0]), int(l.split()[1]), l.split()[2]) for l in s[1:] if l.strip()]


def conversations():
    s, d = descendants()
    return [p for p, parent, nom in d if parent == s]


def fini(page, attente=60):
    page.wait_for_function("!document.querySelector('#chat-envoyer').disabled", timeout=attente * 1000)
    page.wait_for_timeout(700)


with sync_playwright() as pw:
    nav = pw.chromium.launch(channel="msedge")
    page = nav.new_page(viewport={"width": 1280, "height": 720})
    erreurs = []
    page.on("pageerror", lambda e: erreurs.append(str(e)))
    page.on("console", lambda m: erreurs.append(m.text[:150]) if m.type == "error" else None)
    page.goto(B)
    page.wait_for_selector(".card")
    champ = page.locator("#chat-input")
    dernier = lambda: page.locator("#messages .message").last.inner_text().replace("\n", " ")

    def aller(p):
        page.click(f".side button[data-page={p}]")
        page.wait_for_timeout(500)

    def envoyer(texte):
        champ.fill(texte)
        champ.press("Enter")
        page.wait_for_timeout(300)

    print("session: desactive", page.locator("#chat-session").is_disabled(), "| info", page.locator("#session-info").is_visible(), appel("/api/chat/etat"))
    envoyer("un")
    vus = []
    for _ in range(14):
        page.wait_for_timeout(500)
        t = dernier()
        if not vus or vus[-1] != t:
            vus.append(t)
    print("affichages successifs", len(vus), vus[:3], "->", vus[-1])
    fini(page)
    for p in ("tests", "equipe", "studio"):
        aller(p)
        envoyer(p)
        page.wait_for_timeout(1500)
        print(p, "processus directs", len(conversations()))
        fini(page)
    print("apres 4 ecrans", len(conversations()), "processus directs")
    # quatre reponses simultanees
    for p in ("jeux", "tests", "equipe", "studio"):
        aller(p)
        envoyer("simultane " + p)
    maxi = 0
    for _ in range(8):
        maxi = max(maxi, len(conversations()))
        time.sleep(0.5)
    for _ in range(60):
        etats = [m.get("etat") for m in appel("/api/chat") if m["role"] == "assistant"]
        if "en_cours" not in etats:
            break
        maxi = max(maxi, len(conversations()))
        time.sleep(1)
    print("4 simultanes: maximum vu", maxi, "| etats", sorted(set(etats)), "nombre", len(etats))
    # mort et relance
    aller("studio")
    avant = dernier()
    cibles = conversations()
    for pid in cibles:
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(pid)], capture_output=True)
    print("tues", len(cibles), "restants", len(conversations()))
    envoyer("apres mort")
    fini(page)
    print("avant :", avant[:90], "\napres :", dernier()[:90], "| processus", len(conversations()))
    envoyer("mort en cours")
    page.wait_for_timeout(2500)
    for pid in conversations():
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(pid)], capture_output=True)
    fini(page)
    print("mort pendant la reponse :", dernier()[:110])
    # session
    appel("/api/chat/attente")
    page.wait_for_timeout(5000)
    print("session ecoute: desactive", page.locator("#chat-session").is_disabled(), "info visible", page.locator("#session-info").is_visible())
    champ.fill("pour la session")
    page.click("#chat-session")
    page.wait_for_timeout(1500)
    attente = appel("/api/chat/attente")
    print("en attente", [(m["texte"], m["ecran"]["id"]) for m in attente], "| affiche", dernier()[:70])
    appel(f"/api/chat/{attente[0]['id']}/reponse", {"texte": "reponse de la session simulee"})
    page.wait_for_timeout(5000)
    print("affiche", dernier()[:80])
    print("mesures", len(appel("/api/chat/mesures")), appel("/api/chat/mesures")[-1])
    for l, h in ((1280, 720), (1366, 768), (1100, 560)):
        page.set_viewport_size({"width": l, "height": h})
        page.wait_for_timeout(1000)
        print(f"{l}x{h}", page.evaluate("""() => { const c = document.querySelector('#chat').getBoundingClientRect(), m = document.querySelector('#messages'), p = document.querySelector('#chat');
          const b = [...document.querySelectorAll('#chat button, #chat textarea, #chat-lire')].filter(e => e.checkVisibility()).filter(e => e.getBoundingClientRect().bottom > c.bottom + 1).map(e => e.id);
          const k = parseFloat(document.querySelector('.app').style.zoom) || 1;
          return {messages_px: Math.round(m.getBoundingClientRect().height), panneau_defile: p.scrollHeight - p.clientHeight, hors_panneau: b, page: document.documentElement.scrollHeight - innerHeight} }"""))
        page.screenshot(path=f"{C}chat_{l}.png")
    print("ERREURS", erreurs)
    nav.close()
serveur, d = descendants()
json.dump({"serveur": serveur, "enfants": [p for p, _, _ in d]}, open(C + "pids.json", "w"))
print("avant arret: serveur", serveur, "descendants", [(n, p) for p, _, n in d])
