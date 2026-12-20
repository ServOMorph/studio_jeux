import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import preparation


def _moniteurs(*x):
    return [{"x": v, "y": 0, "largeur": 1920, "hauteur": 1080, "principal": v == 0} for v in x]


def test_ecran_jeux_prefere_ecran_3(monkeypatch):
    import ecrans
    monkeypatch.setattr(ecrans, "moniteurs", lambda: _moniteurs(0, 1920))
    assert preparation.ecran_jeux()["x"] == 1920


def test_ecran_jeux_repli_sur_ecran_principal(monkeypatch):
    import ecrans
    monkeypatch.setattr(ecrans, "moniteurs", lambda: _moniteurs(0))
    assert preparation.ecran_jeux()["x"] == 0


def test_placer_le_jeu_vise_ecran_3(monkeypatch):
    import ecrans
    monkeypatch.setattr(ecrans, "moniteurs", lambda: _moniteurs(0, 1920))
    vus = []
    monkeypatch.setattr(preparation, "fenetres_de", lambda pids: [(42, 1000)])
    monkeypatch.setattr(preparation, "plein_ecran_fenetre", lambda f, e: vus.append((f, e["x"])))
    assert preparation.placer_le_jeu(lambda: [1], lambda: True, delai=5, periode=0.01, passes=1) is True
    assert vus == [(42, 1920)]
