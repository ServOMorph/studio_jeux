import subprocess
import sys
import time

sys.path.insert(0, "TESTEUR")
from parcours_t11_outils import appel, descendants


def demander(texte):
    debut = time.time()
    appel("/api/chat", {"message": texte, "ecran": {"id": "tests", "titre": "Tests"}})
    tailles = []
    while time.time() - debut < 150:
        m = [m for m in appel("/api/chat") if m["role"] == "assistant"][-1]
        if not tailles or len(m["texte"]) != tailles[-1][1]:
            tailles.append((round(time.time() - debut, 1), len(m["texte"])))
        if m["etat"] != "en_cours":
            break
        time.sleep(0.25)
    print("Q:", texte, "\n  etat", m["etat"], "| (s, caracteres)", tailles[:8], "nb", len(tailles), "\n  R:", m["texte"][:300])
    s, d = descendants()
    print("  processus:", [(n, p) for p, _, n in d])
    return s, d


demander("Sur quel écran suis-je ? Puis explique en six phrases à quoi il sert. Retiens le mot : ardoise.")
s, d = demander("Quel mot t'ai-je demandé de retenir ? Réponds en un mot.")
for pid, parent, _ in d:
    if parent == s:
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(pid)], capture_output=True)
print("processus tués, restants:", descendants()[1])
s, d = demander("Rappelle ce mot, en un mot.")
print("mesures", appel("/api/chat/mesures"))
print("serveur", s, "pids", ",".join(str(p) for p, _, _ in d))
