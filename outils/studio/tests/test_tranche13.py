import json
import shutil
import subprocess
from pathlib import Path

import pytest

from serveur import creer_app

LOGIQUE = Path(__file__).resolve().parents[1] / "web" / "manette_logique.js"

FAUSSE = """
const M = require(process.argv[1]);
const manette = (id, mapping, boutons = [], axes = [0, 0, 0, 0]) => ({ id, mapping,
  buttons: Array.from({ length: 17 }, (_, i) => ({ pressed: boutons.includes(i), value: boutons.includes(i) ? 1 : 0 })), axes });
const sortie = {};
"""


def jouer(script):
    if not shutil.which("node"):
        pytest.skip("node absent")
    r = subprocess.run(["node", "-e", FAUSSE + script + "\nconsole.log(JSON.stringify(sortie));", str(LOGIQUE)],
                       capture_output=True, text=True, encoding="utf-8", timeout=30)
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout)


def test_tables_et_noms():
    s = jouer("""
    const std = manette('Xbox 360 Controller (XInput)', 'standard', [0, 9], [0.1, -0.9, 0, 0.5]);
    const nsw = manette('PowerA NSW (Vendor: d620 Product: 19a7)', '', [2], [0, 0, 0, 0, 0, 0, 0, 0, 0, -1]);
    const e = M.lire(std, M.controles(std, {}).table);
    sortie.std = [[...e.roles], e.gx, e.gy, e.dy, M.direction(e), M.noms(std.id).face_bas];
    const n = M.lire(nsw, M.controles(nsw, {}).table);
    sortie.nsw = [M.controles(nsw, {}).origine, [...n.roles], M.noms(nsw.id).face_bas, M.disposition(nsw.id)];
    sortie.autres = [M.controles(manette('truc', ''), {}).origine, M.controles(manette('truc', ''), { truc: {} }).origine,
      M.noms('DualSense Wireless Controller').face_bas, M.zoneMorte(0.19), M.zoneMorte(-0.3)];
    """)
    assert s["std"] == [["face_bas", "start"], 0, -0.9, 0.5, "haut", "A"]
    assert s["nsw"] == ["nsw", ["face_bas", "croix_haut"], "A", "Nintendo"]
    assert s["autres"] == ["inconnue", "profil", "Croix", 0, -0.3]


def test_profil_complete_par_defaut():
    s = jouer("""
    const p = { x: { face_bas: { type: 'b', index: 1 } } };
    const t = M.controles(manette('x', 'standard'), p).table;
    sortie.t = [t.face_bas.index, t.face_droite === undefined, t.start.index];
    sortie.inconnue = Object.keys(M.controles(manette('x', ''), p).table);
    """)
    assert s == {"t": [1, True, 9], "inconnue": ["face_bas"]}


def test_repetition():
    s = jouer("""
    let m = { sens: '', prochain: 0 };
    sortie.pas = [0, 100, 399, 400, 500, 550].map(t => { const r = M.repetition(m, 'bas', t); m = r.memoire; return r.agir; });
    sortie.change = M.repetition(m, 'haut', 560).agir;
    sortie.relache = M.repetition(m, '', 570).agir;
    """)
    assert s == {"pas": [True, False, False, True, False, True], "change": True, "relache": False}


def test_navigation_spatiale():
    s = jouer("""
    const r = (x, y) => ({ left: x, top: y, right: x + 100, bottom: y + 40 });
    const liste = [r(0, 100), r(120, 0), r(120, 60), r(400, 0)];
    sortie.v = ['droite', 'bas', 'haut', 'gauche'].map(d => M.plusProche(r(0, 0), liste, d));
    sortie.retour = M.plusProche(r(400, 0), [r(120, 0), r(0, 100)], 'gauche');
    """)
    assert s == {"v": [1, 0, -1, -1], "retour": 0}


def test_apprentissage():
    s = jouer("""
    const repos = [0, 0, -1, 1.29];
    let a = M.demarrerApprentissage();
    a = M.apprendre(a, manette('x', '', [7], repos));
    sortie.attendRelache = a.repos === null;
    a = M.apprendre(a, manette('x', '', [], repos));
    const geste = (boutons, axes = repos) => {
      a = M.apprendre(a, manette('x', '', boutons, axes));
      a = M.apprendre(a, manette('x', '', [], repos));
    };
    geste([3]);
    geste([3]);
    sortie.apresDoublon = a.etape;
    a = M.passer(a); a = M.apprendre(a, manette('x', '', [], repos));
    geste([], [0, 0, 1, 1.29]);
    geste([], [0, 0, -1, -1]);
    geste([], [-0.9, 0, -1, 1.29]);
    sortie.controles = a.controles;
    while (!M.termine(a)) a = M.passer(a);
    sortie.fin = a.etape === M.EMPLACEMENTS.length;
    """)
    assert s["attendRelache"] and s["apresDoublon"] == 1 and s["fin"]
    assert s["controles"] == {
        "face_bas": {"type": "b", "index": 3},
        "face_gauche": {"type": "a", "index": 2, "sens": 1, "repos": -1},
        "face_haut": {"type": "h", "index": 3, "valeur": -1},
        "epaule_g": {"type": "a", "index": 0, "sens": -1, "repos": 0}}


@pytest.fixture
def client(tmp_path):
    registre = tmp_path / "projets.json"
    registre.write_text('{"projets": []}', encoding="utf-8")
    c = creer_app(registre=registre, donnees=tmp_path / "donnees", commande_chat=["commande_absente"],
                  racine=tmp_path).test_client()
    c.environ_base["HTTP_HOST"] = "127.0.0.1:4100"
    return c


def test_profils(client, tmp_path):
    assert client.get("/api/manette").get_json() == {"profils": {}}
    table = {"face_bas": {"type": "b", "index": 3}, "croix_haut": {"type": "h", "index": 9, "valeur": -1}}
    assert client.post("/api/manette", json={"id": "Pad 1", "controles": table}).status_code == 200
    assert client.get("/api/manette").get_json()["profils"] == {"Pad 1": table}
    for corps in ({"id": "", "controles": table}, {"id": "a", "controles": {"inconnu": table["face_bas"]}},
                  {"id": "a", "controles": {"start": {"type": "b", "index": -1}}}, {"id": "a", "controles": []},
                  {"id": "x" * 300, "controles": table}, [1]):
        assert client.post("/api/manette", json=corps).status_code == 400
    externe = {"Origin": "http://exemple.invalid"}
    assert client.post("/api/manette", json={"id": "a", "controles": table}, headers=externe).status_code == 403
    assert client.post("/api/manette", json={"id": "Pad 1", "controles": None}).status_code == 200
    assert client.get("/api/manette").get_json() == {"profils": {}}
    (tmp_path / "donnees" / "manette.json").write_text("{abime", encoding="utf-8")
    assert client.get("/api/manette").get_json() == {"profils": {}}
