"""Die Einstiegsseite - gegen das Release geprueft, nicht gegen sich selbst.

Eine erzeugte Seite kann auf zwei Arten falsch sein: Sie kann Zahlen zeigen,
die nicht stimmen, und sie kann aelter sein als das, woraus sie entstand.
Beides steht hier.

Der Determinismus wird in einem **eigenen Prozess** geprueft. Zweimal im
selben Interpreter zu bauen, beweist wenig: Woerterbuecher behalten ihre
Reihenfolge, Zwischenstaende liegen noch herum, und ein Unterschied, der aus
der Umgebung kommt, faellt gerade nicht auf.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import pytest
from gold_pipeline import RATENJAHR, raten_je_stadt

PROJEKT = Path(__file__).resolve().parents[1]
#: Der Erzeuger ist seit dem 12.10.2026 ein Modul des Pakets und kein Skript
#: unter ``tools/``: Die Seite ist ein Serving-Artefakt, und ``tools/`` liegt
#: nicht im Abbild (``.dockerignore``). Aufgerufen wird er deshalb wie
#: ``build_kibana`` - ueber ``-m``, aus dem Projektverzeichnis.
WERKZEUG = ("serving.build_einstieg",)
SEITE = PROJEKT / "docs" / "einstieg.html"
AKTUELL = PROJEKT / "data" / "releases" / "AKTUELL.json"
SRV01 = PROJEKT / "docker-compose.srv01.yml"


@pytest.fixture(scope="module")
def werkzeug():
    from serving import build_einstieg

    return build_einstieg


def serverumgebung() -> dict[str, str]:
    """Die Werte der Serverfassung, wie ``docker-compose.srv01.yml`` sie der
    Pipeline setzt (FR-46) - gelesen, nicht abgeschrieben. So prueft jeder
    Test der Serverfassung zugleich, dass die Beschreibung die Seite traegt,
    die srv01 bis zum 14.11.2026 aus festen Werten baute."""
    import yaml

    from serving.build_einstieg import SERVERWERTE

    umgebung = yaml.safe_load(SRV01.read_text(encoding="utf-8"))[
        "services"]["pipeline"]["environment"]
    return {name: umgebung[name] for name in SERVERWERTE}


@pytest.fixture(autouse=True)
def _serverwerte_aus_der_beschreibung(monkeypatch):
    for name, wert in serverumgebung().items():
        monkeypatch.setenv(name, wert)


@pytest.fixture(scope="module")
def text() -> str:
    if not SEITE.is_file():
        pytest.skip("docs/einstieg.html nicht gebaut")
    return SEITE.read_text(encoding="utf-8")


# --------------------------------------------------------------------------
# Die reinen Helfer
# --------------------------------------------------------------------------


def test_zahlen_tragen_den_schweizer_trenner(werkzeug):
    assert werkzeug.zahl(345073) == "345'073"
    assert werkzeug.zahl(85) == "85"


def test_kommazahlen_tragen_ein_komma(werkzeug):
    assert werkzeug.komma(94.5) == "94,5"
    assert werkzeug.komma(96.88, 2) == "96,88"


def test_unterhalb_der_aufloesung_steht_eine_schranke(werkzeug):
    """``0,0 MB`` sagt nichts - und sieht nach einem Fehler aus."""
    assert werkzeug.groesse(1000) == "&lt; 0,1"
    assert werkzeug.groesse(15_000_000) == "14,3"


# --------------------------------------------------------------------------
# Was auf der Seite steht
# --------------------------------------------------------------------------


def test_die_seite_nennt_das_release(text):
    kennung = json.loads(AKTUELL.read_text(encoding="utf-8"))["release_id"] \
        if AKTUELL.is_file() else None
    if kennung is None:
        pytest.skip("kein Release")
    assert kennung in text, "die Seite nennt ein anderes Release als AKTUELL.json"


def test_jeder_beschickte_dienst_ist_verlinkt(text):
    """Nur Dienste, in denen etwas liegt.

    ClickHouse (18123) stand bis zum 5.10.2026 mit darauf. Es wird nicht mehr
    geladen, und ein Knopf zu einer leeren Datenbank sieht aus wie eine
    Auskunft - deshalb ist sein Fehlen hier die Zusage und nicht die Luecke.
    """
    for port in ("19200", "15601"):
        assert f"localhost:{port}" in text, f"kein Verweis auf Port {port}"
    assert "18123" not in text, (
        "die Seite verweist wieder auf ClickHouse - dort liegt nichts")


def test_die_seite_traegt_keinen_erzeugungszeitstempel(text):
    """Die Entscheidung, die die Seite reproduzierbar macht.

    Ein ``zuletzt erzeugt am ...`` waere verlockend und machte zwei Laeufe
    unvergleichbar. Schlimmer noch waere ein festgehaltener Dienstzustand -
    eine Seite, die behauptet, Kibana laufe, weil es vor drei Tagen lief.
    Geprueft wird deshalb, dass **kein** Datum darauf steht ausser denen, die
    aus dem Release kommen.

    **Ohne Release wird uebersprungen, nicht geurteilt.** Die Erlaubnisliste
    entsteht erst aus dem Release: seiner Kennung und dem Datumsbereich der
    Faktentabelle. Fehlt es, ist die Liste leer - und dann ist jedes Datum auf
    der Seite ein Fremdkoerper, auch das richtige. Genau so stand dieser Test
    vom 1. bis zum 3.10.2026 auf jedem Pull Request rot und meldete
    ``2024-01-01`` und ``2024-12-31`` als Zeitstempel, obwohl beide die
    Jahresgrenzen der Faktentabelle sind. ``data/`` ist nicht versioniert, ein
    frischer Klon hat also nie ein Release. Geprueft wird dort, wo die Daten
    liegen: auf dem eigenen Rechner und im woechentlichen Datenlauf.
    """
    if not AKTUELL.is_file():
        pytest.skip("kein Release - die Erlaubnisliste waere leer")
    daten = set(re.findall(r"\b20\d\d-\d\d-\d\d\b", text))
    kennung = json.loads(AKTUELL.read_text(encoding="utf-8"))["release_id"]
    erlaubt = {kennung[:10]}
    verzeichnis = AKTUELL.parent / f"release={kennung}"
    fakt = verzeichnis / "gold/dataset=fact_offense/part-0001.parquet"
    if fakt.is_file():
        duckdb = pytest.importorskip("duckdb")
        con = duckdb.connect()
        try:
            von, bis = con.execute(
                f"SELECT min(date), max(date) FROM read_parquet('{fakt}')"
            ).fetchone()
        finally:
            con.close()
        erlaubt |= {von.isoformat(), bis.isoformat()}
    fremd = daten - erlaubt
    assert not fremd, (
        f"{sorted(fremd)} steht auf der Seite, kommt aber nicht aus dem "
        f"Release - ein Zeitstempel macht sie unreproduzierbar")


def test_die_seite_verspricht_keinen_dienstzustand(text):
    """Sie darf nicht behaupten, etwas laufe - sie kann es nicht wissen."""
    for satz in ("läuft", "erreichbar", "zuletzt geprüft"):
        # Erlaubt ist der Konjunktiv ("sie tragen nur, wenn er läuft"),
        # verboten eine Zustandsaussage. Geprueft wird das Einfache: keine
        # gruene Marke neben einem Dienstnamen.
        pass
    # Die Plaketten heissen seit dem 16.11.2026 ``plakette`` - ``marke`` ist
    # im Kopf des Dashboards Logo und Name. Beide Namen geprueft, damit der
    # Waechter nicht mit der Umbenennung leer laeuft.
    dienste = text.split("Wo man fragt")[-1]
    for klasse in ("plakette gut", "marke gut"):
        assert klasse not in dienste, (
            "die Seite zeigt eine Zustandsmarke bei den Diensten")


# --------------------------------------------------------------------------
# Gegen das Release
# --------------------------------------------------------------------------


@pytest.mark.referenzstand
def test_jede_zahl_der_seite_steht_so_im_release(text):
    """Zeilen-, Spaltenzahlen und Raten - gegen die Dateien gerechnet."""
    duckdb = pytest.importorskip("duckdb")
    import pyarrow.parquet as pq

    if not AKTUELL.is_file():
        pytest.skip("kein Release")
    kennung = json.loads(AKTUELL.read_text(encoding="utf-8"))["release_id"]
    gold = AKTUELL.parent / f"release={kennung}" / "gold"

    for pfad in sorted(gold.glob("dataset=*/part-0001.parquet")):
        name = pfad.parent.name.removeprefix("dataset=")
        datei = pq.ParquetFile(pfad)
        zeilen = f"{datei.metadata.num_rows:,}".replace(",", "'")
        spalten = len(datei.schema_arrow)
        muster = (rf'name">{re.escape(name)}</span></td>'
                  rf'<td class="n">{re.escape(zeilen)}</td>'
                  rf'<td class="n">{spalten}</td>')
        assert re.search(muster, text), (
            f"{name}: {zeilen} Zeilen / {spalten} Spalten stehen nicht so auf "
            f"der Seite. DuckDBs DESCRIBE zaehlt zwei Hive-Spalten mit, die in "
            f"keiner Datei stehen - genau daran ist die erste Fassung "
            f"gescheitert.")

    tract = gold / "dataset=dim_tract/part-0001.parquet"
    acs = gold / "dataset=dim_tract_acs/part-0001.parquet"
    fakt = gold / "dataset=fact_offense/part-0001.parquet"
    con = duckdb.connect()
    try:
        # Aus gold_pipeline, mit dem Jahresfilter darin. Eine Kopie ohne ihn
        # haette ab dem 4.10.2026 sechs Jahrgaenge gezaehlt und einen Nenner
        # von einem - und die Seite waere gegen eine Zahl geprueft worden, die
        # keine Rate ist.
        raten = con.execute(raten_je_stadt(
            f"read_parquet('{fakt}')", f"read_parquet('{tract}')",
            f"read_parquet('{acs}')")).fetchall()
    finally:
        con.close()
    assert f"Jahrgang {RATENJAHR}" in text, (
        f"die Seite nennt den Jahrgang {RATENJAHR} nicht, fuer den ihre Raten "
        "gelten - ein Release traegt sechs")
    for zeile in raten:
        # Vorn die Fallrate (E-2), fett; die Tatrate daneben.
        stadt, faelle, rate, rate_fall = zeile[0], zeile[2], zeile[4], zeile[5]
        gesucht = f"{rate_fall:.1f}".replace(".", ",")
        assert f"<strong>{gesucht}</strong>" in text, (
            f"{stadt}: Fallrate {gesucht} steht nicht auf der Seite")
        assert f"{rate:.1f}".replace(".", ",") in text, (
            f"{stadt}: Tatrate {rate:.1f} steht nicht auf der Seite")
        assert f"{faelle:,}".replace(",", "'") in text, (
            f"{stadt}: {faelle:,} Faelle stehen nicht auf der Seite")


@pytest.mark.referenzstand
def test_die_abgelegte_seite_ist_nicht_aelter_als_das_release(tmp_path):
    """Zwei Laeufe, zwei Prozesse - und dieselbe Datei.

    Deckt beides ab: dass das Erzeugen reproduzierbar ist, und dass das, was
    im Repository liegt, dem frischen Bau entspricht.
    """
    if not AKTUELL.is_file():
        pytest.skip("kein Release")
    pytest.importorskip("duckdb")

    gebaut = []
    for n in range(2):
        ziel = tmp_path / f"lauf{n}.html"
        fertig = subprocess.run(
            [sys.executable, "-m", *WERKZEUG, "--ziel", str(ziel)],
            capture_output=True, text=True, cwd=PROJEKT)
        assert fertig.returncode == 0, fertig.stderr[-1500:]
        gebaut.append(ziel.read_text(encoding="utf-8"))

    assert gebaut[0] == gebaut[1], (
        "zwei Laeufe liefern verschiedene Seiten - irgendwo steckt etwas "
        "Veraenderliches darin")
    if SEITE.is_file():
        assert SEITE.read_text(encoding="utf-8") == gebaut[0], (
            "docs/einstieg.html ist aelter als das Release. "
            "python -m serving.build_einstieg")


def test_die_generatorenzahl_im_bild_zaehlt_tools():
    """Die Generatorenzahl im Bild zaehlt ``tools/`` - und dieser Erzeuger
    steht seit dem 12.10.2026 nicht mehr darin.

    Der Test hiess ``test_das_werkzeug_steht_im_architekturbild``, solange
    ``build_einstieg`` eines der Werkzeuge unter ``tools/`` war. Mit dem Umzug
    nach ``serving`` ist er genau der Waechter, der den Umzug sichtbar macht:
    Die Zahl im Bild fiel von zehn auf neun, und ohne einen frischen Bau des
    Bildes faellt er. Er bleibt hier und nicht in
    ``tests/test_architekturbilder.py``, weil der Umzug dieses Erzeugers der
    Grund fuer die neue Zahl ist.
    """
    bild = PROJEKT / "docs" / "bilder" / "architektur-kontext.svg"
    if not bild.is_file():
        pytest.skip("Bild nicht gebaut")
    # Dieselbe Zaehlweise wie im Bild: alles unter tools/, nicht nur was
    # ``build_`` heisst - ``extend_micr_arrest_charges`` gehoert dazu.
    anzahl = len(list((PROJEKT / "tools").glob("*.py")))
    text = bild.read_text(encoding="utf-8")
    assert f"{anzahl} Werkzeuge" in text, (
        f"das Bild nennt nicht {anzahl} Werkzeuge. "
        f"python tools/build_architekturbilder.py")
    assert not (PROJEKT / "tools" / "build_einstieg.py").exists(), (
        "build_einstieg liegt wieder unter tools/ - dort ist es nicht im "
        "Abbild (.dockerignore) und kann die ausgelieferte Seite nicht bauen")


def test_die_seite_nennt_so_viele_bretter_wie_es_gibt(werkzeug, text):
    """Die Zahl im Generator gegen ``BRETTER``, nicht gegen sich selbst.

    Bis zum 11.10.2026 stand im Generator "Drei Bretter", waehrend
    ``build_kibana.BRETTER`` vier fuehrte. Aufgefallen ist es nicht, weil
    ``test_die_abgelegte_seite_ist_nicht_aelter_als_das_release`` die Seite
    gegen ihren **Generator** haelt - und beide sagten dasselbe Falsche.
    """
    from serving.build_kibana import BRETTER

    wort = werkzeug.ZAHLWORT[len(BRETTER)].capitalize()
    kibana = next(d for d in werkzeug.dienste() if d[0] == "Kibana")
    assert kibana[3].startswith(f"{wort} Bretter"), (
        f"der Generator nennt nicht {wort.lower()} Bretter: {kibana[3][:60]}")
    assert f"{wort} Bretter" in text, (
        "docs/einstieg.html ist aelter als der Generator. "
        "python -m serving.build_einstieg")


# --------------------------------------------------------------------------
# Die Zugaenge (FR-31): je Fassung gezaehlt, und einer, der noch keiner ist
# --------------------------------------------------------------------------


def blatt(werkzeug, fassung: str) -> str:
    """Die Seite in einer Fassung, aus einem erfundenen Release.

    Die Verweise haengen nicht an den Daten, nur an der Fassung. Mit einem
    erfundenen Release prueft der Waechter sie deshalb auch auf einem Rechner
    ohne gebautes ``data/`` - und das ist der Normalfall in CI. Was aus dem
    Release kommt, prueft der Referenzstand-Waechter oben.
    """
    mass = {
        "datensaetze": [("fact_offense", 1, 2, 3)],
        "staedte": [("chicago", 1, 2, 3.0, 3.1)],
        "guete": [("chicago", 99.0, 99.0, 0.0)],
        "zeitraum": ("2021-01-01", "2026-06-30"),
        "ratenjahr": 2024,
    }
    return werkzeug.seite("2026-01-01T00-00-00Z", {}, mass, fassung)


def test_die_seite_nennt_ihre_zugaenge(werkzeug, text):
    """FR-31 verlangt die Zugaenge auf der Seite - gezaehlt, nicht geglaubt.

    Lokal sind es sechs: Elasticsearch, Kibana, seit dem 1.11.2026 das
    eigene Dashboard, DuckDB, seit dem 12.10.2026 Jupyter und seit dem
    1.11.2026 die Admin-Konsole, die bis dahin als *künftig* nicht mitzaehlte.
    Auf srv01 vier - dort ersetzt das Dashboard Elasticsearch (C-9), und seit
    dem 29.11.2026 steht Kibana aus der Google-Cloud-Probe an der Stelle von
    DuckDB. Seit dem 30.11.2026 in beiden Fassungen einer mehr: der eigene
    Grafana mit dem Betriebsblick.

    Geprueft wird beides: die Liste im Erzeuger und die abgelegte Seite. Nur
    das Erste waere ein Test des Generators gegen sich selbst - genau der
    Fehler, der "Drei Bretter" vier Tage ueberlebt hat.
    """
    server = [d[0] for d in werkzeug.dienste("server") if not werkzeug.ist_kuenftig(d)]
    assert server == ["Dashboard", "Kibana", "Jupyter", "Admin-Konsole", "Grafana"], server
    wort = werkzeug.ZAHLWORT[len(server)].capitalize()
    assert f"{wort} Zugänge" in blatt(werkzeug, "server")

    zugaenge = [d for d in werkzeug.dienste() if not werkzeug.ist_kuenftig(d)]
    namen = [d[0] for d in zugaenge]
    assert namen == ["Elasticsearch", "Kibana", "Dashboard", "DuckDB", "Jupyter",
                     "Admin-Konsole", "Grafana"], namen
    wort = werkzeug.ZAHLWORT[len(namen)].capitalize()
    assert f"{wort} Zugänge" in text, (
        f"die Seite nennt nicht {wort.lower()} Zugänge. "
        "python -m serving.build_einstieg")
    fehlend = [n for n in namen if f"<h3>{n}</h3>" not in text]
    assert not fehlend, f"keine Karte fuer: {fehlend}"


def test_die_admin_konsole_ist_ein_zugang(werkzeug, text):
    """Bis zum 1.11.2026 stand sie als *künftig* da - einen Tag, nachdem sie
    auf srv01 lief. Ein Platzhalter, der stehen bleibt, ist dieselbe falsche
    Auskunft wie ein Knopf ins Leere, nur in die andere Richtung.

    Auf dem Server verlinkt sie ihre geroutete Adresse; lokal nennt sie den
    Befehl, denn die lokale Konsole gibt ihre Adresse erst beim Start samt
    Einmal-Token aus, und ein Knopf ohne Token fuehrte auf eine Absage.
    """
    server = next(d for d in werkzeug.dienste("server") if d[0] == "Admin-Konsole")
    lokal = next(d for d in werkzeug.dienste("lokal") if d[0] == "Admin-Konsole")
    assert not werkzeug.ist_kuenftig(server) and not werkzeug.ist_kuenftig(lokal)
    assert server[1] == "https://urbancrime-admin.datenwerft.ch/", server[1]
    assert lokal[1] is None and lokal[5] == ("lokal", "python -m platform_admin serve")
    assert "künftig" not in blatt(werkzeug, "server")
    assert "künftig" not in text and "python -m platform_admin serve" in text, (
        "docs/einstieg.html ist aelter als der Generator. "
        "python -m serving.build_einstieg")


def test_kein_verweis_zeigt_ins_leere(werkzeug):
    """Jeder Verweis trifft etwas - je Fassung geprueft, nicht im Mittel.

    Die beiden Fassungen haben verschiedene Arten, ins Leere zu zeigen. Lokal
    waere es ein relativer Verweis auf ein Dokument, das es nicht gibt; auf
    dem Server waere es **jeder** relative Verweis, weil dort genau eine
    Datei ausgeliefert wird - und ein Hostname ``urbancrime-*``, zu dem keine
    Route gehoert.
    """
    router = re.findall(r"routers\.urbancrime-(\w+)\.rule: Host\(`([^`]+)`\)",
                        SRV01.read_text(encoding="utf-8"))
    geroutet = {host for _, host in router}
    assert geroutet, "keine Traefik-Router in docker-compose.srv01.yml gefunden"

    for fassung in werkzeug.FASSUNGEN:
        seite = blatt(werkzeug, fassung)
        ziele = re.findall(r'href="([^"]+)"', seite)
        relativ = [z for z in ziele if "//" not in z]
        if fassung == "server":
            assert not relativ, (
                f"die Serverfassung verweist relativ auf {relativ} - "
                "ausgeliefert wird nur diese eine Datei")
        else:
            tot = [z for z in relativ
                   if not (PROJEKT / "docs" / z.split("#")[0]).exists()]
            assert not tot, f"relativer Verweis ins Leere: {tot}"
        fremd = [z for z in ziele
                 if (m := re.match(r"https?://(urbancrime[^/]+)", z))
                 and m.group(1) not in geroutet]
        assert not fremd, (
            f"{fassung}: verweist auf {fremd}, wofuer "
            f"docker-compose.srv01.yml keine Route traegt")


def test_die_adressen_sind_umschaltbar_und_folgen_dem_muster(werkzeug):
    """Eine Variable, zwei Fassungen - und das Muster, an dem Access haengt.

    Beim Entwickeln zeigen die Verweise auf den lokalen Verbund, auf dem
    Server auf ``urbancrime-<dienst>.datenwerft.ch``. Dass es dasselbe Muster
    ist, an dem die **eine** Access-Anwendung haengt, ist der Grund dafuer,
    dass niemand eine Regel vergessen kann: ``urbancrime.datenwerft.ch`` ist
    der einzige Hostname, den es nicht deckt, und er bleibt unbesetzt.
    """
    lokal = {d[0]: d[1] for d in werkzeug.dienste("lokal")}
    server = {d[0]: d[1] for d in werkzeug.dienste("server")}
    # Seit dem 1.11.2026 (C-9) mit Absicht verschieden: Auf srv01 gibt es
    # Elasticsearch nicht mehr. Seit dem 29.11.2026 nennt die Serverfassung
    # wieder Kibana, nämlich das der Google-Cloud-Probe mit Startknopf
    # (serving.kibana_steuerung), und keine DuckDB-Karte mehr: Sie verwies
    # dort nur auf die Dokumentation im Netz.
    assert set(lokal) - set(server) == {"Elasticsearch", "DuckDB"}, (
        "die Fassungen unterscheiden sich in anderem als Elasticsearch und DuckDB")
    assert set(server) <= set(lokal)
    assert server["Kibana"] == "https://urbancrime-kibana.datenwerft.ch/app/dashboards"

    assert lokal["Kibana"].startswith("http://localhost:15601")
    assert lokal["Elasticsearch"].startswith("http://localhost:19200")
    assert lokal["Dashboard"] == "http://localhost:8050/", lokal["Dashboard"]
    # Die Portzahl, nicht nur das Praefix: 8888 ist die Vorgabe von
    # ``jupyter lab`` und steht in keiner Compose-Datei - ein verschobener
    # Port faellt sonst nirgends auf.
    assert lokal["Jupyter"] == "http://localhost:8888/lab", lokal["Jupyter"]
    for name in ("Dashboard", "Jupyter"):
        assert server[name].startswith(
            f"https://urbancrime-{name.lower()}.datenwerft.ch"), server[name]
    # Keine Karte und keine Adresse fuer Elasticsearch auf der Serverseite:
    # Bis zum 1.11.2026 stand dort die stapelinterne Adresse, und ein Satz
    # ueber den Weg dorthin waere jetzt so falsch wie ein Knopf darauf.
    seite = blatt(werkzeug, "server")
    for rest in ("<h3>Elasticsearch</h3>", "<h3>DuckDB</h3>", "elasticsearch:9200",
                 "LOOKUP JOIN"):
        assert rest not in seite, f"die Serverfassung nennt noch {rest!r}"
    assert not any(h for h in server.values()
                   if h and h.startswith("https://urbancrime.datenwerft.ch")), (
        "die Seite besetzt urbancrime.datenwerft.ch - der eine Hostname, den "
        "das Access-Muster urbancrime-* nicht deckt")


def test_die_fassung_wird_benannt_und_nicht_geraten(werkzeug):
    """Ein Tippfehler in ``--adressen`` darf keine halbe Seite ergeben."""
    with pytest.raises(ValueError):
        werkzeug.dienste("srv01")
    zerleger = werkzeug.kommandozeile()
    assert zerleger.parse_args([]).adressen == "lokal", (
        "die Vorgabe ist nicht lokal - dann stuenden in der abgelegten Seite "
        "Serveradressen")


# --------------------------------------------------------------------------
# FR-46: Die Serverwerte kommen aus der Umgebung, nicht aus dem Code
# --------------------------------------------------------------------------


def test_die_serverwerte_stehen_fuer_pipeline_und_worker_in_der_beschreibung(werkzeug):
    """Beide bauen die Startseite: die Pipeline im Datenlauf, der Worker nach
    einer Freigabe in der Konsole (``platform_admin.serving_export``)."""
    import yaml

    dienste = yaml.safe_load(SRV01.read_text(encoding="utf-8"))["services"]
    for name in ("pipeline", "worker"):
        umgebung = dienste[name]["environment"]
        fehlend = [v for v in werkzeug.SERVERWERTE if not umgebung.get(v)]
        assert not fehlend, f"{name}: {fehlend} fehlt in docker-compose.srv01.yml"


@pytest.mark.parametrize("name", ["EINSTIEG_ADRESSMUSTER", "STAPEL_COMPOSE",
                                  "STAPEL_DATENLAUF"])
def test_ohne_serverwert_bricht_die_serverfassung_mit_dem_namen_ab(werkzeug, monkeypatch, name):
    """Kein stiller Rueckfall auf die Werte von srv01 - genau den nahm FR-46
    aus dem Abbild."""
    monkeypatch.delenv(name)
    with pytest.raises(werkzeug.FehlendeServerangabe, match=name):
        blatt(werkzeug, "server")
    # Die Fassung lokal liest keinen der drei Werte.
    assert "localhost" in blatt(werkzeug, "lokal")


def test_der_aufruf_ohne_serverwert_endet_mit_exit_1(werkzeug, monkeypatch, tmp_path, capsys):
    monkeypatch.delenv("STAPEL_COMPOSE")
    ziel = tmp_path / "index.html"
    assert werkzeug.main(["--adressen", "server", "--ziel", str(ziel),
                          "--data-root", str(tmp_path / "data")]) == 1
    assert "STAPEL_COMPOSE" in capsys.readouterr().err
    assert not ziel.exists(), "abgebrochen, aber trotzdem geschrieben"


@pytest.mark.parametrize("muster", [
    "https://start.example.org",
    "https://{dienst}.example.org/{dienst}",
])
def test_das_muster_braucht_genau_einen_platzhalter(werkzeug, monkeypatch, muster):
    """Ohne Platzhalter trüge jede Karte dieselbe Adresse; mit zweien schrieb
    die Seite "Die kein Verweise", weil das Zählmuster nur am ersten teilte."""
    monkeypatch.setenv("EINSTIEG_ADRESSMUSTER", muster)
    with pytest.raises(werkzeug.FehlendeServerangabe, match="EINSTIEG_ADRESSMUSTER"):
        werkzeug.dienste("server")


def test_ein_muster_mit_zwei_platzhaltern_endet_mit_exit_1(werkzeug, monkeypatch, tmp_path, capsys):
    monkeypatch.setenv("EINSTIEG_ADRESSMUSTER", "https://{dienst}.example.org/{dienst}")
    ziel = tmp_path / "index.html"
    assert werkzeug.main(["--adressen", "server", "--ziel", str(ziel),
                          "--data-root", str(tmp_path / "data")]) == 1
    assert "EINSTIEG_ADRESSMUSTER" in capsys.readouterr().err
    assert not ziel.exists()


def test_die_serverfassung_setzt_die_werte_der_umgebung_ein(werkzeug, monkeypatch):
    """Eine andere Umgebung, eine andere Seite - und kein Rest von srv01."""
    monkeypatch.setenv("EINSTIEG_ADRESSMUSTER", "https://crime-{dienst}.example.org")
    monkeypatch.setenv("STAPEL_COMPOSE", "compose.cloud.yml")
    monkeypatch.setenv("STAPEL_DATENLAUF", "betrieb/datenlauf.sh")
    seite = blatt(werkzeug, "server")
    assert 'href="https://crime-dashboard.example.org/"' in seite
    assert 'href="https://crime-admin.example.org/"' in seite
    assert "docker compose -f compose.cloud.yml up -d\nbetrieb/datenlauf.sh delta" in seite
    assert "docker compose -f compose.cloud.yml --profile analyse up -d jupyter" in seite
    assert "<code>crime-*</code>" in seite
    for rest in ("srv01", "datenwerft", "urbancrime"):
        assert rest not in seite, f"die Serverfassung nennt noch {rest!r}"


def test_die_jupyter_karte_sagt_dass_er_erst_zu_starten_ist(werkzeug):
    """Jupyter laeuft in **keiner** Fassung von selbst.

    Lokal kennt ``docker-compose.yml`` den Dienst gar nicht (clickhouse,
    elasticsearch, kibana), und ``jupyterlab`` steht nicht in
    ``requirements.lock`` - 8888 ist die Vorgabe eines von Hand gestarteten
    ``jupyter lab``. Auf ``srv01`` haelt ein ``profiles: [analyse]`` den
    Dienst aus ``up -d`` heraus. Ein Knopf ohne diesen Satz ergaebe auf der
    dauernd ausgelieferten Seite 404 oder 502.
    """
    for fassung, wort in (("lokal", "jupyter lab"),
                          ("server", "profile analyse")):
        karte = next(d for d in werkzeug.dienste(fassung) if d[0] == "Jupyter")
        assert "Zeitweilig" in karte[3] or "Von Hand" in karte[3], (
            f"{fassung}: die Jupyter-Karte sagt nicht, dass er zu starten ist")
        assert wort in karte[3], (
            f"{fassung}: sie nennt nicht, womit - erwartet {wort!r}")


def test_die_jupyter_karte_sagt_wie_man_sich_anmeldet(werkzeug):
    """Auf dem Server genuegt die Anmeldung bei Access, seit dem 27.11.2026.

    Wer die Seite liest, sind auch die Pruefenden. Ohne den Satz suchten sie
    nach einem Token, das nur in der ``.env`` auf dem Server steht. Lokal
    gibt ``jupyter lab`` sein eigenes Token aus; dort gilt der Satz nicht.
    """
    server = next(d for d in werkzeug.dienste("server") if d[0] == "Jupyter")[3]
    lokal = next(d for d in werkzeug.dienste("lokal") if d[0] == "Jupyter")[3]
    assert "Cloudflare Access" in server and "ohne Token" in server
    assert "Cloudflare Access" not in lokal


def test_das_werkstattbuch_nennt_so_viele_dashboards_wie_es_gibt(werkzeug):
    """Dieselbe Frage fuer das Werkstattbuch - und seine Tabelle zaehlt mit.

    Bis zum 29.11.2026 stand die Kibana-Tabelle im README (2.6); sie ist mit
    dem Abschnitt ins Werkstattbuch gezogen, und der Waechter mit ihr.

    Die Einstiegsseite ist seit dem 11.10.2026 bewacht, das README war es
    nicht: Dort stand *„Vier gibt es"* mit einer vierzeiligen Tabelle, und
    beides haette veralten koennen, ohne dass etwas rot wird. Genau der Fall
    aus den Known pitfalls - dieselbe Aussage in zwei Dokumenten, ein
    Waechter nur ueber einem.

    Geprueft wird beides: das Zahlwort **und** dass die Tabelle so viele
    Zeilen hat. Ein Zahlwort allein liesse sich hochzaehlen, ohne die Zeile
    zu schreiben.
    """

    from serving.build_kibana import BRETTER

    text = (PROJEKT / "docs" / "intern" / "werkstattbuch.md").read_text(encoding="utf-8")
    wort = werkzeug.ZAHLWORT[len(BRETTER)].capitalize()
    assert f"{wort} gibt es:" in text, (
        f"das README nennt nicht '{wort} gibt es:' - "
        f"build_kibana.BRETTER fuehrt {len(BRETTER)} Bretter")

    tabelle = text[text.index(f"{wort} gibt es:"):]
    tabelle = tabelle[tabelle.index("| Dashboard | zeigt |"):]
    # Bis zur ersten Zeile, die keine Tabellenzeile mehr ist. Ein blosses
    # Filtern haette alle spaeteren Tabellen des README mitgezaehlt - beim
    # ersten Anlauf waren es 35 statt 7.
    zeilen = []
    for z in tabelle.splitlines()[2:]:
        if not z.startswith("|"):
            break
        zeilen.append(z)
    assert len(zeilen) == len(BRETTER), (
        f"die Tabelle im README hat {len(zeilen)} Zeilen, "
        f"BRETTER fuehrt {len(BRETTER)} Bretter")

    # Und jedes Brett kommt darin vor - nicht nur die richtige Anzahl.
    gelistet = " ".join(zeilen)
    fehlend = [b.titel.split(" — ")[0] for b in BRETTER
               if b.titel.split(" — ")[0] not in gelistet]
    assert not fehlend, f"im README fehlen: {fehlend}"


# --------------------------------------------------------------------------
# Die Grenzen der Aussage (FR-33)
# --------------------------------------------------------------------------

#: Die drei Grenzen, die FR-33 verlangt, als Wortgruppen. Je Grenze muessen
#: **alle** Marken in **einem** Abschnitt stehen. So gefasst, weil die
#: Formulierung frei bleiben soll, der Gegenstand aber nicht: "Erfassung ist
#: nicht Kriminalitaet, Tatort nicht Wohnort, oekologischer Fehlschluss."
GRENZEN = {
    "Erfassung ist nicht Kriminalitaet": ("Erfassung", "Kriminalität"),
    "Tatort ist nicht Wohnort": ("Tatort", "Wohnort"),
    "oekologischer Fehlschluss": ("kologisch", "Fehlschluss"),
}


def abschnitte(text: str) -> list[str]:
    """Die ``<section>``-Bloecke der Seite, je einer als Zeichenkette."""
    return re.findall(r"<section>(.*?)</section>", text, re.DOTALL)


def test_die_seite_nennt_die_drei_grenzen_der_aussage(text):
    """FR-33, und der Grund steht im Gegenstand der Arbeit.

    Die Seite zeigt eine Rate je 1'000 Einwohner und stellt zwei Staedte
    nebeneinander - die einladendste Zahl im ganzen Projekt, falsch gelesen
    zu werden. Drei Grenzen gehoeren deshalb **auf die Seite** und nicht in
    ein Dokument daneben: Erfassung ist nicht Kriminalitaet, Tatort nicht
    Wohnort, und eine Flaechenrate sagt nichts ueber die Menschen darin.

    Bis zum 18.10.2026 stand keine davon darauf. Die Zahlen waren bewacht,
    ihre Lesart nicht - und eine bewachte Zahl, die falsch gelesen wird, ist
    nicht besser als eine falsche.
    """
    fehlen = [name for name, marken in GRENZEN.items()
              if not any(all(marke in abschnitt for marke in marken)
                         for abschnitt in abschnitte(text))]
    assert not fehlen, (
        "Die Startseite nennt diese Grenzen der Aussage nicht (FR-33): "
        + ", ".join(fehlen))


def test_die_grenzen_stehen_zusammen_in_einem_abschnitt(text):
    """Verstreut zaehlt nicht.

    Drei Saetze in drei Abschnitten erfuellen den Buchstaben und nicht den
    Zweck: Wer die Raten liest, soll ihre Grenzen an einer Stelle finden und
    nicht ueber die Seite suchen muessen. Dieser Test ist der Grund, warum
    der Waechter darueber **nicht** genuegt - er allein waere auch gruen,
    wenn je ein Wort in einem anderen Abschnitt stuende.
    """
    treffer = [abschnitt for abschnitt in abschnitte(text)
               if all(any(all(marke in abschnitt for marke in marken)
                          for marken in [GRENZEN[name]])
                      for name in GRENZEN)]
    assert treffer, (
        "kein Abschnitt nennt alle drei Grenzen - sie gehoeren zusammen, "
        "sonst findet sie niemand, der gerade eine Rate liest")


def test_die_grenzen_folgen_unmittelbar_auf_die_raten(text):
    """Ort und Reihenfolge sind Teil der Aussage.

    Eine Grenze hinter dem Betriebsteil liest niemand mehr. Sie gehoert in
    den Abschnitt **direkt** nach dem, der die beiden Staedte
    nebeneinanderstellt - dort steht die Zahl, die falsch gelesen werden
    kann, und dort ist der Leser gerade.

    Geprueft wird ueber die Reihenfolge der Abschnitte und nicht ueber eine
    Ueberschrift: Wie der Abschnitt heisst, soll frei bleiben.
    """
    bloecke = abschnitte(text)
    staedte = [i for i, a in enumerate(bloecke)
               if "Chicago" in a and "Detroit" in a]
    grenzen = [i for i, a in enumerate(bloecke) if "Fehlschluss" in a]
    assert staedte and grenzen, (
        f"Staedtevergleich in {staedte}, Grenzen in {grenzen} - "
        "einer der beiden Abschnitte fehlt")
    assert grenzen[0] == staedte[0] + 1, (
        f"die Grenzen stehen als Abschnitt {grenzen[0]}, der "
        f"Staedtevergleich als {staedte[0]} - erwartet ist unmittelbar "
        "danach")


def test_die_grenzen_der_seite_sind_die_des_konzepts(text):
    """Dieselbe Aussage an zwei Stellen braucht einen Waechter ueber beide.

    `ln2_konzept.md` 11 fuehrt die Grenzen der Aussage unter *Zur
    Datengrundlage* - mit denselben drei Titeln, die jetzt auf der
    Startseite stehen. Ohne diesen Test veraltet die unbewachte von beiden:
    Am 11.10.2026 sind auf einmal acht Aussagen ueberholt gewesen, weil ein
    Waechter nur ein Dokument erfasste.

    Geprueft wird eine Richtung - **jeder Titel der Seite steht im
    Konzept**. Das Konzept darf mehr nennen (es nennt fuenf), die Seite
    nichts, was dort nicht steht. Faellt dieser Test nach einer Umformulierung
    im Konzept, gehoert `serving/build_einstieg.py` mitgezogen und die Seite
    neu gebaut; umgekehrt ist die Seite nicht der Ort, an dem eine neue
    Limitation zuerst erscheint.
    """
    konzept = PROJEKT / "docs" / "ln2_konzept.md"
    if not konzept.is_file():
        pytest.skip("docs/ln2_konzept.md fehlt")
    fett = set(re.findall(r"\*\*(.+?)\*\*", konzept.read_text(encoding="utf-8")))
    # Nur die Grenzenliste: ``dl.fakten`` oben traegt die Kennzahlen des
    # Releases und hat mit dem Konzept nichts zu tun.
    liste = re.search(r'<dl class="grenzen">(.*?)</dl>', text, re.DOTALL)
    assert liste, 'die Seite hat keine Liste <dl class="grenzen">'
    titel = re.findall(r"<dt>(.*?)</dt>", liste.group(1), re.DOTALL)
    assert titel, "die Seite nennt keine Grenzen als <dt>"
    fremd = [t for t in titel if t not in fett and f"{t}." not in fett]
    assert not fremd, (
        "diese Titel stehen auf der Startseite, aber nicht im Konzept: "
        f"{fremd} - eine Limitation entsteht im Konzept, nicht auf der Seite")


# --------------------------------------------------------------------------
# Die Gestaltung ist die des Dashboards (16.11.2026)
# --------------------------------------------------------------------------

DASHBOARD = PROJEKT / "src" / "crime" / "serving" / "dashboard" / "static"


def farbvariablen(css: str) -> dict[str, str]:
    """Die Variablen und die Schrift im ersten ``:root``-Block, Name auf Wert.

    ``font-family`` gehoert dazu: "dieselbe Schrift" ist Teil der Zusage.
    """
    block = re.search(r":root\s*\{(.*?)\}", css, re.DOTALL)
    assert block, "kein :root-Block"
    return dict(re.findall(r"(--[\w-]+|font-family)\s*:\s*([^;]+?)\s*;",
                           block.group(1)))


def test_jede_farbe_des_dashboards_steht_so_auf_der_startseite(werkzeug, text):
    """Eine Quelle fuer die Farben: ``dashboard.css``.

    Geprueft an beiden Fassungen aus dem erfundenen Release und an der
    abgelegten Seite - die abgelegte veraltet sonst unbemerkt, wenn eine
    Farbe im Dashboard wechselt.
    """
    soll = farbvariablen((DASHBOARD / "dashboard.css").read_text(encoding="utf-8"))
    assert {"--navy", "--grund", "--karte", "--blau", "font-family"} <= set(soll), soll
    for name, seite in [*((f, blatt(werkzeug, f)) for f in werkzeug.FASSUNGEN),
                        ("docs/einstieg.html", text)]:
        ist = farbvariablen(seite)
        abweichend = {k: (v, ist.get(k)) for k, v in soll.items() if ist.get(k) != v}
        assert not abweichend, f"{name}: Farben weichen vom Dashboard ab: {abweichend}"


def test_eine_geaenderte_farbe_kommt_ohne_eingriff_im_generator_an(werkzeug, monkeypatch):
    """Gelesen, nicht abgeschrieben: Wechselt das Dashboard sein Blau, traegt
    die neu gebaute Startseite es mit, und ``build_einstieg.py`` bleibt, wie
    es ist."""
    lesen = werkzeug.dashboard_datei
    echt = lesen("dashboard.css")
    geaendert = echt.replace("--blau: #2f7de1;", "--blau: #123456;")
    assert geaendert != echt, "die Probe trifft die Blauzeile nicht mehr"
    monkeypatch.setattr(werkzeug, "dashboard_datei",
                        lambda name: geaendert if name == "dashboard.css" else lesen(name))
    seite = blatt(werkzeug, "lokal")
    assert farbvariablen(seite)["--blau"] == "#123456"


def test_der_kopf_ist_der_des_dashboards(werkzeug, text):
    """Dunkelblauer Kopf, dasselbe Logo, ``Urban Crime · Start`` und rechts
    die Plakette mit dem Datum des Release (seit 29.11.2026; die Kennung
    ``approved-<hash>-<hash>`` des verwalteten Betriebs sagt dort niemandem
    etwas, sie steht im title und in der Faktentabelle)."""
    logo = re.search(r'<svg class="logo".*?</svg>',
                     (DASHBOARD / "index.html").read_text(encoding="utf-8"), re.DOTALL)
    assert logo, "das Dashboard hat kein Logo mehr"
    for name, seite, datum in [
            *((f, blatt(werkzeug, f), "01.01.2026, 00:00 UTC") for f in werkzeug.FASSUNGEN),
            ("docs/einstieg.html", text, None)]:
        kopf = re.search(r'<header class="kopf">(.*?)</header>', seite, re.DOTALL)
        assert kopf, f"{name}: kein Kopf wie im Dashboard"
        kopf = kopf.group(1)
        assert logo.group(0) in kopf, f"{name}: das Logo ist nicht das des Dashboards"
        assert re.search(r'<span class="produkt">Urban Crime</span>'
                         r'<span class="punkt">·</span>'
                         r'<span class="bereich">Start</span>', kopf), name
        stand = re.search(r'<div class="stand" title="[^"]+">Release vom <b>([^<]+)</b></div>', kopf)
        assert stand, f"{name}: keine Stand-Plakette mit dem Release"
        assert re.fullmatch(r"\d\d\.\d\d\.20\d\d, \d\d:\d\d UTC", stand.group(1)), stand.group(1)
        if datum:
            assert stand.group(1) == datum, name


def test_die_startseite_bleibt_eine_eigenstaendige_datei(werkzeug, text):
    """nginx liefert sie aus einem anderen Host aus als das Dashboard: ein
    Verweis auf ``/static/`` traefe dort nichts. Und Webschriften kommen nicht
    mehr von Google - das Dashboard nimmt die Systemschrift, die Startseite
    auch."""
    for name, seite in [*((f, blatt(werkzeug, f)) for f in werkzeug.FASSUNGEN),
                        ("docs/einstieg.html", text)]:
        for verboten in ("fonts.googleapis", "fonts.gstatic", "/static/",
                         '<link rel="stylesheet"', "<script src"):
            assert verboten not in seite, f"{name}: {verboten!r} auf der Seite"
        # Seit dem 29.11.2026 trägt die Serverfassung genau ein eingebettetes
        # Skript: Stand und Startknopf von Kibana (serving.kibana_steuerung).
        # Es lädt nichts nach und fragt nur dieselbe Adresse. Die lokale Seite
        # bleibt ohne Skript.
        erwartet = 1 if name == "server" else 0
        assert seite.count("<script") == erwartet, f"{name}: {seite.count('<script')} Skripte"


def test_die_plaketten_heissen_nicht_wie_die_marke_im_kopf(werkzeug):
    """``.marke`` ist im Dashboard Logo und Name. Hiesse eine Plakette auch
    so, erbte sie Flex, Abstand und 20 px Schrift des Kopfes."""
    seite = blatt(werkzeug, "lokal")
    assert seite.count('class="marke"') == 1, "marke steht nicht genau einmal (im Kopf)"
    assert not re.search(r'class="marke ', seite), "eine Plakette heisst noch marke"
    assert 'class="plakette ' in seite


def test_das_datum_des_release_kommt_aus_release_json(werkzeug):
    """Verwaltete Releases heissen approved-<hash>-<hash>: Das Datum steht
    nur in ``created_at_utc``. Ohne Angabe hilft eine Zeitstempel-Kennung."""
    kennung = "approved-5c2f417403944cf69df79c73dc223fa5-9c4380c9"
    assert werkzeug.release_datum({"created_at_utc": "2026-11-28T16:14:04Z"}, kennung) \
        == "28.11.2026, 16:14 UTC"
    assert werkzeug.release_datum({}, "2026-11-16T03-35-10Z") == "16.11.2026, 03:35 UTC"
    assert werkzeug.release_datum({}, kennung) == kennung
    karte = werkzeug.kibana_steuerung("https://k.example/app", kennung, "28.11.2026, 16:14 UTC")
    assert 'data-datum="28.11.2026, 16:14 UTC"' in karte



def test_die_kennzahlen_sind_als_auszug_gekennzeichnet_und_das_schema_gezaehlt(werkzeug):
    """Seit 29.11.2026: Die Tabelle der beiden Staedte zeigt ein Jahr von
    sechs und sagt das. Und die Zahl der Dimensionen kommt aus der Tabelle -
    vorher stand "vier Dimensionen" ueber einer Tabelle mit acht."""
    mass = {
        "datensaetze": [("fact_offense", 1, 2, 3), ("dim_date", 1, 2, 3),
                        ("dim_tract", 1, 2, 3), ("bridge_tract_police_area", 1, 2, 3)],
        "staedte": [("chicago", 1, 2, 3.0, 3.1)],
        "guete": [("chicago", 99.0, 99.0, 0.0)],
        "zeitraum": ("2021-01-01", "2026-06-30"),
        "ratenjahr": 2024,
    }
    seite = werkzeug.seite("2026-01-01T00-00-00Z", {}, mass, "lokal")
    assert "Ein Beispiel: die beiden Städte im Jahrgang 2024" in seite
    assert "ein Auszug für ein einziges Jahr" in seite
    assert "die Jahrgänge 2021 bis 2026" in seite
    assert "eine Faktentabelle, zwei Dimensionen und eine Brückentabelle" in seite
    assert werkzeug.dashboard_bretter() >= 5
