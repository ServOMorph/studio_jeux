import subprocess
import time

from playwright.sync_api import sync_playwright

B = "http://127.0.0.1:4199"
C = "TESTEUR/captures/t10_"


def processus(image):
    s = subprocess.run(["tasklist", "/FI", f"IMAGENAME eq {image}", "/FO", "CSV", "/NH"], capture_output=True, text=True).stdout
    return {int(l.split('","')[1]) for l in s.splitlines() if l.startswith('"' + image[:6])}


with sync_playwright() as pw:
    nav = pw.chromium.launch(channel="msedge")
    page = nav.new_page(viewport={"width": 1280, "height": 720})
    page.goto(B)
    page.wait_for_selector(".card")
    avant = processus("godot.exe")
    page.click(".side button[data-page=assets]")
    page.wait_for_selector("[data-asset=voir]", timeout=120000)
    page.locator("[data-asset=voir]").first.click()
    page.wait_for_selector("text=Visionneuse ouverte", timeout=30000)
    time.sleep(3)
    for pid in processus("godot.exe") - avant:
        print(subprocess.run(["python", "TESTEUR/fenetres.py", str(pid), C + "visionneuse.png", "fermer"], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout)
    page.click(".side button[data-page=jeux]")
    carte = page.locator(".card").filter(has_text="Nuit Cendr")
    jeux = processus("NuitCendree.exe")
    carte.locator("[data-action=lancer]").click()
    page.wait_for_timeout(8000)
    nouveaux = processus("NuitCendree.exe") - jeux
    print("jeu lance", len(nouveaux), carte.locator(".result").all_inner_texts())
    for pid in nouveaux:
        subprocess.run(["python", "TESTEUR/fenetres.py", str(pid), C + "jeu.png", "fermer"], capture_output=True)
    page.wait_for_timeout(5000)
    print("apres fermeture", carte.locator(".result strong").all_inner_texts(), "reste", len(processus("NuitCendree.exe") - jeux))
    debut = time.time()
    carte.locator("[data-action=tester]").click()
    page.wait_for_function("[...document.querySelectorAll('.card .result strong')].some(e => /Tests : (terminé|échec|erreur)/.test(e.textContent))", timeout=400000)
    print("tests", round(time.time() - debut), "s", carte.locator(".result strong").all_inner_texts())
    page.wait_for_timeout(800)
    page.screenshot(path=C + "apres_tests.png")
    print("page+", page.evaluate("[document.documentElement.scrollHeight - innerHeight, [...document.querySelectorAll('.card')].filter(c => c.scrollHeight > c.clientHeight + 2).length]"))
    nav.close()
