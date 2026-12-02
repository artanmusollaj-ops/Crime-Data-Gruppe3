"""Die Dashboards - geprueft, bevor sie jemand oeffnet.

Der Grossteil braucht kein Kibana: Ob eine Tafel anzeigbar ist, entscheidet
sich an ihrem JSON, und das ist eine reine Funktion. Kibana selbst prueft
davon **nichts** - es nimmt jedes wohlgeformte Objekt an und zeigt eine leere
Kachel, wenn ein Verweis ins Leere geht.

Drei Pruefungen fassen die laufenden Dienste an. Die wichtigste davon stellt
jede Tafel als echte Elasticsearch-Abfrage und sieht nach, ob etwas
zurueckkommt: Ein Dashboard, das sauber importiert und leer bleibt, ist bei
erzeugten Dashboards der Normalfall - hier faellt er auf.
"""

from __future__ import annotations

import json
import os

import pytest

from gold_pipeline import RATENJAHR
from serving import build_kibana as bk
from serving import load_elasticsearch as le
from serving.load_clickhouse import LadeFehler


ZAEHLEN = bk.Kennzahl("anzahl", "Delikte", "count")
FENSTER = ("2024-01-01T00:00:00.000Z", "2025-01-01T23:59:59.999Z")

#: Eine ES|QL-Abfrage, die keinen Verbund braucht - fuer die Faelle, in denen
#: nur die Form der Tafel geprueft wird und nicht der Nennerindex.
EINFACH = bk.Abfrage("FROM fact_offense | WHERE counts | STATS n = COUNT(*)",
                     (bk.Spalte("n", "Zeilen"),))

#: Ein Ausschluss, den ``EINFACH`` auch wirklich vollzieht - sonst bricht
#: schon ``Tafel.__post_init__`` ab, und die Form-Pruefungen traefen ihn
#: statt dessen, was sie pruefen wollen.
BELEGT = bk.Ausschluss("Zeilen ohne `counts`", "WHERE counts")

#: Alle Tafeln, einmal mit ihrer Brettkennung - die Grundlage der beiden
#: parametrisierten Pruefungen weiter unten.
ALLE_TAFELN = [(b.kennung, t) for b in bk.BRETTER for t in b.tafeln]
TAFELNAMEN = [f"{k}-{t.kennung}" for k, t in ALLE_TAFELN]


def lens(kennung: str, titel: str, art: str,
         kennzahl: bk.Kennzahl | None = ZAEHLEN, **merkmale) -> bk.Tafel:
    """Eine Lens-Tafel, die FR-27 erfuellt, ohne dass jeder Test es tippt.

    Seit dem 17.11.2026 entsteht keine Kachel mehr ohne Frage, Nenner und
    Ausschluesse - auch keine in einem Test, der nur das Raster prueft.
    Die Angaben hier sind die kleinsten, die ``Tafel._pruefe_fr27``
    durchlaesst: das Zeitfenster und je Eimer sein ``ohne_wert``. Was FR-27
    selbst prueft, baut seine Tafel mit ``bk.Tafel`` von Hand.
    """
    merkmale.setdefault("frage", "F")
    merkmale.setdefault("nenner", "N")
    merkmale.setdefault("ausschluesse", (bk.im_zeitfenster(),) + tuple(
        bk.ohne_wert(e) for e in merkmale.get("eimer", ())))
    return bk.Tafel(kennung, titel, art, kennzahl, **merkmale)


def brett(*tafeln: bk.Tafel) -> bk.Brett:
    return bk.Brett("probe", "Probe", "", tafeln, FENSTER)


# --------------------------------------------------------------------------
# Was gar nicht erst gebaut werden darf
# --------------------------------------------------------------------------


def test_eine_unentschiedene_art_bricht_ab():
    with pytest.raises(LadeFehler, match="nicht entschieden"):
        bk.Tafel("t", "T", "wolkendiagramm", ZAEHLEN)


def test_eine_zahl_gruppiert_nicht():
    with pytest.raises(LadeFehler, match="gruppiert nicht"):
        bk.Tafel("t", "T", "zahl", ZAEHLEN,
                 eimer=(bk.Eimer("e", "E", "terms", "reporting_city"),))


def test_ein_balken_ohne_gruppierung_bricht_ab():
    with pytest.raises(LadeFehler, match="mindestens eine"):
        bk.Tafel("t", "T", "balken", ZAEHLEN)


def test_eine_zu_breite_tafel_bricht_ab():
    with pytest.raises(LadeFehler, match="Raster"):
        bk.Tafel("t", "T", "zahl", ZAEHLEN, breite=60)


def test_ein_dashboard_ohne_zeitfenster_bricht_ab():
    """Der Fehler, der sich als leeres Dashboard tarnt."""
    ohne = bk.Brett("p", "P", "", (lens("t", "T", "zahl", ZAEHLEN),))
    with pytest.raises(LadeFehler, match="letzten 15"):
        bk.dashboard_objekt(ohne)


# --------------------------------------------------------------------------
# Die Tafel
# --------------------------------------------------------------------------


def test_gruppierungen_stehen_vor_der_kennzahl():
    tafel = lens("t", "T", "balken", ZAEHLEN,
                     eimer=(bk.Eimer("stadt", "Stadt", "terms",
                                     "reporting_city"),))
    # Lens erwartet die Eimer zuerst; andersherum wird aus dem Balken eine
    # einzige Saeule.
    assert tafel.reihenfolge == ["stadt", "anzahl"]
    assert set(tafel.reihenfolge) == set(tafel.spalten)


def test_ein_textfeld_wird_auf_dem_unterfeld_gruppiert():
    eimer = bk.Eimer("t", "Text", "terms", "source_offense_description",
                     unterfeld_keyword=True)
    # Auf ``text`` laesst sich nicht gruppieren - die Tafel bliebe leer.
    assert eimer.feldname == "source_offense_description.keyword"
    assert eimer.aggregation["terms"]["field"].endswith(".keyword")


def test_nach_schluessel_sortiert_heisst_in_beiden_darstellungen_dasselbe():
    eimer = bk.Eimer("s", "Stunde", "terms", "hour_of_day", 24,
                     ordnung="schluessel")
    lens = eimer.lens_spalte("anzahl")
    assert lens["params"]["orderBy"]["type"] == "alphabetical"
    assert lens["params"]["orderDirection"] == "asc"
    assert eimer.aggregation["terms"]["order"] == {"_key": "asc"}


def test_nach_anzahl_sortiert_zeigt_auf_die_kennzahl():
    eimer = bk.Eimer("d", "Delikt", "terms", "nibrs_code", 15)
    lens = eimer.lens_spalte("anzahl")
    assert lens["params"]["orderBy"] == {"type": "column", "columnId": "anzahl"}
    assert eimer.aggregation["terms"]["order"] == {"_count": "desc"}


def test_unique_count_setzt_seine_genauigkeit_selbst():
    """``cardinality`` schaetzt - und sagt es der Kachel nicht."""
    kz = bk.Kennzahl("t", "Tracts", "unique_count", "tract_geoid")
    assert kz.aggregation["cardinality"]["precision_threshold"] == bk.GENAUIGKEIT


def test_count_ist_keine_aggregation():
    # Elasticsearch liefert die Zeilenzahl als doc_count mit; eine eigene
    # Aggregation dafuer waere Unsinn.
    assert ZAEHLEN.aggregation is None
    assert lens("t", "T", "zahl", ZAEHLEN).aggregation == {"size": 0}


def test_die_aggregation_verschachtelt_in_der_reihenfolge_der_eimer():
    tafel = lens("t", "T", "balken", ZAEHLEN, eimer=(
        bk.Eimer("monat", "Monat", "date_histogram", "occurred_at_utc"),
        bk.Eimer("stadt", "Stadt", "terms", "reporting_city")))
    aggs = tafel.aggregation["aggs"]
    assert set(aggs) == {"monat"}
    assert set(aggs["monat"]["aggs"]) == {"stadt"}


# --------------------------------------------------------------------------
# Was Kibana nicht prueft
# --------------------------------------------------------------------------


def test_eine_spalte_die_niemand_anzeigt_faellt_auf():
    """Der Fehler, den Kibana wortlos durchlaesst.

    Ein XY-Diagramm zeigt genau einen Gruppierungs- und einen
    Aufteilungsverweis. Eine dritte Gruppierung liegt dann in den Spalten,
    wird aber nirgends verwendet - die Kachel erscheint, ohne sie zu zeigen.
    """
    tafel = lens("t", "T", "balken", ZAEHLEN, eimer=(
        bk.Eimer("a", "A", "terms", "reporting_city"),
        bk.Eimer("b", "B", "terms", "mapping_status"),
        bk.Eimer("c", "C", "terms", "geo_status")))
    with pytest.raises(LadeFehler, match="nicht verwendet"):
        bk.pruefe_tafel(tafel)


@pytest.mark.parametrize("brettname,tafel", ALLE_TAFELN, ids=TAFELNAMEN)
def test_jede_echte_tafel_zeigt_alles_was_sie_traegt(brettname, tafel):
    """Gilt fuer beide Sorten Tafel, und zwar aus demselben Grund.

    Eine Lens-Tafel traegt ihre Spalten als ``Kennzahl`` und ``Eimer``, eine
    ES|QL-Tafel als die Spalten, die ihre Abfrage liefert. In beiden Faellen
    fragt ``pruefe_tafel`` dasselbe: Zeigt die Darstellung jede Spalte an,
    die die Tafel mitbringt? Eine, die niemand anzeigt, ist in Kibana nicht
    sichtbar und faellt dort auch nicht auf.
    """
    bk.pruefe_tafel(tafel)
    assert tafel.ist_esql == (tafel.abfrage is not None), brettname


# --------------------------------------------------------------------------
# ES|QL - die Tafeln, die rechnen
# --------------------------------------------------------------------------


def test_eine_esql_tafel_ohne_abfrage_bricht_ab():
    with pytest.raises(LadeFehler, match="braucht eine Abfrage"):
        bk.Tafel("t", "T", "esql_tabelle", frage="F", ausschluesse=(BELEGT,))


def test_eine_lens_tafel_mit_abfrage_bricht_ab():
    """Sonst stuende die Abfrage da und niemand stellte sie."""
    with pytest.raises(LadeFehler, match="bliebe unbenutzt"):
        bk.Tafel("t", "T", "zahl", ZAEHLEN, abfrage=EINFACH)


def test_eine_esql_tafel_mit_kennzahl_bricht_ab():
    with pytest.raises(LadeFehler, match="zweite Beschreibung"):
        bk.Tafel("t", "T", "esql_tabelle", ZAEHLEN, abfrage=EINFACH,
                 frage="F", ausschluesse=(BELEGT,))


def test_eine_lens_tafel_ohne_kennzahl_bricht_ab():
    with pytest.raises(LadeFehler, match="braucht eine Kennzahl"):
        bk.Tafel("t", "T", "zahl")


def test_eine_esql_tafel_ohne_frage_oder_ausschluesse_bricht_ab():
    """FR-27 als Bedingung des Bauens, nicht als gute Absicht."""
    with pytest.raises(LadeFehler, match="ohne 'frage'"):
        bk.Tafel("t", "T", "esql_tabelle", abfrage=EINFACH, nenner="N",
                 ausschluesse=(BELEGT,))
    with pytest.raises(LadeFehler, match="ohne 'nenner'"):
        bk.Tafel("t", "T", "esql_tabelle", abfrage=EINFACH, frage="F",
                 ausschluesse=(BELEGT,))
    with pytest.raises(LadeFehler, match="ohne 'ausschluesse'"):
        bk.Tafel("t", "T", "esql_tabelle", abfrage=EINFACH, frage="F",
                 nenner="N")


def test_eine_lens_tafel_ohne_frage_nenner_oder_ausschluss_bricht_ab():
    """Seit dem 17.11.2026 gilt FR-27 auch fuer Lens."""
    zeit = (bk.im_zeitfenster(),)
    with pytest.raises(LadeFehler, match="ohne 'frage'"):
        bk.Tafel("t", "T", "zahl", ZAEHLEN, nenner="N", ausschluesse=zeit)
    with pytest.raises(LadeFehler, match="ohne 'nenner'"):
        bk.Tafel("t", "T", "zahl", ZAEHLEN, frage="F", ausschluesse=zeit)
    with pytest.raises(LadeFehler, match="ohne 'ausschluesse'"):
        bk.Tafel("t", "T", "zahl", ZAEHLEN, frage="F", nenner="N")


def test_ein_lens_ausschluss_ohne_beleg_im_filter_bricht_ab():
    """Der Ausschluss "weitere Delikte desselben Falls" ohne ``counts_case``.

    Genau der Fehler vom 17.11.2026, nur andersherum: Die Kachel saehe aus,
    als zaehle sie Faelle, und zaehlte Taten.
    """
    with pytest.raises(LadeFehler, match="vollzieht ihn aber nicht"):
        bk.Tafel("t", "T", "zahl", ZAEHLEN, frage="F", nenner="N",
                 ausschluesse=(bk._WEITERE_DELIKTE_DES_FALLS,))
    # Mit dem Filter entsteht sie.
    bk.Tafel("t", "T", "zahl", ZAEHLEN, frage="F", nenner="N",
             filter="counts_case: true",
             ausschluesse=(bk._WEITERE_DELIKTE_DES_FALLS,))


@pytest.mark.parametrize("beleg", ["", "   "])
def test_ein_leerer_beleg_wird_abgelehnt(beleg):
    """``"" in text`` ist immer wahr - ein leerer Beleg belegte alles."""
    with pytest.raises(LadeFehler, match="ohne Beleg"):
        bk.Ausschluss("Zeilen ohne irgendwas", beleg)


def test_ein_lens_beleg_muss_gleich_sein_nicht_enthalten():
    """``counts`` steht in ``counts_case: true``, vollzieht aber nichts."""
    with pytest.raises(LadeFehler, match="vollzieht ihn aber nicht"):
        bk.Tafel("t", "T", "zahl", ZAEHLEN, frage="F", nenner="N",
                 filter="counts_case: true",
                 ausschluesse=(bk.Ausschluss("Teilfaelle", "counts"),))
    # Dasselbe fuer einen Eimer: "nibrs_code" steht in
    # "terms(nibrs_code, 15)", nennt aber die Groesse nicht.
    eimer = bk.Eimer("code", "Code", "terms", "nibrs_code", 15)
    with pytest.raises(LadeFehler, match="vollzieht ihn aber nicht"):
        bk.Tafel("t", "T", "balken", ZAEHLEN, eimer=(eimer,), frage="F",
                 nenner="N", ausschluesse=(
                     bk.ohne_wert(eimer),
                     bk.Ausschluss("Delikte ohne Code (15)", "nibrs_code")))


def test_jeder_eimer_nennt_was_er_weglaesst():
    """Zeilen ohne den gruppierten Wert - und bei ``terms`` die obersten N."""
    eimer = bk.Eimer("code", "Code", "terms", "nibrs_code", 15)
    with pytest.raises(LadeFehler, match="kein Ausschluss nennt es"):
        bk.Tafel("t", "T", "balken", ZAEHLEN, eimer=(eimer,), frage="F",
                 nenner="N", ausschluesse=(bk.im_zeitfenster(),))
    # Belegt, aber ohne die Groesse im Text: "die haeufigsten NIBRS-Codes"
    # liest sich sonst als alle.
    with pytest.raises(LadeFehler, match="nennt die Zahl nicht"):
        bk.Tafel("t", "T", "balken", ZAEHLEN, eimer=(eimer,), frage="F",
                 nenner="N", ausschluesse=(
                     bk.Ausschluss("Delikte ohne Code", eimer.beleg),))
    tafel = bk.Tafel("t", "T", "balken", ZAEHLEN, eimer=(eimer,), frage="F",
                     nenner="N", ausschluesse=(bk.ohne_wert(eimer),))
    assert "15" in tafel.erlaeuterung


def test_ein_filter_steht_nur_an_einer_lens_tafel():
    with pytest.raises(LadeFehler, match="nur fuer Lens"):
        bk.Tafel("t", "T", "esql_tabelle", abfrage=EINFACH, frage="F",
                 nenner="N", ausschluesse=(BELEGT,),
                 filter="counts_case: true")


@pytest.mark.parametrize("kql", [
    "counts_case:true", "counts_case: true or arrest: true",
    "nibrs_family: 13", "not counts_case: true", "geo_status: inside*"])
def test_ein_filter_ausserhalb_der_nachpruefbaren_form_bricht_ab(kql):
    """Nur ``feld: true|false|"wert"`` - das laesst sich exakt nachpruefen."""
    with pytest.raises(LadeFehler, match="nicht die Form"):
        lens("t", "T", "zahl", filter=kql)


def test_ein_filter_wird_exakt_uebersetzt():
    tafel = lens("t", "T", "zahl",
                 filter='counts_case: true and reporting_city: "detroit"')
    assert tafel.filter_abfrage == {"bool": {"filter": [
        {"term": {"counts_case": True}},
        {"term": {"reporting_city": "detroit"}}]}}


def test_eine_rate_ohne_nenner_oder_jahr_bricht_ab():
    """Die Zahl, die nichts bedeutet: 500,7 statt 94,5.

    Sechs Jahrgaenge Zaehler auf einem Jahr Nenner. Die Abfrage wirft dabei
    nichts, das Ergebnis sieht aus wie eine Rate - deshalb ist das Jahr eine
    Bedingung und keine Empfehlung.
    """
    mit_rate = bk.Abfrage(
        "FROM fact_offense | WHERE counts | EVAL rate = 1.0 | KEEP rate",
        (bk.Spalte("rate", "Rate", ist_rate=True),))
    with pytest.raises(LadeFehler, match="Nenner und ihr Jahr"):
        bk.Tafel("t", "T", "esql_tabelle", abfrage=mit_rate, frage="F",
                 ausschluesse=(BELEGT,), jahr=RATENJAHR)
    with pytest.raises(LadeFehler, match="Nenner und ihr Jahr"):
        bk.Tafel("t", "T", "esql_tabelle", abfrage=mit_rate, frage="F",
                 ausschluesse=(BELEGT,), nenner="N")


def test_ein_verbund_auf_einen_index_ohne_lookup_modus_bricht_ab():
    """Der Fehler, den sonst erst der Leser der Kachel sieht.

    ``LOOKUP JOIN`` verlangt ``index.mode: lookup`` am rechten Index.
    Elasticsearch antwortet sonst mit *„Lookup Join requires a single lookup
    mode index"* - beim Oeffnen des Dashboards, nicht beim Bauen.
    """
    standard = next(i.name for i in le.INDIZES if not i.nachschlag)
    with pytest.raises(LadeFehler, match="lookup"):
        bk.Abfrage(f"FROM fact_offense | LOOKUP JOIN {standard} ON geoid",
                   (bk.Spalte("n", "N"),))


def test_ein_verbund_auf_einen_unbekannten_index_bricht_ab():
    with pytest.raises(LadeFehler, match="kein geladener Index"):
        bk.Abfrage("FROM fact_offense | LOOKUP JOIN gibt_es_nicht ON geoid",
                   (bk.Spalte("n", "N"),))


def test_ein_kleingeschriebener_verbund_faellt_nicht_durch():
    """ES|QL nimmt ``lookup join`` an - der Waechter muss es auch lesen.

    Nachgestellt am 11.10.2026: Mit einem Muster nur fuer Grossbuchstaben
    entstand die kleingeschriebene Fassung **ohne Fehler** und meldete
    ``nachschlagindizes == ()``. Derselbe unbekannte Index wurde gross
    geschrieben sauber abgelehnt - die Pruefung liess sich also durch
    Kleinschreibung umgehen.
    """
    klein = "FROM fact_offense | lookup join gibt_es_nicht on geoid"
    with pytest.raises(LadeFehler, match="kein geladener Index"):
        bk.Abfrage(klein, (bk.Spalte("n", "N"),))

    standard = next(i.name for i in le.INDIZES if not i.nachschlag)
    with pytest.raises(LadeFehler, match="lookup"):
        bk.Abfrage(f"FROM fact_offense | lookup join {standard} on geoid",
                   (bk.Spalte("n", "N"),))


def test_ein_ausschluss_ohne_beleg_in_der_abfrage_bricht_ab():
    """Der Fehler, den drei Kacheln mit einem geteilten Tupel hatten.

    Die Stadtkachel nannte *„Tracts ohne Einwohner"*, waehrend ihre Abfrage
    sie mitzaehlt - 1'447 Chicagoer und 361 Detroiter Taten. Die Zahl war
    richtig, der Text war falsch, und kein Test sah hin.
    """
    with pytest.raises(LadeFehler, match="vollzieht ihn aber nicht"):
        bk.Tafel("t", "T", "esql_tabelle", abfrage=EINFACH, frage="F",
                 nenner="N", ausschluesse=(bk.Ausschluss("Tracts ohne Einwohner",
                                             "population > 0"),))


def test_der_nachschlagindex_wird_aus_der_abfrage_gelesen():
    """Keine zweite Liste neben der Abfrage - die veraltete still."""
    assert bk.RATE_JE_STADT.nachschlagindizes == ("dim_tract_acs",)
    assert le.NACH_NAME["dim_tract_acs"].nachschlag is True


def test_eine_esql_tafel_hat_keine_search_aggregation():
    """Sie wirft, statt ``{"size": 0}`` zu liefern.

    Eine leere Aggregation waere der gefaehrlichere Weg:
    ``test_jede_tafel_bekommt_auch_wirklich_daten`` stellte sie, bekaeme
    Treffer und winkte die Kachel als "zeigt Daten" durch, ohne dass ihre
    Abfrage je gelaufen waere.
    """
    # Gesucht und nicht gezaehlt: ``BRETTER[-1].tafeln[0]`` war bis zum
    # 14.10.2026 eine ES|QL-Tafel und ist seit den drei neuen Brettern ein
    # Balken. Der Test lief weiter, haette aber nichts mehr geprueft.
    tafel = next(t for b in bk.BRETTER for t in b.tafeln if t.ist_esql)
    with pytest.raises(LadeFehler, match="_query"):
        tafel.aggregation


@pytest.mark.parametrize("brettname,tafel", ALLE_TAFELN, ids=TAFELNAMEN)
def test_jede_kachel_nennt_frage_nenner_und_ausschluesse(brettname, tafel):
    """FR-27 - fuer jede Kachel, Lens, ES|QL und Karte.

    Bis zum 17.11.2026 galt dieser Waechter nur fuer ES|QL und Karten; fuer
    die Lens-Kacheln hielt er die Rueckstellung fest (``assert not
    tafel.frage``). Dabei fiel auf, dass drei davon "Faelle" hiessen und
    Taten zaehlten. Jetzt verlangt er fuer jede Kachel, was im
    Informationsfeld stehen muss: Frage, Nenner, "Nicht enthalten: …".
    """
    woher = f"{brettname}/{tafel.kennung}"
    assert tafel.frage and tafel.nenner and tafel.ausschluesse, woher
    assert tafel.erlaeuterung.startswith("Frage: "), woher
    assert "Nenner: " in tafel.erlaeuterung, woher
    assert "Nicht enthalten:" in tafel.erlaeuterung, woher
    if tafel.ist_karte:
        # Eine Karte hat keine Abfrage, in der ein Beleg stehen koennte -
        # ihre Pflicht ist dafuer strenger: Nenner und Jahr sind nicht
        # optional, ``_pruefe_karte`` laesst sie sonst nicht entstehen.
        assert tafel.nenner and tafel.jahr, brettname
        return
    # Jede Kachel nennt **ihre eigenen** Ausschluesse: Was dasteht, muss
    # diese Kachel auch vollziehen - die Abfrage einer ES|QL-Tafel, der
    # Filter, ein Eimer oder das Zeitfenster einer Lens-Tafel. Ein geteiltes
    # Tupel ueber drei Kacheln liess die Stadtkachel einen Ausschluss
    # fuehren, den sie nicht macht.
    for ausschluss in tafel.ausschluesse:
        if tafel.ist_esql:
            assert ausschluss.beleg in tafel.abfrage.esql, (
                f"{woher}: '{ausschluss.text[:40]}…' steht im Text, "
                f"'{ausschluss.beleg}' aber nicht in der Abfrage")
        else:
            # Hier hergeleitet und nicht aus ``tafel.belegstellen``: Ein
            # Waechter, der die Liste des geprueften Codes uebernimmt,
            # wiederholt dessen Fehler.
            assert ausschluss.beleg in _erwartete_belege(tafel), (
                f"{woher}: '{ausschluss.text[:40]}…' steht im Text, "
                f"'{ausschluss.beleg}' ist aber weder ein Filterteil noch "
                f"ein Eimer noch das Zeitfenster")
    if tafel.zeigt_rate:
        assert tafel.nenner, f"{woher}: Rate ohne Nenner"
        assert tafel.jahr == RATENJAHR
        # Der Hinweis, den die Rate fuer 2025 und 2026 braucht: Es gibt
        # kein neueres ACS, der Nenner bleibt der von 2024.
        for spaeter in (RATENJAHR + 1, RATENJAHR + 2):
            assert str(spaeter) in tafel.nenner, (
                f"{tafel.kennung}: der Nenner sagt nicht, was fuer "
                f"{spaeter} gilt")


def _erwartete_belege(tafel: bk.Tafel) -> set[str]:
    """Wo eine Lens-Kachel etwas weglaesst - unabhaengig vom Code gerechnet.

    Die Teile des KQL-Filters, je Eimer "terms(feld, N)" oder
    "date_histogram(feld)", die gezaehlte Spalte und das Zeitfenster.
    """
    belege = {f"zeitfenster({bk.ZEITFELD})"}
    if tafel.filter:
        belege |= {t.strip() for t in tafel.filter.split(" and ")}
    for e in tafel.eimer:
        feld = f"{e.feld}.keyword" if e.unterfeld_keyword else e.feld
        belege.add(f"terms({feld}, {e.groesse})" if e.operation == "terms"
                   else f"date_histogram({feld})")
    if tafel.kennzahl.feld:
        belege.add(f"{tafel.kennzahl.operation}({tafel.kennzahl.feld})")
    return belege


LENS_TAFELN = [(k, t) for k, t in ALLE_TAFELN
               if not (t.ist_esql or t.ist_karte)]
LENS_NAMEN = [f"{k}-{t.kennung}" for k, t in LENS_TAFELN]


def test_es_sind_achtzehn_lens_kacheln():
    """Die Zahl aus dem Plan - damit keine still aus dem Waechter faellt."""
    assert len(LENS_TAFELN) == 18


@pytest.mark.parametrize("brettname,tafel", LENS_TAFELN, ids=LENS_NAMEN)
def test_eine_reine_zaehlung_sagt_dass_erst_die_rate_vergleicht(brettname,
                                                                 tafel):
    """Der Nenner einer Zaehlung ist "keiner" - und das allein reicht nicht.

    Chicago ist die groessere Stadt und liegt absolut fast ueberall vorn.
    Wer zwei absolute Zahlen nebeneinander sieht, vergleicht sie trotzdem;
    der Vorbehalt sagt, dass erst die Rate das darf. Ein Anteil dagegen hat
    einen Nenner, und der muss das Ganze nennen, nicht "keiner".
    """
    woher = f"{brettname}/{tafel.kennung}"
    if tafel.art in ("ring", "anteilsbalken"):
        assert tafel.nenner != bk._ZAEHLUNG, (
            f"{woher}: ein Anteil hat einen Nenner - das Ganze, auf das er "
            f"sich bezieht")
        # Ein Ring und ein gestapelter Balken rechnen ueber das, was sie
        # zeigen - die obersten N. Das Ganze ist also "die N haeufigsten".
        groessen = {str(e.groesse) for e in tafel.eimer
                    if e.feld == "nibrs_family"}
        assert any(g in tafel.nenner for g in groessen), (
            f"{woher}: der Nenner nennt nicht, über wie viele Familien der "
            f"Anteil rechnet")
        return
    assert tafel.nenner == bk._ZAEHLUNG, woher
    assert bk._ERST_DIE_RATE in tafel.vorbehalte, (
        f"{woher}: eine absolute Zahl ohne den Hinweis, dass erst die Rate "
        f"die Staedte vergleichbar macht")


@pytest.mark.parametrize("brettname,tafel", ALLE_TAFELN, ids=TAFELNAMEN)
def test_jede_absolute_zahl_sagt_dass_erst_die_rate_vergleicht(brettname,
                                                                tafel):
    """Fuer jede Art, nicht nur Lens - und am Anfang des Nenners erkannt.

    "Tracts ohne Einwohner" und die Heatmap sind ES|QL-Zaehlungen und
    trugen den Vorbehalt bis zur Review vom 17.11.2026 nicht, weil der
    Waechter nur Lens-Kacheln und nur den wortgleichen Nenner ansah.
    """
    if not tafel.nenner.startswith(bk._ZAEHLUNG):
        return
    assert bk._ERST_DIE_RATE in tafel.vorbehalte, (
        f"{brettname}/{tafel.kennung}: eine absolute Zahl ohne den Hinweis, "
        f"dass erst die Rate die Staedte vergleichbar macht")


@pytest.mark.parametrize("brettname,tafel", ALLE_TAFELN, ids=TAFELNAMEN)
def test_jede_kachel_die_faelle_nennt_zaehlt_faelle(brettname, tafel):
    """Der Fund vom 17.11.2026: "Faelle" im Titel, Taten in der Zahl.

    Drei Lens-Kacheln hiessen "Fälle …" und zaehlten jede Zeile von
    ``fact_offense``; der Lens-Zustand trug ``"query": ""``, und das Brett
    Zeitverlauf versprach in seiner Beschreibung ausdruecklich Faelle. Eine
    Kachel, die "Fälle" nennt, filtert seither ``counts_case`` - im
    KQL-Filter, in der ES|QL-Abfrage, oder (Karte) ueber die Rate der
    Fallebene.
    """
    if "Fälle" not in tafel.titel:
        return
    woher = f"{brettname}/{tafel.kennung}"
    if tafel.ist_karte:
        assert "fall" in bk.KARTE_FELD, (
            f"{woher}: die Karte nennt Fälle und faerbt nach "
            f"'{bk.KARTE_FELD}'")
    elif tafel.ist_esql:
        assert "counts_case" in tafel.abfrage.esql, woher
    else:
        assert "counts_case: true" in tafel.filter, (
            f"{woher}: der Titel nennt Fälle, der Filter "
            f"'{tafel.filter}' zaehlt Taten")
        assert tafel.kennzahl.beschriftung == "Fälle", (
            f"{woher}: die Achse heisst "
            f"'{tafel.kennzahl.beschriftung}', gezaehlt werden Faelle")
        assert bk._WEITERE_DELIKTE_DES_FALLS in tafel.ausschluesse, woher


@pytest.mark.parametrize("brettname,tafel", LENS_TAFELN, ids=LENS_NAMEN)
def test_eine_lens_kachel_zaehlt_keine_rate(brettname, tafel):
    """Der Vintage-Hinweis fuer 2025 und 2026 gilt fuer Raten (FR-27).

    Lens-Kacheln brauchen ihn nicht, weil keine eine Rate zeigt. Das ist
    eine Zusage, keine Beobachtung: Zaehlte eine Lens-Kachel ein Feld mit
    ``rate``, stuende eine Rate ohne Nenner und ohne Jahr auf dem Brett -
    ``Tafel`` prueft Nenner und Jahr nur fuer ES|QL und Karten.
    """
    felder = [e.feld for e in tafel.eimer]
    if tafel.kennzahl.feld:
        felder.append(tafel.kennzahl.feld)
    felder += [f for f, _ in bk.filterbedingungen(tafel.filter)] \
        if tafel.filter else []
    assert not [f for f in felder if "rate" in f], (
        f"{brettname}/{tafel.kennung}: {felder}")
    assert not tafel.zeigt_rate


@pytest.mark.parametrize("brettname,tafel", LENS_TAFELN, ids=LENS_NAMEN)
def test_der_filter_steht_im_lens_zustand(brettname, tafel):
    """Im Zustand der Kachel, nicht als Panel-Filter am Brett.

    Ein Panel-Filter ginge verloren, sobald jemand die Kachel im Editor
    oeffnet. Und die Abfrage, mit der die Pruefung gegen Elasticsearch die
    Kachel stellt, traegt denselben Filter.
    """
    zustand = bk.lens_objekt(tafel, brettname)["attributes"]["state"]
    assert zustand["query"] == {"language": "kuery", "query": tafel.filter}
    assert zustand["filters"] == []
    if tafel.filter:
        assert tafel.aggregation["query"] == tafel.filter_abfrage
    else:
        assert "query" not in tafel.aggregation
    assert bk.lens_objekt(tafel, brettname)["attributes"]["description"] \
        == tafel.erlaeuterung


def test_je_jahrgang_sagt_warum_es_nicht_die_startseite_ist():
    """Die Startseite nennt 251'482 / 79'614, die Kachel mehr.

    Beides stimmt: Die Startseite zaehlt nur Faelle in Tracts der Stadt,
    die Kachel zaehlt nach ``reporting_city``. Ohne den Vorbehalt haelt
    jemand, der beide liest, eine von beiden fuer falsch.
    """
    brett = next(b for b in bk.BRETTER if b.kennung == "crime-zeitverlauf")
    tafel = next(t for t in brett.tafeln if t.kennung == "je_jahr")
    assert bk._NACH_MELDESTADT in tafel.vorbehalte
    assert "Startseite" in bk._NACH_MELDESTADT
    # Der Jahrgang ist das lokale Tatdatum, wie in ``dim_date``.
    assert tafel.eimer[0].feld == "date"


def test_die_rate_steht_im_dashboard_und_nicht_woanders():
    """Die Beschreibung des Ueberblicks sagte das Gegenteil.

    Bis zum 11.10.2026 stand dort, die Rate je 1'000 Einwohner stehe *„in
    der DuckDB-Auswertung, nicht hier"* - waehrend
    ``test_die_rate_je_1000_einwohner_ist_aus_elasticsearch_allein_rechenbar``
    das Gegenteil zusicherte. Eine der beiden Aussagen musste fallen.
    """
    ueberblick = next(b for b in bk.BRETTER if b.kennung == "crime-ueberblick")
    assert "nicht hier" not in ueberblick.beschreibung
    raten = [b for b in bk.BRETTER if any(t.zeigt_rate for t in b.tafeln)]
    assert raten, "kein Brett traegt eine Rate"
    # Seit dem 14.10.2026 sind es zwei: das Ratenbrett und die Karte. Die
    # Zahl ist nicht der Punkt - der Punkt ist, dass **jedes** Brett mit
    # einer Rate sein Bezugsjahr nennt. Eine Rate ohne Jahr ist keine
    # (sechs Jahrgaenge auf einen Jahresnenner ergeben 500,7 je 1'000).
    ohne_jahr = [b.kennung for b in raten
                 if str(RATENJAHR) not in b.beschreibung]
    assert not ohne_jahr, f"{ohne_jahr} zeigen eine Rate ohne Bezugsjahr"


@pytest.mark.parametrize("brettname,tafel", ALLE_TAFELN, ids=TAFELNAMEN)
def test_jede_ratenkachel_nennt_die_abweichung_zu_den_dokumenten(brettname,
                                                                 tafel):
    """E5 gehoert dorthin, wo die Zahl steht - nicht nur aufs Brett.

    Das Dashboard stellt die Fallebene voran, die Abgabedokumente fuehren
    die Tatebene. Wer eine Kachel einzeln oeffnet oder ihr Informationsfeld
    liest, sieht die Brettbeschreibung nicht; der Hinweis muss deshalb an
    der Kachel haengen. ``deferred-work.md`` stuetzt sich ausdruecklich
    darauf, dass er dort steht.
    """
    if not tafel.zeigt_rate:
        return
    hinweis = " ".join(tafel.vorbehalte)
    assert "Tatebene" in hinweis and "Fallebene" in hinweis, (
        f"{brettname}/{tafel.kennung}: die Kachel sagt nicht, dass die "
        f"Dokumente die Tatebene fuehren")
    # Und sie sagt **warum**, nicht nur **dass**. Bis zum 11.10.2026 stand
    # dort, beide Masse seien zwei Lesarten derselben Daten - das ist zu
    # freundlich: Chicago erfasst je Fall nur das schwerste Delikt, Detroit
    # jedes (``docs/feldkatalog.md``, ``counts_case``). Ein Vergleich auf der
    # Tatebene misst damit den Erfassungsunterschied mit. Ohne diesen Grund
    # liest sich die Tatebene wie eine gleichwertige zweite Lesart, und genau
    # das ist sie nicht.
    for wort in ("schwerste", "jedes"):
        assert wort in hinweis, (
            f"{brettname}/{tafel.kennung}: der Vorbehalt nennt nicht, dass "
            f"Chicago je Fall nur das schwerste Delikt erfasst und Detroit "
            f"jedes - ohne das steht die Tatebene als gleichwertig daneben")
    # Keine festen Raten im Kacheltext: Eine Zahl, die hier steht, misst
    # beim naechsten Release niemand nach - die Regel steht im Modul selbst.
    assert "133,1" not in tafel.erlaeuterung
    assert "124,6" not in tafel.erlaeuterung


# --------------------------------------------------------------------------
# Das Raster
# --------------------------------------------------------------------------


def test_kachel_um_kachel_ohne_ueberlappung():
    tafeln = tuple(lens(f"t{i}", "T", "zahl", ZAEHLEN, breite=24, hoehe=8)
                   for i in range(4))
    gitter = bk.raster(tafeln)
    assert [(g["x"], g["y"]) for g in gitter] == [
        (0, 0), (24, 0), (0, 8), (24, 8)]


def test_die_zeilenhoehe_richtet_sich_nach_der_hoechsten_kachel():
    """Sonst schiebt Kibana ueberlappende Kacheln beim Oeffnen umeinander."""
    tafeln = (lens("a", "A", "zahl", ZAEHLEN, breite=24, hoehe=8),
              lens("b", "B", "zahl", ZAEHLEN, breite=24, hoehe=20),
              lens("c", "C", "zahl", ZAEHLEN, breite=24, hoehe=8))
    assert bk.raster(tafeln)[2]["y"] == 20


def test_keine_kachel_ragt_ueber_das_raster_hinaus():
    for b in bk.BRETTER:
        for platz in bk.raster(b.tafeln):
            assert platz["x"] + platz["w"] <= bk.RASTER, b.kennung


# --------------------------------------------------------------------------
# Die erzeugten Objekte
# --------------------------------------------------------------------------


def test_die_datenansicht_zeigt_auf_den_alias():
    """Nicht auf einen Release-Index - sonst zeigen die Dashboards auf einen
    Stand, den der naechste Ladelauf stehen laesst."""
    ansicht = bk.datenansicht()
    assert ansicht["attributes"]["title"] == "fact_offense"
    assert "2026" not in ansicht["attributes"]["title"]
    assert ansicht["attributes"]["timeFieldName"] == "occurred_at_utc"


def test_jede_tafel_verweist_auf_die_datenansicht():
    for b in bk.BRETTER:
        for tafel in b.tafeln:
            if tafel.ist_karte:
                # Eine Karte haengt an **zwei** Ansichten, und beide ohne
                # Zeitfeld: Umriss und Rate tragen keines, und das feste
                # Zeitfenster des Bretts filterte sonst jede Flaeche weg.
                verweise = bk.karte_objekt(tafel, b.kennung)["references"]
                assert [v["id"] for v in verweise] == [
                    bk.ANSICHT_FLAECHEN, bk.ANSICHT_RATEN]
                continue
            verweise = bk.lens_objekt(tafel, b.kennung)["references"]
            assert [v["id"] for v in verweise] == [bk.ANSICHT]
            assert verweise[0]["name"].endswith(tafel.schicht)


def test_alle_kennungen_sind_eindeutig():
    """Drei Bretter haben je eine Tafel ``gesamt``, zwei davon heissen
    verschieden. Ohne den Brettnamen in der Kennung ueberschrieb das letzte
    Anlegen die anderen, und ein Brett trug den Titel eines fremden."""
    alle = bk.objekte(_mit_fenster())
    kennungen = [(o["type"], o["id"]) for o in alle]
    assert len(kennungen) == len(set(kennungen))


def test_die_verweise_des_dashboards_zeigen_auf_vorhandene_tafeln():
    alle = bk.objekte(_mit_fenster())
    assert bk.pruefe_verweise(None, alle) == []


def test_das_dashboard_haelt_sein_zeitfenster_fest():
    objekt = bk.dashboard_objekt(brett(lens("t", "T", "zahl", ZAEHLEN)))
    assert objekt["attributes"]["timeRestore"] is True
    assert objekt["attributes"]["timeFrom"] == FENSTER[0]


def test_die_tafeln_stehen_als_text_im_dashboard():
    objekt = bk.dashboard_objekt(brett(lens("t", "Titel", "zahl", ZAEHLEN)))
    tafeln = json.loads(objekt["attributes"]["panelsJSON"])
    assert tafeln[0]["panelRefName"] == "panel_p-t"
    assert objekt["references"][0]["name"] == "p-t:panel_p-t"


def _mit_fenster() -> tuple[bk.Brett, ...]:
    return tuple(bk.Brett(b.kennung, b.titel, b.beschreibung, b.tafeln, FENSTER)
                 for b in bk.BRETTER)


# --------------------------------------------------------------------------
# Gegen die laufenden Dienste
# --------------------------------------------------------------------------
#
#     docker compose --profile analyse up -d && docker compose wait laden
#
# (``laden`` fuellt Elasticsearch und legt die Dashboards an; ohne Docker fuer
# die Lader: ``python -m serving.load_elasticsearch && python -m serving.build_kibana``.)
#
# Die Tafeln werden in einen eigenen Namensraum gelegt und danach weggeraeumt:
# Ein Test, der in die Kennungen des echten Standes greift, ueberschreibt ihn.

KIBANA = os.environ.get("KIBANA_URL", "http://localhost:15601")
ELASTICSEARCH = os.environ.get("ELASTICSEARCH_URL", "http://localhost:19200")


@pytest.fixture
def kibana():
    klient = bk.HttpKlient(KIBANA)
    try:
        zustand = klient.anfrage("GET", "/api/status")
        if zustand["status"]["overall"]["level"] != "available":
            pytest.skip("Kibana ist noch nicht bereit")
    except Exception:
        pytest.skip(f"kein Kibana unter {KIBANA}")
    angelegt: list[tuple[str, str]] = []
    try:
        yield klient, angelegt
    finally:
        for art, kennung in angelegt:
            try:
                klient.anfrage("DELETE", f"/api/saved_objects/{art}/{kennung}")
            except LadeFehler:
                pass


@pytest.fixture
def elastic():
    klient = le.HttpKlient(ELASTICSEARCH)
    try:
        klient.anfrage("GET", "/fact_offense/_count")
    except Exception:
        pytest.skip(f"kein geladenes fact_offense unter {ELASTICSEARCH}")
    return klient


def test_kibana_nimmt_die_erzeugten_objekte_an(kibana):
    klient, angelegt = kibana
    probe = bk.Brett("probe-brett", "Probe", "", (
        lens("zahl", "Delikte", "zahl", ZAEHLEN, breite=24, hoehe=8),
        lens("stadt", "Je Stadt", "balken", ZAEHLEN,
                 eimer=(bk.Eimer("s", "Stadt", "terms", "reporting_city", 5),)),
    ), FENSTER)
    alle = [bk.datenansicht()] + [
        bk.lens_objekt(t, probe.kennung) for t in probe.tafeln
    ] + [bk.dashboard_objekt(probe)]
    angelegt.extend((o["type"], o["id"]) for o in alle
                    if o["type"] != "index-pattern")

    ergebnis = bk.lege_an(klient, alle)
    assert ergebnis["dashboards"] == 1

    gelesen = klient.anfrage(
        "GET", f"/api/saved_objects/dashboard/{probe.kennung}")
    assert gelesen["attributes"]["timeRestore"] is True
    assert len(gelesen["references"]) == 2


def test_ein_verweis_ins_leere_wird_abgefangen(kibana):
    """Kibana legt das Dashboard auch dann an - beim Oeffnen steht dann
    *Could not locate that panel*."""
    klient, angelegt = kibana
    kaputt = bk.dashboard_objekt(
        brett(lens("fehlt", "Fehlt", "zahl", ZAEHLEN)))
    # Gerade weil Kibana es anlegt, muss es auch wieder weg: Bis zum
    # 6.10.2026 verwarf dieser Test die Aufraeumliste (``klient, _``), und
    # das Brett "Probe" blieb im laufenden Kibana stehen - dort gefunden,
    # neben den drei echten. Dieselbe Sorte Rueckstand wie die 681
    # pruefung-Indizes in Elasticsearch, nur unauffaelliger, weil es eines
    # ist und nicht siebenhundert.
    angelegt.append((kaputt["type"], kaputt["id"]))
    with pytest.raises(LadeFehler, match="ins Leere"):
        bk.lege_an(klient, [bk.datenansicht(), kaputt])


@pytest.mark.parametrize("brettname,tafel", ALLE_TAFELN, ids=TAFELNAMEN)
def test_jede_tafel_bekommt_auch_wirklich_daten(brettname, tafel, elastic):
    """Die Pruefung, die das Bild ersetzt.

    Dieselbe Beschreibung, aus der das Lens-Dokument entsteht, wird hier als
    Elasticsearch-Abfrage gestellt. Kommt nichts zurueck, bleibt die Kachel
    leer - und das faellt hier auf und nicht im Vortrag.

    **Zwei Wege, dieselbe Frage.** Eine Lens-Tafel geht ueber ``_search``
    und ihre Aggregation, eine ES|QL-Tafel ueber ``_query`` und ihre
    Abfrage. Der zweite Zweig prueft dabei mehr als "kommt etwas zurueck":
    Er haelt die Spaltennamen der Antwort gegen die, die die Tafel
    anzeigt - stimmen sie nicht ueberein, importiert die Kachel sauber und
    bleibt leer, weil Lens ueber ``fieldName`` abbildet.
    """
    if tafel.ist_karte:
        # Eine Karte stellt keine einzelne Frage - sie verbindet zwei
        # Indizes. Geprueft wird deshalb, was still schiefgehen kann:
        # Kommen Umrisse? Kommen Raten? Und **treffen sich die beiden
        # Schluessel**? Ein Verbund, dessen Schluessel sich nie treffen,
        # faerbt nichts und meldet nichts - die Flaechen bleiben grau.
        schichten = json.loads(
            bk.karte_objekt(tafel, brettname)["attributes"]["layerListJSON"])
        # Der Hintergrund zuerst, die Daten darueber: Die Reihenfolge ist
        # die Zeichenreihenfolge. Gesucht statt gezaehlt - eine Schicht mehr
        # liesse den Test sonst stillschweigend die falsche pruefen.
        assert schichten[0]["sourceDescriptor"]["type"] == "EMS_TMS", (
            f"{tafel.kennung}: keine Hintergrundkarte zuunterst - die "
            f"Flaechen schwebten im Weissen")
        schicht = next(s for s in schichten
                       if s["sourceDescriptor"]["type"] == "ES_SEARCH")
        geofeld = schicht["sourceDescriptor"]["geoField"]
        links = schicht["joins"][0]["leftField"]
        rechts = schicht["joins"][0]["right"]
        mass = rechts["metrics"][0]

        # Der Name, nach dem eingefaerbt wird, muss der sein, den Kibana
        # aus Mass, Feld und Verbundkennung bildet. Steht dort ein anderer,
        # bleiben die Flaechen grau - ohne Fehlermeldung. Gerechnet aus der
        # Schicht selbst und nicht aus ``bk.verbundfeld()``: Sonst
        # verglichen sich zwei Aufrufe derselben Funktion.
        gefaerbt = schicht["style"]["properties"]["fillColor"]["options"]
        erwartet = (f"__kbnjoin__{mass['type']}_of_{mass['field']}"
                    f"__{rechts['id']}")
        assert gefaerbt["field"]["name"] == erwartet, (
            f"{tafel.kennung}: eingefaerbt wird nach "
            f"'{gefaerbt['field']['name']}', Kibana bildet aber "
            f"'{erwartet}'")
        assert gefaerbt["field"]["origin"] == "join"

        # **Der Stadtfilter, und dass er wirklich trennt.** Ohne
        # Hintergrundkarte sieht man nur die Flaechen; traegt jede Karte
        # alle, zeigen beide dasselbe, sobald der Ausschnitt nicht greift -
        # am 15.10.2026 stand so zweimal Detroit unter zwei Beschriftungen.
        # Geprueft wird deshalb nicht nur, *dass* ein Filter dasteht,
        # sondern dass er **weniger** zurueckgibt als der ganze Index.
        filter_text = schicht["query"]["query"]
        assert tafel.stadt in filter_text, (
            f"{tafel.kennung}: der Filter '{filter_text}' nennt "
            f"'{tafel.stadt}' nicht")
        gefiltert = elastic.anfrage(
            "POST", f"/{bk.FLAECHEN_INDEX.name}/_count",
            {"query": {"match": {"city": tafel.stadt}}})["count"]
        ganz = elastic.anfrage(
            "POST", f"/{bk.FLAECHEN_INDEX.name}/_count", {})["count"]
        assert gefiltert, f"{tafel.kennung}: der Filter trifft keine Flaeche"
        assert gefiltert < ganz, (
            f"{tafel.kennung}: der Filter laesst alle {ganz} Flaechen durch "
            f"- beide Karten zeigen dann dasselbe")

        umrisse = elastic.anfrage(
            "POST", f"/{bk.FLAECHEN_INDEX.name}/_search",
            {"size": 1, "_source": [geofeld, links],
             "query": {"exists": {"field": geofeld}}})
        assert umrisse["hits"]["hits"], f"{tafel.kennung}: keine Umrisse"

        raten = elastic.anfrage(
            "POST", f"/{bk.RATEN_INDEX.name}/_search",
            {"size": 0, "aggs": {"schluessel": {
                "terms": {"field": rechts["term"], "size": 10000},
                "aggs": {"wert": {mass["type"]: {"field": mass["field"]}}}}}})
        eimer = raten["aggregations"]["schluessel"]["buckets"]
        assert eimer, f"{tafel.kennung}: keine Raten"
        assert any(e["wert"]["value"] is not None for e in eimer), (
            f"{tafel.kennung}: {mass['type']}({mass['field']}) liefert nur "
            f"NULL - die Karte faerbte nach nichts")

        # Der Verbund selbst: Wie viele Umrisse finden ihre Rate?
        schluessel = {e["key"] for e in eimer}
        alle = elastic.anfrage(
            "POST", f"/{bk.FLAECHEN_INDEX.name}/_search",
            {"size": 0, "aggs": {"k": {
                "terms": {"field": links, "size": 10000}}}})
        flaechen = {e["key"] for e in alle["aggregations"]["k"]["buckets"]}
        treffer = flaechen & schluessel
        assert treffer, (
            f"{tafel.kennung}: kein einziger Umriss findet seine Rate - "
            f"'{links}' und '{rechts['term']}' treffen sich nie")
        assert len(treffer) >= 0.9 * len(schluessel), (
            f"{tafel.kennung}: nur {len(treffer)} von {len(schluessel)} "
            f"Raten finden einen Umriss")
        return

    if tafel.ist_esql:
        antwort = elastic.anfrage(
            "POST", "/_query", {"query": tafel.abfrage.esql})
        assert antwort["values"], f"{tafel.kennung}: keine Zeilen"
        geliefert = [s["name"] for s in antwort["columns"]]
        assert geliefert == tafel.reihenfolge, (
            f"{tafel.kennung}: die Abfrage liefert {geliefert}, die Kachel "
            f"zeigt {tafel.reihenfolge} - Lens bildet ueber den Feldnamen ab")
        return

    antwort = elastic.anfrage("POST", "/fact_offense/_search", tafel.aggregation)
    assert antwort["hits"]["total"]["value"] > 0, f"{tafel.kennung}: keine Zeilen"

    for eimer in tafel.eimer[:1]:
        eimer_liste = antwort["aggregations"][eimer.kennung]["buckets"]
        assert eimer_liste, f"{tafel.kennung}/{eimer.kennung}: keine Gruppen"
        assert any(b["doc_count"] > 0 for b in eimer_liste)

    if (kz := tafel.kennzahl.aggregation) is not None and not tafel.eimer:
        wert = antwort["aggregations"][tafel.kennzahl.kennung]["value"]
        assert wert > 0, f"{tafel.kennung}: {kz} liefert nichts"


#: Die umgestellten Kacheln, je mit einer **von Hand geschriebenen** ES|QL-
#: Rechnung derselben Frage. Nicht aus der Tafel abgeleitet: Eine Rechnung,
#: die aus denselben Eimern entsteht, wiederholte deren Fehler. Die Spalten
#: heissen ``a``, ``b`` (die beiden Gruppierungen, in der Reihenfolge der
#: Eimer) und ``n``.
GEGENRECHNUNG = {
    ("crime-zeitverlauf", "verlauf"): """FROM fact_offense
| WHERE counts_case
| EVAL a = DATE_TRUNC(1 month, occurred_at_utc)
| STATS n = COUNT(*) BY a, b = reporting_city
| LIMIT 10000""",
    ("crime-zeitverlauf", "je_jahr"): """FROM fact_offense
| WHERE counts_case
| EVAL a = DATE_TRUNC(1 year, date)
| STATS n = COUNT(*) BY a, b = reporting_city
| LIMIT 10000""",
    ("crime-deliktstruktur", "je_familie"): """FROM fact_offense
| WHERE counts_case
| STATS n = COUNT(*) BY a = nibrs_family, b = reporting_city
| LIMIT 10000""",
    # Auf der Tatebene (E5): kein counts_case.
    ("crime-deliktstruktur", "anteil"): """FROM fact_offense
| STATS n = COUNT(*) BY a = reporting_city, b = nibrs_family
| LIMIT 10000""",
}


def test_jede_gefilterte_kachel_hat_ihre_gegenrechnung():
    """Ohne ES lauffaehig: Eine neue gefilterte Kachel bringt ihre Rechnung mit.

    Dazu die Anteilskachel der Deliktstruktur, die ungefiltert bleibt, aber
    am 17.11.2026 zwischen Fall- und Tatebene hin und her ging.
    """
    gefiltert = {(k, t.kennung) for k, t in LENS_TAFELN if t.filter}
    assert gefiltert <= set(GEGENRECHNUNG)
    assert set(GEGENRECHNUNG) - gefiltert == {
        ("crime-deliktstruktur", "anteil")}


def _eimerwerte(antwort: dict, tafel: bk.Tafel) -> dict[tuple, int]:
    """Die zwei Ebenen der Lens-Aggregation als ``{(a, b): Anzahl}``."""
    aussen, innen = tafel.eimer
    werte: dict[tuple, int] = {}
    for oben in antwort["aggregations"][aussen.kennung]["buckets"]:
        a = oben.get("key_as_string", oben["key"])
        for unten in oben[innen.kennung]["buckets"]:
            if unten["doc_count"]:
                werte[(a, unten.get("key_as_string", unten["key"]))] = (
                    unten["doc_count"])
    return werte


@pytest.mark.parametrize("schluessel", sorted(GEGENRECHNUNG),
                         ids=lambda k: f"{k[0]}-{k[1]}")
def test_jede_gefilterte_kachel_zaehlt_wie_ihre_gegenrechnung(schluessel,
                                                               elastic):
    """Die Zahl der Kachel gegen eine unabhaengige ES|QL-Rechnung.

    Die Kachel wird so gestellt, wie Kibana sie stellt: ihre Aggregation
    mit ihrem Filter ueber ``_search``. Jede Gruppe, die sie zeigt, muss
    dieselbe Anzahl tragen wie in der Gegenrechnung. Faellt der Filter weg,
    zaehlt die Kachel wieder Taten, und Detroit liegt um rund 5 % zu hoch.
    """
    brettname, kennung = schluessel
    tafel = next(t for k, t in LENS_TAFELN
                 if k == brettname and t.kennung == kennung)
    antwort = elastic.anfrage("POST", "/fact_offense/_search",
                              tafel.aggregation)
    gezeigt = _eimerwerte(antwort, tafel)
    assert gezeigt, f"{kennung}: keine Gruppen"

    rechnung = elastic.anfrage("POST", "/_query",
                               {"query": GEGENRECHNUNG[schluessel]})
    spalten = [c["name"] for c in rechnung["columns"]]
    gerechnet = {(z[spalten.index("a")], z[spalten.index("b")]):
                 z[spalten.index("n")] for z in rechnung["values"]}
    falsch = {k: (v, gerechnet.get(k)) for k, v in gezeigt.items()
              if gerechnet.get(k) != v}
    assert not falsch, (
        f"{kennung}: Kachel gegen Gegenrechnung (Kachel, ES|QL): "
        f"{dict(list(falsch.items())[:5])}")


def test_faelle_je_jahrgang_2024_entspricht_der_esql_rechnung(elastic):
    """Das Abnahmekriterium aus dem Plan, wortwoertlich gerechnet.

    ``FROM fact_offense | WHERE counts_case AND YEAR = 2024 | STATS
    COUNT(*) BY reporting_city`` - mit dem Jahrgang als lokalem Tatdatum.
    """
    brett = next(b for b in bk.BRETTER if b.kennung == "crime-zeitverlauf")
    tafel = next(t for t in brett.tafeln if t.kennung == "je_jahr")
    gezeigt = {b: n for (a, b), n in _eimerwerte(
        elastic.anfrage("POST", "/fact_offense/_search", tafel.aggregation),
        tafel).items() if str(a).startswith(f"{RATENJAHR}-")}
    rechnung = elastic.anfrage("POST", "/_query", {"query": f"""FROM fact_offense
| WHERE counts_case AND DATE_EXTRACT("year", date) == {RATENJAHR}
| STATS n = COUNT(*) BY reporting_city"""})
    gerechnet = {stadt: n for n, stadt in rechnung["values"]}
    assert gezeigt == gerechnet


def test_das_unterfeld_ist_noetig_und_nicht_vorsorglich(elastic):
    """Haelt die Entscheidung gegen die echte Abbildung im Index.

    Ein ``.keyword`` an einem Feld, das schon ``keyword`` ist, waere falsch -
    und ein fehlendes an einem ``text``-Feld macht die Kachel leer.
    """
    abbildung = elastic.anfrage("GET", "/fact_offense/_mapping")
    felder = next(iter(abbildung.values()))["mappings"]["properties"]
    for b in bk.BRETTER:
        for tafel in b.tafeln:
            for eimer in tafel.eimer:
                art = felder[eimer.feld]["type"]
                assert eimer.unterfeld_keyword == (art == "text"), (
                    f"{b.kennung}/{tafel.kennung}: {eimer.feld} ist {art}")


def test_der_nennerindex_laeuft_wirklich_im_lookup_modus(elastic):
    """Die Zusage aus ``INDIZES`` gegen den laufenden Dienst gehalten.

    ``index.mode`` laesst sich nur beim **Anlegen** setzen. Ein Index, der
    vor dieser Aenderung geladen wurde, steht weiter auf ``standard``, und
    die Rate-Kacheln bleiben leer, ohne dass irgendetwas rot wird - der
    Ladelauf selbst ist ja laengst durch.
    """
    name = le.NACH_NAME["dim_tract_acs"].name
    antwort = elastic.anfrage("GET", f"/{name}/_settings")
    modi = {i: e["settings"]["index"].get("mode") for i, e in antwort.items()}
    assert set(modi.values()) == {"lookup"}, (
        f"{modi} - erst 'python -m serving.load_elasticsearch' neu laufen "
        f"lassen; ein bestehender Index nimmt den Modus nicht mehr an")


def test_eine_karte_haengt_nicht_an_der_globalen_abfrage():
    """Ein Filter von aussen leerte die Karte, statt sie zu veraendern.

    Weder ``dim_tract_geo`` noch ``serving/rate_tract`` traegt eine
    Deliktfamilie oder eine Tatzeit. Ein Filter darauf trifft **null**
    Flaechen - gemessen am 15.10.2026: ``city: chicago`` ergibt 782,
    dasselbe mit ``nibrs_family`` ergibt 0. Die Karte waere dann leer statt
    unveraendert, und zwar ohne Fehlermeldung. Was sie zeigt, sagt ihr
    Vorbehalt; was sie **nicht** tut, sichert diese Zusage.
    """
    for brett in bk.BRETTER:
        for tafel in brett.tafeln:
            if not tafel.ist_karte:
                continue
            schicht = next(
                s for s in json.loads(bk.karte_objekt(tafel, brett.kennung)
                                      ["attributes"]["layerListJSON"])
                if s["sourceDescriptor"]["type"] == "ES_SEARCH")
            woher = f"{brett.kennung}/{tafel.kennung}"
            assert schicht["sourceDescriptor"]["applyGlobalQuery"] is False, (
                f"{woher}: die Flaechen haengen an der globalen Abfrage")
            assert schicht["joins"][0]["right"]["applyGlobalQuery"] is False, (
                f"{woher}: der Verbund haengt an der globalen Abfrage")


def test_jede_karte_sagt_dass_ihre_rate_alle_delikte_umfasst():
    """Sonst liest jemand eine Auswahl hinein, die es nicht gibt.

    ``serving/rate_tract`` ist ueber alle Delikte des Bezugsjahrs
    vorgerechnet. Ohne diesen Vorbehalt bleibt offen, warum eine Auswahl
    nach Deliktart die Karte nicht veraendert - und die naheliegende
    Erklaerung waere die falsche.
    """
    for brett in bk.BRETTER:
        for tafel in brett.tafeln:
            if not tafel.ist_karte:
                continue
            # **Nicht auf "alle Delikte" pruefen.** Die Wendung steht auch
            # in ``_FALLEBENE_VORN``; ein Test darauf war gruen, nachdem
            # dieser Vorbehalt entfernt war - gefunden von der
            # Mutationsprobe am 15.10.2026. Geprueft wird der tragende
            # Inhalt: **welche Quelle** die Deliktfamilie nicht kennt.
            assert any("rate_tract" in v and "Deliktfamilie" in v
                       for v in tafel.vorbehalte), (
                f"{brett.kennung}/{tafel.kennung}: kein Vorbehalt dazu, "
                f"dass serving/rate_tract keine Deliktfamilie trägt")


def test_karten_bewegen_sich_nicht_gemeinsam():
    """Kibana bewegt mehrere Karten eines Bretts sonst im Gleichschritt.

    Das ist richtig fuer zwei Blickwinkel auf dieselbe Gegend und falsch
    fuer zwei Staedte: Wer Chicago zurechtrueckt, schiebt Detroit aus dem
    Bild. Am 15.10.2026 im Browser gesehen - die Dateien waren alle richtig,
    nur diese Vorgabe nicht abgeschaltet.

    Geprueft wird am **Panel**, nicht am Kartenobjekt: Die Einstellung
    gehoert zum Brett, und ein Kartenobjekt allein kennt sie nicht.
    """
    for brett in _mit_fenster():
        if not any(t.ist_karte for t in brett.tafeln):
            continue
        panels = json.loads(
            bk.dashboard_objekt(brett)["attributes"]["panelsJSON"])
        karten = [p for p in panels if p["type"] == "map"]
        assert len(karten) > 1 or karten, brett.kennung
        for p in karten:
            assert p["embeddableConfig"].get("isMovementSynchronized") is False, (
                f"{brett.kennung}/{p['panelIndex']}: bewegt sich mit den "
                f"anderen Karten mit")


def test_keine_zwei_karten_teilen_sich_eine_verbundkennung():
    """Zwei Karten auf einem Brett teilen sonst ihre Verbunddaten.

    Am 14.10.2026 trugen beide Karten von ``crime-geografie`` dieselbe
    Verbundkennung (``rate-je-tract``), und Kibana zeigte unter der
    Beschriftung *Chicago* die Flaechen von Detroit. Gespeichert war alles
    uebrige richtig - Titel, Mittelpunkte, Schicht- und Quellkennungen waren
    verschieden -, nur diese eine nicht, und nichts wurde rot.

    Geprueft wird ueber **alle** Bretter und nicht nur ueber das eine: Ein
    zweites Brett mit einer Karte faellt sonst in dieselbe Grube.
    """
    gesehen: dict[str, str] = {}
    for brett in bk.BRETTER:
        for tafel in brett.tafeln:
            if not tafel.ist_karte:
                continue
            schicht = next(
                s for s in json.loads(bk.karte_objekt(tafel, brett.kennung)
                                      ["attributes"]["layerListJSON"])
                if s["sourceDescriptor"]["type"] == "ES_SEARCH")
            kennung = schicht["joins"][0]["right"]["id"]
            woher = f"{brett.kennung}/{tafel.kennung}"
            assert kennung not in gesehen, (
                f"{woher} und {gesehen[kennung]} teilen sich die "
                f"Verbundkennung '{kennung}' - die zuletzt geladene Karte "
                f"gewinnt, und die andere zeigt fremde Flaechen")
            gesehen[kennung] = woher
            # Und die Einfaerbung nennt genau diese Kennung, nicht eine
            # andere Karte: Sonst faerbt Chicago nach Detroits Werten.
            gefaerbt = (schicht["style"]["properties"]["fillColor"]
                        ["options"]["field"]["name"])
            assert gefaerbt.endswith(kennung), (
                f"{woher} faerbt nach '{gefaerbt}', sein Verbund heisst "
                f"aber '{kennung}'")


@pytest.mark.parametrize("brett", bk.BRETTER, ids=lambda b: b.kennung)
def test_ein_auswahlfeld_steht_nur_dort_wo_es_wirkt(brett, elastic):
    """Ein Steuerelement, das nichts bewirkt, ist schlimmer als keines.

    Am 15.10.2026 stand ueber dem Geografie-Brett ein Auswahlfeld
    *Deliktfamilie*. Es konnte nichts bewirken: Weder ``dim_tract_geo`` noch
    ``serving/rate_tract`` traegt ``nibrs_family`` - die Rate je Tract ist
    ueber alle Delikte des Bezugsjahrs vorgerechnet. Wer es benutzte, sah
    nichts geschehen und schloss daraus, die Karte zeige eine Auswahl, die
    sie nicht zeigt. Haette Kibana den Filter durchgereicht, waere die Karte
    **leer** gewesen - null Flaechen, ohne Fehlermeldung.

    Geprueft wird gegen die **Abbildung im Index**, nicht gegen eine Liste
    hier: Eine Spalte, die aus Gold verschwindet, faellt damit von selbst
    auf.
    """
    if not brett.steuerungen:
        return
    betroffen = {bk.FLAECHEN_INDEX.name, bk.RATEN_INDEX.name} if any(
        t.ist_karte for t in brett.tafeln) else set()
    for index in sorted(betroffen):
        abbildung = elastic.anfrage("GET", f"/{index}/_mapping")
        felder = set(next(iter(abbildung.values()))["mappings"]["properties"])
        fehlend = [s.feldname for s in brett.steuerungen
                   if s.feldname not in felder]
        assert not fehlend, (
            f"{brett.kennung}: das Auswahlfeld {fehlend} gibt es in "
            f"'{index}' nicht - auf den Karten dieses Bretts bewirkt es "
            f"nichts, und wer es benutzt, liest eine Auswahl hinein")


def test_die_karten_kommen_aus_den_studienstaedten():
    """Je Studienstadt eine Karte, und keine Stadt faellt still heraus (FR-43).

    Bis zum 21.11.2026 baute das Brett seine Karten aus ``KARTE_JE_STADT``
    selbst. Eine dritte Stadt in ``STUDIENSTAEDTE`` ohne Ausschnitt bekam dann
    einfach keine Karte, und die Pruefung in ``karte_objekt``, die sie nennen
    sollte, konnte nie anschlagen - der Kommentar daneben versprach es
    trotzdem.
    """
    from gold_pipeline import STADT_SCHLUESSEL

    karten = {t.stadt for b in bk.BRETTER for t in b.tafeln if t.ist_karte}
    assert karten == set(STADT_SCHLUESSEL.values())


def test_eine_stadt_ohne_ausschnitt_bricht_ab_und_wird_genannt():
    """Die andere Haelfte: Fehlt der Ausschnitt, bricht der Bau ab."""
    karte = next(t for b in bk.BRETTER for t in b.tafeln if t.ist_karte)
    with pytest.raises(LadeFehler, match="dallas"):
        bk.replace(karte, stadt="dallas")


class _AufraeumKibana:
    """Ein Kibana, das sich merkt, was gefunden und was geloescht wurde."""

    def __init__(self, vorhanden):
        self.vorhanden = list(vorhanden)
        self.geloescht: list[str] = []

    def anfrage(self, methode, pfad, koerper=None):
        if methode == "GET" and pfad.startswith("/api/saved_objects/_find"):
            return {"saved_objects": [{"type": t, "id": i} for t, i in self.vorhanden]}
        if methode == "DELETE":
            self.geloescht.append(pfad.removeprefix("/api/saved_objects/"))
            return {}
        raise AssertionError(f"unerwartet: {methode} {pfad}")


def test_eine_umbenannte_kachel_wird_aufgeraeumt():
    """C-3: Was im neuen Stand fehlt und uns gehoert, verschwindet."""
    alle = bk.objekte(_mit_fenster())
    kibana = _AufraeumKibana([(o["type"], o["id"]) for o in alle]
                             + [("lens", "lens-crime-ueberblick-alter-name")])
    assert bk.raeume_auf(kibana, alle) == ["lens/lens-crime-ueberblick-alter-name"]
    assert kibana.geloescht == ["lens/lens-crime-ueberblick-alter-name"]


def test_fremde_objekte_bleiben_stehen():
    """Was nicht unser Praefix traegt, hat jemand von Hand angelegt."""
    alle = bk.objekte(_mit_fenster())
    kibana = _AufraeumKibana([(o["type"], o["id"]) for o in alle]
                             + [("dashboard", "mein-eigenes-brett"),
                                ("index-pattern", "logs-*")])
    assert bk.raeume_auf(kibana, alle) == []
    assert kibana.geloescht == []


def test_lege_an_raeumt_nicht_selbst_auf():
    """Sonst loeschte ein Live-Test mit einem Probebrett jedes echte Brett."""
    import inspect

    assert "raeume_auf" not in inspect.getsource(bk.lege_an)
