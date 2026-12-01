"""Gemeinsame Vorgaben fuer die Serving-Tests.

**Der letzte Tag bleibt in den Testbestaenden.** Das Dashboard laesst seit dem
1.12.2026 den letzten Tag je Stadt beim Laden weg, weil die Quellen ihn nur
angefangen liefern (``serving.dashboard.taten.LETZTEN_TAG_WEGLASSEN``). Die
Testbestaende sind dagegen von Hand gebaut und enden absichtlich an einem
bestimmten Tag - etwa Chicago am 1.3.2025 -, und viele Tests rechnen genau mit
diesem Tag. Hier bleibt er deshalb drin; die Tests in
``test_dashboard_datenende.py`` schalten das Weglassen gezielt ein.
"""

from __future__ import annotations

import pytest


@pytest.fixture(autouse=True, scope="session")
def letzter_tag_bleibt():
    """Fuer die ganze Sitzung: Einige Bestaende sind Modul-Fixtures und
    entstehen vor jeder Fixture mit Funktionsbereich."""
    from serving.dashboard import taten

    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(taten, "LETZTEN_TAG_WEGLASSEN", False)
        yield
