"""Prueft die Zahlen in den Abgabedokumenten gegen die gebauten Daten.

``tests/test_aenderungen.py`` bewacht den Kopfabschnitt von ``AENDERUNGEN.md``.
Das genuegte nicht: Beim Neubau von Silver und Gold am 12.9. blieben fuenf
Zahlen in ``ln2_konzept.md`` und ``projektabsprache.md`` stehen - 344'607 statt
344'617, 85'335 statt 85'345, Detroits Rate 132,5 statt 132,6. Alle Tests waren
gruen, weil keiner diese Dateien ansieht.

Genau das ist die teuerste Art Fehler in einer Abgabe: Eine Zahl auf einer Folie
stimmt nicht mit der Zahl im Konzept ueberein, und niemand weiss mehr, welche
die richtige ist.

Geprueft werden deshalb die Zahlen, die eine Aussage tragen - Zeilenzahlen der
Schichten, die Raten je Einwohner, die Granularität. **Nicht** geprueft wird der
Fliesstext: Er beschreibt Entscheidungen und Vergangenes und soll sich nicht
mit jedem Ladelauf aendern.

Fehlt eine Datei oder eine Schicht, wird uebersprungen statt rot: Die Tests
muessen auch in einem frischen Klon ohne ``data/`` durchlaufen.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

import pytest
from gold_pipeline import RATENJAHR, raten_je_stadt


PROJECT_ROOT = Path(__file__).resolve().parents[1]
KONZEPT = PROJECT_ROOT / "docs" / "ln2_konzept.md"
ABSPRACHE = PROJECT_ROOT / "docs" / "intern" / "projektabsprache.md"
README = PROJECT_ROOT / "README.md"

SILVER = PROJECT_ROOT / "data" / "silver"
GOLD = PROJECT_ROOT / "data" / "gold"


def parquet(schicht: Path, dataset: str) -> Path | None:
    """Die Datei einer Tabelle - flach oder unter einem ``vintage=``.

    ``tract`` und ``place`` haengen an einem Zensusjahrgang und liegen deshalb
    eine Ebene tiefer als die uebrigen. Wer das hier fest verdrahtet, baut
    denselben Fehler ein, den dieser Test verhindern soll.
    """
    wurzel = schicht / f"dataset={dataset}"
    flach = wurzel / "part-0001.parquet"
    if flach.exists():
        return flach
    treffer = sorted(wurzel.glob("vintage=*/part-0001.parquet"))
    return treffer[-1] if treffer else None


@pytest.fixture(scope="module")
def con():
    duckdb = pytest.importorskip("duckdb")
    verbindung = duckdb.connect()
    yield verbindung
    verbindung.close()


@pytest.fixture(scope="module")
def konzept() -> str:
    return KONZEPT.read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def absprache() -> str:
    return ABSPRACHE.read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def readme() -> str:
    return README.read_text(encoding="utf-8")


def zeilen(con, pfad: Path | None) -> int:
    if pfad is None or not pfad.exists():
        pytest.skip(f"nicht gebaut: {pfad}")
    return con.execute(f"SELECT count(*) FROM read_parquet('{pfad}')").fetchone()[0]


def genannt(text: str, muster: str) -> int:
    """Eine Zahl aus dem Dokument, mit Apostroph als Tausendertrenner."""
    treffer = re.search(muster, text)
    assert treffer, f"Muster nicht im Dokument gefunden: {muster}"
    return int(treffer.group(1).replace("'", ""))


# --------------------------------------------------------------------------
# Die Zeilenzahlen der Schichten
# --------------------------------------------------------------------------


@pytest.mark.parametrize(
    "dataset,muster",
    [
        ("crime_offense", r"\| `crime_offense` \|[^|]*\| \*\*gebaut\*\*, ([0-9']+) Zeilen \|"),
        ("tract", r"\| `tract` \|[^|]*\| \*\*gebaut\*\*, ([0-9']+) Zeilen \|"),
        ("place", r"\| `place` \|[^|]*\| \*\*gebaut\*\*, ([0-9']+) Zeilen \|"),
        ("weather_day", r"\| `weather_day` \|[^|]*\| \*\*gebaut\*\*, ([0-9']+) Zeilen \|"),
    ],
)
@pytest.mark.referenzstand
def test_silber_tabelle_in_82(con, konzept, dataset, muster):
    """Kapitel 8.2 nennt je Silver-Tabelle ihre Zeilenzahl."""
    assert genannt(konzept, muster) == zeilen(con, parquet(SILVER, dataset)), dataset


@pytest.mark.parametrize(
    "dataset,muster",
    [
        ("fact_offense", r"\| `fact_offense` \| \*\*eine Tat\*\* \| ([0-9']+) \|"),
        ("dim_tract", r"\| `dim_tract` \|[^|]*\| ([0-9']+) \|"),
        ("dim_offense", r"\| `dim_offense` \| ein NIBRS-Delikt \| ([0-9']+) \|"),
        ("dim_date", r"\| `dim_date` \| ein Kalendertag \| ([0-9']+) \|"),
    ],
)
@pytest.mark.referenzstand
def test_gold_tabelle_in_52(con, konzept, dataset, muster):
    """Kapitel 5.2 nennt je Gold-Tabelle ihre Zeilenzahl."""
    assert genannt(konzept, muster) == zeilen(con, parquet(GOLD, dataset)), dataset


@pytest.mark.referenzstand
def test_dim_city_day_in_52_zaehlt_die_tage_mit_wetter(con, konzept):
    """Kapitel 5.2 nennt ``dim_city_day`` als "Stadt und Tag, mit dem Wetter".

    Seit Gold-Vertrag 9 (19.11.2026) ist die Tabelle ein Geruest aus der
    Fallspanne und den Studienstaedten; das Wetter kommt per LEFT JOIN, und
    an den Tagen, fuer die NOAA noch nicht geliefert hat, sind die
    Wetterspalten NULL. Die genannte Zahl zaehlt deshalb die Zeilen **mit**
    Wetter - bis Vertrag 8 war das dasselbe wie alle Zeilen. Ein Gold mit
    Vertrag 8 haelt den Waechter deshalb genauso.

    Seit dem 10.12.2026 nennt die Zeile beides: in der Zahlenspalte alle
    Zeilen wie die uebrigen Zeilen der Tabelle und die LN2-Dokumentation, in
    der Beschreibung die Tage mit Wetter. #392 hatte die Zahlenspalte auf alle
    Zeilen gesetzt, und dieser Waechter lief nur ausserhalb der CI.
    """
    pfad = parquet(GOLD, "dim_city_day")
    if pfad is None or not pfad.exists():
        pytest.skip(f"nicht gebaut: {pfad}")
    alle, mit_wetter = con.execute(
        f"SELECT count(*), count(*) FILTER (WHERE temp_max_c IS NOT NULL) "
        f"FROM read_parquet('{pfad}')"
    ).fetchone()
    assert genannt(konzept, r"\| `dim_city_day` \|[^|]*\| ([0-9']+) \|") == alle
    assert genannt(konzept, r"\| `dim_city_day` \|[^|]*gemessen an ([0-9']+) davon") == mit_wetter


# --------------------------------------------------------------------------
# Die Granularität - die Zahl, an der Detroit und Chicago auseinandergehen
# --------------------------------------------------------------------------


@pytest.mark.referenzstand
def test_detroits_granularitaet_in_der_kurzfassung(con, konzept):
    """Kapitel 1: "N Anklagen zu M Taten" - der Befund, der Detroit traegt.

    Gezaehlt wird der **ganze Bestand**, nicht ein Jahrgang: Die Aussage ist
    eine ueber Detroits Erfassungspraxis und nicht ueber ein Jahr, und die
    Kurzfassung sagt seit dem 4.10.2026 "Jahrgänge 2021–2026" statt "Jahrgang
    2024". Welche Jahre das sind, steht nicht in dieser Regex - sonst waere
    hier eine zweite Stelle, die beim naechsten Jahrgang nachzuziehen ist.
    """
    pfad = parquet(SILVER, "crime_offense")
    if pfad is None:
        pytest.skip("Silver nicht gebaut")
    echt = con.execute(
        f"SELECT count(*) FILTER (WHERE counts), count(*) FROM read_parquet('{pfad}') "
        "WHERE city = 'detroit'"
    ).fetchone()
    anklagen = genannt(konzept, r"\| Detroit, Jahrgänge [^|]*\| ([0-9']+) Anklagen zu")
    taten = genannt(konzept, r"\| Detroit, Jahrgänge [^|]*\| [0-9']+ Anklagen zu ([0-9']+) Taten \|")
    assert (taten, anklagen) == echt


@pytest.mark.referenzstand
def test_gold_granularitaet_in_der_absprache(con, absprache):
    """Die Absprache nennt dieselbe Gold-Zeilenzahl wie das Konzept."""
    assert genannt(absprache, r"Gold kommt damit auf ([0-9']+)\)") == zeilen(
        con, parquet(GOLD, "fact_offense")
    )


# --------------------------------------------------------------------------
# Die Rate je Einwohner - was am ehesten auf eine Folie kommt
# --------------------------------------------------------------------------


def gemessene_raten(con) -> dict[str, tuple[int, int, int, float, float]]:
    """Delikte, Faelle, Einwohner und die beiden Raten je Stadt, fuer ein Jahr.

    Aus ``gold_pipeline.raten_je_stadt`` - dieselbe Abfrage, die hinter jeder
    Ratenzeile des Projekts steht, mit dem Jahresfilter darin. Vor dem
    4.10.2026 stand sie hier zweimal in Kopie, einmal ohne die Faelle, und
    beide zaehlten alle Zeilen der Faktentabelle. Das war richtig, solange
    diese genau einen Jahrgang trug.
    """
    fakt, dim = parquet(GOLD, "fact_offense"), parquet(GOLD, "dim_tract")
    acs = parquet(GOLD, "dim_tract_acs")
    if fakt is None or dim is None or acs is None:
        pytest.skip("Gold nicht gebaut")
    return {
        z[0]: (z[1], z[2], z[3], z[4], z[5])
        for z in con.execute(raten_je_stadt(
            f"read_parquet('{fakt}')", f"read_parquet('{dim}')",
            f"read_parquet('{acs}')")).fetchall()
    }


@pytest.mark.parametrize("stadt", ["Chicago", "Detroit"])
@pytest.mark.referenzstand
def test_rate_je_einwohner(con, konzept, stadt):
    """Die Ratenzeile in 5.4 - und sie muss ihr Jahr nennen.

    Eine Rate braucht einen Zeitraum, sonst ist sie keine. Mit sechs
    Jahrgaengen in ``fact_offense`` ergaebe dieselbe Zeile ohne Jahresfilter
    500,7 fuer Chicago: sechs Jahre Zaehler auf einem Jahr Nenner. Geprueft
    wird deshalb nicht nur die Zahl, sondern dass die Tabelle ``2024``
    dasteht - sonst ist die Zahl richtig und die Aussage falsch.
    """
    echt = gemessene_raten(con)
    treffer = re.search(
        rf"\| {stadt} \| ([0-9']+) \| ([0-9']+) \| \*\*([0-9]+,[0-9])\*\* \|", konzept
    )
    assert treffer, f"Ratenzeile fuer {stadt} nicht gefunden"
    faelle = int(treffer.group(1).replace("'", ""))
    einwohner = int(treffer.group(2).replace("'", ""))
    rate = float(treffer.group(3).replace(",", "."))
    # Seit E-2 (12.11.2026) die Fallebene: Faelle und Fallrate.
    _, faelle_echt, einwohner_echt, _, rate_echt = echt[stadt.lower()]
    assert (faelle, einwohner) == (faelle_echt, einwohner_echt)
    assert rate == pytest.approx(rate_echt, abs=0.05)
    # Die 500 Zeichen vor der Zeile, nicht "der Absatz davor": Eine
    # Tabellenzeile hat als Absatz die Kopfzeile der Tabelle, und darin steht
    # kein Jahr. Bemessen, damit das Jahr in der Naehe stehen muss und nicht
    # irgendwo im Dokument.
    kopf = konzept[max(0, treffer.start() - 500):treffer.start()]
    assert str(RATENJAHR) in kopf, (
        f"die Ratentabelle nennt den Jahrgang {RATENJAHR} nicht - ueber sechs "
        "Jahrgaenge ist eine Rate ohne Jahr keine"
    )


# --------------------------------------------------------------------------
# H3: die Tabelle in 8.5
# --------------------------------------------------------------------------


@pytest.mark.referenzstand
def test_h3_tabelle_in_85(con, konzept):
    """Die Tatebene-Zahlen, mit denen H3 teilweise falsifiziert wird."""
    fakt = parquet(GOLD, "fact_offense")
    silber = parquet(SILVER, "crime_offense")
    if fakt is None or silber is None:
        pytest.skip("Gold oder Silver nicht gebaut")
    je_stadt = dict(con.execute(f"""
        SELECT s.city, count(*) FROM read_parquet('{fakt}') f
        JOIN read_parquet('{silber}') s ON s.offense_id = f.offense_id
        GROUP BY 1
    """).fetchall())
    gesamt = zeilen(con, fakt)

    assert genannt(
        konzept, r"über die ([0-9']+) Delikte der Jahrgänge") == gesamt
    treffer = re.search(
        r"\| Delikte \(Tatebene\) \| ([0-9']+) \| ([0-9']+) \| ([0-9']+) \|", konzept
    )
    assert treffer, "Tatebene-Zeile in 8.5 nicht gefunden"
    chi, det, zusammen = (int(g.replace("'", "")) for g in treffer.groups())
    assert (chi, det, zusammen) == (
        je_stadt["chicago"], je_stadt["detroit"], gesamt
    )


# --------------------------------------------------------------------------
# Nicht verortete Faelle: der Satz in Kapitel 8
# --------------------------------------------------------------------------


@pytest.mark.referenzstand
def test_nicht_verortete_faelle_in_kapitel_8(con, konzept):
    """Der Anteil der Faelle ohne Koordinate im Ratenjahrgang, je Stadt.

    Bis zum 3.12.2026 stand im Konzept fuer Chicago 0,83 %, gemessen am
    Release vom 10.11. Das Release vom 26.11. ergibt 2'177 von 259'671
    Faellen, also 0,84 %. Kein Test sah den Satz an, und die Zahl veraltete
    unbemerkt.

    Gezaehlt wie das Dashboard »Geografie«: Faelle (``counts_case``) mit
    ``geo_status = 'missing_coordinate'`` an allen Faellen des Jahres, je
    ``reporting_city``.
    """
    fakt = parquet(GOLD, "fact_offense")
    if fakt is None:
        pytest.skip("Gold nicht gebaut")
    gemessen = {
        stadt: round(100.0 * ohne / alle, 2)
        for stadt, ohne, alle in con.execute(f"""
            SELECT reporting_city,
                   count(*) FILTER (geo_status = 'missing_coordinate'),
                   count(*)
            FROM read_parquet('{fakt}')
            WHERE counts_case AND year(date) = {RATENJAHR}
            GROUP BY 1
        """).fetchall()
    }
    treffer = re.search(
        rf"{RATENJAHR} ([0-9],[0-9]{{2}}) % in Chicago, ([0-9],[0-9]{{2}}) % in Detroit",
        konzept,
    )
    assert treffer, f"Satz zu den nicht verorteten Faellen {RATENJAHR} nicht gefunden"
    chicago, detroit = (float(g.replace(",", ".")) for g in treffer.groups())
    assert (chicago, detroit) == (gemessen["chicago"], gemessen["detroit"])


# --------------------------------------------------------------------------
# README - die erste Seite, die jemand liest
# --------------------------------------------------------------------------


WERKSTATTBUCH = PROJECT_ROOT / "docs" / "intern" / "werkstattbuch.md"


@pytest.mark.parametrize(
    "dataset,schicht,muster,dokument",
    [
        ("crime_offense", SILVER, r"`silver/crime_offense` \| ([0-9']+) Zeilen", README),
        ("fact_offense", GOLD, r"`gold/fact_offense` \| ([0-9']+) Zeilen", README),
        # Die Silver-Tabelle steht seit dem 29.11.2026 im Werkstattbuch (2.2),
        # nicht mehr im README.
        ("crime_offense", SILVER, r"\| `crime_offense` \|[^|]*\| ([0-9']+) \|", WERKSTATTBUCH),
        ("tract", SILVER, r"\| `tract` \| ein Census Tract \| ([0-9']+) \|", WERKSTATTBUCH),
        ("place", SILVER, r"\| `place` \|[^|]*\| ([0-9']+) \|", WERKSTATTBUCH),
        ("weather_day", SILVER, r"\| `weather_day` \|[^|]*\| ([0-9']+) \|", WERKSTATTBUCH),
    ],
)
@pytest.mark.referenzstand
def test_readme_nennt_die_zeilenzahlen(con, dataset, schicht, muster, dokument):
    """Der Kopf des README nennt den Stand der Schichten, das Werkstattbuch die Silver-Tabelle."""
    text = dokument.read_text(encoding="utf-8")
    assert genannt(text, muster) == zeilen(con, parquet(schicht, dataset)), dataset


@pytest.mark.parametrize("stadt", ["Chicago", "Detroit"])
@pytest.mark.referenzstand
def test_readme_nennt_die_raten(con, readme, stadt):
    """Dieselbe Rate auf der ersten Seite, die jemand liest - mit ihrem Jahr."""
    echt = gemessene_raten(con)
    # Vorn die Fallebene (E-2, 12.11.2026): Faelle und Fallrate.
    treffer = re.search(
        rf"\| {stadt} \| ([0-9']+) Fälle .*?\*\*([0-9]+,[0-9])\*\* je 1'000",
        readme,
    )
    assert treffer, f"Ratenzeile fuer {stadt} nicht im README"
    faelle = int(treffer.group(1).replace("'", ""))
    rate = float(treffer.group(2).replace(",", "."))
    assert faelle == echt[stadt.lower()][1]
    assert rate == pytest.approx(echt[stadt.lower()][4], abs=0.05)
    kopf = readme[max(0, treffer.start() - 500):treffer.start()]
    assert str(RATENJAHR) in kopf, (
        f"die Ratenzeilen im README nennen den Jahrgang {RATENJAHR} nicht"
    )


def test_readme_nennt_die_testzahl(readme):
    """"Erwartet werden N bestandene Tests" - die Zusage an jeden, der neu klont.

    Steht dort eine zu hohe Zahl, glaubt der Nächste, seine Einrichtung sei
    kaputt. Steht eine zu niedrige, faellt nicht auf, dass Tests fehlen.
    """
    genannte = {
        int(z.replace("'", ""))
        for z in re.findall(r"\*\*([0-9']+) (?:bestandene )?Tests?\*\*", readme)
    }
    assert genannte, "Das README nennt keine Testzahl"
    fertig = subprocess.run(
        [sys.executable, "-m", "pytest", "--collect-only",
         "-o", "addopts=", "-p", "no:cacheprovider"],
        capture_output=True, text=True, cwd=PROJECT_ROOT,
    )
    treffer = re.search(r"([0-9]+) tests? collected", fertig.stdout)
    if treffer is None:
        pytest.skip(f"Sammellauf lieferte keine Zahl: {fertig.stdout[-200:]}")
    gesammelt = int(treffer.group(1))
    assert genannte == {gesammelt}, (
        f"README nennt {sorted(genannte)} Tests, gesammelt werden {gesammelt}"
    )


@pytest.mark.referenzstand
def test_das_konzept_nennt_die_testzahl_ueberall_gleich(konzept):
    """Drei Stellen im Konzept nennen die Testzahl, und nur eine war bewacht.

    Am 13.9. stand in der Kurzfassung **627**, in der bewachten Tabelle 5.3
    aber 864 - dasselbe Dokument, zwei Zahlen, und die falsche stand vorn.
    Geprueft wird deshalb **jede** Stelle: Kurzfassung, Tabelle 5.3 und der
    Reproduktionsweg in Kapitel 10.

    **Zwei Zahlen sind erlaubt, aber nur diese zwei.** Kapitel 10 beschreibt
    ``python -m pytest``, und der Standardlauf waehlt die Referenzwaechter ab:
    Er sammelt weniger als das Ganze. Bis zum 28.9. nannte das Konzept auch
    dort die Gesamtzahl, und dieser Test bestand darauf - die Zusage war
    dadurch bewacht **und** falsch. Gemessen werden jetzt beide Staende;
    genannt werden darf nur, was einer von ihnen ist. Gegen den Fall von
    damals schuetzt das unveraendert: 627 ist keiner von beiden.
    """
    genannte = {
        int(z.replace("'", ""))
        for z in re.findall(r"([0-9']+) (?:automatisierte |bestandene )?Tests?\b", konzept)
    }
    assert len(genannte) >= 1, "Das Konzept nennt keine Testzahl"

    def sammle(*zusatz: str) -> str:
        return subprocess.run(
            [sys.executable, "-m", "pytest", "--collect-only",
             "-p", "no:cacheprovider", *zusatz],
            capture_output=True, text=True, cwd=PROJECT_ROOT,
        ).stdout

    treffer = re.search(r"([0-9]+) tests? collected", sammle("-o", "addopts="))
    if treffer is None:
        pytest.skip("Sammellauf lieferte keine Zahl")
    gesammelt = int(treffer.group(1))

    # Der Standardlauf meldet "1276/1353 tests collected (77 deselected)".
    # Fehlt der Schraegstrich, waehlt gerade nichts ab - dann gibt es auch
    # keine zweite gueltige Zahl.
    eng = re.search(r"([0-9]+)/[0-9]+ tests? collected", sammle())
    erlaubt = {gesammelt} | ({int(eng.group(1))} if eng else set())

    assert genannte <= erlaubt and gesammelt in genannte, (
        f"Das Konzept nennt {sorted(genannte)} Tests, gueltig sind "
        f"{sorted(erlaubt)} (ganz / ohne Referenzwaechter). "
        "Alle drei Stellen mitziehen: Kurzfassung, Tabelle 5.3, Kapitel 10."
    )


def test_das_konzept_nennt_jedes_notebook_in_11_2(konzept):
    """Kapitel 11.2 heisst "Die Notebooks: der Rechenweg" und fuehrt sie auf.

    Bis zum 25.11.2026 endete die Liste bei 34. Die Notebooks 35 bis 37 gab es
    seit Wochen, 36 rechnet die Hypothesen, und das Konzept verweist an zwei
    anderen Stellen darauf - nur sein eigenes Verzeichnis kannte es nicht.
    Geprueft wird gegen ``notebooks/``, nicht gegen eine Liste hier.
    """
    anfang = konzept.index("### 11.2")
    abschnitt = konzept[anfang:konzept.index("### 11.3", anfang)]
    fehlt = [nb.name for nb in sorted((PROJECT_ROOT / "notebooks").glob("*.ipynb"))
             if f"(../notebooks/{nb.name})" not in abschnitt]
    assert not fehlt, f"ln2_konzept.md 11.2 nennt nicht: {fehlt}"


@pytest.mark.referenzstand
def test_die_beispielabfrage_im_readme_ergibt_die_raten_der_tabelle(readme):
    """Die SQL-Abfrage in README 3.3 laeuft und trifft die Zahlen darueber.

    Am 2.12.2026 beim Durchspielen der Installation gefunden: Die Abfrage las
    ``population`` aus ``dim_tract``, wo die Einwohner seit den mehreren
    ACS-Vintages nicht mehr stehen, und brach mit *Binder Error* ab. Kein Test
    hatte sie je ausgefuehrt.
    """
    duckdb = pytest.importorskip("duckdb")
    datenbank = PROJECT_ROOT / "data" / "serving" / "analyse.duckdb"
    if not datenbank.is_file():
        pytest.skip("data/serving/analyse.duckdb fehlt - erst bauen")
    abschnitt = readme[readme.index("### 3.3 Abfragen"):readme.index("### 3.4 ")]
    sql = re.search(r"```sql\n(.*?)```", abschnitt, re.S).group(1)
    erwartet = {}
    for stadt, faelle, einwohner, rate in re.findall(
            r"^\| (Chicago|Detroit) \| ([0-9']+) Fälle · ([0-9']+) Einwohner · "
            r"\*\*([0-9,]+)\*\* je 1'000 \|$", readme, re.M):
        erwartet[stadt.lower()] = (int(faelle.replace("'", "")),
                                   int(einwohner.replace("'", "")),
                                   float(rate.replace(",", ".")))
    assert set(erwartet) == {"chicago", "detroit"}, erwartet
    verbindung = duckdb.connect(str(datenbank), read_only=True)
    try:
        gefunden = {stadt: (int(f), int(e), float(r))
                    for stadt, f, e, r in verbindung.execute(sql).fetchall()}
    finally:
        verbindung.close()
    assert gefunden == erwartet


def test_kein_befehlsblock_im_readme_traegt_einen_kommentar(readme):
    """Die zsh, auf macOS die Vorgabe, nimmt ``#`` interaktiv als Argument.

    Am 2.12.2026 beim Durchspielen der Installation (Christian): Ein Block aus
    README 4.1 mit Kommentaren hinter den Befehlen, so kopiert, endete vier Mal
    mit *unrecognized arguments: # ...* und einmal mit *no such service: #*.
    Erklaerungen gehoeren in den Text neben den Block.
    """
    funde = []
    for block in re.finditer(r"```(?:bash|sh|zsh|shell)\n(.*?)```", readme, re.S):
        zeile = readme[:block.start()].count("\n") + 1
        funde += [f"Zeile {zeile}: {z.strip()}" for z in block.group(1).splitlines()
                  if "#" in z and not z.lstrip().startswith("#!")]
    assert not funde, "Kommentar in einem Befehlsblock:\n  " + "\n  ".join(funde)
