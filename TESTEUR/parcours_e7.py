import ctypes, json, subprocess, sys, time, urllib.request
from ctypes import wintypes
from pathlib import Path
from PIL import ImageGrab
from playwright.sync_api import sync_playwright

u = ctypes.windll.user32
u.SetProcessDPIAware()


def processus():
    q = "Get-CimInstance Win32_Process | % { [pscustomobject]@{i=$_.ProcessId;p=$_.ParentProcessId;n=$_.Name;c=$_.CommandLine;t=([DateTimeOffset]$_.CreationDate).ToUnixTimeMilliseconds()/1000} } | ConvertTo-Json -Compress"
    r = subprocess.run(["powershell", "-NoProfile", "-Command", "[Console]::OutputEncoding=[Text.Encoding]::UTF8; " + q], capture_output=True, text=True, encoding="utf-8")
    return {x["i"]: x for x in json.loads(r.stdout) if x["t"] is not None}


def fenetres(pids):
    trouvees = []
    def voir(h, _):
        pid = wintypes.DWORD()
        u.GetWindowThreadProcessId(h, ctypes.byref(pid))
        if pid.value in pids and u.IsWindowVisible(h):
            r = wintypes.RECT()
            u.GetWindowRect(h, ctypes.byref(r))
            if r.right - r.left > 200:
                t = ctypes.create_unicode_buffer(200)
                u.GetWindowTextW(h, t, 200)
                trouvees.append((pid.value, t.value, r.left, r.top, r.right, r.bottom))
        return True
    u.EnumWindows(ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)(voir), 0)
    return trouvees


for _ in range(60):
    try:
        urllib.request.urlopen("http://127.0.0.1:4199/api/version", timeout=2); break
    except OSError:
        time.sleep(0.5)
serveur = int(Path("TESTEUR/captures/e7_serveur.pid").read_text())
with sync_playwright() as pw:
    nav = pw.chromium.launch(channel="msedge")
    page = nav.new_page(viewport={"width": 1280, "height": 720})
    page.goto("http://127.0.0.1:4199")
    page.wait_for_selector(".card")
    for jeu in sys.argv[1:]:
        print("==", jeu, flush=True)
        lances = {}
        page.click(".side [data-page=jeux]")
        boutons = page.locator(".card", has_text={"nuit_cendree": "Nuit Cendrée", "nino_2d": "Jeu pour Nino (2D)", "coredive_3d": "CoreDive", "ponganoid_v6": "Ponganoid"}[jeu]).get_by_role("button", name="Lancer")
        if not boutons.count():
            print("  bouton Lancer introuvable", page.locator(".card").all_inner_texts()[:4]); continue
        boutons.first.click()
        debut = time.time()
        pos = []
        while time.time() - debut < 30:
            time.sleep(1)
            tous = processus()
            ajout = True
            while ajout:
                ajout = False
                for i, p in tous.items():
                    if i not in lances and (p["p"] == serveur or p["p"] in lances or "3920,50" in (p["c"] or "")) and p["t"] >= debut - 2 and p["n"].lower() != "powershell.exe":
                        lances[i] = p
                        ajout = True
            f = fenetres(set(lances))
            if f:
                pos.append((round(time.time() - debut), [(x[1], x[2], x[3], x[4] - x[2], x[5] - x[3]) for x in f]))
                if time.time() - debut - pos[0][0] > 10:
                    break
        print("  fenêtre :", pos[0] if pos else "aucune", "| à la fin :", pos[-1] if pos else "")
        tous = processus()
        vivants = [i for i, p in lances.items() if i in tous and tous[i]["t"] == p["t"]]
        for i in vivants:
            print("  processus", i, lances[i]["n"], (lances[i]["c"] or "")[-120:])
        for x in fenetres(set(lances))[:1]:
            ImageGrab.grab(bbox=(x[2], x[3], x[4], x[5]), all_screens=True).resize((640, int(640 * (x[5] - x[3]) / (x[4] - x[2])))).save(f"TESTEUR/captures/e7_{jeu}.png")
        taches = json.load(urllib.request.urlopen("http://127.0.0.1:4199/api/taches", timeout=30))
        for t in taches:
            if t["projet"] == jeu:
                print("  tâche", t["etat"], t.get("code"), "| sortie :", t.get("sortie", "")[-900:])
        for i in vivants:
            if lances[i]["n"].lower() != "conhost.exe":
                subprocess.run(["taskkill", "/F", "/PID", str(i)], capture_output=True)
        time.sleep(2)
        tous = processus()
        print("  restants :", [i for i in vivants if i in tous and tous[i]["t"] == lances[i]["t"]])
    nav.close()
