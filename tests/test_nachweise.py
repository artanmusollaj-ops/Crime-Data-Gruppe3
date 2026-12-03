"""Die ausgefuehrten Notebooks unter ``docs/nachweise/`` gegen die Notebooks.

Die Beurteilung von LN1 hat den Replay und die Benchmarks als "nicht durch
gespeicherte Notebook-Ausgaben belegt" gewertet. ``tools/build_nachweise.py``
legt die Ausgaben seither neben die Notebooks, nicht in sie hinein. Dieser
Waechter sorgt dafuer, dass ein Nachweis nicht still veraltet: Aendert sich
der Code eines Notebooks, stimmt sein Abdruck im juengsten Nachweis nicht
mehr, und der Test nennt das Werkzeug, das ihn erneuert.

Gerechnet wird nur mit Dateien im Repository - kein Kernel, keine Daten. Im
frischen Klon und auf jedem Pull Request laeuft er also mit.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import re
from pathlib import Path

import pytest

PROJEKT = Path(__file__).resolve().parents[1]
NACHWEISE = PROJEKT / "docs" / "nachweise"
WERKZEUG = PROJEKT / "tools" / "build_nachweise.py"


def werkzeug():
    spec = importlib.util.spec_from_file_location("build_nachweise", WERKZEUG)
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    return modul


def juengster() -> Path:
    """Nach erstellt_utc, nicht nach Name - am selben Tag entschied sonst der Hash."""
    dateien = werkzeug().nach_erstellung(NACHWEISE)
    assert dateien, "Kein Nachweis abgelegt - python tools/build_nachweise.py"
    return dateien[-1].parent


def test_der_juengste_nachweis_ist_an_sein_release_gebunden():
    """Seit dem 7.11.2026: Silvers Fingerabdruck steht im derived_from des Releases."""
    stand = json.loads((juengster() / "nachweis.json").read_text(encoding="utf-8"))["datenstand"]
    assert stand["release_passt_zum_arbeitsstand"], (
        f"{juengster().name} ist an kein Release gebunden (letztes: {stand['release_aktuell']}). "
        "Erst ein Release bilden (run_all --release), dann den Nachweis erneuern.")


def test_der_juengste_nachweis_umfasst_genau_die_belegenden_notebooks():
    nachweis = json.loads((juengster() / "nachweis.json").read_text(encoding="utf-8"))
    assert tuple(nachweis["notebooks"]) == werkzeug().NOTEBOOKS


@pytest.mark.parametrize("name", werkzeug().NOTEBOOKS)
def test_der_nachweis_passt_zum_code_des_notebooks(name):
    """Markdown darf sich aendern, Code nicht - der bestimmt die Ausgabe."""
    nachweis = json.loads((juengster() / "nachweis.json").read_text(encoding="utf-8"))
    quelle = json.loads((PROJEKT / "notebooks" / f"{name}.ipynb").read_text(encoding="utf-8"))
    assert nachweis["notebooks"][name]["code_sha256"] == werkzeug().code_abdruck(quelle), (
        f"Der Code von {name} hat sich seit dem Nachweis {juengster().name} geaendert. "
        "Erneuern: python tools/build_nachweise.py (braucht die gebauten Schichten)."
    )


@pytest.mark.parametrize("name", werkzeug().NOTEBOOKS)
def test_das_html_ist_das_im_nachweis_genannte(name):
    nachweis = json.loads((juengster() / "nachweis.json").read_text(encoding="utf-8"))
    html = (juengster() / f"{name}.html").read_bytes()
    assert hashlib.sha256(html).hexdigest() == nachweis["notebooks"][name]["html_sha256"]


@pytest.mark.parametrize("name", werkzeug().NOTEBOOKS)
def test_das_ausgefuehrte_notebook_liegt_bei_und_ist_das_genannte(name):
    """Seit dem 3.12.2026 liegt neben dem HTML das ausgefuehrte .ipynb.

    GitHub zeigt eine HTML-Datei nur als Quelltext, ein Notebook mit seinen
    Ausgaben. Es muss also da sein, Ausgaben tragen und keinen Fehler.
    """
    nachweis = json.loads((juengster() / "nachweis.json").read_text(encoding="utf-8"))
    pfad = juengster() / f"{name}.ipynb"
    assert pfad.is_file(), f"{juengster().name} hat kein {name}.ipynb"
    assert hashlib.sha256(pfad.read_bytes()).hexdigest() == nachweis["notebooks"][name]["ipynb_sha256"]
    zellen = [z for z in json.loads(pfad.read_text(encoding="utf-8"))["cells"]
              if z["cell_type"] == "code"]
    ausgaben = [a for z in zellen for a in z.get("outputs", [])]
    assert ausgaben, f"{name}.ipynb im Nachweis traegt keine Ausgabe"
    assert not [a for a in ausgaben if a.get("output_type") == "error"], name


def test_der_nachweis_nennt_je_notebook_seinen_bezug():
    """Quelle am Tag oder Abgabestand - sonst liest jemand eine Live-Zahl als Abgabezahl."""
    nachweis = json.loads((juengster() / "nachweis.json").read_text(encoding="utf-8"))
    w = werkzeug()
    assert {n: e["bezug"] for n, e in nachweis["notebooks"].items()} == {
        n: w.bezug(n) for n in w.NOTEBOOKS}


def test_ein_bereinigtes_notebook_laesst_sich_als_ipynb_schreiben(tmp_path):
    """bereinige() gab bis zum 3.12.2026 einfache dicts zurueck, und
    nbformat.writes brach nach einem vollen Lauf ab."""
    nbformat = pytest.importorskip("nbformat")
    w = werkzeug()
    nb = nbformat.v4.new_notebook(cells=[nbformat.v4.new_code_cell("print(1)")])
    nb.cells[0].outputs = [nbformat.v4.new_output(
        "stream", name="stdout", text=f"{tmp_path}/x\n")]
    w.bereinige(nb, tmp_path)
    text = w.als_ipynb(nb)
    assert "<projekt>/x" in text and str(tmp_path) not in text


def test_nur_ein_live_notebook_bekommt_weitere_versuche(monkeypatch, tmp_path):
    """Eine Quelle darf kurz ausfallen, ein Notebook auf dem Bestand nicht."""
    pytest.importorskip("nbclient")
    from nbclient.exceptions import CellExecutionError

    w = werkzeug()
    monkeypatch.setattr(w, "PAUSE_S", 0)
    aufrufe = []

    def scheitert_zweimal(name, kopie):
        aufrufe.append(name)
        if aufrufe.count(name) < 3:
            raise CellExecutionError("Zeitueberschreitung", "ReadTimeout", "")
        return {}, 0.0

    monkeypatch.setattr(w, "fuehre_aus", scheitert_zweimal)
    live = w.QUELLE_AM_TAG[0]
    assert w.fuehre_aus_mit_geduld(live, tmp_path) == ({}, 0.0)
    assert aufrufe.count(live) == 3
    bestand = next(n for n in w.NOTEBOOKS if n not in w.QUELLE_AM_TAG)
    with pytest.raises(CellExecutionError):
        w.fuehre_aus_mit_geduld(bestand, tmp_path)
    assert aufrufe.count(bestand) == 1


def test_was_bronze_schreibt_laeuft_zuletzt():
    """02 laedt einen Lauf in die Kopie. Vor 36 haette der Replay ihn mitgebaut."""
    w = werkzeug()
    folge = w.reihenfolge(w.NOTEBOOKS)
    assert set(folge[-len(w.ZULETZT):]) == set(w.ZULETZT)
    assert set(w.ZULETZT) <= set(w.QUELLE_AM_TAG) <= set(w.NOTEBOOKS)


def test_der_nachweis_umfasst_jedes_notebook():
    """Kein Notebook ohne ausgefuehrte Fassung - die Kritik aus LN1."""
    vorhanden = tuple(sorted(p.stem for p in (PROJEKT / "notebooks").glob("*.ipynb")))
    assert vorhanden == werkzeug().NOTEBOOKS


def test_die_nachweise_werden_mit_lf_ausgecheckt():
    """Sonst stimmt auf Windows kein HTML-Hash (Lauf 42364142333)."""
    regeln = (PROJEKT / ".gitattributes").read_text(encoding="utf-8")
    assert "docs/nachweise/** text eol=lf" in regeln


def test_kein_nachweis_traegt_einen_rechnerpfad():
    """Ein Nachweis geht an Dritte: kein Heimverzeichnis, kein Temp-Pfad."""
    muster = re.compile(r"/Users/|/home/[a-z]|/var/folders/|/private/tmp/|[A-Z]:\\\\Users")
    treffer = [p.relative_to(NACHWEISE).as_posix()
               for p in sorted(NACHWEISE.rglob("*")) if p.is_file()
               and muster.search(p.read_text(encoding="utf-8"))]
    assert not treffer, f"Rechnerpfade in: {treffer}"


def test_jeder_nachweis_nennt_commit_datenstand_und_neubau():
    for datei in sorted(NACHWEISE.glob("*/nachweis.json")):
        n = json.loads(datei.read_text(encoding="utf-8"))
        assert re.fullmatch(r"[0-9a-f]{40}", n["commit"]), datei
        assert datei.parent.name.endswith("_" + n["commit"][:7]), datei
        assert n["datenstand"]["aufbau"]["exit"] == 0, datei
        assert n["datenstand"]["silver_crime_offense"]["input_fingerprint"], datei


def test_das_verzeichnis_folgt_aus_den_nachweisen():
    assert (NACHWEISE / "README.md").read_text(encoding="utf-8") == werkzeug().verzeichnis(), (
        "docs/nachweise/README.md ist erzeugt - python tools/build_nachweise.py "
        "schreibt es neu."
    )
