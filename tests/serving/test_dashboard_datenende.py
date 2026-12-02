"""Das Ende einer Linie im Dashboard (1.12.2026).

Gemeldet von Christian: Nach dem Umschalten auf »Tage« sackte im Brett
»Überblick« der letzte Eintrag stark ab, in beiden Städten, auch für
1.1.-25.6.2024. Drei Ursachen, alle am Ende einer Reihe:

1. **Eine angeschnittene Periode.** Der 24.6.2024 ist ein Montag; die letzte
   Woche hatte zwei Tage und in Chicago 1'559 statt rund 5'500 Delikte. Der
   Verlauf zeigt bei Wochen und Monaten deshalb das Mittel je Tag.
2. **Der letzte Tag der Quelle ist nur angefangen**: Chicago 8 statt rund 660
   Fälle, Detroit 4 statt rund 240 (Stand 28.11.2026). Er fällt beim Laden weg
   (``taten.LETZTEN_TAG_WEGLASSEN``).
3. **Detroit meldet nach**: die vier Tage davor bei 51 bis 73 %. Die letzten
   ``VORLAEUFIG_TAGE`` vor dem Datenende sind als vorläufig gekennzeichnet.

Die übrigen Serving-Tests behalten den letzten Tag (``conftest.py``); hier ist
das Weglassen eingeschaltet, wo es gebraucht wird.
"""

from __future__ import annotations

from datetime import date, timedelta

import pytest

import serving.dashboard.zeitraum as zr
from serving.dashboard import Bestand, taten
from test_dashboard import TRACT_C, TRACT_D, stern


def _tage(stadt: str, tract: str, von: date, bis: date, je: int) -> list:
    tage = (bis - von).days + 1
    return [(stadt, von + timedelta(days=i), "13A", tract) for i in range(tage) for _ in range(je)]


@pytest.fixture
def gleichmaessig(tmp_path) -> Bestand:
    """Jeden Tag gleich viel: Chicago 5, Detroit 2, vom 1.1. bis 30.6.2024.

    Dazu ein angefangener letzter Tag (1.7.) mit einer einzigen Tat, wie ihn
    die Quellen liefern.
    """
    taten_ = (_tage("chicago", TRACT_C, date(2024, 1, 1), date(2024, 6, 30), 5)
              + _tage("detroit", TRACT_D, date(2024, 1, 1), date(2024, 6, 30), 2)
              + [("chicago", date(2024, 7, 1), "13A", TRACT_C),
                 ("detroit", date(2024, 7, 1), "13A", TRACT_D)])
    return Bestand(stern(tmp_path, taten_))


@pytest.fixture
def ohne_letzten_tag(monkeypatch):
    monkeypatch.setattr(taten, "LETZTEN_TAG_WEGLASSEN", True)


def _reihe(bestand: Bestand, werte: dict, stadt: str) -> dict:
    v = bestand.ueberblick(bestand.auswahl(werte, "ueberblick"))["verlauf"]
    return next(r for r in v["reihen"] if r["stadt"] == stadt), v


def test_eine_angeschnittene_woche_faellt_je_tag_nicht_ab(gleichmaessig):
    """Der gemeldete Fall: 1.1.-25.6.2024, die letzte Woche hat zwei Tage."""
    chicago, v = _reihe(gleichmaessig, {"von": "2024-01-01", "bis": "2024-06-25"}, "chicago")
    assert v["je_tag"] is True
    assert chicago["tage"][-1] == 2 and chicago["anzahl"][-1] == 10
    assert set(chicago["werte"]) == {5.0}, "jede Woche, auch die angeschnittene, hat 5 je Tag"
    assert chicago["status"][-1] == "teil"


def test_die_monate_sind_je_tag_gleich_lang(gleichmaessig):
    """Auch ein ganzer Februar faellt nicht mehr ab: 29 Tage gegen 31."""
    detroit, _ = _reihe(gleichmaessig, {"jahr": "2024", "von": "1", "bis": "6"}, "detroit")
    assert detroit["anzahl"][:2] == [62, 58]
    assert detroit["werte"] == [2.0] * 6


def test_eine_tagesachse_zeigt_die_zahl_selbst(gleichmaessig):
    chicago, v = _reihe(gleichmaessig, {"von": "2024-06-01", "bis": "2024-06-30"}, "chicago")
    assert v["je_tag"] is False
    assert chicago["werte"] == chicago["anzahl"] == [5] * 30


def test_der_letzte_tag_der_quelle_faellt_weg(tmp_path, ohne_letzten_tag):
    """Er ist nur angefangen: hier eine Tat statt fuenf."""
    taten_ = (_tage("chicago", TRACT_C, date(2024, 1, 1), date(2024, 6, 30), 5)
              + [("chicago", date(2024, 7, 1), "13A", TRACT_C)])
    b = Bestand(stern(tmp_path, taten_))
    cur = b._cursor()
    assert cur.execute("SELECT max(bis) FROM fenster").fetchone()[0] == date(2024, 6, 30)
    assert cur.execute("SELECT count(*) FROM fakt WHERE tag = DATE '2024-07-01'").fetchone()[0] == 0
    chicago, _ = _reihe(b, {"von": "2024-06-01", "bis": "2024-07-15"}, "chicago")
    assert chicago["anzahl"][-15:] == [None] * 15, "der 1.7. ist eine Luecke, kein Absturz"


def test_ohne_weglassen_bliebe_der_absturz(gleichmaessig):
    """Die Gegenprobe zum Test darueber: Mit dem letzten Tag faellt die Linie."""
    chicago, _ = _reihe(gleichmaessig, {"von": "2024-06-01", "bis": "2024-07-01"}, "chicago")
    assert chicago["werte"][-2:] == [5, 1]


def test_die_letzten_tage_vor_dem_datenende_sind_vorlaeufig(gleichmaessig):
    """Detroit endet am 1.7.2024 (hier ohne Weglassen): 25.6. bis 1.7. sind vorlaeufig."""
    detroit, _ = _reihe(gleichmaessig, {"von": "2024-06-01", "bis": "2024-07-15"}, "detroit")
    vorlaeufig = [date(2024, 6, 1) + timedelta(days=i)
                  for i, x in enumerate(detroit["vorlaeufig"]) if x]
    assert vorlaeufig == [date(2024, 7, 1) - timedelta(days=i)
                          for i in reversed(range(zr.VORLAEUFIG_TAGE))]


def test_eine_woche_mit_einem_vorlaeufigen_tag_ist_vorlaeufig(gleichmaessig):
    detroit, _ = _reihe(gleichmaessig, {"von": "2024-01-01", "bis": "2024-06-25"}, "detroit")
    assert detroit["vorlaeufig"][-1] is True
    assert not any(detroit["vorlaeufig"][:-2])


# --------------------------------------------------------------------------
# Dasselbe im Brett »Zeitverlauf« (1.12.2026)
# --------------------------------------------------------------------------


def test_im_zeitverlauf_sackt_die_angeschnittene_woche_nicht_ab(gleichmaessig):
    s = gleichmaessig.zeitverlauf(gleichmaessig.auswahl(
        {"stadt": "chicago", "von": "2024-01-01", "bis": "2024-06-25"}, "zeitverlauf"))
    chicago = s["staedte"][0]
    assert s["je_tag"] is True
    assert chicago["tage"][-1] == 2 and chicago["jetzt_anzahl"][-1] == 10
    assert set(chicago["jetzt"]) == {5.0}
    assert set(chicago["index"]["werte"]) == {100.0}, "der Index folgt dem Mittel je Tag"


def test_im_zeitverlauf_sind_die_letzten_tage_vorlaeufig(gleichmaessig):
    s = gleichmaessig.zeitverlauf(gleichmaessig.auswahl(
        {"stadt": "detroit", "von": "2024-06-01", "bis": "2024-07-15"}, "zeitverlauf"))
    detroit = s["staedte"][0]
    assert s["je_tag"] is False
    assert sum(detroit["vorlaeufig"]) == zr.VORLAEUFIG_TAGE
    assert detroit["jetzt"] == detroit["jetzt_anzahl"]
