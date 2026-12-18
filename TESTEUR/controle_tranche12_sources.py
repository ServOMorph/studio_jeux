import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, "outils/studio")
from serveur import creer_app

URLS = ["/api/orchestrateur", "/api/orchestrateur/attente", "/api/orchestrateur/tranches/1", "/api/orchestrateur/agents/codeur",
        "/api/orchestrateur/agents/orchestrateur", "/api/orchestrateur/documents/roadmap", "/api/orchestrateur/documents/tests-manuels",
        "/api/orchestrateur/documents/journal", "/api/orchestrateur/documents/brief-1", "/api/orchestrateur/documents/bilan-1"]


def essai(nom, fichiers):
    r = Path(tempfile.mkdtemp(prefix="orc_"))
    for chemin, contenu in fichiers.items():
        (r / chemin).parent.mkdir(parents=True, exist_ok=True)
        (r / chemin).write_bytes(contenu if isinstance(contenu, bytes) else contenu.encode())
    app = creer_app(racine=r, donnees=r / "donnees", port=4199)
    client = app.test_client()
    codes = [client.get(u, base_url="http://127.0.0.1:4199").status_code for u in URLS]
    print(nom, codes)


brief = {"CODEUR/brief_tranche1.md": "# t\nx\n"}
essai("tout absent", {})
essai("brief seul", brief)
essai("vides", {**brief, "roadmap_dynamique.md": "", "tests_manuels.md": "", "_contexte/journal_session.md": "", "TESTEUR/bilan_tranche1.md": "", "CODEUR/brief_tranche1.md": ""})
binaire = bytes(range(256)) * 20
essai("binaires", {k: binaire for k in ["CODEUR/brief_tranche1.md", "TESTEUR/bilan_tranche1.md", "roadmap_dynamique.md", "tests_manuels.md",
                                        "_contexte/journal_session.md", "donnees/orchestrateur.json", "donnees/activite.json"]})
for nom, orc, act in [("json tronqué", "{", "{"), ("listes", "[1]", "[1]"), ("types faux", '{"tache":"x","tranches":"y"}', '{"codeur":"x"}'),
                      ("statut liste", '{"tranches":{"1":["a"]}}', "{}"), ("statut objet", '{"tranches":{"1":{}}}', "{}"),
                      ("tâche objet", '{"tache":{"texte":{"a":1},"depuis":5}}', '{"codeur":{"tache":5,"etat":[1]}}')]:
    essai(nom, {**brief, "donnees/orchestrateur.json": orc, "donnees/activite.json": act})

app = creer_app(donnees=Path(tempfile.mkdtemp(prefix="orc_")), port=4199)
client = app.test_client()
print("traversées")
for u in ["documents/..%2F..%2F.claude%2FCLAUDE.md", "documents/..%5C..%5Cregles_validation.md", "documents/%2e%2e", "documents/brief-1/../../x",
          "documents/brief-../1", "documents/brief-1%00", "documents/bilan-1%20", "documents/D:%5CServOMorph", "documents/roadmap.md",
          "documents/brief-99999", "documents/brief--1", "documents/bilan-%D9%A1", "agents/..%2Fcodeur", "agents/CODEUR", "agents/codeur%7C.*",
          "tranches/-1", "tranches/../../x", "tranches/999", "documents/roadmap?chemin=../../README.md", "../../regles_validation.md"]:
    r = client.get("/api/orchestrateur/" + u, base_url="http://127.0.0.1:4199")
    print(r.status_code, u, (r.get_json(silent=True) or {}).get("titre", ""))
base = "http://127.0.0.1:4199"
print("hôte étranger", client.get("/api/orchestrateur", base_url="http://exemple.test").status_code,
      "| origine étrangère", client.get("/api/orchestrateur", base_url=base, headers={"Origin": "http://exemple.test"}).status_code,
      "| POST", client.post("/api/orchestrateur", base_url=base).status_code)
