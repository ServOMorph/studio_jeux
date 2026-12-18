import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pytest


@pytest.fixture(autouse=True)
def sans_pilote(monkeypatch):
    """Les tests ne lisent jamais le vrai ~/.codex/etat_rythme.json : pilotage coupe sauf demande."""
    import quotas
    monkeypatch.setattr(quotas, "ETAT_RYTHME", None)
