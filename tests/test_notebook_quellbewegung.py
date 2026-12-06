"""Prueft die Gegenprobe in ``notebooks/37_quellbewegung.ipynb``.

Das Notebook laeuft nur im woechentlichen Datenlauf und im Nachweissatz. Die
Gegenprobe haelt die Tabelle ``silver/source_change`` gegen eine Zahl, die
nicht aus ihr kommt: die Zeilenzahlen der Bronze-Manifeste. Ausgefuehrt wird
sie hier auf einer kuenstlichen Tabelle und kuenstlichen Manifesten.

**Der Fehler, der diesen Test ausgeloest hat.** Bis zum 6.12.2026 verglich
die Zelle den aeltesten mit dem juengsten Chicagoer Vollabzug ueber alle
Jahrgaenge. Seit Chicago je Jahrgang einen eigenen Vollabzug laedt, passte
das zu keinem Paar, und jeder Nachweissatz seit dem 3.12.2026 zeigte
"WEICHT AB".
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest


PROJECT_ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK = PROJECT_ROOT / "notebooks" / "37_quellbewegung.ipynb"


@pytest.fixture(scope="module")
def gegenprobe() -> str:
    if not NOTEBOOK.is_file():
        pytest.skip(f"{NOTEBOOK} fehlt")
    zellen = json.loads(NOTEBOOK.read_text(encoding="utf-8"))["cells"]
    treffer = ["".join(z["source"]) for z in zellen
               if z["cell_type"] == "code" and "pruefbaren Paaren" in "".join(z["source"])]
    assert len(treffer) == 1, "die Zelle mit der Gegenprobe ist nicht eindeutig"
    return treffer[0]


def _bestand(tmp_path, duckdb, neu_2024: int):
    """Zwei Jahrgaenge mit je einem Paar, dazu ein Paar ohne Manifest."""
    bronze = tmp_path / "bronze" / "city=chicago"
    for run_id, jahr, zeilen, start in (
            ("run_a", 2024, 100, "2026-10-01"), ("run_b", 2024, 103, "2026-11-01"),
            ("run_c", 2025, 50, "2026-10-01"), ("run_d", 2025, 49, "2026-11-01")):
        ziel = bronze / f"year={jahr}" / run_id / "manifest.json"
        ziel.parent.mkdir(parents=True)
        ziel.write_text(json.dumps({"run_id": run_id, "row_count": zeilen,
                                    "started_at_utc": start + "T00:00:00Z"}))
    zeilen = ([("run_a", "run_b", 2024, "neu")] * neu_2024
              + [("run_c", "run_d", 2025, "verschwunden")]
              + [("run_x", "run_b", 2024, "neu")])
    werte = ", ".join(f"('chicago', '{a}', '{b}', {j}, '{art}')" for a, b, j, art in zeilen)
    tabelle = tmp_path / "source_change.parquet"
    con = duckdb.connect()
    con.execute(f"COPY (SELECT * FROM (VALUES {werte}) "
                f"t(city, vorher_run_id, run_id, jahrgang, art)) TO '{tabelle}'")
    return {"con": con, "DATA_ROOT": tmp_path, "QUELLE": f"read_parquet('{tabelle}')",
            "frage": lambda sql: con.execute(sql).fetchall()}


def test_die_gegenprobe_stimmt_je_paar(gegenprobe, tmp_path, capsys):
    """Jahrgang 2024 waechst um drei, 2025 verliert eins: beide Paare stimmen."""
    duckdb = pytest.importorskip("duckdb")
    namen = _bestand(tmp_path, duckdb, neu_2024=3)
    exec(gegenprobe, namen)
    ausgabe = capsys.readouterr().out
    assert "2 von 2 pruefbaren Paaren stimmen" in ausgabe, ausgabe
    assert "1 Paare nicht pruefbar" in ausgabe, ausgabe
    assert "WEICHT AB" not in ausgabe


def test_die_gegenprobe_faellt_bei_einer_verlorenen_zeile(gegenprobe, tmp_path):
    """Fehlt im Paar 2024 eine neue Zeile, muss die Zelle scheitern."""
    duckdb = pytest.importorskip("duckdb")
    namen = _bestand(tmp_path, duckdb, neu_2024=2)
    with pytest.raises(AssertionError, match="verliert oder erfindet"):
        exec(gegenprobe, namen)
