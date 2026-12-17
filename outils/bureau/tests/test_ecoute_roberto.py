import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ecoute_roberto import Filtre, appelle


def test_appel_reconnu_malgre_la_transcription():
    assert appelle("Roberto, il y a des zombies")
    assert appelle("Oberto, est-ce que tu as entendu ?")
    assert appelle("Il faudrait ROBERTO que tu améliores")
    assert not appelle("Tu l'as pris le truc ?")
    assert not appelle("le robot est là")


def test_phrase_sans_appel_ignoree():
    filtre = Filtre(suite=12)
    filtre.recevoir(0, "On va par là.")
    assert filtre.vider(100) is None
    assert filtre.total == 1 and filtre.appels == 0


def test_appel_regroupe_avec_la_suite():
    filtre = Filtre(suite=12)
    filtre.recevoir(0, "Roberto, il y a des zombies qui spawnent")
    assert filtre.vider(5) is None
    filtre.recevoir(6, "juste à côté de nous.")
    assert filtre.vider(10) is None
    assert filtre.vider(19) == "Roberto, il y a des zombies qui spawnent juste à côté de nous."
    assert filtre.vider(30) is None
    filtre.recevoir(40, "C'est bon.")
    assert filtre.vider(60) is None
    assert filtre.appels == 1 and filtre.total == 3


def test_fenetre_bornee_et_vidage_force():
    filtre = Filtre(suite=12, maxi=40)
    for instant in range(0, 50, 5):
        filtre.recevoir(instant, "Roberto encore" if instant == 0 else "suite")
    assert filtre.vider(46) is not None
    filtre.recevoir(60, "Roberto, dernière chose")
    assert filtre.vider(61) is None
    assert filtre.vider(61, force=True) == "Roberto, dernière chose"
