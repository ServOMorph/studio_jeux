import json
import logging
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, "outils/studio")
from serveur import creer_app

logging.disable(logging.CRITICAL)
d = Path(tempfile.mkdtemp(prefix="pad_"))
c = creer_app(donnees=d, port=4199).test_client()
B = "http://127.0.0.1:4199"
table = {"face_bas": {"type": "b", "index": 0}}


def post(corps=None, brut=None, type_="application/json", **entetes):
    r = c.post("/api/manette", base_url=B, data=brut if brut is not None else json.dumps(corps), content_type=type_, headers=entetes)
    return r.status_code


print("valide", post({"id": "a", "controles": table}))
print("hôte étranger", c.get("/api/manette", base_url="http://exemple.test").status_code,
      "| origine", post({"id": "a", "controles": table}, Origin="http://exemple.test"), "| text/plain", post(brut=json.dumps({"id": "a", "controles": table}), type_="text/plain"))
cas = {"pas un objet": [1], "sans id": {"controles": table}, "id vide": {"id": " ", "controles": table}, "id 201": {"id": "x" * 201, "controles": table},
       "table vide": {"id": "a", "controles": {}}, "rôle inconnu": {"id": "a", "controles": {"x": table["face_bas"]}},
       "index 64": {"id": "a", "controles": {"face_bas": {"type": "b", "index": 64}}}, "index booléen": {"id": "a", "controles": {"face_bas": {"type": "b", "index": True}}},
       "type liste": {"id": "a", "controles": {"face_bas": {"type": ["b"], "index": 1}}}, "sens 2": {"id": "a", "controles": {"face_bas": {"type": "a", "index": 1, "sens": 2, "repos": 0}}}}
for nom, corps in cas.items():
    print(nom, post(corps), end=" ; ")
print("\ntronqué", post(brut="{"), "| 70 Ko", post(brut="x" * 70000), "| imbriqué", post(brut="[" * 30000), "| substitut isolé", post(brut='{"id":"\\ud800","controles":{"face_bas":{"type":"b","index":0}}}'))
for i in range(25):
    s = post({"id": f"p{i}", "controles": table})
print("au-delà de 20 profils", s, len(c.get("/api/manette", base_url=B).get_json()["profils"]))
for nom, contenu in {"tronqué": b"{", "liste": b"[1]", "binaire": bytes(range(256)), "table texte": b'{"a":"x","b":{"face_bas":5,"zz":{}},"c":{"face_bas":{"type":"h","index":1,"valeur":"x"}}}',
                     "NaN": b'{"a":{"face_bas":{"type":"h","index":1,"valeur":NaN}}}', "imbriqué": b"[" * 100000}.items():
    (d / "manette.json").write_bytes(contenu)
    r = c.get("/api/manette", base_url=B)
    print("fichier", nom, r.status_code, r.get_json(silent=True))
