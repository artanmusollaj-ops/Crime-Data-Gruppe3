# Änderungen an der Datenstrecke

Diese Datei hält fest, **was sich an den Zahlen und Zusagen geändert hat und
warum** — gedacht für die Dokumentation und die Präsentation. Neueste zuerst.

Sie ersetzt nicht die Git-Historie. Dort steht, *was* im Code passiert ist; hier
steht, was es für die Aussagen des Projekts bedeutet.

**Wann ein Eintrag entsteht.** Wenn sich etwas ändert, das die Abgabe behauptet:
eine **Zahl**, eine **Zusage** (etwa „die Crosswalks sind reproduzierbar
abgeleitet"), oder eine Aussage in einem der Abgabedokumente, die wir korrigiert
haben. Ein Pull Request, der nur aufräumt, ein Werkzeug bequemer macht oder
einen Kommentar richtigstellt, bekommt **keinen** — steht dann aber unten unter
*Bewusst ohne Eintrag*, damit eine Lücke in den Nummern als Entscheidung
erkennbar ist und nicht als Versehen.

Die frühere Fassung dieser Regel sagte *„ein Eintrag je gemergtem Pull
Request"* **und** *„Testarbeit steht bewusst nicht hier"*. Beides zusammen geht
nicht, und entsprechend fehlten vier Einträge, bis es am 12.9. auffiel.

**Arbeitsteilung seit 12.9.2026:** Christian bearbeitet Silver und Gold, Artan
Dokumentation und Präsentation. Wo unsere Arbeit eine Aussage in
`ln2_konzept.md`, `projektabsprache.md` oder `leistungsnachweise.md` überholt,
korrigieren wir die **Sachaussage** und lassen Aufbau und Formulierung; der
Eintrag hier sagt, was das war.

---

## Der Stand in Zahlen

| | |
| --- | ---: |
| Tests | **3'777** |
| Jahrgänge | **2021–2026**, 2026 als Teiljahr |
| `silver/crime_offense` | 1'922'278 Zeilen (Detroit: eine Anklage) |
| `gold/fact_offense` | **1'900'131** Zeilen (eine Tat) |
| Chicago | 256'317 Fälle · 2'713'800 Einwohner · **94,4** je 1'000 |
| Detroit | 79'619 Fälle · 638'635 Einwohner · **124,7** je 1'000 |
| Tatebene (`fact_offense`) | Chicago 256'347 · Detroit 85'701 Taten; je 1'000: Chicago **94,5** · Detroit **134,2** |

> **Zwei Zeiträume in einer Tabelle, und das ist Absicht.** Die beiden
> Zeilenzahlen sind der **Bestand** über alle sechs Jahrgänge — die Antwort auf
> „was liegt hier?". Die drei Zeilen darunter gelten für den **Jahrgang 2024**,
> den jüngsten vollständigen (`gold_pipeline.RATENJAHR`): Eine Rate braucht
> einen Zeitraum, und sechs Jahre Zähler auf einem Jahr Nenner ergäben 511,7
> je 1'000 für Chicago. Das wäre keine zu hohe Rate, sondern keine.
>
> **Die Fallebene steht vorn** (E-2, seit dem 12.11.2026): Ein Fall ist ein
> Vorfall mit seinem schwersten Delikt (`counts_case`, die Hierarchieregel des
> UCR Handbook, für beide Städte dieselbe). Sie bringt beide Städte auf einen
> amtlichen Massstab. Die Tatebene steht in der Zeile darunter, weil Anteile je
> Deliktart nur dort addieren.
>
> Die Rate zählt nur Delikte in Tracts, die einer der beiden Städte zugeordnet
> sind — die Fallzahlen seit dem 4.10.2026 ebenso, damit Zahl und Rate in einer
> Zeile dieselbe Grundmenge haben; vorher zählte die Fallzahl über
> `reporting_city` und damit auch Taten jenseits der Stadtgrenze. Absolute
> Fallzahlen legen das Gegenteil nahe — Chicago hat in fast jeder Kategorie
> mehr Fälle.

---

## Vertragsversionen

Was sich ändert, wenn eine dieser Zahlen steigt: **was** geladen oder gedeutet
wird — Zeitfenster, Feldauswahl, Dedup-Regel, Granularität. Nicht, *wie* der Code es
tut; dafür steht der Git-Commit im selben Manifest.

Jeder Lauf trägt seine Version bei sich. *„Ab wann wurde anders geladen?"* ist
damit eine **Abfrage** und kein Eintrag, den jemand pflegen muss: der erste
Lauf mit der höheren Zahl. Diese Tabelle sagt, was die Zahl bedeutet.

| Datensatz | Version | seit | was der Vertrag festlegt |
| --- | ---: | --- | --- |
| `bronze/city=chicago` | 1 | 14.09.2026 | Jahresfenster über `date`, Delta über `updated_on` mit 14 Tagen Rückgriff, feste id-Liste als Vollständigkeitsnachweis |
| `bronze/city=detroit` | **3** | 18.09.2026 | Abfragefenster in **Detroiter Ortszeit** statt UTC (Konzept 8.6). Version 1 zog es in UTC — jene Läufe enthielten 66 Fälle aus 2023 und vermissten 56 vom Jahresende 2024. Version 3: **Delta über `updated_at` mit 14 Tagen Rückgriff** innerhalb des Tatjahrgangs, Zeilen ohne Stempel immer dabei — der erste Lauf bleibt ein Vollschnappschuss |
| `bronze/dataset=tiger_tract`, `bronze/dataset=tiger_place` | 1 | 14.09.2026 | Vintage-Archiv je Bundesstaat, Geometrie als WKB in EPSG:4269, Feld-Allowlist mit `_extra` |
| `bronze/dataset=acs5_tract` | 1 | 14.09.2026 | fünf Variablen je Tract, Fehlwert `-666666666` bleibt unverändert stehen |
| `bronze/dataset=noaa_ghcnd` | 1 | 14.09.2026 | Vollschnappschuss je Station, bedingter Abruf über ETag, Mindestabstand sieben Tage |
| `bronze/dataset=gebiete` | 1 | 25.11.2026 | Grenzen der Polizeibezirke je Stadt und Ebene, GeoJSON unverändert in Raw, WKB in Bronze; jeder Lauf ein neuer Stand, vollständig gegen die Zählung des Portals |
| `silver/tract` | **2** | 14.09.2026 | ein Census Tract je Zeile, TIGER und ACS über einen vollen äusseren Join. Version 2: `median_household_income_usd` und `population_below_poverty` als `INTEGER` statt `BIGINT` — die Einwohnerzahl bleibt `BIGINT`, sie ist der Nenner jeder Rate |
| `silver/place` | 1 | 14.09.2026 | ein Ort je Zeile, Geometrie für die Stadtgrenze |
| `silver/weather_day` | 1 | 14.09.2026 | eine Stadt an einem Tag, eine Station je Stadt |
| `silver/crime_offense` | **6** | 25.11.2026 | eine Anklage je Zeile; `counts` markiert die Tat, `counts_case` den Fall; NIBRS als gemeinsame Achse. Version 2: `local_time_ambiguous` und `local_time_nonexistent` weisen die beiden Zeitzonen-Randfälle je Zeile aus. Version 3: **`source_offense_description` trägt für Chicago beide IUCR-Hälften** (`primary_type: description`) — die zweite allein war bei 23,7 % der Zeilen mehrdeutig. Version 4: **Die Zuordnung ist Crosswalk plus `config/mapping_overrides.csv`** — eine Zeile dort gewinnt gegen den erzeugten Crosswalk und trägt die Herkunft `admin_review` (Einstufung `ambiguous`). Die Datei fehlt nie; ohne Korrekturen hat sie nur die Kopfzeile, und dann ist das Ergebnis dasselbe wie in Version 3. Version 5: **Polizeibezirke und Festnahme.** `police_area` aus dem räumlichen Join gegen `silver/police_area`, `police_area_source` aus der Quelle (Zahl ohne führende Null), `case_status` für Detroit; `arrest` ist für Detroit nicht mehr `NULL`, sondern `case_status = 'CLEARED BY ARREST'`. Version 6: `community_area` aus dem räumlichen Join gegen `silver/community_area` |
| `silver/police_area` | 1 | 25.11.2026 | ein Polizeibezirk je Zeile (Chicago District, Detroit Precinct), Teilpolygone vereinigt, `area_id` als Zahl ohne führende Null, Fläche auf dem Ellipsoid |
| `silver/community_area` | 1 | 25.11.2026 | ein Stadtteil je Zeile (Chicago Community Area, Detroit Master Plan Neighborhood), gebaut wie `police_area`; `area_id` ist in Detroit der Name |
| `silver/source_change` | **4** | 08.11.2026 | Unterschied zwischen aufeinanderfolgenden **Vollabzügen** je Quelle, eine Zeile je geändertem Feld; `ESRI_OID` und reine Leerzeichen ausgenommen, Zeitstempel als `beruehrt` statt als Inhaltsänderung. Version 2 ergänzte die **Datierung aus den Deltas**: `zuerst_gesehen_in`, `zuerst_gesehen_am` und `datierung` mit `delta` / `kein_delta` / `nicht_datierbar`. Gefunden wird weiter nur zwischen Vollabzügen — aus einem Delta liesse sich *verschwunden* nicht von *ruhig* unterscheiden. Version 3: Die Datierung **klebt** — sie nennt den besten je bestimmten Befund, nicht den heutigen, sonst löschte das Aufräumen der Deltas sie wieder. Version 4: Jede Zeile nennt ihre **Deliktsart** (`quellcode`, `quellkategorie` — aus dem älteren Abzug, bei `neu` aus dem jüngeren), jedes Paar seinen **Bestand** (`bestand_vorher`, `bestand_nachher`) und seinen **Jahrgang** (`jahrgang`, aus dem Manifest des Laufs). Ohne Deliktsart war nicht zu sagen, *was* verschwindet; ohne Bestand nicht, ob eine Stadt *viel* löscht. Beides klebt wie die Datierung und wird für ältere Paare nachgetragen, solange ihre Schnappschüsse lesbar sind |
| `gold/*` | **12** | 25.11.2026 | Sternschema, eine Zeile je Tat, Mehrheitsregel für die Stadtzuordnung. Version 2: `dim_date` mit `SMALLINT`/`TINYINT` statt `BIGINT`, `fact_offense.hour_of_day` als `TINYINT`. Version 3: `dim_city_day` führt `precipitation_trace` und `snowfall_trace` mit — ein Messwert 0 mit Spurenflag ist nicht trocken. Version 4: `fact_offense` führt `local_time_ambiguous` mit, weil `hour_of_day` dort gerechnet wird. Version 5: `source_offense_description` übernimmt Silvers Vertrag 3 — für Chicago beide IUCR-Hälften | Version 6: Die ACS-Masse liegen **je Vintage** in der neuen Tabelle `dim_tract_acs` (`population`, `median_household_income_usd`, `poverty_rate`); `dim_tract` behält die Stadtzuordnung und nennt mit `reference_vintage`, aus welchem Jahrgang sie kommt; `fact_offense` trägt `population_vintage` und sagt damit je Zeile, welcher Nenner für sie gilt. Eine Tabelle mit einer Zeile je Tract konnte nur eine Einwohnerzahl tragen — über mehrere Jahrgänge hätte jede Tat denselben Nenner bekommen, auch die von 2021 Version 7: `dim_date` trägt `year_is_complete` — ob der Jahrgang dieses Tages ganz in den Daten liegt. Ein Teiljahr darf nicht in einen Jahresvergleich geraten: 2026 hat am 3.10. neun Monate, und neun gegen zwölf gestellt ergeben einen Rückgang, den es nicht gibt. Dazu im Manifest von `fact_offense` der Nachweis `year_coverage` je Jahrgang, mit `days_with_offenses` gegen `days_in_year` — denn eine Lücke **innerhalb** des Jahres sieht man an der Spalte nicht Version 8: Die neue Tabelle `dim_tract_geo` trägt den **Umriss** je Tract der beiden Studienstädte als WKT — 1'055 Zeilen, vereinfacht mit Douglas-Peucker 0,00002 Grad (rund zwei Meter, 0,0002 % Fläche je Tract). Sie ist die Grundlage der Choroplethenkarte in Kibana, die eine Fläche braucht und mit dem Schwerpunkt in `dim_tract` nichts anfangen kann. **Eigene Tabelle und keine Spalte an `dim_tract`:** Die Dimension deckt beide Countys ab (6'282 Zeilen) und wäre mit Umrissen 26 MB statt 194 KB; `dim_tract_geo` kostet 133 KB. Keine Kennzahl darin — wer färben will, verbindet über `geoid` Version 9: `dim_city_day` ist ein **Gerüst** aus der Spanne der Falldaten und jeder Studienstadt; das Wetter kommt per LEFT JOIN, und an Tagen, für die NOAA noch nicht geliefert hat, sind die Wetterspalten `NULL`. Dazu je Stadt und Tag `sunrise_utc`, `sunset_utc` und `daylight_hours` nach NOAA „General Solar Position Calculations“ (Zenit 90,833°) am Schwerpunkt der Ortsgrenze aus `silver/place`, immer gefüllt. Der Untergang liegt im Sommer am UTC-Folgetag; hell heisst `sunrise_utc <= occurred_at_utc < sunset_utc` für dieselbe Stadt und dasselbe `date`. Tage ohne Wetter tragen in `quality_flags` das Flag `no_weather`. Version 10: Die Mehrheitsregel rechnet den Anteil auf die **Landfläche** des Tracts (Anteil der Gesamtfläche × (Land + Wasser) / Land, höchstens 1; ohne Land keine Stadt). Über die Gesamtfläche scheiterten bewohnte Tracts am Seeufer am Wasser, weil die TIGER-Grenze von Chicago am Ufer endet. `city_area_share` trägt seither den Landanteil Version 11: **Polizeibezirke.** Neu `dim_police_area` (ein Bezirk je Zeile, `within_city` nach der Mehrheitsregel der Tracts, Umriss als WKT) und `bridge_tract_police_area` (Flächenanteil je Stadt-Tract und Bezirk, je Tract auf 1 normiert); `fact_offense` trägt `police_area`, `police_area_source` und `case_status`, und `arrest` ist für Detroit gefüllt (Silver-Vertrag 5) Version 12: **Stadtteile.** `dim_community_area` und `bridge_tract_community_area` wie die Bezirkstabellen, `fact_offense.community_area`; die Brücke verlangt volle Verteilung nur für bewohnte Tracts (Belle Isle liegt in keinem Detroiter Stadtteil)
| `serving/comparison_*` | **3** | 01.11.2026 | vier aus Gold abgeleitete Vergleichstabellen (`comparison_day`, `comparison_week`, `comparison_month`, `partition_quality`): eine Stadt, eine Periode, eine NIBRS-Kategorie; Taten und Fälle summieren sich auf `fact_offense`; Teilperioden als `days_in_window` ausgewiesen; Taten ohne Code als Kategorie `unmapped` Version 2: `rate_tract` kommt dazu — eine Zeile je Tract **mit Einwohnern** im Bezugsjahr (`gold_pipeline.RATENJAHR`), mit Fällen, Taten, Einwohnerzahl und beiden Raten je 1'000. Gerechnet wird sie mit **derselben** Abfrage, die `gold_pipeline.raten_je_tract` auch dem Wächter der Kibana-Ratenkachel stellt, nicht mit einer zweiten. Sie entsteht, weil Kibanas Karte eine Fläche nach **einem** Feld einfärbt und zwischen zwei verbundenen Feldern nicht rechnen kann — und eine Karte nach Fallzahlen wäre hier irreführend: Die Einwohnerzahl je Tract reicht von 35 bis 13'521 (2024, Median 2'861). Tracts ohne Einwohner fehlen, für sie ist keine Rate definiert. Version 3: **`days_in_window` misst am Fenster je meldender Stadt**, nicht mehr am gemeinsamen beider. Chicagos Daten enden am 26.9.2026, Detroits am 4.10.; mit dem gemeinsamen Fenster hiess Chicagos September vollständig, obwohl vier Tage fehlten (C-10) |
| `serving/source_movement` | 1 | 08.11.2026 | die Quellbewegung im Release, eine Zeile je bewegtem Feld, je neuer und je verschwundener Zeile und je ruhigem Paar wie in `silver/source_change`; Arten übersetzt (`changed`, `touched`, `added`, `removed`, `unchanged`), Zeitstempel als `is_stamp` markiert, Deliktsart über den heute gültigen Crosswalk samt Overrides auf `nibrs_code` gebracht. `event_year` nennt den Tatjahrgang des Paares. Liest als einzige Serving-Tabelle aus Silver: Sie beschreibt die Quelle, nicht die Taten, und steht deshalb nicht im Stern. Ohne `silver/source_change` leer, mit Vermerk |

> **Der Feldkatalog wird erzeugt, nicht gepflegt.** Am 14.9. wurde
> `docs/feldkatalog.md` von Hand bearbeitet (`f1c9b42`): Spaltentypen von
> `BIGINT` auf `SMALLINT`, `TINYINT` und `INTEGER`. Die Datei entsteht aber
> aus `tools/build_feldkatalog.py` und den Manifesten — die Änderung wäre
> beim nächsten Lauf verschwunden, und der Wächter
> `test_ein_zweiter_lauf_liefert_dieselbe_datei` schlug an. Die schmaleren
> Typen sind ein berechtigter **Wunsch**, aber kein Zustand: `year(tag)`
> liefert in DuckDB `BIGINT`. Wer sie will, setzt sie als `CAST` in
> `dim_date_query` und `build_tract`. **Genau das ist am 14.9. geschehen**
> (#86): Die Typen stehen jetzt im Code, der Katalog sagt `SMALLINT` — und es
> stimmt. Dabei fiel auf, dass die Handänderung `median_household_income_usd`
> nur in `gold/dim_tract` umgestellt hatte, nicht in `silver/tract`, obwohl
> Gold den Wert von dort übernimmt. Im Code gesetzt, stimmen beide
> zwangsläufig überein — das ist das Argument für den Code und gegen das
> Dokument.

**Version 1 heisst „der Vertrag, wie er am 14.9.2026 gilt".** Frühere
Änderungen — das Tatebene, das Fallebene, die Mehrheitsregel — stehen als
Einträge weiter unten; rückwirkend Nummern zu vergeben, hätte eine Ordnung
vorgetäuscht, die es damals nicht gab. Detroit ist die Ausnahme: Dort steht
die 2 seit dem 11.9. in den Daten selbst.

---

## 10.12.2026 · Das Konzept nennt die Kopie mit 140 MB und keinen Chi-Quadrat-Test mehr (Branch `konzept-kopie-und-koordinaten`)

Zwei Sachfehler in `docs/ln2_konzept.md`, Artans Dokument, auf Christians
Auftrag direkt korrigiert; Aufbau und Ton bleiben.

- **Sichten und Kopie (7.x):** Die Zahlen stammten vom 20.9.2026, als Silver
  vier Tabellen hatte (Kopie rund 62 MB, gut das 200-Fache). Notebook 33 misst
  im Nachweis `2026-12-10_796ca60` alle sieben Tabellen, 2'100'268 Zeilen und
  121,8 MB Parquet, und eine Kopie von 140 MB, das 510-Fache der Sichten.
- **8.7, fehlende Koordinaten:** Der Abschnitt nannte einen
  Chi-Quadrat-Unabhängigkeitstest in Notebook 03 und 13. Gerechnet wurde er
  nie; die Notebooks vergleichen Anteile je Delikttyp, Notebook 34 das
  Vielfache des Stadtschnitts. Der Text sagt das jetzt und nennt die Faktoren
  (Sexualdelikte 7,5-fach in Chicago, 3,7-fach in Detroit). Die
  LN2-Dokumentation ist seit dem Morgen gleich korrigiert.

`tests/test_forschungsfragen.py` verlangt weiter das Wort „Chi-Quadrat“ in
Kapitel 8, weil LN1 den Test als Verfahren nannte. Sein Docstring behauptete,
der Test sei gerechnet worden; er sagt jetzt, dass er es nie wurde.

**Zwei Referenzwächter waren auf dem Abgabestand rot**, gefunden beim
Gegenlauf dieser Änderung im Nachbau aus dem Archiv, und beide seit dem
6.12.2026:

- `test_dim_city_day_in_52_zaehlt_die_tage_mit_wetter`: #392 hatte die Zeile
  im Konzept auf alle Zeilen gesetzt (4'306), der Wächter verlangte die Tage
  mit Wetter (4'286). Der Eintrag zu #392 sagte, kein Wächter halte die Zeile;
  er läuft nur nicht in der CI. Jetzt nennt die Zeile beides („gemessen an
  4'286 davon“ | 4'306), und der Wächter prüft beides gegen Gold. Gegenprobe:
  4'287 oder 4'305 im Konzept machen ihn rot.
- `test_keine_dokumentzahl_ist_eine_veraltete_kennzahl`: Die 1'507 Objekte des
  Sicherungssatzes in `abgabestand.md` (#393) sah er als veraltete Fassung von
  `bridge_tract_police_area` (1'504). Die Zeile steht jetzt mit Begründung in
  `SCHUTZ`.

Danach im Nachbau aus dem Archiv: 109 Referenzwächter grün, 7 übersprungen
(Elasticsearch und Kibana).

Tests unverändert.

## 10.12.2026 · Der Nachweis für die Abgabe steht auf 796ca60 (Branch `nachweis-796ca60`)

Der Nachweis `docs/nachweise/2026-12-10_796ca60/` führt alle sechzehn
Notebooks auf dem Merge-Commit `796ca60` (#396) aus, im frischen Klon auf dem
Nachbau aus dem Abgabearchiv: fehlerfrei, Datenstand `6c54608789ef`, Release
`2026-11-26T05-27-08Z` passt. H1 172 Läufe, H4 71,2 % und 62,4 %, H6 Median
102,3 s (100,0 bis 102,3 s). Notebook 31: 88'704 Zeilen, NDJSON 89,8 MB, zstd
4,8 MB, fünf Spalten 5,2-mal, Gruppierung 105-mal schneller. Notebook 33: Kopie
140,0 MB, das 510-Fache der Sichten. Der Nachweis `2026-12-10_269dd35` nennt
den Branch-Commit und bleibt als früherer Lauf liegen.

Tests unverändert.

## 10.12.2026 · Der Text der Notebooks steht auf dem Datenmodell der Abgabe (Branch `notebooks-text-datenmodell`)

Eine Durchsicht aller sechzehn Notebooks gegen ihre Ausgaben im Nachweis
`2026-12-09_0119ddf` fand den Text vielerorts auf dem Stand von LN1: ein
Jahrgang 2024, fünf Gold-Tabellen, `fact_offense` mit 345'073 Zeilen, Pläne
für Dinge, die längst gebaut sind. Der Code rechnete da schon über 2021 bis
2026, und Text und Ausgabe standen im Nachweis untereinander und
widersprachen sich. Neun Notebooks waren seit dem 19./20.9.2026 nicht mehr
angefasst worden.

**Drei Fehler im Code, nicht nur im Text.**

- **Notebook 13** suchte den jüngsten Detroiter Vollabzug über alle
  Jahrgänge. Seit dem monatlichen Vollabzug je Jahrgang (3.10.2026) war das
  der von 2026, und Schritt 3 verglich 2024 mit 2026: „366 Tage ohne Fall“
  unter einem Text, der „kein Tag ohne Fall“ sagte. Jetzt liest es nur
  `full/year=2024` und vergleicht die Vollabzüge vom 11.9. und 10.11.2026.
- **Notebook 31** mass den letzten Lauf überhaupt, einen Delta mit 4'918
  Zeilen. Jetzt misst es den jüngsten Vollabzug 2024 (10.11.2026, 88'704
  Zeilen, mit Raw-Schicht, die Abschnitt 6 gegen das Modell hält).
- **Notebook 34, Abschnitt 4** teilte sechs Jahre Fälle durch die Einwohner
  eines Jahres (512,8 je 1'000). Jetzt zählt es das Ratenjahr wie Abschnitt 3.

**Text.** Veraltete Zahlen ersetzt oder als LN1 gekennzeichnet, Gebautes als
gebaut beschrieben, der monatliche Vollabzug und die Silver-Regel „jüngster
Vollabzug als Boden“ ergänzt. In Notebook 38 heisst es 26 statt 25 Gewichte
(Statistics Canada, Tabelle 1), in Notebook 36 sind die Gebiete die sechste
Quelle. Die LN2-Dokumentation ist mitgezogen: Ein Chi-Quadrat-Test, den sie
nannte, ist nirgends gerechnet; der Satz nennt jetzt das Vielfache des
Stadtschnitts aus Notebook 34. Dazu 26 Gewichte, 139,5 MB statt 62 MB für die
Kopie (Notebook 33) und die Gebiete bei H1.

Nicht geändert: `docs/ln2_konzept.md` (Artans Dokument) nennt den
Chi-Quadrat-Test in 8.7 und 62 MB in Z. 376; die `retirement_note` in
`dim_offense` sagt „Falldaten 2024“ (Gold-Generator, nach der Abgabe).

**Nachweis** `docs/nachweise/2026-12-10_269dd35/` auf dem Branch-Commit, im
frischen Klon auf dem Nachbau aus dem Abgabearchiv: fehlerfrei, Datenstand
`6c54608789ef`, Release passt. H6 Median 100,7 s (100,2 bis 118,7 s), H4
71,2 % und 62,4 %. Notebook 31: 88'704 Zeilen, NDJSON 89,8 MB, zstd 4,8 MB,
fünf Spalten 5,2-mal, Gruppierung 106-mal schneller. Nach dem Squash folgt ein
Nachweis auf dem Merge-Commit.

Tests unverändert.

## 09.12.2026 · Der Nachweis für die Abgabe steht auf 0119ddf (Branch `nachweis-0119ddf`)

Die Detroiter Quelle lieferte vom 6. bis 8.12.2026 nur 400 statt rund 846'000
Zeilen; der Nachweis `2026-12-06_cc0abb0` zeigt deshalb in den Notebooks 11
und 12 den leeren Stand. Seit dem 8.12. (11:41 UTC, `dataLastEditDate`) ist
die Quelle wieder vollständig: am 9.12. 847'377 Zeilen.

Der Nachweis `docs/nachweise/2026-12-09_0119ddf/` führt alle sechzehn
Notebooks auf dem Merge-Commit `0119ddf` (#394) aus, wie am 6.12. im frischen
Klon auf dem Nachbau aus dem Abgabearchiv: fehlerfrei, Datenstand
`6c54608789ef`, Release `2026-11-26T05-27-08Z` passt. Der Code ist der von
`cc0abb0`; geändert hat sich nur der Text von Notebook 36. H1 172 Läufe, H4
Chicago 71,2 %, Detroit 62,4 %, Notebook 11 zeigt Detroit mit 847'662 Zeilen.

**H6 hat sich bewegt:** Median 101,4 s (100,5 bis 102,5 s) statt 76,4 s,
derselbe Entwicklungsrechner, Budget 600 s. Ein zweiter Lauf am selben Abend
ergab 102,6 s (101,4 bis 104,9 s); der Neubau vorab brauchte 104 s und 210 s
statt 77 s. Der Rechner war ausgelastet (Last bis 27, Spotlight indizierte
den Klon, Platte zu 98 % voll). Abgelegt ist der erste Lauf. Die Zahl
schwankt mit dem Zustand des Rechners, wie schon am 26.11. (109,1 s) — genau
die Grenze, die H6 ohne festgelegten Referenzrechner hat.

Tests unverändert.

## 09.12.2026 · Notebook 36 nennt H5 und H6 teilweise belegt, wie die Abgabe (Branch `notebook36-bilanz-teilweise`)

Die LN2-Dokumentation führt H5 und H6 als **teilweise belegt**: H5 baute in
der zweiten Umgebung 12 von 13 Tabellen gleich, für H6 ist kein
Referenzrechner festgelegt. Notebook 36 sagte an vier Stellen noch „hält“: in
der Einleitung („Alle sechs halten“), in den Ergebnissen zu H5 und H6 und in
der Bilanz. Die Bilanz nannte für H4 in Chicago zudem „den weitaus grössten
Teil der Zeilen“, ein Rest der 97,9 % vor der Korrektur vom 6.12.; die
Messung zeigt rund sieben von zehn (71,2 %).

Nur Markdown, keine Codezelle. Der Code-Abdruck in `tests/test_nachweise.py`
bleibt deshalb gleich, und der Nachweis `2026-12-06_cc0abb0` bleibt gültig,
bis der neue auf dem Merge-Commit dieses Branches gebaut ist. Den Text zeigt
erst dieser neue Nachweis.

Nicht geändert: `docs/ln2_konzept.md` (Artans Dokument) sagt in 3.3 noch
„Alle sechs halten, zwei mit Einschränkung“ und nennt für H6 den Median vom
26.11. (109,1 s).

Tests unverändert.

## 06.12.2026 · Jupyter auf srv01 liest den Abgabestand, schreibgeschützt (Branch `srv01-jupyter-abgabestand`)

Seit dem Zurücksetzen des Release-Zeigers am 3.12. brachen die Notebooks 34,
37 und 38 auf `srv01` in der ersten Zelle ab: `/app/data` trug Gold vom 26.11.
und Silver vom 29.11., und der Herkunftsnachweis war entwertet. Grafana zeigte
seit demselben Nachmittag „No data“, weil die Metrikdatei neben der Startseite
fehlte. Und das gesicherte Volume trug noch den Sicherungssatz vom 29.11.,
ohne Rohdaten und ohne das Abgabe-Release.

Alle drei sind behoben, ohne den verwalteten Bestand anzufassen; die
Handgriffe stehen in `abgabestand.md`. Neu im Repository ist nur die
Einhängung: Jupyter bekommt das Volume `abgabestand` schreibgeschützt unter
`/app/abgabestand`, und `test_jupyter_haengt_data_schreibgeschuetzt_ein`
verlangt jetzt für jede Einhängung ausser Arbeitsbereich und Datensperren
`:ro`. Anlass: Der Nachbau lag zuerst im Arbeitsbereich, und Christian konnte
eine seiner Parquet-Dateien aus dem Dateibrowser löschen, weil Jupyter als
root läuft. Die Notebooks lehnten den Bestand danach ab, die Prüfsummen
griffen. Die Probe mit der Einhängung ohne `:ro` macht den Test rot.

Die Zahlen der Abgabe ändern sich nicht. Tests unverändert (3'777).

## 06.12.2026 · `dim_city_day` hat 4'306 Zeilen, nicht 4'286 (Branch `docs/konzept-dim-city-day`)

Die Tabelle der Gold-Tabellen im Konzept nannte für `dim_city_day` noch
4'286 Zeilen, den Wert des Zwischenstands vom 20.11.2026 (#263). Das
Abgabe-Release `2026-11-26T05-27-08Z` und der Nachweis
`2026-12-06_cc0abb0` (Notebook 34) zeigen 4'306, also 2'153 Tage × 2 Städte;
das erzeugte Sternbild (`docs/bilder/stern.svg`) hatte die Zahl schon richtig.
Aufgefallen ist es in Artans Review der LN2-Dokumentation (R26). Die übrigen
zehn Zeilenzahlen der Tabelle stimmen mit dem Nachweis überein. Kein Wächter
hält diese Zeile; ihn nachzurüsten wäre eine Codeänderung und kommt nach der
Abgabe.

Tests unverändert.

## 06.12.2026 · Der Nachweis für die Abgabe steht auf cc0abb0 (Branch `nachweis-cc0abb0`)

#390 wurde per Squash gemergt; der Nachweis darin nennt den Branch-Commit
`32097ca`, der nicht auf `main` liegt. Der Code auf `main` ist mit ihm
identisch. Der Nachweis `docs/nachweise/2026-12-06_cc0abb0/` führt alle
sechzehn Notebooks auf dem Merge-Commit `cc0abb0` aus, auf dem Nachbau aus dem
Abgabearchiv im frischen Klon: fehlerfrei, Datenstand `6c54608789ef`, Release
`2026-11-26T05-27-08Z` passt. H4 Chicago 71,2 %, Notebook 37 2 von 2 prüfbaren
Paaren, H6 Median 76,4 s (75,9 bis 77,4 s). `cc0abb0` ist damit der Code der
Abgabe; der Satz `32097ca` bleibt als früherer Lauf liegen.

Tests unverändert.

## 06.12.2026 · H4 in Chicago liegt bei 71,2 %, nicht bei 97,9 %; die Gegenprobe der Quellbewegung rechnet je Paar (Branch `notebooks-h4-und-gegenprobe`)

Gefunden beim Abgleich von Artans Review vom 6.12.2026 mit dem Nachweis
`2026-12-06_f30ef8e`. Codestopp für diese Korrektur aufgehoben.

**H4, Chicago.** Notebook 36 verband Chicagos Bronze nur über die Kennung, über
alle vorhandenen Läufe. Stand eine Kennung in einem älteren Lauf mit anderem
Code, traf ihre alte Bezeichnung den neuen NIBRS-Code aus Silver, und die
Bezeichnung sah mehrdeutiger aus, als sie ist. Die Zahl hing ausserdem davon
ab, welche Läufe gerade vorlagen: 97,9 % auf dem Entwicklungsbestand, 94,8 %
auf dem Nachbau aus dem Archiv. Jetzt verbindet das Notebook wie für Detroit
über Kennung **und** Code, nimmt je Paar die jüngste Fassung und prüft, dass
jede Silver-Zeile genau einmal getroffen wird.

| Chicago | bisher | richtig |
| --- | ---: | ---: |
| mehrdeutige Bezeichnungen | 24 von 31 | 19 von 31 |
| Zeilen darunter | 97,9 % | 71,2 % |
| NIBRS-Codes unter `THEFT` | 12 | 7 |

Die „Verschiebung gegenüber LN1" (71 % → 97,9 %, `THEFT` 7 → 12), die
`ln2_konzept.md` mit den sechs Jahrgängen erklärte, gab es nicht. Das Ergebnis
von H4 bleibt: Es hält in beiden Städten, in Chicago (71,2 %) deutlicher als
in Detroit (62,4 %, unverändert). Sachkorrektur in `ln2_konzept.md`, Kapitel 3.

**Gegenprobe in Notebook 37.** Sie verglich den ältesten mit dem jüngsten
Chicagoer Vollabzug über alle Jahrgänge. Seit Chicago je Jahrgang einen
eigenen Vollabzug lädt, passt das zu keinem Paar, und jeder Nachweissatz seit
dem 3.12.2026 zeigte „WEICHT AB". Jetzt rechnet sie je Paar gegen die
Manifeste desselben Jahrgangs und bricht bei einer Abweichung ab; ein Paar mit
aufgeräumtem Lauf weist sie als nicht prüfbar aus. Auf dem Entwicklungsbestand
stimmen alle 7 prüfbaren Paare.

Dazu im Notebook 36 die H3-Prosa: Sie nannte noch 49 Chicagoer Zeilen in der
doppelten Stunde (ein Jahrgang); gemessen sind 320. Sie verweist jetzt auf die
Zahl der Zelle.

Drei neue Tests führen die korrigierten Zellen auf künstlichen Läufen aus
(`tests/test_notebook_hypothesen.py`, `tests/test_notebook_quellbewegung.py`);
gegen die alte H4-Zelle ist der Test rot. Tests: 3'777, im Standardlauf 3'661.

**Nachweis `docs/nachweise/2026-12-06_32097ca/`**, auf dem Nachbau aus dem
Abgabearchiv im frischen Klon: alle sechzehn Notebooks fehlerfrei, Datenstand
`6c54608789ef`, Release `2026-11-26T05-27-08Z` passt. H4 Chicago 19 von 31,
71,2 %; Notebook 37: 2 von 2 prüfbaren Paaren stimmen, 15 nicht prüfbar (ihre
Läufe liegen nicht im Archiv). H6 diesmal Median 75,5 s (75,3 bis 75,8 s).
Detroits ArcGIS-Dienst lieferte am 6.12.2026 durchgehend nur 400 Zeilen aus
(am 5.12. noch 846'447); die live fragenden Notebooks 11 und 12 zeigen diesen Stand
der Quelle, der Abgabestand ist davon nicht berührt.

## 06.12.2026 · Das README zeigt die zweite Review-Sitzung im Container (Branch `readme-zweite-review-sitzung`)

Aus Christians Abnahmetest: Wie gibt ein Tester lokal einen Antrag frei, wenn
die Vier-Augen-Regel die Freigabe durch den Antragsteller verbietet? Bisher
stand die zweite Sitzung nur in `ENGINEERING_KONSOLE.md`, Schritt 6, und nur
ohne Docker unter Windows. README 4.2 nennt jetzt den Befehl für eine zweite
Konsole `Reviewer` auf Port 18766 im Container, auf demselben `data-konsole/`.
Im Playground geprüft: Sie startet, meldet sich als `Reviewer` mit allen
Rollen und liest denselben Bestand.

Code unverändert, Tests unverändert.

## 06.12.2026 · Konsole mit und ohne Docker nicht auf demselben Bestand (Branch `readme-konsole-eigener-bestand`)

Aus Christians Abnahmetest im Playground: Neben der Docker-Konsole (18765) lief
die Konsole ohne Docker (8765) auf demselben `data-konsole/`. Der Worker im
Container hatte den Antrag gerechnet und unter `/app/data-konsole/…` archiviert;
die Konsole auf dem Rechner sieht ihre Wurzel woanders und lehnte den Pfad in
`impact_archive.checked` ab: »Nachweise« zeigte „Ungueltiger Archivpfad". Der
Nachweis selbst war vollständig, über 18765 kamen Bericht, Artefakte und ZIP.
README 4.2 sagt jetzt, dass die beiden Wege nicht gleichzeitig denselben Bestand
nutzen. Relative Pfade im Code wären die gründlichere Lösung, berühren aber gut
zwanzig Stellen der Konsole und bleiben für nach der Abgabe.

Code unverändert, Tests unverändert.

## 06.12.2026 · Der Nachweis für die Abgabe steht auf f30ef8e (Branch `nachweis-f30ef8e`)

#386 hat Code nach `cd88775` geändert (`serving.pruefe_stand`). Der Nachweis
`docs/nachweise/2026-12-06_f30ef8e/` führt alle sechzehn Notebooks auf dem
Merge-Commit `f30ef8e` aus, auf dem Nachbau aus dem Abgabearchiv: fehlerfrei,
Datenstand `6c54608789ef`, Release `2026-11-26T05-27-08Z` passt. `f30ef8e` ist
damit der Code der Abgabe; die Sätze davor bleiben als frühere Läufe liegen.

Nachgetragen zum README-Durchgang: Die Live-Läufe sind grün. README 3.1 auf dem
Rechner in 69 min (1'928'680 Taten, frische Quelldaten), alle 18 Einzelstufen
aus 3.2, und `docker compose run --rm strecke` neben dem ganzen Stapel in
72 min mit den DuckDB-Grenzen und ohne OOM.

Tests unverändert.

## 06.12.2026 · Der README-Durchgang auf dem Tag findet sechs Stellen (Branch `nachbau-ohne-fehlalarm`)

Durchgang aller README-Schritte auf dem Tag `ln2-abgabe` (`4c1bb07`), in einem
frischen Klon von GitHub, mit eigener Umgebung, leerer Shell-Umgebung und den
Anhängen ohne Anmeldung heruntergeladen. Ausgelassen nur Abschnitt 5 (Google
Cloud, kostet). Gefunden:

1. **Platzbedarf, Rundungsgrenze.** Zwei Nachbauten aus dem Archiv liegen
   11,7 KB auseinander (Parquet-Metadaten, Fliesskomma-Endstellen in
   `dim_tract`, DuckDB-Datei), und die Summe kippte von 1'709,6 auf
   1'709,5 MB. Der Wächter verlangte die abgelegte Datei byteweise. Jetzt:
   derselbe Text, jede Zahl im Spielraum der übrigen Wächter der Datei; zwei
   Läufe auf denselben Daten bleiben byteweise gleich.
2. **`pruefe_stand`: „12 von 12 weichen ab“.** Mit laufendem Elasticsearch
   verglich der Wächter das nachgebaute Gold byteweise mit dem Release. Neues
   Urteil `nachgebaut`: Weicht die Prüfsumme ab, aber stimmen
   Eingangs-Fingerabdruck, Vertrag und Zeilen mit `release.json` überein, ist
   es derselbe Stand. Eine neue Ingestion ändert den Fingerabdruck und bleibt
   `weicht ab`.
3. **Grafana „Release publiziert“ zeigte „No data“** nach einem Lauf ohne
   Release (am 5.12. schon gefragt). Ein Messwert 0 hätte
   `ReleaseNichtPubliziert` ausgelöst; die Kachel fällt stattdessen auf −1
   zurück und zeigt „kein Release“.
4. **README 4 und 4.2, Reihenfolge der Konsole.** In der dokumentierten
   Reihenfolge legt `alles up` (4) `data-konsole/` leer an und übernimmt ihn
   ohne Vergleichsbasis; 4.2 scheiterte danach an `mkdir: File exists`.
   README 4 legt den Bestand jetzt vor dem ersten Start an, 4.2 nennt den
   Weg, einen schon übernommenen beiseitezulegen.
5. **README 3.3:** Die Kommandozeile `duckdb` kommt nicht mit
   `requirements.txt`; jetzt steht es da, mit dem Weg über Python.
6. **README 3.5:** `release holen` braucht SeaweedFS; steht jetzt in der
   Tabelle.

Alles Übrige lief wie beschrieben: 2.3 grün, 2.4 Nachbau in 67 s, 3.3 genau
die Raten der Tabelle (94,4 und 124,7), Dashboard mit 259'671 Fällen und 94,4
für Chicago 2024, Einstiegsseite byteweise gleich, 3.5/3.6, der ganze Stapel
aus 4 mit `laden`, 4.1, die Konsole mit Antrag im Worker-Container (62'861
Datensätze), Jupyter mit Notebook 34 und 37, `ruff`.

- Sieben neue Tests: 3'774, im Standardlauf 3'658.

## 06.12.2026 · Der Nachweis für die Abgabe steht auf cd88775 (Branch `nachweis-cd88775`)

#384 hat Code nach `b155972` geändert (`orchestration.sicherungssatz`). Der
Nachweis `docs/nachweise/2026-12-06_cd88775/` führt alle sechzehn Notebooks auf
dem Merge-Commit `cd88775` aus, zum ersten Mal auf einem Nachbau aus dem
Abgabearchiv statt auf einem Entwicklungsbestand: fehlerfrei, Datenstand
`6c54608789ef`, Release `2026-11-26T05-27-08Z` passt. `cd88775` ist damit der
Code der Abgabe; die Sätze davor bleiben als frühere Läufe liegen.

Tests unverändert.

## 06.12.2026 · Der Nachbau aus dem Abgabearchiv hält alle Referenzwächter (Branch `archiv-vollstaendig`)

Christians Test des Abgabe-Release: das Archiv entpackt, nachgebaut,
`pytest -m referenzstand` - 10 Wächter rot. Einzeln eingeordnet, und
keiner davon betraf eine Zahl der Abgabe:

- **Drei zu Elasticsearch** brachen ab, weil der Nachbau keinen Zeiger
  `releases/AKTUELL.json` hatte. Das Archiv trug ihn nicht.
- **Sechs zum Platzbedarf und einer zum Feldkatalog** prüften erzeugte
  Dokumente, die aus Christians Entwicklungsbestand gemessen waren
  (3'625,4 MB, 14 Release-Stände, Release `approved-9d265b70…`). Ein Nachbau
  aus dem Archiv konnte sie nie treffen.
- Dabei aufgefallen, und das ist der eigentliche Fund: **`silver/source_change`
  fehlte im Archiv.** Die Tabelle wird fortgeschrieben statt neu gebaut und
  lässt sich nicht nachrechnen. Der Nachbau ergab 38'662 Zeilen Quellbewegung,
  das Abgabe-Release hat 113'745 (der Feldkatalog nannte 170'567, den Stand
  des Entwicklungsrechners).

Geändert:

- `orchestration.sicherungssatz` nimmt `silver/source_change` mit
  (`FORTGESCHRIEBEN`, verglichen nach Inhalt statt nach Dateizahl) und legt
  den Zeiger dazu. Der Satz: 1'329,9 MiB in 1'507 Objekten und der Zeiger.
  Die Tabelle im Eimer ist noch der Stand vom 13.11., aus dem das
  Abgabe-Release gebaut wurde (gleiche Bauzeit, 113'745 Zeilen).
- Ein Nachbau aus dem neuen Archiv ist inhaltlich gleich zum Abgabe-Release,
  `source_movement` und alle Serving-Tabellen eingeschlossen; nur in
  `dim_tract` weichen 252 Zeilen in den letzten Stellen von Fliesskommazahlen
  ab, wie bei H5.
- `docs/intern/platzbedarf.md` und `docs/feldkatalog.md` sind jetzt aus diesem
  Nachbau erzeugt, nicht mehr aus einem Entwicklungsbestand. Schichtgrössen
  in `architektur-ist-und-ziel.md` A.1 und im Einseiter: raw 431,4 MB,
  bronze 490,8, silver 222,7, gold 91,2, serving 3,1, releases 470,4 MB; ein
  Release 198,3 MB. Die Hochrechnung für 2021–2026 sinkt von 3,84 auf
  2,55 GB, weil der Entwicklungsbestand Konsolen-Releases mit eigenem
  Silver enthielt.
- README 2.4 (neu): der Nachbau aus dem Archiv, Schritt für Schritt. README
  4.2 und `ENGINEERING_KONSOLE.md`: Die Konsole übernimmt das Abgabe-Release
  aus dem Archiv ohne `KONSOLE_BASISRELEASE`.
- Sechs neue Tests: 3'767, im Standardlauf 3'651.

Lehre aus dem Bau: Ein Lauf in einem zweiten Klon mit dem Python des
Hauptrepos schrieb Silver, Gold und Serving ins Hauptrepo, weil die
editierbare Installation dorthin zeigt und die Stufen ihre Vorgabe-Wurzel von
dort nahmen. Inhaltlich gleich (derselbe Fingerabdruck), aber ein Klon braucht
eine eigene Umgebung oder `PYTHONPATH` und `--data-root`.

## 05.12.2026 · Der Nachweis für die Abgabe steht auf b155972 (Branch `nachweis-b155972`)

#382 hat Code nach `8febd7e` geändert (`platform_admin`, `docker-compose.yml`).
Der Nachweis `docs/nachweise/2026-12-05_b155972/` führt deshalb alle sechzehn
Notebooks noch einmal aus, auf dem Merge-Commit `b155972`: fehlerfrei,
Datenstand `6c54608789ef`, Release `2026-11-26T05-27-08Z` passt. `b155972`
ist damit der Code der Abgabe; der Satz auf `8febd7e` bleibt als früherer
Lauf liegen.

Tests unverändert.

## 05.12.2026 · Strecke und Konsole laufen lokal aus dem Abgabearchiv (Branch `compose-duckdb-grenzen-und-konsolenbasis`)

Zwei Funde beim Durchspielen der Abgabe mit Docker. Der Codestopp vom 5.12.
ist dafür auf Christians Anweisung aufgehoben.

**Die Strecke starb mit `-9`.** `docker compose run --rm strecke` setzte keine
DuckDB-Grenzen. DuckDB rechnete mit der ganzen Docker-VM (4,8 GiB), obwohl
Elasticsearch, Kibana und ClickHouse daneben 2,9 GiB belegten, und
`silver · crime_offense` wurde vom Kernel beendet. Nachgestellt mit dem
Archiv; mit den Grenzen der srv01-Pipeline (896 MB, zwei Threads,
Auslagerung nach `data/duckdb-tmp`) lief derselbe Lauf daneben in 3:12 min
grün durch, 1'900'131 Taten.

**Die Konsole hatte keinen Bestand.** Ein frischer `data-konsole/` ist leer,
und jeder Mapping-Antrag scheiterte mit „Keine lokalen Bronze-Daten für den
Kandidatenaufbau vorhanden". Das Archiv dorthin entpackt reicht nicht ganz: Es
enthält keinen Zeiger, die Konsole übernahm keine Vergleichsbasis, und der
Auswirkungsbericht zeigte alle 1'922'278 Zeilen als neu. Mit dem Zeiger auf
`2026-11-26T05-27-08Z` ergab Chicago `0860` von 23C auf 23H 62'861 geänderte
Datensätze, so viele trägt der Code im Abgabe-Release; nach der Freigabe stand
er im neuen Release vollständig auf 23H. Geprüft ohne Docker und im
Worker-Container.

- `docker-compose.yml`: `strecke` mit den drei DuckDB-Variablen;
  `konsole-init` reicht `KONSOLE_BASISRELEASE` als `--basis-release` durch.
- `platform_admin enable-managed --basis-release`: setzt den Zeiger auf ein
  entpacktes Release, nur lokal, nur auf einem noch nicht verwalteten
  Bestand und erst nach der Prüfung aller Dateien gegen ihre Hashes.
- Die Fehlermeldung nennt den nächsten Schritt.
- README 4.2 und 4.3, `ENGINEERING_KONSOLE.md` Schritt 5.
- Elf neue Tests: 3'761, im Standardlauf 3'645.

## 05.12.2026 · Drei Census-Läufe gehören zum Abgabestand (Branch `pin-tiger-place-abgabe`)

Gegenprobe am Release `ln2-abgabe`: Das Datenarchiv entpackt in eine leere
Ablage, dann `run_all --ohne-ingestion --jahre 2021-2026`, ohne Eimer und ohne
Quellen. Abbruch bei `silver · place_2021`: Die `tiger_place`-Läufe der
Vintages 2021, 2022 und 2023 (`run_20261004T165015580607Z`,
`…165017875266Z`, `…165020053035Z`) waren nicht gepinnt. `release.json` nennt
sie in seiner Herkunft nicht; die Prüfung der 123 Herkunftsläufe konnte sie
deshalb nicht finden.

Mit den drei Läufen läuft der Nachbau in 99 s durch. Silver hat denselben
Fingerabdruck `6c54608789ef` wie das Abgabe-Release, Gold 1'900'131 Zeilen;
8 von 11 Gold-Tabellen sind gleich, drei weichen nur in den letzten Stellen
von Fliesskommazahlen ab (Schwerpunkte, Flächenanteil), wie bei H5.

- `config/referenzstand.csv`: die drei Läufe, Grund `Abgabe`.
- `storage-architektur.md` (Nachtrag), `architektur-ist-und-ziel.md` B.6:
  1'328,0 MiB in 1'505 Objekten.

Offen nach dem 31.1.2027: `release.json` soll alle Eingänge nennen, auch die
Census-Orte.

## 04.12.2026 · Der Nachweis für die Abgabe steht auf 8febd7e (Branch `nachweis-8febd7e`)

#379 hat Code nach `d970014` geändert (`orchestration.sicherungssatz`). Der
Nachweis `docs/nachweise/2026-12-04_8febd7e/` führt deshalb alle sechzehn
Notebooks noch einmal aus, auf dem Merge-Commit `8febd7e`: fehlerfrei, ohne
zweiten Versuch, Datenstand `6c54608789ef`, Release
`2026-11-26T05-27-08Z` passt. `8febd7e` ist damit der Code der Abgabe; der
Satz auf `d970014` bleibt als früherer Lauf liegen.

Tests unverändert.

## 04.12.2026 · Der Sicherungssatz nimmt die Rohdaten mit (Branch `fix/sicherungssatz-rohdaten`)

Beim Messen der Daten für die Abgabe aufgefallen: `orchestration.sicherungssatz`
hat das Raw keines gepinnten Laufs je geholt. `verzeichnisse_oben` legte je
Verzeichnisname einen Pfad ab, Raw und Bronze heissen gleich, und Bronze
überschrieb Raw. Damit fehlten im Volume `urbancrime_sicherung` 389,8 MiB in
1'037 Objekten; oben im Eimer lagen sie die ganze Zeit.

- `verzeichnisse_oben` führt je Name eine Liste von Pfaden.
- Neuer Test `test_raw_und_bronze_desselben_laufs_kommen_beide_hinein`. Der
  bestehende `test_der_satz_nennt_jeden_gepinnten_lauf_und_das_release` hatte
  den Fehler festgeschrieben: Er legte `run_A` in Raw und Bronze an und
  erwartete die Kennung einmal. Er vergleicht jetzt die Menge der Kennungen.
- `storage-architektur.md` (Nachtrag) und `architektur-ist-und-ziel.md`, B.6:
  am 4.12.2026 1'274,5 MiB in 1'481 Objekten. Die Messung vom 18.10. bleibt
  als damaliger Stand stehen.
- `docs/referenz` neu gebaut (Docstring).

Auf `srv01` wächst das Volume beim nächsten Holen um das Raw, die Sicherung
nach B2 entsprechend. Weil Code nach `d970014` geändert hat, wird der
Nachweissatz auf dem neuen Commit neu gebaut.

## 04.12.2026 · Der Zugang der Prüfenden gilt bis Ende Januar, so lange bleibt srv01 beim Abgabestand (Branch `pruefzugang-bis-ende-januar`)

Entscheid Christian, 4.12.2026: Die Prüfenden schauen allenfalls erst nach dem
Kolloquium. Die Access-Policy aus FR-23 entsteht deshalb am 10. oder 11.12.2026
und gilt bis zum 31.1.2027. Danach wird sie von Hand gelöscht, weil Access für
diese Policies kein Ablaufdatum kennt.

Daraus folgt: `srv01` zeigt bis Ende Januar den Abgabestand. Der Montagslauf
bleibt ausgesetzt, und in der Konsole wird nichts freigegeben. Bisher hiess
es, der Lauf komme nach dem Kolloquium wieder und störe nicht.

- `offene-punkte.md`: S-13 (Montagslauf, Konsole) jetzt „nach dem 31.1.2027“;
  neu S-15 mit dem Ablauf für die Policy.
- `abgabestand.md` und `fr-stand.md` nennen die Frist.

Tests unverändert.

## 04.12.2026 · Der Nachweis für die Abgabe steht auf d970014 (Branch `nachweis-abgabestand`)

Nach Artans #376 (Detroit-Client, Einstiegsseite) ist `d970014` der Code der
Abgabe. Der Nachweis `docs/nachweise/2026-12-04_d970014/` führt alle sechzehn
Notebooks darauf aus, fehlerfrei und ohne zweiten Versuch; das Release
`2026-11-26T05-27-08Z` passt zum Arbeitsstand. Kein Rechnerpfad und kein
Schlüssel in den Ausgaben. Die Notebooks 11 und 12 laufen damit über den
neuen Detroit-Client.

Lokal grün: `python -m pytest -m ""`, 3'749 Tests.

Tests unverändert.

## 04.12.2026 · Zwei Regressionstests zum Detroit-Import (Branch `feature/onprem-detroit-import`)

Die Tests decken gzip-Antworten und den Wiederholungsversuch nach einem abgebrochenen Abruf ab. Damit umfasst die Sammlung 3'749 Tests, davon 3'633 in der Standardauswahl.

## 03.12.2026 · Das README ordnet rote Referenzwächter nach einem Neuaufbau ein (Branch `readme-referenzstand-und-konsolenlink`)

Aus Artans Installationstest unter Windows vom 3.12.2026 (UAT):

- **Referenzstand nach einem Neuaufbau.** Gegen einen frisch aus den Quellen
  gebauten Bestand waren 53 der Referenzwächter rot. Erwartbar ist ein Teil
  davon, weil neuere Daten die festgehaltenen Zahlen verschieben (1'927'319
  statt 1'900'131 Taten). Erklärt sind damit aber nicht alle: Jede Abweichung
  ist einzeln als Datenstand oder als verletzte Eigenschaft einzuordnen. Das
  README sagt das jetzt in 2.3, und dass die Referenzwerte dafür nicht
  angepasst werden. Die Einordnung der 53 steht noch aus.
- **Der Absprung zur Konsole.** Lokal startet das Dashboard ohne Compose-Dienst;
  ohne `DASHBOARD_KONSOLE_URL` fehlt in »Datenqualität« die Spalte »Aktion«,
  ohne Meldung. Das README nennt die Variable jetzt in 3.4.

Die Beispielzahl 1'927'319 sah für den Zahlenwächter wie eine veraltete Fassung
von `silver/crime_offense` aus; ihre Zeile steht mit Begründung in `SCHUTZ`.

Tests unverändert.

## 03.12.2026 · Alle sechzehn Notebooks liegen ausgeführt im Nachweis (Branch `nachweise-alle-notebooks`)

Die Beurteilung von LN1 vermisste gespeicherte Notebook-Ausgaben. Seit dem
7.11.2026 lagen sie für die sieben belegenden Notebooks (31, 33 bis 38) unter
`docs/nachweise/`. Die neun zu den Quellen und zur Ingestion (01, 02, 03, 11,
12, 13, 21, 22, 32) gab es weiter nur ohne Ausgaben.

- `tools/build_nachweise.py` führt jetzt **alle sechzehn** aus. Die Notebooks
  in `notebooks/` bleiben ohne Ausgaben (`tests/test_notebooks.py`).
- **Neben dem HTML liegt das ausgeführte `.ipynb`.** GitHub zeigt HTML nur als
  Quelltext, ein Notebook dagegen mit allen Ausgaben.
- **Bezug je Notebook** in `nachweis.json`: Sieben fragen die Quelle live ab
  (01, 02, 11, 12, 21, 22, 32), ihre Ausgaben zeigen den Stand am Tag des
  Laufs. Die übrigen lesen den Bestand.
- **02 läuft zuletzt.** Es lädt fünf Datensätze als neuen Bronze-Lauf in die
  Kopie; vor 36 hätte der Replay ihn mitgebaut.
- **Keine Geheimnisse im Nachweis.** Das Werkzeug entfernt Schlüssel und
  Tokens aus der Umgebung. Notebook 01 verlangte den Socrata-Token zwingend
  und nimmt ihn jetzt optional wie die Pipeline. Notebook 21 führt die
  Census-Antwort ohne Schlüssel ohnehin absichtlich vor („Missing Key“).

Tests: 3'708 → 3'747, Standardauswahl 3'592 → 3'631. Neu: das ausgeführte
Notebook je Nachweis, dass ein bereinigtes Notebook sich schreiben lässt, dass nur ein
Live-Notebook bis zu drei Versuche bekommt (die Chicagoer API antwortete im
ersten Bau einmal nicht), der Bezug, die Reihenfolge und dass jedes Notebook
erfasst ist; die bestehenden Prüfungen je Notebook laufen jetzt über sechzehn
statt sieben.

## 03.12.2026 · Die Serversicherung läuft wieder (Branch `sicherung-wieder-gruen`)

Die Zusage „gesichert wird jede Nacht, am Monatsersten wird das Zurückspielen
geprobt“ galt vom 15.11. bis 3.12.2026 nicht. Jeder Nachtlauf scheiterte, weil
das Konto bei B2 an seiner Speichergrenze von 10 GB stand: Die Volumes waren als
`.tar.gz` gepackt, und in komprimierten Archiven erkennt restic keine gleichen
Teile wieder. Die Rückspielprobe vom 1.12. war ebenfalls rot.

Seit dem 3.12.2026 gilt die Zusage wieder. Das Repository bei B2 ist neu
angelegt, die Volumes liegen als `.tar` darin. Der erste Snapshot entstand um
20:06 (3,45 GiB), und die Rückspielprobe war am selben Abend grün.
`offene-punkte.md` führt das als S-14. Zwei Punkte bleiben offen: Der Fix ist
auf `srv01` noch nicht eingecheckt (S-12), und nach dem Kolloquium kommen
Montagslauf und Konsole zurück (S-13).

Tests unverändert.

## 03.12.2026 · Die Karten lassen rund um die Stadt einen Rand (Branch `karte-mit-rand`)

Gemeldet von Christian: In »Geografie« waren Chicagos Tracts im Norden und im
Süden nicht ganz zu sehen. Der Ausschnitt endete genau an der äussersten
Koordinate. Der Rahmen schnitt die Umrisslinien ab, der Nordpfeil lag über dem
Nordufer bei Rogers Park und die Massstabsleiste über dem Süden. Es fehlte
keine Fläche; alle 793 Tracts waren in den Daten.

`serving.dashboard.geografie.pfade` legt jetzt auf jeder Seite einen Rand von
5 % der längeren Seite um die Städte (`KARTENRAND`). Das gilt für Tracts,
Sechsecke, Polizeibezirke und Stadtteile, weil alle denselben Ausschnitt
rechnen. Im Browser geprüft gegen den Abgabestand, für Chicago allein und für
beide Städte. An den Zahlen ändert sich nichts.

Tests: 3'707 → 3'708 (`test_die_karte_laesst_rund_um_die_stadt_einen_rand`);
zwei bestehende Tests rechnen den Rand mit ein. Standardauswahl 3'591 → 3'592.

Nebenbei: `abgabestand.md` nennt seit #371 die Tatzahl der Konsolenfreigabe
vom 28.11. (1'902'868). Der Referenz-Wächter hielt sie für eine veraltete
Fassung von `gold/fact_offense` und war rot; die Zeile steht jetzt mit
Begründung in seiner Liste `SCHUTZ`. Die Einstiegsseite auf `srv01` ist nicht
mehr offen. `docs/referenz/` ist neu erzeugt.

## 03.12.2026 · srv01 zeigt den Abgabestand, der Montagslauf ist ausgesetzt (Branch `srv01-abgabestand-festhalten`)

Nach #370 zeigte `srv01` noch die Konsolenfreigabe vom 28.11.
(`approved-5c2f…-9c4380c9`). Sie hat 1'902'868 statt 1'900'131 Taten in
`gold/fact_offense`, und fast jede Tabelle weicht ab. Das Dashboard zeigte
also andere Zahlen als die Abgabedokumente.

- **Zeiger zurück auf `2026-11-26T05-27-08Z`.** Im verwalteten Betrieb bricht
  `release zuruecknehmen` ab, und die Konsole kann nicht zurückschalten.
  Der Weg (verwaltete Datei beiseite, zurücknehmen, `enable-managed`) steht
  jetzt in `storage-architektur.md`. Die Konsole führt das Release seither als
  Grundlage.
- **Montagslauf ausgesetzt** bis nach dem Kolloquium. Ein Lauf am 7.12.
  hätte ein neueres Release aktiv gemacht.
- **Offen:** Die Einstiegsseite auf `srv01` nennt noch den 28.11.
  (`abgabestand.md`).

Tests unverändert.

## 03.12.2026 · Der Stand vom 26.11. ist der Abgabestand und gepinnt (Branch `abgabestand-pinnen`)

**Entscheid (Christian, 3.12.2026):** Abgabestand ist das Release
`2026-11-26T05-27-08Z`, nicht wie bisher geplant der Montagslauf vom 7.12.
Alle Abgabedokumente, der Nachweissatz `2026-12-03_4bceb6e` und die Wächter
stehen schon auf diesem Stand. Die Zahlen ändern sich deshalb nicht. Code darf
bis zur Abgabe noch ändern; der Commit des Abgabestands wird danach
festgehalten.

- **Pin `Abgabe`** in `config/referenzstand.csv`: 110 Läufe aus
  `orchestration.aufraeumen --pinnen Abgabe` und die Zeile für das Release.
  Zusammen mit den Läufen, die schon als `LN2` gepinnt waren, sind alle 123
  Läufe gepinnt, die `release.json` nennt. Gegenprobe: Der
  `input_fingerprint` von `silver/crime_offense` (`6c546087…`) ist derselbe
  wie im Release.
- **Wortlaut:** „Zwischenstand, nicht der Abgabestand“ heisst jetzt
  „Abgabestand“ in `architektur-ist-und-ziel.md`, `eine-zahl.md`,
  `zaehlperspektiven.md` (zweimal), `datenhistorie.md`, `ln2_konzept.md` und
  `abgabestand.md`. `eine-zahl.md` sagt nicht mehr „gepinnt ist dieser
  Zwischenstand nicht“. In `architektur-ist-und-ziel.md` standen an zwei
  Stellen noch 111 statt 116 Referenzstand-Wächter.
- **Offen auf srv01:** Der Pin gilt dort erst mit einem neuen Abbild. Aktiv
  ist im gemeinsamen Eimer noch die Konsolenfreigabe vom 28.11.
  (`approved-5c2f…-9c4380c9`), nicht das gepinnte Release.

Tests unverändert.

## 03.12.2026 · Ein Wächter hält den Anteil nicht verorteter Fälle im Konzept (Branch `waechter-nicht-verortet`)

Im Konzept (Kapitel 8) stand für Chicago bis #368 der Anteil vom Release des
10.11. Kein Test las den Satz, deshalb fiel die veraltete Zahl erst beim
Abgleich mit dem LN2-Entwurf auf. Neu prüft
`test_nicht_verortete_faelle_in_kapitel_8` (Marker `referenzstand`) beide
Prozentwerte gegen `gold/fact_offense`. Gezählt wird wie im Dashboard
„Geografie“: Fälle (`counts_case`) mit `geo_status = 'missing_coordinate'` an
allen Fällen des Ratenjahrgangs, je `reporting_city`. Mit 0,83 % für Chicago
schlägt der Wächter an.

Tests: 3'706 → 3'707 (Referenzstand 115 → 116), Standardauswahl unverändert
3'591.

## 03.12.2026 · Das Konzept nennt den Anteil nicht verorteter Fälle nach dem Release vom 26.11. (Branch `konzept-nicht-verortet-084`)

Sachkorrektur in `docs/ln2_konzept.md`, Kapitel 8: Für Chicago standen dort
noch 0,83 % nicht verortete Fälle im Ratenjahrgang 2024. Der Wert stammt vom
Release `2026-11-10T13-47-23Z`. Auf dem Release `2026-11-26T05-27-08Z` haben
2'177 von 259'671 Fällen keine Koordinate, das sind 0,84 %. Detroit bleibt bei
0,28 %. Der Eintrag vom 12.11. weiter unten nennt den damaligen Stand und
bleibt so.

Tests unverändert.

## 03.12.2026 · Das Konzept nennt H4 für beide Städte (Branch `konzept-h4-beide-staedte`)

Sachkorrektur in `docs/ln2_konzept.md`, Kapitel 3: Die 97,9 % zu H4 standen
dort ohne Stadt, gemessen waren sie nur für Chicago. Seit #366 misst Notebook 36
auch Detroit (62,4 % der Zeilen, `FRAUD` mit 9 Codes). Absatz und
Ergebnistabelle nennen jetzt beide Städte; Aufbau und Formulierung bleiben.

Tests unverändert.

## 03.12.2026 · Notebook 36 misst H4 auch für Detroit (Branch `h4-detroit`)

Anlass war Artans Review der LN2-Dokumentation vom 2.12.2026 (R11): Die
Messung zu H4 betraf nur Chicago, und der Text sagte das nicht. Detroit führt
neben dem MICR-Code `state_offense_code` eine Kategorie `offense_category`, das
Gegenstück zu Chicagos `primary_type`. Notebook 36 misst jetzt beide Städte nach
derselben Methode.

Ein Schritt kommt für Detroit dazu: Detroit ändert alte Einträge in grossem
Umfang, und ein Eintrag kann über die Läufe mehr als eine Kategorie tragen.
Verbunden wird deshalb über Kennung und Code, je Paar mit der Kategorie der
jüngsten Fassung. Alle 504'440 Silver-Zeilen Detroits finden so genau eine
Bezeichnung; das Notebook prüft das mit einem `assert`.

| H4, alle Zeilen 2021–2026 | Chicago | Detroit |
| --- | ---: | ---: |
| Kategoriebezeichnungen | 31 | 32 |
| davon mit mehr als einem NIBRS-Code | 24 | 15 |
| Zeilen unter solchen Bezeichnungen | 97,9 % | 62,4 % |
| breiteste Bezeichnung | `THEFT`, 12 Codes | `FRAUD`, 9 Codes |

Gemessen am lokalen Bestand vom 3.12.2026. H4 hält in beiden Städten, in
Detroit schwächer: Seine Kategorien sind feiner geschnitten. Die Bilanz des
Notebooks sagt das jetzt so. Die Chicagoer Werte bleiben unverändert.

Noch nicht nachgezogen sind `docs/ln2_konzept.md` (Abschnitt zu den
Hypothesen, Artans Dokument) und der LN2-Entwurf. Beide nennen für H4 nur die
Chicagoer 97,9 %, ohne die Stadt zu nennen.

Die Nachweise sind neu gebaut, weil `tests/test_nachweise.py` jede Änderung an
einem Notebook bemerkt.

Tests unverändert.

## 03.12.2026 · `laden` verträgt einen zweiten Start, und lokal wartet `compose wait` statt `--wait` (Branch `laden-ein-zweites-mal`)

Die Probe, die in #364 offen blieb: das Profil `alles` komplett, mit `laden`
gegen die eigenen Analysedienste. Zwei Befunde, beide aus #364.

**`laden` scheiterte bei jedem Start nach dem ersten.** Der Indexname in
Elasticsearch hängt am Release, und ein zweites `PUT` darauf beantwortet
Elasticsearch mit 400 „resource_already_exists_exception“. Auf `srv01` kam das
nie vor, weil jeder Lauf ein neues Release bringt; lokal startet `laden` mit
jedem `up`. Jetzt prüft `load_elasticsearch.lade` einen Index, der schon hinter
dem Alias steht, nur nach (derselbe Abgleich wie nach dem Laden). Einen Index
ohne Alias, den Rest eines gescheiterten Laufs, baut es neu. Das Testdoppel
überschrieb einen bestehenden Index bisher still und verbarg den Fehler; es
antwortet jetzt wie Elasticsearch. ClickHouse (`CREATE OR REPLACE`) und Kibana
vertrugen den zweiten Lauf schon.

**`up --wait` meldet jeden Einmallauf als Fehler.** Mit Compose 5.6.1 endete
`docker compose --profile alles up -d --wait` mit Code 1, sobald
`betriebsstand` fertig war, auch mit Exit 0, und wartete nicht auf `laden`.
Seit #364 trägt jedes lokale Profil einen Einmallauf. Die Anleitungen nehmen
jetzt `up -d` und danach `docker compose wait laden`, das wartet und den
Exit-Code weitergibt (geprüft mit Exit 3). Nachgezogen: README 4,
`docker-compose.yml`, die lokale Startseite, `storage-architektur.md`,
Werkstattbuch, `tools/build_dashboardbilder.py`. Ein Wächter verbietet
`--profile … --wait` an diesen Stellen.

Gemessen am 3.12.2026: `alles` gestartet, `laden` zweimal, beim zweiten
„stand schon, nachgeprüft“ für alle zwölf Indizes, 7 Dashboards, 5
ClickHouse-Tabellen, Exit 0.

Tests: 3'702 → 3'706.

## 02.12.2026 · Lokal startet ein Aufruf alle Docker-Dienste samt Konsole (Branch `lokal-alles-in-einem-compose`)

Gewünscht von Christian: Abschnitt 4 des README war zu verzweigt – drei
Profile oder Abbilder, sechs Python-Befehle zum Laden und eine Konsole, die
nur ohne Docker lief. Jetzt startet

```bash
docker compose --profile alles up -d --build --wait
```

ClickHouse, Elasticsearch, Kibana, Prometheus, Grafana und die
Engineering-Konsole mit ihrem Worker. Neu in `docker-compose.yml`, alle aus dem
Abbild der Strecke, das Compose selbst baut:

- `laden` lädt das aktive Release nach Elasticsearch, Kibana und ClickHouse,
  sobald die drei gesund sind,
- `betriebsstand` schreibt den Betriebsstand für Grafana,
- `konsole-init`, `konsole` und `worker`: die Konsole auf
  `127.0.0.1:18765`, mit eigenem Bestand in `data-konsole/`,
- `strecke` (nur eigenes Profil): `docker compose run --rm strecke` ersetzt
  den langen `docker run` aus 4.3.

Der Entscheid vom Morgen bleibt: Ohne Profil startet nichts, und `analyse`,
`betrieb` und das neue `konsole` gehen weiter einzeln. Jeder lokale Container
arbeitet mit `STORAGE_BACKEND=local` und liest aus der `.env` nur den Census-
und den Socrata-Schlüssel – auch auf einem Rechner, dessen `.env` auf den
gemeinsamen Eimer zeigt. Der bisherige `docker run --env-file .env` hätte dort
nach SeaweedFS publiziert.

**Ein Fehler im README nebenbei.** 4.4 startete die Konsole ohne
`ADMIN_RELEASE_MODE`; die Vorgabe `coupled` verlangt für jede Freigabe einen
Pull Request, und die scheiterte lokal an „ADMIN_GITHUB_REPOSITORY als
owner/repo konfigurieren“. Container und README setzen jetzt `separate`.

**Wohin die Konsole committet** (Frage von Christian): lokal nirgends. Auf
`srv01` stellt der Worker jede Freigabe über die GitHub-API als Pull Request in
`ADMIN_GITHUB_REPOSITORY`, mit dem Token aus der `.env`. Das Repository stand
fest in `docker-compose.srv01.yml`; ein Neuaufbau aus einem Fork hätte Artans
Repository angesprochen. Es ist jetzt über die `.env` überschreibbar, die
Vorgabe ist dieselbe. In der `.env` auf `srv01` ist die Variable nicht gesetzt,
der Betrieb ändert sich nicht.

Für den Container braucht `platform_admin serve` die Option `--bind`: Der
Server band fest an 127.0.0.1, und Dockers Weiterleitung erreicht die Loopback
des Containers nicht. Ohne Option bleibt es bei 127.0.0.1; nach aussen hängt
der Port auch im Container an 127.0.0.1, und die Konsole nimmt weiter nur
localhost als Host an. `.dockerignore` schliesst `data-konsole/` aus.

Durchgespielt am 2.12.2026 auf macOS: Profil `konsole` gebaut und gestartet
(Link im Log, ohne Token 401, mit Token der Zustand), ein zweiter Start meldet
`already_managed`, `betriebsstand` schreibt 67 Messwerte, `strecke` meldet
`Modus: local`. **`laden` ist nicht gegen eigene Analysedienste gelaufen:**
Auf dem Rechner lief zugleich der Stapel aus Christians Testklon, und für einen
zweiten fehlte Docker der Speicher. Geprüft ist nur, dass `laden` die
Dienstnamen anspricht.

Nachgezogen: README (2 und 4), die Startseite in der lokalen Fassung, Code-Referenz,
`storage-architektur.md` und das Werkstattbuch. Neue Wächter in
`tests/test_srv01_compose.py` (sieben) und `tests/platform_admin/test_control_plane.py`
(einer).

Tests: 3'694 → 3'702.

## 02.12.2026 · Notebook 38 nimmt die Jahrgänge aus den Daten (Branch `deliktschwere-jahre-aus-daten`)

Gemeldet von Christian beim Durchspielen der Installation: Mit einem Bestand nur
für 2024 (`run_all --jahre 2024`) brach Notebook 38 mit `ZeroDivisionError` ab.
Es legte die Jahrgänge 2021 bis 2026 fest und standardisierte den Index auf
2021; ohne 2021 war die Summe der Einwohner null.

Jetzt liest es die Jahrgänge aus `fact_offense` (`JAHRE`), und die Basis des
Index ist das erste Jahr im Bestand. Beim vollen Bestand bleibt alles, wie es
war: ausgeführt am lokalen Release vom 26.11.2026, Index-Basis 2021, Chicago
2021 73,7 und gewichtet 7'677, Verhältnis 2021 1,50. Gegen einen Probebestand
nur aus 2024 (die vier Gold-Tabellen, `fact_offense` gefiltert, mit
`storage.analysesitzung.bestaetige` bestätigt) läuft es durch und ergibt für
2024 dieselben Werte (gewichtet 8'454 und 11'155, Verhältnis 1,32); nur der
Index steht dann auf 2024.

Die Nachweise sind neu gebaut, weil `tests/test_nachweise.py` jede Änderung an
einem Notebook bemerkt.
## 02.12.2026 · Das README startet die Strecke im Container mit dem ganzen Stand (Branch `readme-strecke-im-container`)

Auf Christians Frage zum Befehl in README 4.3: `docker run … urban-crime` ohne
Befehl führt den Standardbefehl des Abbilds aus (`CMD` im `Dockerfile`),
`python -m orchestration.run_all` ohne `--jahre` und ohne `--release`. Das
baut nur 2024 und lokal kein Release, also genau die beiden Fälle, vor denen
3.1 warnt. Das README nennt jetzt den Befehl mit `--jahre 2021-2026 --release`
und erklärt die Teile: Einhängen von `data/`, `--rm`, `--env-file`, und dass
alles nach dem Abbildnamen den Standardbefehl ersetzt. Der Standardbefehl des
Abbilds bleibt, wie er ist: Auf `srv01` und in der CI ruft ihn niemand ohne
Argumente auf.
## 02.12.2026 · Das README zeigt, wie man ClickHouse abfragt (Branch `readme-clickhouse-play`)

Beim Durchspielen der Installation (Christian): Unter der Adresse aus README 4.1,
<http://localhost:18123>, steht nur „Ok.“; das ist die HTTP-Schnittstelle für
Programme. Das README nennt jetzt die eingebaute Abfrageoberfläche `/play`, eine
Beispielabfrage, den Client im Container (`docker compose exec clickhouse
clickhouse-client`) und dass `load_clickhouse` die Tabellen unter dem Namen
des Release anlegt und darüber Sichten mit den gewohnten Namen. Geprüft am
lokalen ClickHouse: `/play` antwortet, `fact_offense` hat 346'176 Zeilen.

Tests unverändert.

## 02.12.2026 · Die Befehlsblöcke im README lassen sich in der zsh kopieren (Branch `readme-ohne-kommentare-in-befehlen`)

Beim Durchspielen der Installation (Christian) scheiterte der Block aus README
4.1, so kopiert: Die zsh, auf macOS die Vorgabe, nimmt `#` in einer
interaktiven Sitzung nicht als Kommentar, sondern als Argument
(*unrecognized arguments: # …*, *no such service: #*). Siebzehn Blöcke trugen
Kommentare hinter oder zwischen den Befehlen.

Abfolgen zum Kopieren sind jetzt reine Befehle, die Erklärung steht im Text
daneben (Installation, Stufen, Laden der Analysedienste, Abbilder,
Google Cloud). Sammlungen von Varianten sind Tabellen „Befehl · Wirkung“
(Testläufe, `run_all`, Release, Aufräumen, Stoppen und Abbauen). Die
Release-Tabelle nennt jetzt auch `release erstellen`. 2.1 erklärt den Grund
und `setopt interactivecomments`. Ein Wächter verlangt, dass kein Befehlsblock
im README einen Kommentar trägt.

Tests 3'693 (+1), Standardauswahl 3'578.

## 02.12.2026 · Die Beispielabfrage im README läuft wieder und trifft die Raten (Branch `readme-beispielabfrage`)

Beim Durchspielen der Installation (Christian) brach die SQL-Abfrage aus
README 3.3 mit *Binder Error* ab: Sie las `population` aus `dim_tract`. Die
Einwohner stehen seit den mehreren ACS-Vintages je Tract und Vintage in
`dim_tract_acs`. Kein Test hatte die Abfrage je ausgeführt.

Die neue Abfrage verbindet `dim_tract_acs` über Tract und Vintage 2024, zählt
mit `counts_case` die Fälle und beschränkt sich auf 2024. Sie ergibt genau die
Tabelle darüber: Chicago 256'317 Fälle, 2'713'800 Einwohner, 94,4; Detroit
79'619, 638'635, 124,7. Der Text erklärt die drei Bedingungen (Stadtfilter,
Vintage, Fallebene) und nennt die Tatebene (94,5 und 134,2); geprüft, dass
2025 und 2026 das Vintage 2024 tragen.

Neuer Referenzstand-Wächter
`test_die_beispielabfrage_im_readme_ergibt_die_raten_der_tabelle`: Er nimmt
die Abfrage aus dem README, führt sie gegen `data/serving/analyse.duckdb` aus
und vergleicht mit der Tabelle im README.

Tests 3'692 (+1, Referenzstand 115), Standardauswahl 3'577.

## 02.12.2026 · Das README sagt »kopieren« und welches Python (Branch `readme-env-kopieren-und-python`)

Beim Durchspielen der Installation von Hand (Christian, 2.12.2026) zwei
Stolpersteine: `mv .env.example .env` statt einer Kopie liess vier Tests
scheitern (sie lesen die Vorlage, `test_verweise` meldet den toten Verweis aus
`storage-architektur.md`), und die Umgebung war aus dem Conda-Python 3.14
entstanden, weil `python` auf Conda zeigte. Das README nannte nur „nach dem
Muster von `.env.example`“ und einen allgemeinen Conda-Hinweis.

Jetzt: 2.1 legt die Umgebung mit ausgeschriebener Fassung an und prüft sie mit
`which python` und `python --version`; der Conda-Fall nennt das Zeichen
`(base)`, die Folge (andere Fassung, Zertifikate greifen nicht) und den Weg
über den Interpreter von python.org. 2.2 sagt `cp .env.example .env`, warum
die Vorlage bleiben muss und dass leere Zeilen als nicht gesetzt gelten
(geprüft an den Ladern und an `storage.duckdb`). Die Störungstabelle hat zwei
Zeilen mehr.

Tests unverändert.

## 02.12.2026 · Lokal ist jeder Docker-Dienst optional (Branch `analysedienste-optional`)

Entscheid Christian: ClickHouse, Elasticsearch und Kibana sollen lokal nur auf
Verlangen starten. Sie stehen jetzt im Profil `analyse` von
`docker-compose.yml`; ein blosses `docker compose up -d` startet nichts mehr.
Der Betriebsblick bleibt im Profil `betrieb` und zieht die Analysedienste nicht
mehr mit, beide lassen sich verbinden. Für das Dashboard braucht es keinen
Docker-Dienst. Zusammen belegen alle rund 3,2 GiB; am 1.12.2026 hatte Docker
Desktop Elasticsearch beendet, als alle zugleich liefen.

Nachgezogen, wo der alte Aufruf stand: README (Abschnitte 2 und 4), die
Startseite in der lokalen Fassung (`serving.build_einstieg`; das Dashboard
zuerst, Elasticsearch und Kibana als optional), die Hinweise von
`serving.pruefe_stand`, `tools/build_dashboardbilder.py`, das Werkstattbuch
und ein Testkommentar. `test_die_entwicklungsfassung_bleibt_lauffaehig`
verlangt jetzt, dass kein Dienst ohne Profil startet und das Profil `analyse`
genau die drei Analysedienste trägt.

Tests unverändert.

## 02.12.2026 · Das README führt durch die lokale Installation samt Docker und durch Google Cloud (Branch `readme-lokal-und-google-cloud`)

Auftrag von Christian: Das README soll zeigen, wie man das Projekt installiert,
lokal samt der Docker-Dienste betreibt und auf Google Cloud ausrollt. Bevor es
geschrieben wurde, ist der Weg in einem frischen Klon von `main` (`c52c620`)
durchgespielt worden: Installation nach README, Suite (3'536 bestanden, 40
übersprungen), `run_all --jahre 2024` von den Quellen (19 Stufen, 6½ Minuten),
Release, Dashboard (Fallebene 2024: Chicago 94,5, Detroit 124,7), ClickHouse,
Elasticsearch und Kibana gestartet und befüllt, das Profil `betrieb` mit
Prometheus und Grafana, beide Abbilder gebaut (Strecke 1:22 min), JupyterLab im
Container mit den Notebooks 34, 35 und 37, die Konsole lokal.

**Vier Lücken, die dabei auffielen:**

- **ClickHouse startete auf einem frischen Volume nicht.** Das Startskript
  des Abbilds ändert rekursiv den Besitzer von `/var/lib/clickhouse`, und darin
  hängt `data/releases` schreibgeschützt; `chown` scheiterte, der Dienst endete
  mit Code 1. Auf jedem Rechner mit älterem Volume blieb das unsichtbar.
  `docker-compose.yml` setzt jetzt `CLICKHOUSE_DO_NOT_CHOWN`, ein Wächter hält es.
- **`run_all` ohne `--jahre` baut nur 2024.** Das README nannte den Aufruf ohne
  Angabe „alles“. Es nennt jetzt `--jahre 2021-2026` als Normalfall.
- **Lokal entstand kein Release**, und Dashboard und Lader brauchen eines. Das
  README nennt `--release` und `orchestration.release erstellen`.
- **Jupyter im Container** braucht `DATA_LOCK_ROOT`, weil `data/` nur lesend
  hängt; sonst bricht Notebook 34 an der Sperrdatei ab.

Notebook 38 setzt die Jahrgänge 2021 bis 2026 fest und bricht auf einem
Bestand mit nur 2024 ab. Es bleibt unverändert, weil der volle Bau der
Normalfall ist und eine Änderung den Nachweis vom 30.11.2026 ungültig machte.

**Das README neu:** Abschnitt 2 nennt Docker mit mindestens 6 GB als
Voraussetzung und den Klon; 3.1 den vollen Bau mit Release; neu 4 · Lokal mit
Docker (Analysedienste mit Ports und Ladern, Betriebsblick, Abbilder samt
Jupyter-Container, Konsole) und 5 · In Google Cloud ausrollen (Voraussetzungen,
`gcp-aufbauen.sh`, `.env` der VM, `gcp-starten.sh`, IAP-Tunnel, Kosten,
Stoppen und Abbauen); „Wenn etwas klemmt“ hat vier Zeilen mehr und ist jetzt 6,
die Tests 7. Der Verweis im Werkstattbuch ist nachgezogen.
`storage-architektur.md` 17 nannte noch das alte Budget (15, 30, 45 $).

Tests 3'691 (+1), Standardauswahl 3'577.

## 02.12.2026 · Zwei Tabellen im Grafana-Brett zeigen Spalten statt Reihennamen (Branch `grafana-tabellen-als-tabelle`)

Beim ersten Blick auf das neue Grafana unter `urbancrime-grafana.datenwerft.ch`
(Anmeldung über Access funktioniert) zeigten »Exitcode je Stufe« und »Zeilen je
gebauter Tabelle« den rohen Reihennamen und eine Auswahl statt einer Tabelle:
Ihre Abfrage lief ohne `format: table`, Grafana legte je Zeitreihe einen eigenen
Rahmen an. Das Drift-Panel daneben hatte das Format. Beide fragen jetzt als
Tabelle und benennen die Spalten (Gruppe, Stufe, Exitcode; Tabelle, Zeilen).
Am lokalen Grafana geprüft. Ein Wächter verlangt `format: table` für jedes
Tabellen-Panel.

Das Brett liest Grafana aus dem Repository; auf `srv01` genügt `git pull`, ein
neues Abbild braucht es nicht.

Tests 3'690 (+1), Standardauswahl 3'576.

## 01.12.2026 · Auch der Zeitverlauf zeigt Wochen und Monate je Tag (Branch `zeitverlauf-je-tag`)

Nachzug zu #352. Im Brett »Zeitverlauf« zeigen die Verläufe je Stadt (gegen das
Vorjahr) und der Index bei Wochen und Monaten jetzt das Mittel je Tag: Eine
angeschnittene letzte Periode sackte dort genauso ab. Das Vorjahr teilt durch
seine eigenen Tage mit Daten (`Zeitraum.tage_je_periode_vorjahr`). Der Index
rechnet aus den ungerundeten Werten je Tag; die Rundung auf zwei Stellen hätte
bei kleinen Zahlen jeden Punkt verschoben. Die letzten sieben Tage vor dem
Datenende sind auch hier gestrichelt. Die Antwort trägt dazu `je_tag`,
`jetzt_anzahl`, `tage`, `vorjahr_anzahl`, `tage_vorjahr` und `vorlaeufig`; der
Tooltip nennt die gezählten Fälle und Tage.

Beispiel 1.1.–25.6.2024 auf dem lokalen Release vom 26.11.2026: die letzte
Woche (2 Tage) in Chicago 779,5 je Tag gegen 791,7 davor, der Index 108,0 gegen
109,7. Im Browser geprüft, keine Fehler in der Konsole.

Drei Tests rechneten mit Anzahlen und lesen sie jetzt aus `jetzt_anzahl` und
`vorjahr_anzahl`; der Index-Test rechnet je Tag (der Januar hat dort zwölf
Tage). Zwei neue Tests in `test_dashboard_datenende.py`.

Tests 3'689 (+2), Standardauswahl 3'575.

## 01.12.2026 · Das Ende einer Linie sackt nicht mehr ab (Branch `verlauf-je-tag-und-datenende`)

Gemeldet von Christian: Nach dem Umschalten auf »Tage« sackte im Brett
»Überblick« der letzte Eintrag stark ab, in beiden Städten, auch für
1.1.–25.6.2024. Gemessen auf `srv01` waren es drei Ursachen am Ende einer
Reihe:

- **Angeschnittene Perioden.** Der 24.6.2024 ist ein Montag; die letzte Woche
  hatte zwei Tage, in Chicago 1'559 statt rund 5'500 Delikte. Der Verlauf im
  Überblick zeigt bei Wochen und Monaten jetzt das **Mittel je Tag** (Titel
  „…, Mittel je Tag“): dieselbe Woche ergibt 779,5 gegen 792 davor. Der Tooltip
  nennt die gezählten Delikte und die Tage. Bei einer Tagesachse bleibt es die
  Zahl selbst.
- **Der letzte Tag der Quelle ist nur angefangen**: am Stand vom 28.11.2026
  Chicago (20.11.) 8 statt rund 660 Fälle, Detroit (28.11.) 4 statt rund 240.
  Er **fällt beim Laden weg** (`taten.LETZTEN_TAG_WEGLASSEN`); Zählung, Rate,
  Abdeckung und Achse enden damit am letzten ganzen Tag. Die Abdeckung heisst
  „Letzter ganzer Tag im Bestand“. Die Zahlen der Abgabe (Jahrgang 2024)
  berührt das nicht.
- **Detroit meldet nach**: die vier Tage vor dem Datenende bei 51 bis 73 % eines
  normalen Tages. Die letzten sieben Tage vor dem Datenende sind **vorläufig**
  (`zeitraum.VORLAEUFIG_TAGE`): Die Linie ist dort gestrichelt, der Tooltip
  sagt es dazu. Gezählt wird alles.

Im Browser gegen das lokale Release vom 26.11.2026 geprüft (Überblick und
Zeitverlauf, Monats- und Tageswahl, keine Fehler in der Konsole). Die übrigen
Serving-Tests behalten den letzten Tag, weil ihre Bestände absichtlich an einem
bestimmten Tag enden (`tests/serving/conftest.py`); sieben neue Tests in
`test_dashboard_datenende.py`. Offen: Das Brett »Zeitverlauf« zeigt Perioden
weiter als Anzahl und hat dort dieselbe angeschnittene letzte Periode.

Tests 3'687 (+7), Standardauswahl 3'573.

## 01.12.2026 · Wer auf »Tage« umschaltet, bekommt die Achse nach der Spanne (Branch `achse-tageswahl-nach-spanne`)

Gemeldet von Christian: Im Brett »Überblick« blieb nach dem Umschalten von
»Monate« auf »Tage« das Diagramm »Monatliche Entwicklung registrierter
Delikte« monatlich. Die Leiste übernimmt beim Umschalten den bisherigen
Zeitraum, also ganze Monate, und `zeitraum.koernung` gab für ganze Monate eines
Jahres immer »monat« zurück, egal wie gewählt. Der Titel war zur Achse
passend, die Achse aber nicht zur Wahl.

Die Regel aus den Entscheiden vom 23.11.2026 („ganze Monate bleiben Monate“)
gilt jetzt nur für die Monatswahl (`jahr=2024&von=3&bis=5`). Eine Tageswahl
(`von=2024-01-01&bis=…`) folgt immer der Spanne: bis 92 Tage je Tag, bis zwei
Jahre je Woche, darüber je Monat. Dafür trägt `Auswahl` ein Feld `tagesgenau`.
Das gilt für alle Bretter mit Zeitachse. Ein alter Link mit Daten auf
Monatsgrenzen zeigt jetzt Wochen statt Monate.

Im Browser gegen eine Probe-App geprüft: Monatswahl 2024 → »Monatliche
Entwicklung«, »Vollständige Monate«; nach »Tage« → »Wöchentliche Entwicklung«,
»Vollständige Wochen 53 / 53«; keine Fehler in der Konsole.

`test_beide_schreibweisen_liefern_dieselbe_antwort` verlangte byteweise
gleiche Antworten für beide Schreibweisen. Er hält jetzt die Achse fest und
verlangt Gleichheit nur noch für die Zahlen; ein neuer Test zeigt, dass die
Achse sich unterscheidet. Richtiggestellt in `werkstattbuch.md` und
`textvorschlag-dashboard.md`.

Tests 3'680 (+5), Standardauswahl 3'566.

## 30.11.2026 · Das Alter rechnet Prometheus, und die Zensus-Jahrgänge melden nur ihr Fehlen (Branch `betriebsstand-alter-zur-abfragezeit`)

Zwei Fehler im Betriebsblick, beide beim Umzug in den eigenen Stapel
aufgefallen.

**„Alter des Standes“ stand still.** `serving.betriebsstand` schrieb
`urbancrime_lauf_alter_sekunden` und `urbancrime_quelle_alter_sekunden`,
gerechnet beim Schreiben der Datei. Die Datei liegt nach einem Lauf still; das
Brett zeigte für den Stand vom 29.11.2026 „3 ms“. Fällt ein Lauf aus,
schreibt niemand neu, und `StandVeraltet` konnte genau diesen Fall, den vom
12. und 15.10.2026, nie melden. Im Verlauf seit Mitte Oktober war das Alter
höchstens drei Tage. Die Datei trägt jetzt nur Zeitpunkte
(`urbancrime_lauf_ende_sekunden`, neu `urbancrime_quelle_stand_sekunden`), und
Regeln wie Brett rechnen mit `time() - …`.

**`JahrgangsquelleVeraltet` war ein Fehlalarm.** Die Regel gab TIGER und ACS
35 Tage, in der Annahme, der Volllauf am zweiten Montag hole sie neu. Er tut
es nicht: Ein Jahrgang ist eingefroren, `download_tiger` und `download_acs`
schreiben für einen geladenen Jahrgang keinen neuen Lauf. Die jüngsten Läufe
auf `srv01` sind vom 4.10.2026; vom 8. bis 30.11. stand der Alarm dauernd an.
An ihre Stelle tritt `JahrgangsquelleFehlt`: Es gibt ein Laufprotokoll, aber
keinen fertigen Lauf der Quelle. Das Brett zeigt im Panel zum Quellenalter nur
noch die wöchentlichen Quellen.

`promtool test rules` hat die neuen Regeln nachgespielt: Mit unveränderter
Datei schweigt `StandVeraltet` nach sieben Tagen und feuert nach acht,
`QuelleVeraltet` ebenso, und `JahrgangsquelleFehlt` meldet einen fehlenden
ACS-Jahrgang, aber nicht 200 Stunden alte TIGER-Jahrgänge. Neue Wächter: Die
Datei hängt nicht vom Schreibzeitpunkt ab, keine Regel und kein Panel fragt ein
`_alter_sekunden`, jede Altersschwelle geht von `time()` aus, und für die
Jahrgänge gibt es keine Altersschwelle. Der Namensleser in
`tests/test_alarmregeln.py` überspringt jetzt Zeichenketten und Markenlisten
(`on(quelle)`).

Richtiggestellt in `storage-architektur.md` und `ausblick.md`; in
`fr-stand.md` als Nachtrag.

**Offen, bewusst nicht hier:** Der „Stand“ ist der letzte Konsolen-Auftrag mit
Arbeit, nicht der letzte Datenlauf. Am 29.11.2026 war es ein
Nacharbeiten-Auftrag von 19,5 Sekunden.

Tests 3'675 (+3), Standardauswahl 3'561.

## 30.11.2026 · Grafana bekommt 384 MiB statt 256 (Branch `grafana-speichergrenze`)

Beim Einsetzen auf `srv01` lag der neue Grafana nach dem ersten Start bei
233 MiB und blieb ohne eine einzige Anmeldung bei 212 MiB stehen; die Spitze
erreichte die Grenze genau (`memory.peak` 256,0 MiB). Die 256 MiB stammten vom
geteilten Grafana (170 MiB) und waren nicht an diesem gemessen. Jetzt 384 MiB.
`metriken` lag bei 84 von 192 MiB und bleibt. Dauerbetrieb 1'856 MiB, mit dem
Zeitweiligen 3'136 von 4'325. `storage-architektur.md` führt beide Dienste
jetzt auch in der Tabelle der Speichergrenzen, die #348 nicht nachgezogen
hatte.

Tests unverändert.

## 30.11.2026 · Prometheus und Grafana laufen im eigenen Stapel (Branch `betriebsblick-eigener-stapel`)

Bis heute hingen Scrape, Alarmregeln und Brett am geteilten
Monitoring-Stapel von `srv01`. Dessen Grafana (`infra-grafana`) kennt nur ein
Admin-Konto; Artan und die Prüfenden kamen nicht hin. Entscheid Christian:
ein eigener Stapel, auf `srv01` und lokal, Anmeldung über Cloudflare Access,
Alarme ziehen mit um.

- **`metriken`** (Prometheus 3.12.0, `docker/prometheus/srv01.yaml`) holt den
  Betriebsstand von `start`, wertet die neun Regeln aus `docker/prometheus-regeln/`
  aus und schickt Alarme an den Alertmanager des Servers, also weiter an
  Telegram. Der Dienst heisst nicht `prometheus`: Er liegt dafür im Netz
  `monitoring`, und dort heisst der geteilte Prometheus schon so.
- **`grafana`** (13.1.0) unter `urbancrime-grafana.datenwerft.ch` zeigt das
  Brett aus `docker/grafana-brett/` als Startseite. Angemeldet wird mit dem
  JWT aus Cloudflare Access (`Cf-Access-Jwt-Assertion`, geprüft gegen
  `iss` und `aud` der Access-Anwendung). Jede Person ist Betrachterin, Admin
  ist nur `GRAFANA_ADMIN_EMAIL` aus der `.env`. Formular, Basic-Auth und
  anonymer Zugang sind aus. Die Prüfenden kommen über FR-23 dazu.
- **`start`** liegt nicht mehr im Netz `monitoring`.
- **Lokal** laufen dieselben Abbilder im Profil `betrieb` von
  `docker-compose.yml` (Grafana auf 13000, Prometheus auf 19090, an
  `127.0.0.1`), ohne Alertmanager und ohne node-exporter. Den Betriebsstand
  schreibt `python -m serving.betriebsstand --ziel data/betriebsstand/metrics`;
  `data/betriebsstand/` steht in `.gitignore`.
- Die Startseite hat eine Karte „Grafana“.
- Speicher: 192 MiB für `metriken`, 256 MiB für `grafana`, abgelesen am
  geteilten Stapel (116 und 170 MiB unter mehr Last). Dauerbetrieb 1'728 MiB,
  mit dem Zeitweiligen 3'008 von 4'325.

`tests/test_betriebsblick.py` hält die Verbindungen zwischen den Teilen:
Jobname gegen Regel, Regelpfad, Konfigurationsdatei je Fassung,
Datenquellen-uid gegen jedes Panel, Brett-Pfad gegen den Anbieter, die
Anmeldung auf `srv01` und die Bindung an `127.0.0.1` lokal. Der Jobname-Wächter
in `tests/test_alarmregeln.py` liest jetzt die beiden Konfigurationen statt des
Ablagedokuments; die zwei Tests zum Netz `monitoring` in
`tests/test_srv01_compose.py` sind durch zwei ersetzt, die das Gegenteil
halten.

Am Einsatztag zu tun, ausserhalb des Repositorys: die Tunnel-Route für
`urbancrime-grafana` (Christian), `GF_SECURITY_ADMIN_PASSWORD` und
`GRAFANA_ADMIN_EMAIL` in der `.env`, und im geteilten Stapel Scrape,
Regelverzeichnis und Brett-Anbieter des Vorhabens entfernen, sonst meldet
jeder Alarm zweimal.

Tests 3'672 (+16), Standardauswahl 3'558, Referenzstand-Wächter 114.
## 30.11.2026 · Die Sternbild-Tests mit Daten sind Referenzstand-Wächter (Branch `sternbild-referenzstand`)

Der wöchentliche Datenlauf vom 30.11.2026 fiel nicht nur bei „Drift
ausweisen“, sondern auch bei „Alle Tests, jetzt mit Daten“, mit zwei Fehlern
in `tests/test_sternbild.py`: `stern.svg` hiess veraltet, und
`sternschema-und-wuerfel.md` nannte nicht 1'904'556 Taten. Beide Tests
halten die abgelegten Zahlen gegen das Gold, das gerade unter `data/` liegt.
Auf dem frischen Bestand des Datenlaufs weichen sie gewollt ab, genau wie die
Drift. Ein Fehler der Strecke war es nicht.

`test_ein_zweiter_lauf_liefert_dieselben_bytes` und
`test_die_kopfzahlen_passen_zu_den_manifesten` tragen jetzt den Marker
`referenzstand`. Sie laufen nach jedem Neubau des Referenzstands mit
`pytest -m referenzstand` und nicht mehr im Standardlauf. In der CI ändert
sich nichts: Ohne Gold-Manifeste wurden beide dort schon übersprungen.

Tests 3'656 (unverändert), Standardauswahl 3'542, Referenzstand-Wächter 114.

## 30.11.2026 · Notebook 38 liegt auch im Jupyter-Abbild (Branch `jupyter-notebook-38`)

Das Analyse-Abbild bringt jetzt vier Vorlagen mit statt drei:
`38_deliktschwere` kommt zu `34_gold_sternschema`, `35_kontrollen` und
`37_quellbewegung`. Es liest wie 34 nur Gold über die Analysesitzung, braucht
kein Netz und schreibt nicht in den Bestand. `Dockerfile.jupyter`,
`.dockerignore` und `VORLAGEN` in `tests/test_jupyter_abbild.py` nennen es,
Abschnitt 16 von `storage-architektur.md` ebenso.

Die Jupyter-Karte der Startseite sagte, die Notebooks läsen die selbständige
`analyse.duckdb` aus dem Release. Das stimmte für keines: 34, 37 und 38 lesen
über die Analysesitzung den gebauten Datenbestand, 35 erzeugt seine Beispiele
selbst. Die Karte sagt das jetzt und nennt die vier.

**Auf `srv01` erscheint es nicht von selbst.** Der Einstieg legt Vorlagen
nur in einen leeren Arbeitsbereich, und der dortige ist belegt. Nach dem
Einsetzen muss die Vorlage einmal von Hand aus `/vorlagen` in den
Arbeitsbereich kopiert werden.

Die Zahl der datengebundenen Wächter stand in `ln2_konzept.md` (Kapitel 5)
und `architektur-ist-und-ziel.md` als 111; es sind 112.

Tests 3'656 (+2), Standardauswahl 3'544.

## 30.11.2026 · Notebook 38 misst die Deliktschwere nach Strafe und nach Kosten (Branch `deliktschwere-notebook`)

Die Beurteilung von LN1 vermisste eine Metrik für die Schwere der Delikte. Das
neue Notebook `38_deliktschwere` gewichtet die Fälle beider Städte auf zwei
unabhängige Arten und rechnet je Jahrgang 2021 bis 2026 die gewichtete Rate und
das mittlere Gewicht je Fall: nach dem Crime Severity Index von Statistics
Canada (Strafe; je 1'000 Einwohner und Jahr, dazu ein Index mit beiden Städten
2021 = 100) und nach den Kosten je Delikt in den USA von Miller et al. (2021)
(Schaden; Dollar je Einwohner und Jahr). Die zweite Gewichtung kam auf Christians
Einwand dazu, dass kanadische Gewichte für US-Städte fremd sind. Ein laufender Jahrgang wird
über die Tage mit Daten aufs Jahr gerechnet.

- **Die Gewichte** sind die 25 Beispielgewichte und das Mittel aus Wallace et
  al. (2009), Tabelle 1, Gerichtsdaten 2002/03 bis 2006/07. Die vollständige
  Liste der Aktualisierungen 2013 und 2022 ist nicht frei zugänglich. Jeder
  NIBRS-Code ist direkt, angenähert, über das Mittel (69) oder als „kein Delikt“
  (09C, 90I) zugeordnet; das Notebook nennt den Anteil der Fälle je Art.
- **Die Kosten** stammen aus Tabelle 5 von Miller et al. (2021), Dollar von 2017,
  bei sechs Delikten die Zeile für der Polizei gemeldete Fälle. Die Quelle
  trennt schwere und einfache Angriffe nicht; 13A und 13B kosten deshalb gleich
  viel. Codes ohne Zeile (darunter 13C) bekommen die Auffangzeile, 501 Dollar.
  Abgedeckt sind direkt 85 % (Chicago) und 90 % (Detroit) der Fälle. Das PDF
  ist lizenziert und liegt nicht im Repository, nur die abgeschriebenen Zahlen.
- **Gezählt wie die Abgabedokumente:** Fallebene, Tracts mit Stadtzuordnung,
  Nenner aus `gold_pipeline.einwohner_je_stadt`. Eine Gegenprobe hält die
  ungewichtete Rate 2024 gegen `raten_je_stadt` (94,4 und 124,7).
- **Sensitivität:** 13A als *Assault level 3*, Codes ohne Gewicht als 0, ohne
  Tötungsdelikte, und für die Kosten ohne einfache Angriffe und ohne
  Tötungsdelikte. Detroit liegt in jeder Variante und jedem Jahr vor Chicago,
  nach Kosten mit dem 1,53- bis 1,84-Fachen.
- **Nur im Notebook.** Gold, Vertrag, Dashboard und die Zahlen der
  Abgabedokumente bleiben unberührt.

Eingebunden: `orchestration.analyse` kennt Notebook 38 (vier Gold-Tabellen,
eine Teilmenge von 34), `tools/build_nachweise.py` und der Datenlauf führen es
aus, `docs/ln2_konzept.md` 11.2 und `docs/README.md` nennen es. Neuer Test
`test_notebook_38_braucht_gold_und_nur_die_vier_tabellen_der_schwere`; drei
weitere Tests prüfen 38 neben 34 und 37 mit. Die Nachweise sind neu gebaut.

Tests 3'654 (+7), Standardauswahl 3'542.

## 30.11.2026 · `leistungsnachweise.md` sagt, dass das Repository öffentlich ist (Branch `leistungsnachweise-repo-oeffentlich`)

Abschnitt 10.1 führte noch einen Blocker „Das Repository ist nicht öffentlich
erreichbar (HTTP 404)“, die Liste in 10.5 ebenso, und der Entscheid zur
Sichtbarkeit stand leer. Am 30.11.2026 antwortete die Adresse abgemeldet mit
HTTP 200, `gh repo view` meldet `PUBLIC`. Der Blocker heisst jetzt „Erledigt“,
der Entscheid lautet „öffentlich“, und der Punkt in 10.5 ist abgehakt.

## 30.11.2026 · Das Budget der Probe ist so gross wie das Studienguthaben: 50 CHF (Branch `budget-50-chf`)

Das Studienguthaben für Google Cloud beträgt 50 CHF, nicht 60 $ wie im Plan
vom 15.11.2026. `docker/gcp-gemeinsam.sh` setzt das Budget jetzt
vorgabemässig auf 50 CHF, die Schwellen (25, 50 und 75 %) liegen damit bei
12.50, 25 und 37.50 CHF. Ein schon angelegtes Budget ändert `gcp-aufbauen.sh`
nicht, es meldet nur „besteht“. Ob das angelegte Budget stimmt, prüft
Christian in der Console.
`test_das_budget_hat_drei_schwellen_und_zaehlt_das_guthaben_nicht` prüft jetzt
`--budget-amount=50CHF` und die Schwellen 12.50, 25 und 37.50.

Tests 3'647 (unverändert), Standardauswahl 3'535.

## 29.11.2026 · Die Startseite liest sich menschlicher, die Kennzahlen 2024 sind ein Auszug (Branch `startseite-wording`)

Christian wollte die Texte der Startseite menschlicher. Überarbeitet mit dem
Skill human-writer-de: kürzere Sätze, keine Geviertstriche mehr, weniger
Verdichtung. Der Analysator gibt 5 von 100 Punkten.

Die Tabelle der beiden Städte heisst jetzt „Ein Beispiel: die beiden Städte
im Jahrgang 2024“. Darunter steht, dass sie ein Auszug für ein Jahr ist, dass
das Release die Jahrgänge 2021 bis 2026 enthält und dass das Dashboard die
anderen Jahre zeigt. Die Jahre kommen aus dem Datenzeitraum des Release.

Beim Überarbeiten fielen drei sachliche Fehler auf:

- „Ein Sternschema: eine Faktentabelle, vier Dimensionen“ stand über einer
  Tabelle mit acht Dimensionen und zwei Brückentabellen. Der Satz wird jetzt
  aus der Tabelle gezählt.
- Die Karte des Dashboards zählte fünf Bretter auf, das Dashboard hat acht.
  Die Zahl wird jetzt aus `serving/dashboard/static` gezählt.
- Der Startbefehl der Serverfassung nannte `docker/srv01-datenlauf.sh`. Seit
  dem verwalteten Betrieb sperrt `storage.verwaltet` diesen Weg;
  `STAPEL_DATENLAUF` zeigt jetzt auf `docker/srv01-konsole-datenlauf.sh`.

Dazu ein Grammatikfehler („sonst verglichen man“) und „Die Sieben
Kibana-Bretter“. Die Karte beschreibt Kibana jetzt als Option für die
Vorführung, passend zum LN2-Entwurf. `docs/einstieg.html` ist neu erzeugt.
Neuer Test `test_die_kennzahlen_sind_als_auszug_gekennzeichnet_und_das_schema_gezaehlt`.

Tests 3'647 (+1), Standardauswahl 3'535.

## 29.11.2026 · Die Startseite nennt das Datum des Release statt seiner Kennung (Branch `startseite-release-datum`)

Seit dem verwalteten Betrieb (28.11.2026) heissen Releases
`approved-<hash>-<hash>`. Auf der Startseite standen Kopf, Einleitung und die
Kibana-Karte deshalb mit einer Kennung von 50 Zeichen, die niemandem etwas sagt.
In der Karte lief sie zudem über den Rand. Jetzt steht dort das Datum aus
`created_at_utc` in `release.json`, etwa „Release vom 28.11.2026, 16:14 UTC“.
UTC und nicht Zürcher Zeit, damit die Seite an nichts als dem Release hängt.
Die Kennung bleibt in der Faktentabelle, in der Fusszeile und als `title` der
Plakette im Kopf.

Die Karte nennt das Release, das Kibana zeigt. Ist es das der Seite, steht dort
dessen Datum. Bei einer alten Zeitstempel-Kennung liest die Karte das Datum aus
der Kennung, sonst steht „ein anderes Release“. Im Browser mit nachgestellten
Antworten geprüft. `docs/einstieg.html` ist neu erzeugt, die Änderung betrifft
nur Titel, Kopf und Einleitung. Neuer Test
`test_das_datum_des_release_kommt_aus_release_json`.

Tests 3'646 (+1), Standardauswahl 3'534.

## 29.11.2026 · Der erste ganze Start: zwei Fehler behoben (Branch `kibana-auftrag-ohne-home`)

**Die Quelle bekam die Prüfsummen-Schalter von Google Cloud.** Der erste Druck
auf „Ganzer Start“ brach beim Kopieren ab: `SignatureDoesNotMatch` beim
Herunterladen aus SeaweedFS, einmal bei der ersten, im Nachstellen bei der
zweiten Datei. Das Prüfprotokoll von SeaweedFS zeigt den Unterschied. Beide
abgelehnten Abrufe trugen die Schalter `when_required`, und mit ihnen holte
s3transfer in Teilbereichen (Antwort 206). Mit der Vorgabe `when_supported`
gingen alle 18 Transfers der letzten Stunde durch. `when_required` braucht nur
Google Cloud. botocore liest den Schalter beim Anlegen eines Clients aus der
Umgebung, und die Steuerung setzte ihn vor beiden Clients. Jetzt legt sie die
Quelle zuerst an, wie es `kopiere_release.main` schon tat. Der Test des
Kopierschritts prüft die Reihenfolge; gegen die alte Fassung ist er rot.

**Der Auftragsdienst auf der VM lief ohne HOME nicht.**

Beim Einrichten auf der laufenden Probe-VM brach `urbancrime-kibana-auftrag`
sofort ab: `gcp-gemeinsam.sh: line 59: HOME: unbound variable`. Unter systemd
gibt es kein `HOME`, und `gcp-gemeinsam.sh` liest es unter `set -u` für
`GCP_ZUSTAND`. Die Tests des Eintrags darunter liefen alle mit `HOME`.
`docker/gcp-kibana-auftrag.sh` setzt jetzt `HOME=/root`, wenn es fehlt, und
die Einheit trägt `Environment=HOME=/root`. Auf der VM wirkt dasselbe bis zum
nächsten Start als Drop-in (`home.conf`). Der neue Test
`test_der_auftragsdienst_laeuft_ohne_home` lässt den Dienst ohne `HOME` laufen;
gegen die alte Fassung ist er rot.

Tests 3'645 (+1, der Kopiertest prüft nur mehr), Standardauswahl 3'533.

## 29.11.2026 · Ganzer Start: die Startseite lädt das aktuelle Release nach Kibana (Branch `kibana-ganzer-start`)

Der zweite Knopf der Kibana-Karte, angekündigt im Eintrag darunter. „VM
starten“ bringt Kibana mit dem Release, das zuletzt geladen war. „Ganzer Start
mit aktuellem Release“ bringt das aktuelle Release von `srv01` hinein, ohne
dass jemand `docker/gcp-starten.sh --nur-kibana` auf dem eigenen Rechner
ausführt.

- **Ablauf:** Die Steuerung auf `srv01` kopiert das aktuelle Release in den
  Eimer der Probe (`tools/kopiere_release.py`). Danach setzt sie der VM das
  Metadatum `kibana-auftrag` (`<release> <UTC-Zeit>`) und startet sie, wenn sie
  aus ist. Auf der VM wartet der neue Dienst `urbancrime-kibana-auftrag`
  (`docker/gcp-kibana-auftrag.sh`) auf das Metadatum und lädt mit denselben
  Befehlen wie `--nur-kibana`. Den Fortschritt meldet er über Gastattribute
  (`urbancrime/phase`: lädt, fertig, fehler mit Grund). Die Karte zeigt ihn und
  sperrt beide Knöpfe, solange ein Auftrag läuft. Eine laufende VM bekommt den
  Auftrag ohne Neustart. Bricht der Abendstopp das Laden ab, holt der nächste
  Start es nach.
- **Kopieren mit wenig Speicher:** `kopiere_release` ging über
  `storage.release.hole` und `publiziere`, und `publish_files` liest jede Datei
  ganz in den Speicher. Gemessen am 29.11.2026 gegen das Release von 361 MiB
  (die grösste Datei 186 MiB): 417 MiB Spitze. Jetzt geht es Datei für Datei:
  holen, gegen die SHA-256 aus `release.json` halten, mit dem neuen
  `S3Client.upload` hochladen (ein Teil, damit das ETag die MD5 bleibt) und
  oben prüfen. Spitze 92 MiB. `release.json` geht weiter zuletzt hoch, danach
  `AKTUELL.json`. Das gilt auch für `--nur-kibana`.
- **Rolle:** `urbancrimeKibanaSteuerung` bekommt zwei Rechte dazu,
  `compute.instances.setMetadata` und `compute.instances.getGuestAttributes`.
  `setMetadata` erlaubt auch, das Startskript zu ersetzen; der Schlüssel liegt
  deshalb wie die Zugangsdaten des Eimers nur auf `srv01`. Ein Neustart
  (`reset`) und die serielle Konsole waren der erste Plan und sind nicht nötig.
- **VM:** `docker/gcp-aufbauen.sh` setzt `enable-guest-attributes=TRUE` und
  gleicht bei einer bestehenden VM das Startskript an. Es ist eine Kopie im
  Metadatum, und erst das neue richtet den Auftragsdienst ein.
- **Compose:** `kibana-steuerung` hängt die beiden Werkzeuge ein, bekommt die
  Ablage von `srv01`, `GCP_PROBE_ABLAGE` (die `hmac.env` der Probe, base64)
  und das Volume `kibana-steuerung-arbeit` für die Datei, die gerade
  unterwegs ist. Die Grenze steigt von 96 auf 192 MiB; Dauerbetrieb 1'280
  MiB, mit dem grösseren Zeitweiligen 2'560 von 4'325.
- **Nachgeführt:** `storage-architektur.md` §16 (Rechnung), `vorfuehrung.md`,
  `.env.example`, die Referenz. Die Testzahlen in README, Konzept,
  Architektur, Einseiter und Leistungsnachweisen.

Tests 3'644 (+25), Standardauswahl 3'532: 13 neue in
`test_kibana_steuerung.py` gegen die nachgebildete Google-API (Kopieren,
Auftrag, Fortschritt, 412 bei gleichzeitigem Schreiber, eigener Kopf über
HTTP), 12 in `test_gcp_stapel.py` (Rolle mit vier Rechten, Metadaten der VM,
Auftragsdienst mit nachgebildetem Metadatenserver).

**Was noch fehlt, bevor der Knopf wirkt:** `docker/gcp-aufbauen.sh` noch einmal
ausführen (Rolle, Startskript, Gastattribute), `GCP_PROBE_ABLAGE` in die `.env`
auf `srv01` legen, das Abbild einsetzen.

## 29.11.2026 · Die Startseite zeigt Kibana mit Stand und Startknopf (Branch `kibana-auf-der-startseite`)

Christian wollte auf der Startseite statt der DuckDB-Karte einen Weg zu Kibana,
mit einer Anzeige, ob es läuft, und einem Knopf zum Starten. Kibana läuft seit
dem 15.11.2026 auf der Probe-VM in Google Cloud. Bis jetzt startete sie nur,
wer `docker/gcp-starten.sh` auf dem eigenen Rechner ausführte.

- **Startseite** (`serving.build_einstieg`, Serverfassung): Die DuckDB-Karte
  fällt weg, sie verwies dort nur auf die Dokumentation im Netz. An ihrer
  Stelle steht „Kibana“ mit Stand, Verweis und Knopf „VM starten“. Die Seite
  bleibt statisch und behauptet keinen Zustand. Ein eingebettetes Skript
  fragt beim Öffnen und alle 15 Sekunden nach. Der Verweis ist erst bereit,
  wenn Kibana `available` meldet; ein früherer Aufruf vergiftet den
  Zwischenspeicher von Cloudflare (17.11.2026). Die Karte nennt das Release,
  das Kibana zeigt, und ob es das aktuelle ist. Die lokale Fassung
  (`docs/einstieg.html`) ist byteweise unverändert.
- **Neuer Dienst `kibana-steuerung`** (`docker/kibana_steuerung.py`): Er
  liefert `/kibana-steuerung/stand` und `/kibana-steuerung/starten`. nginx
  der Startseite leitet den Pfad weiter, also dieselbe Adresse und dieselbe
  Access-Anmeldung. Ein Start verlangt den Kopf `X-Kibana-Steuerung` und
  läuft nur, wenn die VM aus ist; wer startet, steht im Protokoll. Stoppen
  kann er nicht, das macht der Abendstopp um 20:00. Er liegt unter `docker/`
  und nicht unter `src/`, weil FR-44 nichts Cloud-Spezifisches im Code der
  Strecke erlaubt (`test_fr44_kein_gcp_sonderweg_unter_src`).
- **Ein eigenes Konto** statt des Tunnelkontos. Das Tunnelkonto darf mit
  Absicht weder starten noch stoppen. `docker/gcp-aufbauen.sh` legt neu
  `urbancrime-probe-steuerung` an, mit einer eigenen Rolle aus genau
  `compute.instances.get` und `compute.instances.start`, gebunden an die eine
  VM. Ausgeführt hat das Skript noch niemand.
- **Compose:** `kibana-steuerung` im Abbild der Strecke, 96 MiB (lokal
  gemessen 41 MiB), nur im Stapelnetz. Der Tunnel tritt dem Stapelnetz bei,
  damit die Steuerung Kibana fragen kann. Dauerbetrieb jetzt 1'184 MiB, mit
  dem grösseren Zeitweiligen 2'464 von 4'325. Das Einsetzskript startet die
  Steuerung mit einem neuen Abbild neu.
- **Nachgeführt:** `storage-architektur.md` §16 (acht Dienste, Rechnung),
  `vorfuehrung.md`, `pflichtbestandteile.md`, Werkstattbuch, Wegweiser,
  `.env.example`.

Neue Tests `tests/test_kibana_steuerung.py` (16) gegen eine nachgebildete
Google-API mit echt signierter Anmeldung, dazu ein Test der Rolle in
`test_gcp_stapel.py`.

**Was noch fehlt, bevor der Knopf auf srv01 wirkt:** `docker/gcp-aufbauen.sh`
ausführen, den Schlüssel base64-kodiert als `GCP_STEUERUNG_SCHLUESSEL` in die
`.env` auf srv01 legen, das Abbild einsetzen. Ohne Schlüssel zeigt die Karte
„nicht eingerichtet“. Der zweite Knopf, der ganze Start mit dem aktuellen
Release, folgt als eigener PR.

Tests 3'619 (+17), Standardauswahl 3'507.

## 29.11.2026 · H3 bis H6 in Konzept und Notebook 36 auf dem heutigen Stand (Branch `hypothesen-h4-h6-nachgezogen`)

Beim Zusammenstellen der LN2-Dokumentation fiel auf: Konzept 3.3 und der Text
von Notebook 36 nannten für H4 und H6 noch die Werte aus LN1, gemessen an
einem Jahrgang. Die gespeicherten Ausgaben im Nachweis vom 26.11.2026
(`2026-11-26_64122b1`) messen auf sechs Jahrgängen anderes. Die Ergebnisse der
Hypothesen bleiben, nur die Werte haben sich verschoben.

| | LN1, ein Jahrgang | Nachweis vom 26.11.2026 |
| --- | --- | --- |
| H4, Zeilen unter mehrdeutiger Bezeichnung | 71 % | 97,9 % |
| H4, NIBRS-Codes unter `THEFT` | 7 | 12 |
| H6, Median Silver bis Serving | 27 bis 31 s | 109,1 s, Budget 600 s |

- **`ln2_konzept.md` 3.3:** Die Ergebnisspalte nennt die Werte von heute, ein
  Absatz darüber stellt sie den LN1-Werten gegenüber.
- **Notebook 36:** Der Text zu H4 und die Bilanz nennen keine feste Zahl mehr,
  sondern verweisen auf die Messung darüber. Sonst stünde im HTML-Nachweis eine
  Zahl neben einer Ausgabe, die anders lautet (`abgabestand.md`). Dazu war ein
  Satz zu H6 falsch geworden: „rund eine Grössenordnung unter dem Budget" galt
  für einen Jahrgang. Bei 109,1 gegen 600 Sekunden ist es ein Mehrfaches. Auch
  der Satz zum Cachezustand nannte noch 62 MB und eine halbe Minute.

- **Drei weitere veraltete Stellen in Notebook 36:**
  - Die Einleitung zu H3 sagte noch „Der zweite [Teil] nicht“, das Ergebnis
    darunter sagt seit dem 16.9.2026 das Gegenteil.
  - Ergebnis und Bilanz zu H5 nannten die zweite Umgebung „noch offen“. Seit
    dem 15.11.2026 ist sie in Google Cloud belegt, 12 von 13 Tabellen byteweise
    gleich, gebaut aus Bronze (`storage-architektur.md` §17).
  - „Was dieses Notebook nicht zeigt“ führte noch die Reproduktion auf einem
    zweiten Rechner. Jetzt steht dort, dass das Notebook sie nicht selbst
    misst, und wo der Beleg steht.

Nicht angefasst ist `forschungsfragen.md`. Es ist aus dem LN1-PDF erzeugt und
zitiert die damaligen Werte mit Absicht. Der Nachweis selbst wird am Abgabetag
neu gebaut und zeigt dann den neuen Text.

Die Testzahl bleibt.

## 29.11.2026 · Das README ist aufgeräumt, der Rest steht im Werkstattbuch (Branch `readme-aufgeraeumt`)

Das README war auf 1'262 Zeilen gewachsen. Zu fast jeder Funktion standen
dort ihre Geschichte, die Begründung und die Messung. Christian wollte ein
README, das sagt, was das Projekt ist, wie es funktioniert, wie man es
installiert und bedient.

- **`README.md`** hat jetzt 383 Zeilen in sechs Teilen: was das Projekt ist,
  mit dem Stand in Zahlen und den Raten 2024; wie es funktioniert, also
  Schichten, Stufen, Releases, Ablage und den Betrieb auf srv01 über die
  Konsole; Installieren; Bedienen mit Gesamtlauf, einzelnen Stufen,
  Abfragen, Dashboard, Ablage, Aufräumen und Container; „Wenn etwas klemmt“
  mit einer neuen Zeile für den gesperrten, verwalteten Bestand; Tests.
  Am Ende steht ein kurzer Wegweiser.
- **`docs/intern/werkstattbuch.md`** ist neu und trägt den Rest, mit
  derselben Nummerierung wie vorher (1.1 bis 2.7, 4). Ein älterer Verweis auf
  „README 2.5“ meint jetzt „Werkstattbuch 2.5“. Die Verweise in
  `architektur-ist-und-ziel.md`, `ausblick.md`, `projektabsprache.md` und
  `ln2_konzept.md` zeigen auf das Werkstattbuch. In `ln2_konzept.md` 11.5 ist
  es als internes Dokument eingetragen, weil Wegweiser und Konzept dieselbe
  Liste führen müssen. Die Testzahlen und die Fehlertabelle stehen nur im
  README, damit keine zweite Fassung unbewacht veraltet.
- **Die Wächter sind mitgezogen**, wo ihre Aussage umgezogen ist: die
  letzten acht Releases (`test_aufraeumen`), „von aussen gemessen“ mit
  Abschnitt 16 (`test_betriebsstand`), die sieben Kibana-Dashboards
  (`test_einstieg`) und die Silver-Zeilenzahlen (`test_abgabedokumente`).
  Neu hält ein Referenzstand-Wächter auch `crime_offense` in der
  Silver-Tabelle des Werkstattbuchs. Die Zahl steht dort ein zweites Mal
  neben dem README-Kopf.

Tests 3'602 (+1, ein Referenzstand-Wächter), Standardauswahl unverändert
3'490.

## 29.11.2026 · E-5 und S-10 sind abgenommen (Branch `e5-s10-abgenommen`)

Mit dem Probelauf vom 28.11.2026 lief auf `srv01` zum ersten Mal ein
geplanter Quellenlauf ganz über die Konsole. Am 29.11.2026 liefen Notebook 34
und 37 auf dessen Job. Damit sind beide Punkte erledigt und stehen in
`offene-punkte.md` unter „Erledigt“, mit den Messwerten.

- **S-10:** Umgestellt am 28.11.2026 (#333). Der Probelauf brauchte rund 15
  Minuten bis zum aktiven Release `approved-5c2f4174…-9c4380c9`, das
  Qualitätstor gab ihn frei. Die Rate 2024 bleibt bei 94,4 / 124,7, und der
  Worker brauchte höchstens 990,5 MiB.
- **E-5:** Notebook 34 lief mit 19 von 19 Codezellen, Notebook 37 mit 15 von
  15, beide ohne Fehler auf dem Job `5c2f4174…` über den Job-Zeiger.
  Ausgeführt mit `nbclient` und dem Kernel in `/app/arbeit`. Der erste
  Versuch mit `nbconvert` brach in der Startzelle ab, weil der Kernel im
  Ordner der Vorlage lief. Der neue Abschnitt in `e5-pruefnachweis.md` hält
  das fest.
- **Nachgeführt:** `e5-pruefnachweis.md`, `notebook-analysesitzungen.md`,
  `ENGINEERING_KONSOLE.md` (samt PDF), `storage-architektur.md` §15/§16 und
  in `ln2_konzept.md` eine Zeile des Wegweisers („verbleibende
  Serverprüfung“ stimmte nicht mehr).

Die Testzahl bleibt.

## 29.11.2026 · Die Konsole zeigt bei einem Quellenlauf keine offenen Git-Schritte (Branch `konsole-ablauf-ohne-git`)

Der Probelauf von S-10 am 28.11.2026 lief vollständig durch. Das
Qualitätstor gab den Kandidaten frei, und `approved-5c2f4174…-9c4380c9`
wurde das aktive Release. Die Konsole zeigte unter „Veröffentlichung“
trotzdem „Pull Request: Ausstehend“ und „Git-Merge: Ausstehend“. Christian
fiel das auf.

- **Ursache:** Die Ablaufliste der Antragsansicht zeigte die vier Schritte
  für jede Revision. Pull Request und Merge gibt es aber nur für `mapping`
  und `settings` (`release_flow.requires_git`). Ein geplanter Quellenlauf
  hat die Ressource `data` und veröffentlicht ohne Git. Der Git-Anzeiger
  daneben unterschied das schon richtig.
- **Jetzt:** Bei einer Revision ohne Git-Schritt stehen beide Schritte grau
  und gestrichelt als „Nicht erforderlich“ da. Hat das Qualitätstor
  freigegeben, heisst die fachliche Freigabe „Abgeschlossen ·
  Qualitätstor“. Englisch übersetzt ist beides.
- **Kein Fehler, nur nachgesehen:** Der Job steht nach der Freigabe weiter
  auf `AWAITING_REVIEW`. Das ist der technische Endzustand des
  Rechenauftrags, und auch die von Hand freigegebenen Kandidaten stehen so
  da. Den Stand der Freigabe führt die Konsole am Impact (`PUBLISHED`). Auch
  im Protokoll `release_event` fehlt der Quellenlauf mit Absicht. Es führt
  nur den Git-gekoppelten Ablauf
  (`candidates.publish`, nur wenn `coupled`). Belegt ist der Quellenlauf in
  der Entscheidung des Qualitätstors und in `admin/approval.json` des
  Release.

Geprüft durch Ausführen der geänderten Schleife in `node`, mit Platzhaltern
für einen Quellenlauf, eine offene und eine gemergte Mapping-Korrektur. Neue
Tests `tests/platform_admin/test_publication_flow_data.py`. Zwei der drei
scheitern am alten Stand.

Auf `urbancrime-admin` erscheint die Änderung erst mit einem neuen Abbild.

Tests 3'601 (+3), Standardauswahl 3'490.

## 28.11.2026 · S-10: Der Wochenlauf geht über die Konsole (Branch `s10-verwalteter-betrieb`)

Christian hat am 28.11.2026 entschieden, auf den verwalteten Betrieb
umzustellen. Getestet wird mit einem Probelauf von Hand an diesem Wochenende,
denn am Montag, 30.11., fällt der Lauf aus (fünfter Montag). Das ist
Schritt 0 aus `umstellung-verwaltet.md`, der Teil im Repository:

- **Crontab** (`deploy/cron/urbancrime.crontab`): Aktiv sind jetzt der Takt
  der Konsole und montags `srv01-konsole-datenlauf.sh auto`. Die Zeile des
  alten Datenlaufs steht auskommentiert als Rückweg da. Der Takt war auf
  srv01 seit S-8 von Hand eingeschaltet, stand in der Datei aber noch
  auskommentiert. Ein `crontab deploy/cron/urbancrime.crontab` hätte ihn
  wieder abgeschaltet.
- **Die Sperre erreicht den alten Lauf** (`docker-compose.srv01.yml`): Der
  Dienst `pipeline` hängt `konsole:/app/data/admin:ro` ein. Bis jetzt sah er
  den Marker `managed.json` nicht, und `srv01-datenlauf.sh` wäre nach
  `enable-managed` weiter durchgelaufen und hätte am Review vorbei
  veröffentlicht. Neuer Test
  `test_wer_den_arbeitsraum_beschreibt_sieht_den_marker_der_konsole`. Er
  verlangt das Volume für jeden Dienst, der `arbeitsdaten` beschreibt.
- **Von Hand einreihen statt laufen lassen:** `abgabestand.md` Schritt 1 und
  der Hinweis am Ende von `srv01-abbild-einsetzen.sh` nennen jetzt
  `srv01-konsole-datenlauf.sh delta`. Der alte Befehl scheiterte nach der
  Umstellung an `storage.verwaltet`.
- **Nachgeführt:** `ENGINEERING_KONSOLE.md`, `storage-architektur.md` §16,
  `umstellung-verwaltet.md` und S-10 in `offene-punkte.md`. Die drei
  Crontab-Tests halten den neuen Stand.

Was die Konsole dabei nicht braucht: einen geschützten `main`. Den Schutz
prüft sie nur, wenn sie eine Korrektur in `main` merged
(`gitops.check_protection`), und auf srv01 gilt `ADMIN_GIT_SCHUTZ:
entwicklung`. `enable-managed` und der Wochenlauf sprechen GitHub nicht an.

Auf srv01 wirkt das erst mit `git pull`, `enable-managed` und
`crontab deploy/cron/urbancrime.crontab` (Schritte 1 bis 3), danach folgt
der Probelauf (Schritt 4). Ein neues Abbild braucht es dafür nicht.

Tests 3'598 (+1), Standardauswahl 3'487.

## 28.11.2026 · „Die Vergleichspaare" sind so hoch wie die Tafel daneben (Branch `vergleichspaare-scrollbar`)

Auf „Quellbewegung" stand die Tabelle „Die Vergleichspaare" (auf srv01 heute
34 Paare) ganz auf der Seite. Sie war damit deutlich höher als die Tafel
„Welche Deliktsarten verschwinden?" daneben. Christian wollte, dass sie
gleich hoch sind. Die Tabelle steht jetzt in einem Scrollfenster, das dort
endet, wo die Tafel daneben endet. `scrollfenster` in `gemeinsam.js` hat
dafür die Option `nachbar`. Stehen die Tafeln untereinander, gilt die Regel
mit 20 Zeilen, ebenso wenn neben der Tabelle für weniger als 6 Zeilen Platz
ist. Untereinander stehen sie auf Bildschirmen unter 1'000 px Breite.

Im Browser geprüft mit der echten Antwort von srv01: nebeneinander sind
beide Tafeln gleich hoch, untereinander zeigt das Fenster 20 Zeilen.
Gemessen ist das nebeneinander nur in einem 757 px breiten Fenster mit
erzwungenen zwei Spalten. Die Breite liess sich in der Probe nicht ändern.
`test_die_langen_tabellen_scrollen_nach_zwanzig_zeilen` prüft jetzt auch
diese Tabelle. Er scheitert an der alten Seite. Die Testzahl bleibt.

Auf `urbancrime-dashboard` erscheint die Änderung erst mit einem neuen Abbild.

## 28.11.2026 · Auch „Entfernte Einträge" scrollt nach 20 Zeilen (Branch `entfernte-scrollbar`)

Die Tabelle „Entfernte Einträge" auf „Quellbewegung" zeigte bis zu 200
Zeilen am Stück, auf srv01 heute 194. Sie steht jetzt im selben Fenster wie
seit #329 die Zuordnungstabelle: Es zeigt 20 Zeilen, der Rest scrollt darin,
und der Kopf bleibt stehen. Das Fenster misst jetzt die gemeinsame Funktion
`scrollfenster` in `gemeinsam.js`. `datenqualitaet.js` hatte dafür eine eigene
Funktion, die ist dabei entfallen.

Im Browser geprüft mit der echten Antwort von srv01 (194 Einträge) und mit
60 erzeugten Quellcodes auf „Datenqualität": je 20 Zeilen ganz sichtbar, der
Kopf bleibt beim Scrollen stehen, und eine Suche beginnt wieder oben. Dabei
fiel ein eigener Fehler des Umbaus auf, eine versehentlich gelöschte
Variable. Ohne sie zeichnete „Datenqualität" die Detailtabelle nicht. Die
Tests hatten ihn nicht gemeldet, weil sie das JavaScript nur als Text lesen
und nicht ausführen.

Der Test zur Zuordnungstabelle heisst jetzt
`test_die_langen_tabellen_scrollen_nach_zwanzig_zeilen` und prüft beide
Tabellen. Er scheitert an der alten Seite „Quellbewegung". Die Testzahl
bleibt.

Auf `urbancrime-dashboard` erscheint die Änderung erst mit einem neuen Abbild.

## 28.11.2026 · Das Streudiagramm zeigt seltene Delikte und lässt sich bedienen (Branch `streuung-achse-zoom`)

Christian fiel auf: Bei den Tötungsdelikten liegen im Diagramm „Jeder Tract
ein Punkt" auf „Soziales Umfeld" fast alle Punkte am Boden. Das war ein
Fehler der Achse. Sie war logarithmisch, begann fest bei 1 Fall je 1'000
Einwohner und setzte alles darunter auf 1. Gemessen auf srv01 für 2025:
Von 1'052 Tracts mit tragfähiger Basis hatten 675 keinen Fall und 314 eine
Rate unter 1. Damit lagen 989 Punkte auf derselben Linie. Für alle Delikte
zusammen fiel das nicht auf, weil die kleinste Rate dort 1,8 ist.

- **Die Achse richtet sich nach den Daten** und reicht in 1-3-10-Stufen von
  der kleinsten bis zur grössten Rate über 0, bei Tötungsdelikten von 0,1
  bis 10. Eine Rate 0 hat auf einer logarithmischen Achse keinen Ort. Diese
  Tracts stehen deshalb in einem eigenen Streifen „0" unter der Achse. Jeder
  Punkt hat dort einen festen Versatz, und der Streifen nennt ihre Zahl
  („675 Tracts ohne Fall").
- **Ein- und Ausblenden:** Ein Klick auf eine Stadt in der Legende blendet
  sie aus und wieder ein, auch mit der Tastatur. Die Achse bleibt dabei
  stehen.
- **Zoomen:** Mit der Maus ein Rechteck aufziehen zoomt hinein. Reicht das
  Rechteck in den Nullstreifen, bleibt der Streifen sichtbar.
  „Zurücksetzen" oder ein Doppelklick führt zurück, und ein neuer Filter
  beginnt ungezoomt. Auf dem Telefon bleibt das Wischen dem Scrollen.

Im Browser geprüft mit der echten Antwort von srv01 (Tötungsdelikte 2025)
und mit erzeugten Daten. Geprüft sind Zoomen, Zoomen in den Streifen,
Ausblenden und beide Wege zurück. Neuer Test
`test_das_streudiagramm_zeigt_seltene_delikte_und_laesst_sich_bedienen`. Er
scheitert am alten JavaScript.

Auf `urbancrime-dashboard` erscheint die Änderung erst mit einem neuen Abbild.

Tests 3'597 (+1), Standardauswahl 3'486.

## 28.11.2026 · Die Zuordnungstabelle scrollt nach 20 Zeilen (Branch `zuordnung-scrollbar`)

Bisher zeigte die Tabelle „NIBRS-Zuordnung im Detail" auf „Datenqualität"
die ersten 50 Quellcodes und darunter einen Knopf „alle … zeigen". Christian
wollte 20 sehen und den Rest beim Scrollen. Die Tabelle steht jetzt in
einem Fenster, das nach der zwanzigsten Zeile endet und eine eigene
Scrollleiste hat. Der Tabellenkopf bleibt darin stehen, und der Knopf
entfällt. `datenqualitaet.js` misst die Höhe der ersten 20 Zeilen, denn eine
lange Bezeichnung bricht ihre Zeile um. Die Höhe wird nach jedem Filter und
nach einer Änderung der Fensterbreite neu gemessen. Ein neuer Filter beginnt
wieder oben. Bei 20 oder weniger Treffern gibt es kein Fenster.

Im Browser geprüft an einem lokalen Dashboard mit 60 Zeilen und einer
umbrechenden Bezeichnung: genau 20 Zeilen ganz sichtbar, der Kopf bleibt
beim Scrollen stehen, und bei einem Treffer verschwindet das Fenster. Neuer
Test `test_die_zuordnungstabelle_scrollt_nach_zwanzig_zeilen`. Er scheitert
am alten JavaScript.

Auf `urbancrime-dashboard` erscheint die Änderung erst mit einem neuen Abbild.

Tests 3'596 (+1), Standardauswahl 3'485.

## 28.11.2026 · Kopf und Filter bleiben beim Scrollen stehen (Branch `kopf-bleibt-sichtbar`)

Christian wollte die Filterauswahl auch weiter unten auf einem Brett sehen.
Kopf, Reiter und Filterleiste liegen jetzt auf allen acht Brettern in einem
gemeinsamen Block `.fixiert` (`position: sticky`). Der Block haftet oben,
während der Inhalt darunter durchläuft. Auf schmalen (bis 700 px) oder
niedrigen (bis 560 px) Bildschirmen haftet er nicht, weil er dort zu viel
der Höhe nähme. `gemeinsam.js` misst die Höhe des Blocks, denn die Leiste
bricht je nach Breite um. So landet ein Sprungziel, etwa der Sprung zum
Zuordnungsdetail auf „Datenqualität", unter dem Block und nicht dahinter.

Im Browser geprüft an einem lokalen Dashboard auf Testdaten: Auf
„Zeitverlauf" öffnet sich die Stadtwahl im gescrollten Zustand über dem
Inhalt. Auf „Geografie" laufen Karte und Kartenknöpfe unter dem Block durch.
Neuer Test `test_kopf_reiter_und_filter_bleiben_beim_scrollen_stehen`. Er
scheitert, sobald einem Brett der Block fehlt.

Auf `urbancrime-dashboard` erscheint die Änderung erst mit einem neuen Abbild.

Tests 3'595 (+1), Standardauswahl 3'484.

## 27.11.2026 · Die Liste der Zeitwahl heisst „Schnellauswahl" (Branch `zeitwahl-schnellauswahl`)

Christian hat bestätigt, dass die gewählte Vorgabe seit #326 stehen bleibt.
Die Liste hiess „Vorgabe …" und heisst jetzt „Schnellauswahl …", sichtbar und
für Vorleser (`aria-label`). Das Verhalten bleibt gleich.
`test_die_vorgabeliste_zeigt_die_aktive_vorgabe` prüft zusätzlich die
Beschriftung. Die Testzahl bleibt.

Auf `urbancrime-dashboard` erscheint die Beschriftung erst mit einem neuen Abbild.

## 27.11.2026 · Die Zeitwahl zeigt die aktive Vorgabe (Branch `zeitwahl-zeigt-vorgabe`)

Christian wünschte sich zwei Änderungen an der Tageswahl des Dashboards:

- **Die Liste bleibt auf der gewählten Vorgabe.** Bis jetzt sprang sie nach
  jeder Wahl auf „Vorgabe …" zurück, und man sah nicht mehr, welcher
  Zeitraum filtert. Jetzt zeigt sie die Vorgabe, deren Zeitraum genau dem
  gewählten entspricht. Das gilt auch nach dem Neuladen und auf dem nächsten
  Brett, weil die Liste den Zeitraum aus der Adresse liest. Wer ein Datum von
  Hand ändert, sieht wieder „Vorgabe …". Die neue Funktion `passendeVorgabe`
  in `static/gemeinsam.js` sucht die Vorgabe. Fallen zwei Vorgaben auf
  denselben Zeitraum, bleibt die gewählte stehen. Weil die Vorgaben am letzten
  Tag mit Daten hängen, trifft ein alter Link „Letzte 7 Tage" nach einem neuen
  Release nicht mehr. Die Liste zeigt dann „Vorgabe …", und das stimmt auch.
- **„Ganzer Bestand" heisst „Ganzer Zeitraum"** (`Bestand._tagesfenster`).

Im Browser geprüft an einem lokalen Dashboard auf Testdaten: Wahl, Neuladen,
Datum von Hand und „Ganzer Zeitraum". Neuer Test
`test_die_vorgabeliste_zeigt_die_aktive_vorgabe`. Er scheitert am alten
JavaScript.

Auf `urbancrime-dashboard` erscheint beides erst mit einem neuen Abbild.

Tests 3'594 (+1), Standardauswahl 3'483.

## 27.11.2026 · Das Wetterbrett misst die Abweichung in °C (Branch `wetter-grad-celsius`)

Christian fiel auf: Das Diagramm „Bereinigt: wärmer oder kälter als der Monat"
beschriftete seine Bänder in K, alles andere im Dashboard steht in °C. Falsch
war es nicht, denn für eine Differenz ist ein Kelvin so gross wie ein Grad
Celsius. Es war aber die einzige Angabe in Kelvin, und sie las sich wie ein
Fehler.

- **`serving.dashboard.wetter.ABWEICHUNG`:** Die Bänder heissen jetzt
  „5 °C und mehr kälter" bis „5 °C und mehr wärmer". Die Grenzen sind
  dieselben, die Zahlen auch.
- **Test:** `test_die_baender_schliessen_unten_ein_und_oben_aus` prüft
  zusätzlich, dass jedes Band beider Diagramme in °C beschriftet ist.
  Die Testzahl bleibt.

Auf `urbancrime-dashboard` erscheint die neue Beschriftung erst mit einem neuen Abbild.

## 27.11.2026 · Das Dashboard lädt vor und im Hintergrund nach (Branch `dashboard-laedt-vor`)

Beim ersten Öffnen des Dashboards dauerte es lange, bis Daten kamen. Die
Verbindung zu DuckDB war nicht der Grund. Gemessen auf `srv01` in einem
Wegwerf-Container mit Abbild, Umgebung und Speichergrenze des Dienstes:
- Start der App 0,5 s;
- **erster Aufruf 20,4 s**, jeder danach 0,1 s oder weniger;
- Verbindung samt S3-Einrichtung rund 1,5 s.

Der erste Aufruf baute den ganzen Bestand auf: 49 DuckDB-Abfragen, zusammen
16,7 s. Die grössten werten je die ganze Faktentabelle aus: `fakt` 3,1 s,
Stadtmitten 2,5 s, `licht` 2,2 s, Doppelte 1,8 s. Das Netz trägt wenig bei:
Der erste Lesezugriff auf die Faktentabelle im Eimer kostet 2,3 s, der zweite
0,27 s, von der Platte 0,25 s. Dieselbe Wartezeit traf nach jedem neuen
Release die Anfrage, die es bemerkte.

**1. Vorladen.** `create_app(vorladen=True)` baut den Bestand beim Start in
einem Hintergrund-Thread auf. Eine Anfrage in den ersten Sekunden wartet auf
genau diesen Aufbau, nicht auf einen eigenen. `docker-compose.srv01.yml` setzt
`DASHBOARD_VORLADEN: "1"`, und `python -m serving.dashboard` lädt immer vor.
Scheitert das Vorladen, versucht es die erste Anfrage wie bisher. `/healthz`
meldet zusätzlich `bestand: true/false`.

**2. Nachladen im Hintergrund.** `Bestand.beobachten()` prüft je Minute auf ein
neues Release und baut es in einem eigenen Thread auf. Anfragen prüfen nicht
mehr selbst und bekommen bis zum Wechsel den alten Bestand. Ein Fehler beim
Nachladen lässt den alten Stand stehen und wird im nächsten Durchgang
wiederholt.

**Gemessen** unter Gunicorn im Wegwerf-Container auf `srv01`, mit dem neuen
Code: Bestand 20,6 s nach dem Start im Hintergrund fertig, danach braucht die
erste Anfrage `/api/optionen` 0,01 s, `/api/ueberblick` 0,07 s und
`/api/zeitverlauf` 0,12 s.

**Tests** (`tests/serving/test_dashboard_vorladen.py`, 17):
- Vorladen mit und ohne Schalter, eine Anfrage während des Vorladens;
- keine Anfrage prüft selbst;
- ein eingeschobener Bestand wird weder vorgeladen noch beobachtet;
- gescheitertes Vorladen;
- die Umgebung, der Verbund;
- am echten Bestand: neues Release ohne Anfrage, der alte Bestand antwortet
  während des Nachladens, ein Fehler hält den Thread nicht an.

Vier Mutationsproben in einer Kopie fallen je auf: kein Vorladen, Anfrage
prüft selbst, Beobachter tut nichts, Fehler beendet den Thread.

**Testzahl.** Nach #322 und #323 sammelte `main` 3'576 Tests, die Dokumente
nannten 3'575. Die Summe beim Zusammenführen war um einen Test zu niedrig.
Jetzt 3'593 (+17 hier, +1 nachgetragen), Standardauswahl 3'482.

Wirksam erst mit einem neuen Abbild auf `srv01`.

## 27.11.2026 · Die Lecturer lesen, dass eine Anmeldung genügt (Branch `lecturer-zugang-jupyter`)

Seit #321 nimmt Jupyter die Anmeldung bei Access. Christian hat es im Browser
bestätigt: Jupyter öffnet direkt, ohne Token. Wo die Lecturer nachlesen,
stand das noch nicht.

- **Einstiegsseite** (`serving.build_einstieg`): Die Jupyter-Karte der
  Serverfassung sagt jetzt, dass die Anmeldung bei Cloudflare Access genügt
  und das Token nur noch für den Weg ohne Access gilt. Die lokale Fassung
  bleibt ohne den Satz, denn dort gibt `jupyter lab` sein eigenes Token aus.
  `docs/einstieg.html` ist die lokale Fassung und deshalb byteweise
  unverändert. Neuer Test `test_die_jupyter_karte_sagt_wie_man_sich_anmeldet`.
- **`architektur-ist-und-ziel.md` B.3:** Ein Absatz nach dem Entscheid vom
  9.10.2026 zum Zugang der Prüfenden: Mit der Policy bekommen sie einen Zugang
  für alle Dienste und kein Geheimnis vom Server.

Auf `urbancrime-start` erscheint der Satz erst mit einem neuen Abbild.

Tests 3'575 (+1), Standardauswahl 3'464.

## 27.11.2026 · Jupyter nimmt die Anmeldung bei Access (Branch `jupyter-access-anmeldung`)

Wer `urbancrime-jupyter.datenwerft.ch` öffnete, meldete sich bei Cloudflare
Access an und musste danach das Token von Jupyter eingeben. Das steht nur in
der `.env` auf `srv01`. Für die Prüfenden wäre das ein Geheimnis gewesen, das
sie nicht sehen können.

**Neu:** `serving.jupyter_zugang` mit einem Anmeldebaustein für
`jupyter_server` (`ServerApp.identity_provider_class`). Kommt eine Anfrage mit
einer gültigen Marke im Kopf `Cf-Access-Jwt-Assertion`, ist die Person
angemeldet, als die E-Mail-Adresse darin. Geprüft wird wie in der Konsole:
Signatur gegen die Schlüssel des Teams, Aussteller, Zielgruppe und Ablauf.
Ohne gültige Marke gilt weiter das Token. `docker/jupyter_server_config.py`
setzt den Baustein nur ein, wenn `CF_ACCESS_ISSUER` und `CF_ACCESS_AUD`
gesetzt sind. `docker-compose.srv01.yml` gibt sie dem Dienst `jupyter` jetzt
mit, aus derselben `.env` wie bei `admin`: Jupyter liegt hinter derselben
Access-Anwendung (Kennung `7b915eae…` in der Weiterleitung).

**Gemessen** in einem Wegwerf-Container aus dem laufenden Jupyter-Abbild auf
`srv01`, ohne Netz und mit einem Testschlüssel:
- ohne alles 403, mit Token 200;
- mit gültiger Marke 200, `/api/me` nennt die E-Mail-Adresse;
- fremd signiert, abgelaufen und mit fremder Zielgruppe je 403;
- Schreiben ohne XSRF 403, mit XSRF 201;
- Kernel starten 201, Websocket mit Marke verbunden, ohne 403.

Aus dem laufenden Container sind die Schlüssel der Teamdomain
(`/cdn-cgi/access/certs`) erreichbar.

**Tests** (`tests/serving/test_jupyter_zugang.py`, 30), mit echt signierten
Marken:
- die Anmeldung;
- acht Arten falscher Marken;
- die Regel für den Aussteller;
- die Klasse über synchroner und asynchroner Grundlage;
- die Konfiguration mit und ohne Access;
- die Umgebung im Verbund.

`storage-architektur.md` §16 beschreibt den neuen Weg.

Tests 3'574 (+30), Standardauswahl 3'463. Wirksam erst mit einem neuen Abbild
auf `srv01`.

## 27.11.2026 · Die Konsole zeigt sich sofort (Branch `konsole-startet-sofort`)

Beim Öffnen der Engineering-Konsole dauerte es rund 10 Sekunden, bis alles
angezeigt war. Einen Timeout gab es dabei nicht. Gemessen im `admin`-Container
auf `srv01` brauchte jeder Baustein der Startseite unter 0,02 s, bis auf
`sources.source_status` mit **10,5 s**. Diese Funktion las alle
Bronze-Manifeste beider Städte, 136 Stück, eines nach dem anderen, je ein
S3-GET von rund 70 ms. Gezeigt werden davon 20 je Stadt. `refresh()` im
Frontend wartete mit `Promise.all` auf `state` **und** `sources`, erst dann
zeichnete es irgendetwas. Mit jedem Delta-Lauf wäre es länger geworden.

**Backend.** `source_status` sortiert die Pfade wie bisher, neueste zuerst,
und liest nur noch die gezeigten 20 Manifeste je Stadt, parallel mit acht
Lesern (`SHOWN_RUNS`, `READERS`). `run_count` zählt weiter alle Läufe. Auf
`srv01` mit dem laufenden Bestand verglichen: identisches Ergebnis, 1,3 s
statt 9,6 s. Ein unlesbares Manifest trägt jetzt auch seinen Pfad und behält
damit seinen Platz in der Reihenfolge.

**Frontend.** `refresh()` wartet nur noch auf `state`. Die Quellenliste
wird nachgetragen, sobald sie da ist. Scheitert sie, meldet die Konsole
„Quellenstand nicht geladen“, der Rest der Seite steht trotzdem.

**Tests** (`tests/platform_admin/test_source_inventory_start.py`): nur die
gezeigten Läufe werden gelesen, mit voller Zählung; ein kaputtes Manifest
behält seinen Platz; `refresh()` wartet nicht auf `api('sources')`. Der
erste und der dritte scheitern am alten Code; der zweite hält fest, was schon
galt. Die Code-Referenz ist
neu erzeugt (`tools/build_referenz.py`).

Tests 3'544 (+3), Standardauswahl 3'433. Wirksam erst mit einem neuen Abbild
auf `srv01`.

## 27.11.2026 · Auch eine Modulfixture sieht keine `.env` (Branch `tests-ohne-env-in-modulfixtures`)

Seit dem 26.11.2026 scheiterten auf Christians Rechner sechs der achtzehn
Tests in `tests/serving/test_dashboard_taten.py`. In CI und in einem frischen
Checkout waren sie grün. Der Unterschied war die `.env`, die auf den Eimer
zeigt.

**Ursache.** `conftest._frische_ablage` räumt Umgebung und Ablage je Test auf.
Die Fixture `bestand` hat aber `scope="module"` und entsteht vor ihr. Am Ende
des vorigen Tests steht die Standardablage auf `None`, also las
`storage.get_storage()` sie neu, mit `.env`. So baute `build_comparison` aus
`gold/` im echten Eimer, und das Dashboard las dessen aktives Release statt
der Testdaten. Das trifft jede Fixture mit `scope="module"` oder höher, die
eine Ablage braucht. `bestand` fiel nur als erste auf.

**Korrektur.** Neu in `tests/conftest.py` ist `_keine_env_fuer_die_ablage`,
autouse mit `scope="session"`. Sie entsteht vor jeder Modulfixture, entfernt
dieselben Umgebungsvariablen wie `_frische_ablage` und lässt
`storage.config.find_dotenv` nichts finden. Kein Test brauchte diese `.env`.
Wer `load` prüft, ruft es mit `dotenv=False` auf.

**Wächter.** `tests/test_keine_env_vor_dem_test.py` legt eine `.env` mit
`STORAGE_BACKEND=s3` ins Arbeitsverzeichnis und fragt aus einer Modulfixture
nach der Ablage. Vor der Korrektur kam `'s3'` zurück, danach `'local'`.

Tests 3'541 (+1), Standardauswahl 3'430. Beide Läufe grün: Standardlauf
3'416 bestanden, 14 übersprungen; `-m referenzstand` 110 bestanden,
1 übersprungen. Die Testzahl ist an allen bewachten Stellen nachgezogen.

## 26.11.2026 · S-11 ist erledigt (Branch `s11-erledigt`)

Die Konsole hat ihre Testkorrektur `3072` → `26A` selbst zurückgenommen:
Revision `2a09e688…`, gemergt als #317. Danach ist das Abbild `4f2959f` auf
`srv01` eingesetzt (Strecke `sha256:2a7bb619fad6…`, Jupyter
`sha256:dc62bc3cdefb…`). `/app/config/mapping_overrides.csv` hat dort nur die
Kopfzeile und ist byteweise gleich `main` (sha256 `f64d574c…`). `admin`,
`dashboard` und `jupyter` melden `healthy`. Von Hand lief kein Datenlauf; der
planmässige am 7.12.2026 baut Detroits `3072` als `23C`.

S-11 steht jetzt unter „Erledigt“ in `offene-punkte.md`. Nachgezogen sind die
drei Stellen, die die Zeile noch als vorhanden beschrieben: `README.md`
(Mapping), `eine-zahl.md` (Stufe 5) und `ln2_konzept.md` 11.4 (Faktenkorrektur).

Tests unverändert (3'540).

## 26.11.2026 · S-11 nennt die richtige Reihenfolge (Branch `s11-reihenfolge`)

#315 schrieb, S-11 sei vor dem nächsten Einsetzen eines Abbilds zu erledigen.
Das war falsch herum. Die Konsole prüft vor jedem Kandidatenlauf zweimal gegen
das **laufende Abbild**:
- `release_flow.check_mapping_basis`: Die aktive Mapping-Revision (#259, mit
  der Zeile) muss zu `/app/config` im Abbild passen.
- `release_flow.capture`: Das Abbild muss byteweise `main` entsprechen.

Das Abbild `1e2bb8f` auf `srv01` ist ohne die Zeile gebaut, also scheitern
beide, und die Konsole kann keine Korrektur bauen. Die Reihenfolge ist deshalb:
1. Abbild aus `main` einsetzen.
2. Die neue Korrektur auf `23C` anlegen, freigeben, mergen.
3. Wieder ein Abbild einsetzen.

Dazwischen kein Datenlauf von Hand, und vor dem planmässigen am 7.12.2026
fertig sein.

**Stand am selben Tag:** Schritt 1 ist mit dem Abbild `b3fa048` erledigt.
Schritt 2 ist mit Revision `2a09e688…` (#317) erledigt: Ihr PR entfernt die
Zeile `3072` → `26A`, und `3072` fällt auf den Crosswalk-Wert `23C` zurück.
Offen ist nur noch Schritt 3, das Abbild aus `main` (`cac6d48`).

Tests unverändert (3'540).

## 26.11.2026 · Die Testkorrektur der Konsole steht wieder in Git (Branch `konsolenkorrektur-3072-wiederhergestellt`)

Am 25.11.2026 hatte #309 die Konsolenkorrektur aus #259 per `git revert`
entfernt: Detroits `3072` → `26A` in `config/mapping_overrides.csv`, dazu
`config/admin_reviews/d6e211ef41fe4dcea667194ebc124116.json`. Das war der
falsche Weg. Die Konsole führt jede Korrektur als Revision mit Review und
Nachweis; eine Rücknahme an ihr vorbei lässt ihren Zustand und `config/`
auseinanderlaufen. Entscheid Christian vom 26.11.2026: Die Rücknahme geschieht
in der Konsole.

Beide Dateien sind deshalb wiederhergestellt, byteweise wie in #259
(`mapping_overrides.csv` sha256 `c5c52e36…`). Offen als **S-11** in
`offene-punkte.md`: In der Konsole eine neue Korrektur anlegen, die den
Crosswalk-Wert `23C` wieder wählt. Die Betriebsaktion „Rücknahme“
(`git-withdraw`) passt nicht: Sie gilt nur für Freigaben im Status
`AWAITING_GIT`. Und der PR der neuen Korrektur verlangt, dass `main` die
Zeile noch enthält (`gitops.open_pr`). Deshalb musste sie zurück nach Git.

**Was das für die Daten heisst.** Der Zwischenstand vom 26.11.2026 (Release
`2026-11-26T05-27-08Z`) und das Abbild auf `srv01` (`1e2bb8f`) sind ohne die
Zeile gebaut, `3072` steht dort auf `23C`. Ein Abbild aus diesem Stand bekäme
sie wieder. (Berichtigt im Eintrag darüber: Die Reihenfolge ist umgekehrt;
zuerst muss ein Abbild mit der Zeile eingesetzt sein.)

**Dokumente:** `README.md` (Mapping-Korrekturen), `ln2_konzept.md` 11.4 und
`eine-zahl.md` Stufe 5 sagen jetzt, dass die Zeile in Git steht und in der
Konsole zurückgenommen wird.

Tests unverändert (3'540).

## 26.11.2026 · Die Mehrheitsregel ist neu gemessen (Branch `neumessung-mehrheitsregel`)

Der Rest aus Schritt 6 von `abgabestand.md`: die beiden Stellen zur
Mehrheitsregel, die kein Wächter sieht, neu gemessen mit Notebook 34 am
Zwischenstand vom 26.11.2026.

**Notebook 34 mass eine andere Regel als die gebaute.** Zelle 20 bildete den
Flächenanteil selbst und über die ganze Tractfläche. Gold rechnet seit Vertrag
10 über die Landfläche (`build_gold.dim_tract_query`). Die Zelle rechnet jetzt
dieselbe Formel. Die Zellen 23 bis 30 lasen schon `dim_tract` aus Gold.

**Ergebnis**, Jahrgang 2024, Chicago:

| | vor Vertrag 10 | jetzt |
| --- | ---: | ---: |
| Flächengewichtung | 2'651'921 | 2'714'927 |
| Mehrheitsregel | 2'661'953 | 2'713'800 |
| Abstand zum Zensus 2020 | −3,1 % | −1,2 % |
| Fälle in der Stadt, aber in einem fremden Tract | 5'249 | 441 |
| Rate (Tatebene) ohne und mit ihnen | 94,5 / 95,6 | 94,5 / 94,5 |
| Regel „Chicago“, Punkt jenseits der Grenze | 1 | 27 |

„Um gut einen Punkt untertrieben" gilt nicht mehr. Detroit ändert sich nicht.

**Geändert:**
- **Notebook 34:** Zelle 20 und der Text in 21, 24, 27, 29 und 31. Dazu die
  Wetterabfrage in Zelle 36: nur Tage mit Wetter. Diese Korrektur verlangt
  `abgabestand.md` seit Vertrag 9.
- **Notebook 36:** Der H6-Text nennt keine feste Zahl mehr („27 Sekunden",
  „Faktor 22"), sondern verweist auf die Messung darüber.
- **Weitere Stellen:**
  - Modulkopf von `build_gold`: Regeltabelle, Landfläche, und „acht
    Dimensionen, zwei Brücken" statt „vier Dimensionen".
  - `eine-zahl.md` (Stufe 2 und „Was die Zahl nicht sagt"), `ausblick.md`.
- **Konzept (Artans Dokument):** Nur die Zeile zur Flächengewichtung in 5.2
  und die beiden Vermerke sind geändert. Der Wortlaut für den Absatz in 5.2 und
  den Punkt in Kapitel 9 steht als Vorschlag in
  `textvorschlag-mehrheitsregel.md`.

**Lokal neu aufgebaut**, weil das Notebook nur auf einem bestätigten Aufbau
läuft. `run_all --ohne-ingestion` mit `STORAGE_BACKEND=local`, aus denselben
Bronze-Läufen. Gold trägt denselben Eingabe-Abdruck wie das Release
(`93735e47…`). Feldkatalog, `platzbedarf.md` und die Grössenzeilen sind danach
neu erzeugt bzw. übernommen.

**Nachweis:** `docs/nachweise/2026-11-26_64122b1`, gebaut mit
`tools/build_nachweise.py` vom Commit der Neumessung aus.
`release_passt_zum_arbeitsstand` ist `true`, kein Notebook bricht ab.
**H6 hat sich bewegt:** Median 109,1 s (105,8 bis 109,4) statt 24,2 s am
14.11. Die Zeilen sind kaum mehr geworden, die Strecke schon (Gebiete,
Quellbewegung, elf Gold-Tabellen). Das Budget von zehn Minuten hält weiter,
mit Faktor fünfeinhalb statt 25. Nachgetragen in `ausblick.md` 3 und
`textvorschlag-fr-58.md` Punkt 1.

Tests unverändert (3'540).

## 26.11.2026 · Die Dokumente stehen auf dem Zwischenstand vom 26.11.2026 (Branch `referenzstand-2026-11-26`)

Siebter und letzter Teil der Dokumentdurchsicht: die Zahlen, die die
Referenzwächter halten.

**Warum nicht der Stand vom 23.11.** Das Release `2026-11-23T03-36-24Z`
trägt Gold-Vertrag 10 und sieben Gold-Tabellen, ohne Polizeibezirke und
Stadtteile. Auch `2026-11-25T12-38-05Z` (Vertrag 12) kam nicht in Frage:
Beide waren mit dem Abbild gebaut, das noch die Probekorrektur `3072` → `26A`
aus #259 trug. Auf Christians Entscheid:
- Abbild vom `main` `0efcbac` gebaut und auf `srv01` eingesetzt.
- Delta-Lauf von Hand unter der Sperre des Zeitplans: Exit 0, Release
  **`2026-11-26T05-27-08Z`**, Gold-Vertrag 12.
- `3072` steht wieder auf `23C` (6'601 Anklagen).

**Lokal hergestellt** nach `abgabestand.md`, Schritt 2:
- Silver, Gold, Serving und `pipeline_run.json` vom Arbeitsvolume auf
  `srv01` geholt; der alte Stand liegt unter `data/_vorher-2026-11-26/`.
- Die 180 Bronze- und Raw-Läufe, die Silver nennt, aus dem Eimer geholt.
- Das Release eingesetzt und das lokale Elasticsearch neu geladen.
- Gegenprobe: Silver trägt denselben Abdruck wie das Release. Nicht gepinnt;
  das bleibt dem Abgabetag.

**Was sich bewegt hat.** Das meiste ist Vertrag 10 (elf Chicagoer
Seeufer-Tracts zählen zur Stadt), den Rest machen sechs Tage Deltas:

| | vorher (20.11.) | jetzt (26.11.) |
| --- | ---: | ---: |
| `silver/crime_offense` | 1'917'351 | 1'922'278 |
| `gold/fact_offense` | 1'895'123 | 1'900'131 |
| Chicago 2024: Tracts, Einwohner | 782, 2'661'953 | 793, 2'713'800 |
| Chicago 2024: Fälle, Rate | 251'483, 94,5 | 256'317, **94,4** |
| Chicago 2024: Tatebene | 251'513, 94,5 | 256'347, 94,5 |
| Detroit 2024: Fälle, Rate | 79'615, 124,7 | 79'619, 124,7 |
| Detroit 2024: Tatebene | 85'660, 134,1 | 85'701, **134,2** |
| ausserhalb der Stadt, 2021–2026 | 1,8 % | 0,4 % |

Ersetzt wurde je Wert und je Bedeutung, nicht pauschal. Der Wächter
`test_dokumentzahlen` ordnet nach Ähnlichkeit zu und nannte etwa 1'413'936
(Chicagos Fälle) eine Fassung der Anklagen.

**Was zum Abgabestand bleibt** (`abgabestand.md`, Schritt 6):
- Die Mehrheitsregel-Tabelle in Konzept 5.2: Nur die Mehrheitszeile ist neu.
  Die beiden Zeilen darüber und der Absatz darunter stammen aus Notebook 34
  vor Vertrag 10; sie tragen jetzt einen datierten Vermerk.
- Kapitel 9 („94,5 statt 95,6", 5'249 Grenzfälle): ebenfalls vor Vertrag 10
  gemessen, mit Vermerk.
- Beides ist neu zu messen und als Textvorschlag an Artan zu geben.

**Berichtigt:**
- **Abschnitt 3 im Sternschema-Dokument.** Er rechnet am Septemberstand, an
  dem die Würfel verworfen wurden. Bild, Würfelzahlen und Differenzen gehören
  zu 347'957 und 344'617; nur Tabelle und Alt-Text hatte die Ersetzung vom
  4.10. auf 348'329 und 345'091 gehoben. Zurück auf den Entscheidungsstand.
  Dazu 3,9 % statt 3,8 % (wie im Bild).
- **Feldkatalog:** nennt 4,6 % über 2021–2026 statt 3,8 % ohne Jahr
  (`tools/build_feldkatalog.py`).
- **`zaehlperspektiven.md`:**
  - 32 Silver-Spalten statt 28, 60 Bronze-Läufe je Stadt statt 36;
  - die Ränder des Zeitfensters (letzte Woche ein Tag, letzte volle Woche ab
    16.11.).
- **`eine-zahl.md`:** Titel 94,4. Dazu die Herkunftskette mit Vertrag 12 und
  den beiden Gebietstabellen.

**Wächter:**
- `test_eine_zahl` liest die Zahl aus dem Titel statt aus zwei Literalen.
- `test_zaehlperspektiven` liest die Spaltenzahl aus dem Dokument, und
  „1 Tag" ist erlaubt.
- `test_ausblick` sucht die Tract-Umrisse per Muster; mit „1'066" übersprang
  er sich still.
- `test_der_einseiter_traegt_dieselben_zahlen` hat seine Liste nachgezogen.
- `test_dokumentzahlen` nimmt die Unterschiedszeile in 5.2 aus.

Neu erzeugt: Feldkatalog, Einstiegsseite, `platzbedarf.md`, Sternbild. Die
Grössenzeilen in `architektur-ist-und-ziel.md` und im Einseiter sind von dort
übernommen.

Tests unverändert (3'540). Beide Läufe sind grün: Standardlauf 3'415
bestanden, 14 übersprungen; `-m referenzstand` 110 bestanden, 1
übersprungen.

## 26.11.2026 · Der Ausblick steht auf dem heutigen Stand, S-6 ist erledigt (Branch `dokumente-ausblick`)

Sechster Teil der Dokumentdurchsicht vom 25.11.2026: `ausblick.md`, nur
Fakten. Was dort als offen stand und gebaut oder entschieden ist, trägt
jetzt Datum und Beleg. Der Text darüber bleibt als Begründung stehen.

- **Gebaut statt offen:**
  - das Dashboard (1.11.2026, Flask statt des vorgeschlagenen Streamlit);
  - der Versionspfad (`releases/`, 17.9.2026, mit dem gebauten
    Verzeichnisbild statt `gold/release=…`);
  - sechs Jahrgänge und vier Vintages (4.10.2026);
  - die DuckDB-Grenzen (3.10.2026);
  - `silver/source_change` (seit 16.10.2026 im Lauf);
  - die Alarmierung auf `srv01`.
  
  Die Sperre über den ganzen Lauf gibt es auf `srv01` per `flock`, im Code
  nicht.
- **Entschieden:** Die Fallebene ist die Hauptaussage (E-2, 5.10.2026).
  Cloud-Stufe 1 ist einmal durchgespielt (15.11.2026).
- **Release-Inhalt:** elf Gold- und sechs Serving-Tabellen statt fünf und
  vier.
- **Begriffswahl:** Die Anmerkung sagte „Granularität statt Granularität".
  Die Ersetzung *Korn* → *Granularität* (#85) hatte sie selbst getroffen. Sie
  ist neu geschrieben, der Punkt 8 der Reihenfolge abgehakt.
- **Konzept, dieselbe Sorte:** „Ein zweites Granularität … Das Tatebene" in
  5.2 ist berichtigt. „Keine Alarmierung ausser dem roten Lauf" (5.3 und 9)
  gilt nur noch für GitHub Actions; auf `srv01` melden neun Regeln über
  Telegram.

**S-6 erledigt.** `ADMIN_GITHUB_TOKEN` steht in der `.env` auf `srv01`. Am
26.11.2026 nachgesehen, ohne den Wert zu lesen: gesetzt, mehr als 20 Zeichen.
`docker-compose.srv01.yml` reicht es nur an `worker` weiter. Die Konsole legt
seit dem 18.11.2026 PRs an (#254–#259). Nachgezogen in `offene-punkte.md`
(nach „Erledigt"), `storage-architektur.md` §16 und
`umstellung-verwaltet.md`.

**Wächter:** `test_es_gibt_offene_punkte` verlangte mindestens fünf offene
Punkte. Nach S-6 sind es vier, und der Test fiel, obwohl nichts falsch
gelesen war. Er prüft jetzt, was gemeint war: Jede Kennungszeile der offenen
Abschnitte wird als Zeile mit fünf Feldern gelesen.

Tests unverändert (3'540).

## 26.11.2026 · Die Speicherarchitektur steht auf dem heutigen Stand (Branch `dokumente-storage`)

Fünfter Teil der Dokumentdurchsicht vom 25.11.2026: `storage-architektur.md`,
nur Fakten.

- **Takt der Konsole:** jede Minute, wie `crontab` und der Text daneben es
  sagen, nicht fünf Minuten (Dienstetabelle und Konsolenabschnitt).
- **Alarme:** neun Regeln im Prüfbefehl statt acht. „Eine siebte Quelle"
  heisst „eine weitere"; die siebte, `dataset=gebiete`, ist da und bewacht.
- **Löschregel:** entschieden am 4.10.2026 (gepinnt plus acht), nicht offen.
- **Kibana-Tunnel:** eingesetzt und gemessen am 15.11.2026, nicht
  „beschrieben, noch nicht eingesetzt“. Die Grenze der 302-Messung bleibt
  benannt.
- **Routen:** Die Route für `urbancrime-start` stand einmal als angelegt
  (14.10.) und einmal als „fällig und noch nicht angelegt“. Jetzt steht die
  Liste aller Routen mit Datum da. Der Satz „Offen ist allein der Datenträger
  für Restic:“ führte ins Leere; der Datenträger ist entfallen.
- **Einstiegsseite:** „Der Nachweis fehlt hier noch ganz“ ist ersetzt.
  Route seit dem 14.10., Dienst `healthy` auf `srv01`.
- **Module und Tests:** Die Modultabelle nennt alle elf Module von `storage`.
  Neu darin: `parquet`, `release`, `quellen`, `verwaltet`, `analysesitzung`.
  `tests/storage` sammelt 317 Tests, nicht 103.
- **Kleinere:** Jede abgeleitete Tabelle trägt `built_at_utc` (nicht „alle
  neun“). Die lokale `analyse.duckdb` hat 26 Sichten statt 17. Stufe 5 von 19
  statt von 14. Die Dashboard-Spitze liegt seit dem 23.11. bei rund 475 MiB;
  die 429 MiB vom 1.11. bleiben als Messung stehen.
- **Konsolensicherung:** Das tägliche Archiv unter `backups/control/` lässt
  seit dem 25.11.2026 die Job-Daten aus.

Tests unverändert (3'540).

## 25.11.2026 · Die Architektur-Dokumente stehen auf dem heutigen Stand (Branch `dokumente-architektur`)

Vierter Teil der Dokumentdurchsicht vom 25.11.2026: `architektur.md`,
`architektur-ist-und-ziel.md` und der Einseiter, nur Fakten.

**`architektur.md`:** Gold mit acht Dimensionen und zwei Brücken statt fünf
Dimensionen. Die Serving-Tabelle nennt die Zeilen des Release vom 20.11.2026
(76'756 / 14'334 / 3'638 / 142) statt des Jahrgangs 2024, dazu `rate_tract`
und `source_movement`. „Im zweiten Bild" heisst Bild 3. Zwölf Pakete in der
Referenz statt zehn, drei Bilder statt zwei. Die Prosa-Zahlen im Kopf sind
als Stand vom 20.9. datiert; heute zählt `ast` 923 Docstrings im Code und
1'861 in den Tests. Vorher widersprachen sich 339 / 295 und 733 / 512 im
selben Dokument.

**`architektur-ist-und-ziel.md`, Teil A:** Gebiete im Schichtbild und in den
Ladestrategien. `platform_admin` läuft auf `srv01` als `admin` und `worker`
statt „nirgends ausgerollt". Ein Release braucht 17 Tabellen statt neun.
Zwei Zeitpläne statt einem. Drei Architekturbilder.

**Teil B:** Was gebaut ist, steht jetzt als gebaut, mit Datum:
- Der Zeitplan auf `srv01` feuert seit dem 12.10.2026. Die Läufe vom 16. und
  23.11. endeten mit Exit 0 und publizierten je ein Release. Am 25.11. in
  `logs/scheduled-pipeline.log` nachgelesen.
- Sieben Dienste statt drei.
- Einstiegsseite, Konsole und Grafana mit neun Alarmregeln (B.5).
- Die Sicherung über `orchestration.sicherungssatz` (B.6).
- Die Aufräumregel, entschieden am 4.10.

„Nichts davon ist gebaut" und „heute gibt es nichts zu schützen, weil nichts
läuft" sind gestrichen. Das Zielbild in B.1 trägt einen Vermerk zu den zwei
Abweichungen. Der Referenzstand am Schluss ist der Zwischenstand vom 20.11.
wie in A.1; gepinnt bleibt der 10.11. Offen bleibt die geübte Rückspielung
der Sicherung. Den kaputten Satz „Damals waren beide Abbilder sind" gibt es
nicht mehr. Die Dashboard-Spitze steht auf rund 475 MiB statt 429.

**Einseiter:** 2021–2026 statt 2024, Gebiete als sechste Quelle im Bild,
fünf Vergleichstabellen, 12 / 19 statt 10 / 14. Der Baustein-Kasten nennt,
was gebaut ist, statt „zu bauen ist eigentlich nur admin-web". „Was offen
ist" ist entschieden.

**Wächter:** `NOCH_WAHR` in `test_betriebsstand.py` ist leer; die letzte
„Einrichtung, kein Nachweis" ist mit Beleg gedreht. Der Test prüft jetzt in
einer Schleife statt mit `parametrize`. Sonst bliebe bei leerer Liste ein
übersprungener Test stehen, und die Testzahl hinge davon ab, wie viel gerade
unbelegt ist. Sie bleibt 3'540.

## 25.11.2026 · Das Konzept steht auf dem heutigen Stand (Branch `dokumente-konzept`)

Dritter Teil der Dokumentdurchsicht vom 25.11.2026: `ln2_konzept.md`, nur
Fakten. Neue Argumentation geht als Textvorschlag an Artan.

- **Titel:** Leistungsnachweis 2 statt 1.
- **Schichten:** sieben Silver-Tabellen statt vier (8.2 mit `police_area`,
  `community_area`, `source_change`); Gold mit acht Dimensionen und zwei
  Brücken statt vier oder fünf; 26 Sichten statt elf; fünf
  Vergleichstabellen samt `rate_tract`, dazu `source_movement`; `releases/`
  im Verzeichnisbaum.
- **Gebiete:** Districts, Community Areas, Precincts und Neighborhoods in 5.1
  und 6.1, der Ladebefehl in Kapitel 10.
- **Dashboard:** in 5.1, in der Konsumententabelle und in 11.1. Es liest das
  aktive Release, nicht die Sichten. Kibana läuft seit dem 6.11. nur noch in
  der Vorführung.
- **Nenner:** Einwohner aus `dim_tract_acs` je Vintage, nicht „über 2024
  konstant"; die Lücke „Vintage 2024 hart verdrahtet" in 5.3 ist ersetzt
  durch die echte: 2025 und 2026 ruhen auf 2024.
- **Zahlen:** 5,7 % statt 5,6 % (wie in 9 und `zaehlperspektiven.md`);
  Verortung 99,2 % im Ratenjahrgang (3.4) und 98,5 % / 99,9 % über
  2021–2026 (8.2) statt 99,3 % / 99,7 % ohne Bezug; 42'412 Taten im Auffang
  statt 10'476, 3,0 % statt 2,97 %; Feldkatalog 280 Spalten in 24 Tabellen.
- **Läufe:** 8.3 nennt die drei Chicago-Läufe als Stand vom 6.9.; Kapitel 10
  verweist für den Referenzstand auf die Wächter und `derived_from`, nicht
  mehr auf 8.3.
- **Notebooks:** 35 bis 37 in 11.2; acht im Datenlauf statt sechs.
- **Betrieb:** Der Zeitplan auf `srv01` feuert seit dem 12.10. jede Woche.
  Der Datenlauf in GitHub Actions war einmal grün, am 14.9., und ist seither
  rot, seit dem 11.11. nur noch am Schritt „Drift ausweisen". Beides stand
  als „Einrichtung, kein Nachweis".
- **Die Korrektur für `3072` ist zurückgenommen.** Seit #259 (18.11.2026,
  über die Konsole, Begründung „E2E Test, Erneute Impact Analyse") legte
  `config/mapping_overrides.csv` Detroits `3072` auf `26A`, gegen 8.5 („nach
  `23C Shoplifting`"). Es war ein Test; zurückgenommen per `git revert` wie
  schon #257, samt `config/admin_reviews/d6e211ef….json`. Die Datei ist
  wieder leer bis auf die Kopfzeile, 8.5 gilt unverändert. Wirksam in den
  Daten erst mit dem nächsten Silver-Bau: Das Release vom 20.11. und die
  lokale Silver tragen noch `26A` (6'643 Anklagen).

**Textvorschlag:** `docs/intern/textvorschlag-dashboard.md`, die acht Bretter
als Stoff für einen Abschnitt in 5.2, im Wegweiser und in 11.5.

**Wächter:** `test_das_konzept_nennt_jedes_notebook_in_11_2` hält 11.2 gegen
`notebooks/`. Dafür entfällt der Fall `ln2_konzept.md` in `NOCH_WAHR` von
`test_betriebsstand.py`; die Testzahl bleibt 3'540.

## 25.11.2026 · README und Wegweiser stehen auf dem heutigen Stand (Branch `dokumente-readme`)

Zweiter Teil der Dokumentdurchsicht vom 25.11.2026.

**README:**
- Studienzeitraum 2021–2026 statt „das Jahr 2024".
- Gebiete als sechste Quelle im Schichtbild und im Ingestion-Block.
- Gold mit acht Dimensionen und zwei Brücken, Silver mit sieben Tabellen samt
  Bau-Befehlen, Serving mit fünf Vergleichstabellen und der Quellbewegung.
- Paketbaum mit `gebiete_pipeline` und `platform_admin`.
- 19 Stufen, mit 2021–2026 44.
- Die Vintage-Ablehnung gibt es seit dem 4.10. nicht mehr.
- `mapping_overrides.csv` hat eine Zeile.
- Detroits Überzählung über 2021–2026: 4,6 % statt 3,8 %.
- 26 Sichten in der Analyse-Datenbank, Release-Inhalt elf Gold- und sechs
  Serving-Tabellen, die Aufbewahrungsregel „gepinnt plus acht".
- Zwölf Elasticsearch-Indizes.
- `srv01` im Präsens: Elasticsearch und Kibana sind entfernt, Zeitplan und
  Einstiegsseite laufen.
- Notebook 37 statt 36 im Datenlauf; 111 Referenzwächter.

**Wegweiser:** drei Architekturbilder; 280 Spalten in 24 Tabellen, ebenso in
`ln2_konzept.md`. `Data_Pipeline_fuer_Folie.png` gibt es nicht. Artans
Dashboard-Entwürfe und die beiden nicht mehr eingebundenen Architekturbilder
vom 22.9. stehen jetzt in der Liste.

**Code-Kommentare:** `run_all` (Vintages, Stufenzahl) und `build_analysis_db`
(Sichten).

**Neuer Wächter:** `test_andere_dokumente_nennen_die_zahlen_des_katalogkopfs`.
Wer „N Spalten in M Tabellen" schreibt, muss die Zahl des Katalogkopfs nennen.
Erzeugt war nur der Katalog, nicht seine Zitate. Die Testzahl bleibt 3'540: Für das README entfällt ein Fall in `test_betriebsstand.py`. Er verlangte dort „Einrichtung, kein Nachweis", obwohl der Zeitplan auf `srv01` seit Wochen Releases baut.

## 25.11.2026 · Die internen Dokumente stehen auf dem heutigen Stand (Branch `dokumente-intern`)

Erster Teil der Dokumentdurchsicht vom 25.11.2026: vier Prüfungen gegen den
Code, gut 140 Befunde. Hier die internen Dokumente, zuerst die Sachfehler, die
etwas auslösen:

- **S-10 und der alte Datenlauf.** `offene-punkte.md`, `ENGINEERING_KONSOLE.md`
  und `storage-architektur.md` sagten, nach `enable-managed` scheitere der
  Cron-Datenlauf an `storage.verwaltet`. Das stimmt nicht: Der Dienst
  `pipeline` hängt das Volume `konsole` nicht ein und sieht den Marker nicht
  (`docker-compose.srv01.yml`, `umstellung-verwaltet.md` Punkt 4). Der Tausch
  der Crontab-Zeilen ist der einzige Schutz. Wichtig für den Entscheid am
  27.11.
- **`abgabestand.md`** verlangte Gold-Vertrag 10. Gültig ist 12, und das Release
  vom 25.11. auf `srv01` trägt ihn.
- **Konsolenhandbuch:** Der Worker lädt auf `srv01` weder Elasticsearch noch
  Kibana (`SERVING_BETRIEB=server`). Der Gesamtimport lädt auch die Gebiete. Die
  Abnahme von E-5 für den Cron-Weg ist seit dem 14.11. erledigt.
- **`fr-stand.md`:** neun offene, nicht zehn (FR-43 ist erfüllt). FR-37 nennt kein
  festes Datum mehr, FR-58 verweist auf den Textvorschlag.
  **`pflichtbestandteile.md`:** elf Gold-Tabellen statt sieben, P1 kennt den
  Textvorschlag.
- **`offene-punkte.md`:** C-6 (Karte je Deliktfamilie) erledigt, durch »Geografie«
  im eigenen Dashboard.
- **`dritte-stadt.md`:** Die Gebiete sind Code, kein Eintrag in `quellen.toml`
  (Punkt 4a). `BEZEICHNUNG` steht bei den Stellen ohne Folgen für eine Zahl.
  `textvorschlag-fr-58.md` sagt dasselbe und nennt die Speicherspitze des
  Dashboards mit rund 475 MiB statt 429.
- **`datenhistorie.md`:** Der Referenzstand ist seit dem 12.11. entschieden.
  Der Abschnitt „offen seit 17.9." bleibt als Verlauf.
- **Konsolensicherung** ohne `jobs/<id>/data` (`konsole-vorschlagseditor.md`).
  **Job-Zeiger** statt fester `CRIME_ANALYSIS_ROOT` (`notebook-analysesitzungen.md`).
- **Fakten in Artans Dokumenten**, Text unverändert:
  - `leistungsnachweise.md`: sieben Silver-Tabellen, sechs Quellen, 19 Stufen,
    Dashboard gebaut, Alarmregeln vorhanden, Vintage nicht mehr verdrahtet;
  - `projektabsprache.md`: elf Gold-Tabellen.
- **`DETROIT_PIPELINE_ANLEITUNG.md`:** Paketpfad, Testzahlen und Testliste.
- **`vorfuehrung.md`:** Elasticsearch und Kibana wurden am 6.11. entfernt, nicht am 1.11.

## 25.11.2026 · Das Sternbild wird erzeugt (Branch `sternbild-erzeugt`)

`docs/bilder/stern.svg` war von Hand gezeichnet und zeigte **vier
Dimensionen und 344'617 Taten**, den Stand des Jahrgangs 2024 vom September.
Gold hat heute elf Tabellen: die Faktentabelle, acht Dimensionen und zwei
Brücken. Die Kopie in `sternschema-und-wuerfel.html` zeigte einen dritten
Stand (fünf Dimensionen, 1'851'950 Taten). Kein Wächter sah hin: Die Zahlen
standen mit schmalen Leerzeichen da, und `test_dokumentzahlen.py` liest weder
SVG noch diese Seite.

Jetzt zeichnet `tools/build_sternbild.py` das Bild aus `gold_pipeline.TABELLEN`
und den Gold-Manifesten, als Datei und in die HTML-Seite. Eine neue
Gold-Tabelle ohne Platz im Bild bricht den Lauf ab. `tests/test_sternbild.py`
hält jede Gold-Tabelle im Bild, beide Fassungen gleich, einen zweiten Lauf im
eigenen Prozess byteweise gleich, und die Kopfzahlen von `.md` und `.html`
(Faktentabelle 1'895'123, acht Dimensionen mit 39'173 Zeilen, zwei Brücken mit
3'814) gegen die Manifeste. Die HTML-Seite nennt in Abschnitt 2 dieselben
Zahlen wie das Markdown.

## 25.11.2026 · Die Sechsecke in »Geografie« haben eine Begründung (Branch `sechseck-begruendung`)

Bisher stand nur, *wie* das Raster gebaut ist. Jetzt steht im Modulkopf von
`serving.dashboard.geografie` auch, *warum*: Das Raster ist das Gegenbild zum
Modifiable Areal Unit Problem (Openshaw 1984). Sechsecke statt Quadrate, weil
jede Zelle sechs gleich weit entfernte Nachbarn hat (Birch, Oom und Beecham
2007). 500 m ist gesetzt, nicht hergeleitet. Und die Dichte zeigt, wo viele
Fälle sind, nicht, wo das Risiko hoch ist. Je zwei Sätze davon stehen im
README und im Hinweis unter der Karte. Keine Zahl der Abgabe ändert sich.

## 25.11.2026 · »Geografie« zeigt die Stadtteile (Branch `dashboard-stadtteile`)

Der Schalter **Raum** hat eine vierte Stellung: **Stadtteil**, aus
`dim_community_area` und `bridge_tract_community_area` (Gold-Vertrag 12).
Alle sechs Kennzahlen gelten dort wie je Bezirk. Detroits Schlüssel ist ein
Name; im Speicher trägt die Faktentabelle den Stadtteil als Aufzählung
(`stadtteil`, 131 Werte, ein Byte je Tat). Ein älteres Release lädt weiter,
der Raum meldet dann, dass es keine Stadtteile führt.

Lokal auf einem Probe-Release geprüft: über alle Stadtteile 2024 Chicago
94,3 und Detroit 124,6 Fälle je 1'000 und Jahr - die Stadtraten aus demselben
Bestand. Höchste Rate in Chicago Fuller Park (268,6), in Detroit der Central
Business District (434,5; Tatort ist nicht Wohnort).

Keine Zahl der Abgabe ändert sich.

---

## 25.11.2026 · Die Stadtteile laufen durch die Strecke (Branch `stadtteile-pipeline`)

Neben den Polizeibezirken kommt eine zweite Einteilung der Städte: die
**Stadtteile**. Chicago: die 77 **Community Areas** (Data Portal
`igwz-8jzy`). Detroit: die 54 **Master Plan Neighborhoods** - die 205
»Current City of Detroit Neighborhoods« sind im Mittel kaum grösser als ein
Tract und gewännen gegen ihn nichts. Detroits Schlüssel ist der Name;
`MapNo` ist eine Kartenblattnummer und kommt mehrfach vor.

- **Ingestion:** `gebiete_pipeline` lädt dieselbe Quelle mit der Ebene
  `stadtteil` dazu; Vertrag unverändert (das Schema ist dasselbe).
- **Silver:** `community_area` (Vertrag 1), gebaut vom selben Code wie
  `police_area`, der jetzt eine `Ebene` kennt. Chicago 598,1 km², Detroit
  356,7 km², keine Überlappung. `crime_offense` Vertrag 6 trägt
  `community_area` aus dem räumlichen Join.
- **Gold** Vertrag 12, jetzt elf Tabellen: `dim_community_area` (131 Zeilen)
  und `bridge_tract_community_area` (2'310), `fact_offense.community_area`.
  Die Einwohner der Stadtteile ergeben die der Stadt (2024: 2'713'800 und
  638'635). 99,9 % der Taten in der Stadt liegen in einem Stadtteil.

**Belle Isle** (Tract 26163985500, ein Inselpark ohne Einwohner) liegt in
keinem Detroiter Stadtteil. Der Wächter, der jeden Stadt-Tract ganz auf
Gebiete verteilt sehen will, verlangt das deshalb nur noch für Tracts mit
Einwohnern - für die Polizeibezirke ändert das nichts.

Das Dashboard bekommt die Stadtteile als Raum in einem eigenen Schritt, nach
#301. Keine Zahl der Abgabe ändert sich.
## 25.11.2026 · »Geografie« rechnet sechs Kennzahlen auf drei Räumen (Branch `geografie-kennzahlen`)

Der eine Umschalter wird zu zwei: **Raum** (`raum`: Tract, Polizeibezirk,
Sechseck) und **Kennzahl** (`kennzahl`). Ein Link mit dem früheren `ansicht`
gilt weiter. `starteBrett` in `gemeinsam.js` kennt dafür jetzt mehrere
Umschalter je Seite; die übrigen Bretter haben einen und merken nichts.

Neue Kennzahlen, je Tract und je Bezirk:

- **Geglättet:** Empirical Bayes, global je Stadt nach Marshall (1991).
  Kleine Tracts rücken zum Mittel der Stadt, statt schraffiert zu werden.
- **Zum Vorjahr:** Fälle gegenüber denselben Tagen ein Jahr früher, über die
  Tage mit Daten in beiden Jahren (`zeitraum.vergleich`), Grenzen −20, −5,
  +5, +20 %. Ein neutrales Band von ±10 % liess 2024 jeden Bezirk grau.
- **Deliktprofil:** Lokationsquotient der gewählten Kategorien - ihr Anteil
  hier durch ihren Anteil in der Stadt. Ohne Einwohner gerechnet; ohne
  gewählte Kategorie meldet das Brett, was fehlt.
- **Nacht:** Anteil der Fälle bei Dunkelheit, nach derselben Regel wie »Tag
  und Nacht«. Die Faktentabelle im Speicher trägt dafür `dunkel`.
- **Festnahmen** gibt es jetzt auch je Tract.

**Neuer Raum Sechseck:** ein Raster mit 500 m Kante (0,65 km² je Zelle),
axial nach Red Blob Games, gerechnet in Metern um den Mittelpunkt der Taten
jeder Stadt; die Faktentabelle trägt `hq` und `hr`. Ohne Einwohner ist die
Rate dort eine Dichte, Fälle je km² und Jahr; geglättet gibt es nicht. Auf
dem lokalen Bestand sind es 2024 rund 970 Zellen in Chicago.

Lokal im Browser geprüft, jede Kombination einmal, ohne Konsolenfehler.
Speicher auf `srv01` nicht gemessen: drei Spalten mehr im Speicher
(`dunkel`, `hq`, `hr`, zusammen rund 5 Byte je Tat, also etwa 10 MB).
## 25.11.2026 · Das Dashboard überlebt das Nachladen eines Release (Branch `dashboard-auslagerung-je-ladung`)

**Vorfall auf `srv01`, 25.11.2026, 10:55 UTC.** Nach dem Release
`2026-11-25T10-47-20Z` antwortete jede Anfrage an das Dashboard mit HTTP 500:
*„Could not read enough bytes from file
.tmp/duckdb_temp_storage_DEFAULT-0.tmp"*. Ein Neustart des Dienstes um 11:22
UTC behob es; das Dashboard zeigte danach das neue Release.

**Ursache.** Das Dashboard lädt ein neues Release in eine neue
DuckDB-Verbindung und schliesst danach die alte. Beide lagerten ohne eigenes
Verzeichnis nach `.tmp/` im Arbeitsverzeichnis aus, unter demselben
Dateinamen. Das Schliessen der alten nahm der neuen ihre ausgelagerten
Blöcke. Das Dashboard lagert bei 256 MB Grenze schon in Ruhe rund 9 MB aus;
mit dem grösseren Stand vom 25.11. (Polizeibezirke, Festnahme) lagen beim
Wechsel zwei Stände im Speicher.

**Behoben:** Jede Ladung bekommt ein eigenes Verzeichnis
(`DUCKDB_TEMP_DIRECTORY` oder das Temp-Verzeichnis des Systems), und das der
alten Ladung wird nach dem Schliessen entfernt. Ein Test lädt zweimal und
rechnet danach weiter.

Keine Zahl der Abgabe ändert sich.

---

## 25.11.2026 · »Geografie« zeigt Polizeibezirke und Festnahmen (Branch `polizeibezirke-dashboard`)

Vierter und letzter Schritt. Das Brett »Geografie« hat einen Umschalter mit
drei Ansichten (`ansicht`, Vorgabe `tract`):

- **Rate je Tract**, wie bisher.
- **Rate je Polizeibezirk:** dieselben Fälle wie je Tract (`inside_city`,
  Fallebene), gruppiert nach dem Bezirk ihrer Koordinate; der Nenner sind die
  Einwohner des Bezirks aus `bridge_tract_police_area` mal `dim_tract_acs`,
  je Vintage und mit Personenjahren wie die Tract-Rate. Über alle Bezirke
  ergibt das die Rate der Stadt.
- **Festnahmen je Polizeibezirk:** Anteil der Fälle mit Festnahme unter den
  Fällen mit bekanntem Stand, eigene grüne Farbreihe. Unter 30 Fällen mit
  bekanntem Stand schraffiert. Reicht der Zeitraum in das letzte Jahr vor dem
  Datenende einer Stadt, nennt das Brett das je Stadt (`jung`): Der Stand
  wird nachgetragen, in Detroit stark.

Chicagos District 31 erscheint in keiner Bezirksansicht (`within_city`
falsch). Ein Release vor Gold-Vertrag 11 lädt weiter; die Bezirksansichten
melden dann, dass das Release keine Polizeibezirke führt.

Nebenbei korrigiert: `geografie.pfade` las aus jedem Umriss nur den ersten
Ring. Für die Tracts fiel das nicht auf, für District 31 aus drei Teilen
hätte es zwei Drittel verschluckt. Jetzt wird jeder Ring ein Teilpfad, Löcher
stanzt `fill-rule: evenodd` aus.

Lokal im Browser geprüft, auf einem Probe-Release aus dem lokalen Gold: alle
drei Ansichten, der Hinweis auf junge Fälle für Januar bis Juni 2026, keine
Konsolenfehler. **Nicht gemessen** ist der Speicher auf `srv01`: Die
Faktentabelle im Dashboard trägt zwei Spalten mehr (`bezirk` als `UTINYINT`,
`festnahme`), geschätzt 4 MB bei 1,9 Mio. Taten.

Keine Zahl der Abgabe ändert sich.

---

## 25.11.2026 · Gold führt die Polizeibezirke und den Nenner je Bezirk (Branch `polizeibezirke-gold`)

Dritter Schritt zur Karte je Polizeibezirk und zur Aufklärungskarte. **Gold
Vertrag 11**, zwei Tabellen mehr (jetzt neun):

- **`dim_police_area`**, ein Bezirk je Zeile mit Fläche, Umriss als WKT und
  `within_city` nach derselben Mehrheitsregel wie `dim_tract`. Sie trifft
  genau einen Bezirk: Chicagos **District 31** liegt zu 0,2 % in der Stadt,
  es ist der Bezirk von Norridge und Harwood Heights. `city` ist hier nie
  `NULL`, weil sich die Nummern beider Städte überschneiden.
- **`bridge_tract_police_area`**, 1'504 Zeilen: welcher Flächenanteil eines
  Stadt-Tracts in welchem Bezirk liegt, je Tract auf 1 normiert. Daraus
  ergeben sich die Einwohner je Bezirk, und zusammen genau die der Stadt
  (2024: Chicago 2'713'800, Detroit 638'635). Gold summiert nicht selbst; das
  tut das Serving je Vintage. Der Bau hält an, wenn ein Stadt-Tract nicht
  ganz verteilt ist oder eine Stadt keinen zählenden Bezirk hat.
- **`fact_offense`** trägt `police_area`, `police_area_source` und
  `case_status` aus Silver, und `arrest` ist für Detroit gefüllt.

**Gemessen** am lokalen Bestand: 99,87 % (Chicago) und 99,66 % (Detroit) der
Taten in der Stadt liegen in einem zählenden Bezirk; das Manifest von
`fact_offense` hält es je Stadt fest (`reconciliation.police_area`). Die Rate
je Bezirk 2024 reicht in Chicago von 40,9 (District 16) bis 195,3 (District
11) Fälle je 1'000, in Detroit von 73,9 (Precinct 4) bis 206,6 (Precinct 3).

Elasticsearch lädt beide Tabellen (`INDIZES`, `dim_police_area` als
Nachschlagindex mit Fläche). `ln2_konzept.md` nennt in „Was geliefert wird“
jetzt neun Tabellen, mit den beiden neuen Zeilen; der Anker in
`pflichtbestandteile.md` zieht mit. Der Referenzwächter
`test_fuer_jede_spalte_jedes_index_ist_ein_typ_entschieden` liest das
aktuelle Release und wird erst mit dem ersten Release aus diesem Stand grün.

Keine Zahl der Abgabe ändert sich.

---

## 25.11.2026 · Jede Tat kennt ihren Polizeibezirk, und Detroit seine Festnahmen (Branch `polizeibezirke-silver`)

Zweiter Schritt zur Karte je Polizeibezirk und zur Aufklärungskarte.

**Neue Silver-Tabelle `police_area`** (`silver_pipeline.build_police_area`,
Vertrag 1): ein Bezirk je Zeile, 23 Districts für Chicago und 11 Precincts für
Detroit. Teilpolygone der Quelle sind vereinigt (Chicago 31 aus drei,
Detroit 7 aus zwei), `area_id` ist die Zahl ohne führende Null, die Fläche
ist auf dem Ellipsoid gerechnet: Chicago 608,9 km², Detroit 362,2 km². Die
grösste Überlappung zweier Bezirke liegt bei 0,014 % der kleineren Fläche;
ab 0,5 % bricht der Bau ab. Silver behält **District 31**, obwohl nur 0,2 %
seiner Fläche in Chicago liegen: Es ist der Bezirk der umschlossenen
Gemeinden Norridge und Harwood Heights. Dass er nicht zur Stadt zählt,
entscheidet Gold nach derselben Mehrheitsregel wie bei den Tracts.

**`crime_offense` Vertrag 5**, drei Spalten mehr, eine anders gefüllt:

- `police_area`: der Bezirk, in dem die Koordinate liegt, aus dem eigenen
  räumlichen Join wie `tract_geoid`.
- `police_area_source`: der Bezirk, den die Polizei nennt, in derselben Form.
- `case_status`: Detroits Stand des Falls, Chicago `NULL`.
- `arrest` für Detroit: bisher `NULL`, jetzt `case_status = 'CLEARED BY
  ARREST'`, und `NULL` ohne Stand.

**Gemessen** am lokalen Bestand (1'917'351 Zeilen): Von den Taten mit beiden
Angaben liegen 98,6 % (Chicago) und 97,3 % (Detroit) in dem Bezirk, den die
Polizei nennt. Das Manifest hält den Abgleich je Stadt fest
(`checks.police_area`). Die Festnahmequote je Fall: Chicago 12,7 % (2021)
bis 16,1 % (2025), Detroit 12,3 % (2021) bis 9,4 % (2024), dann 5,7 % (2025)
und 4,6 % (2026). Der Einbruch in Detroit ist zum grössten Teil keiner: Der
Stand eines Falls wird nachgeführt, und junge Fälle sind noch nicht geklärt.
Die Karte muss das sagen.

Gold übernimmt `arrest` unverändert; für Detroit ist es dort nach dem
nächsten Gold-Bau ebenfalls gefüllt. Keine Zahl der Abgabe ändert sich.

---

## 25.11.2026 · Die Polizeibezirke beider Städte kommen als sechste Quelle (Branch `polizeibezirke-ingestion`)

Erster Schritt zu einer Karte je Polizeibezirk und einer Karte der
Aufklärung. Die Grenzen kommen von den Portalen der Städte:

- **Chicago:** »Boundaries - Police Districts (current)«, Datensatz
  `24zt-jpfn`, 25 Polygone für 23 Districts (District 31 in drei Teilen).
- **Detroit:** Layer `DPD_Precincts_Reid2` (»2015 New Precincts Overlay«),
  12 Polygone für 11 Precincts (07 in zwei Teilen).

Neues Paket `gebiete_pipeline` mit `download_gebiete`: Raw hält das GeoJSON
unverändert, Bronze die Polygone als WKB mit `gebiet_id`, `gebiet_name` und
`_extra`. Vollständig heisst: so viele Polygone, wie das Portal in einer
zweiten Abfrage zählt. Anders als TIGER schreibt **jeder Lauf einen neuen
Stand**, denn die Portale führen den aktuellen Stand und sagen nicht, wann er
sich ändert; ob sich eine Grenze bewegt hat, zeigt der SHA-256 der Raw-Datei.
Die Quelle steht in der wöchentlichen Altersregel neben Taten und Wetter.

**Gemessen vor dem Bau**, an den vollen Läufen 2024: Die Koordinaten liegen
in Chicago bei 97,4 % der Taten im Polygon des Districts, den die Polizei
nennt (252'841 von 259'686), in Detroit bei 96,6 % (85'817 von 88'816).

Mitgezogen: die Stufe in `run_all` (jetzt siebzehn), die Platzregel, die
Alarmregel, die Vertragsversion `bronze/dataset=gebiete` 1, die Konsole, der
Volllauf, die Verantwortung in der Absprache 7.3 und die Zählungen in den
Dokumenten — sechs Quellen, fünf Ingestion-Pakete, zwölf Pakete, 34 Kanten.
Die beiden Architekturbilder und die Referenz sind neu erzeugt. Silver, Gold
und das Dashboard folgen in eigenen Schritten.

Keine Zahl der Abgabe ändert sich.

---

## 25.11.2026 · Die Karten beschriften die eingeschlossenen Gemeinden nicht mehr (Branch `karte-enklaven-zurueck`)

Am selben Tag eingeführt (#295) und zurückgenommen: Die Namen von Norridge,
Harwood Heights, Hamtramck und Highland Park standen nach dem Einsetzen auf
`srv01` doppelt in der Karte, einmal vom Dashboard und einmal von den
OpenStreetMap-Kacheln darunter. Die Kacheln nennen die Gemeinden schon; die
eigene Beschriftung brachte nichts dazu. Code, Tests und Testzahl sind auf dem
Stand vor #295. Warum die Löcher da sind, steht damit nur hier: Chicago
umschliesst Norridge und Harwood Heights, Detroit Hamtramck und
Highland Park; ihre Tracts liegen zu 0 bis 1,3 % in der Studienstadt.

Keine Zahl der Abgabe ändert sich.

---

## 25.11.2026 · Die Konsolensicherung lässt die Job-Daten aus (Branch `konsolensicherung-ohne-jobdaten`)

`object_store.backup` packt `jobs/<Job-ID>/data/` nicht mehr ins tägliche
Archiv unter `backups/control/`. Der Ordner ist die Arbeitskopie eines
Kandidaten — Bronze-Abzug, Silver, Gold und das Kandidaten-Release, beim
Kandidaten vom 18.11. 1,1 GiB — und machte jedes Archiv 830 MiB statt
2,2 MiB gross. Alles darin lässt sich aus Bronze im Eimer nachbauen, und das
Volume `konsole` geht ohnehin jede Nacht als Ganzes in die Serversicherung
(S-7). Die Nachweise daneben (`run.log`, Auswirkungsbericht, `result.json`)
und der Job-Zeiger bleiben im Archiv; `backup.json` nennt die ausgelassenen
Jobs (`job_data_left_out`).

Was das nach einem Restore aus dem Archiv kostet: Ein Kandidat im Review oder
vor der Publikation wird neu eingereiht, und Notebook 34 und 37 finden die
Daten des aktiven Release erst nach einem neuen Kandidaten.

Damit fällt Befund 5 in [`umstellung-verwaltet.md`](umstellung-verwaltet.md)
als Hindernis für S-10 weg. Wirksam wird es mit dem nächsten eingesetzten
Abbild; die sieben schweren Archive (4,98 GiB) fallen danach binnen einer
Woche von selbst weg.

Keine Zahl der Abgabe ändert sich.

---

## 25.11.2026 · Die Konsolensicherung ist auf srv01 nachgemessen (Branch `s10-sicherung-gemessen`)

Die beiden Lücken in Befund 5 von [`umstellung-verwaltet.md`](umstellung-verwaltet.md)
sind auf `srv01` gemessen, nur lesend: `du` im Dienst `admin`, das Kontingent
mit `s3.bucket.list` in `weed shell`. Geändert ist nur das Dokument.

- **Die 830 MiB kommen aus einem Ordner.** `jobs/9d265b70…/data` im Volume
  `konsole` belegt 1,1 GiB (Bronze 455, Releases 343, Silver 209, Gold 84 MiB).
  Er gehört zum aktiven Release `approved-9d265b70…`. Am 24.11. war das aus
  Code und Zeitpunkt erschlossen; jetzt ist es gemessen.
- **Das Kontingent des Eimers ist 24 GiB**, belegt sind 9,7 GiB logisch
  (40,4 %). Mit Umstellung und ohne Entscheid zur Sicherung wären es rund
  16 GiB. Das läuft nicht über, lässt aber wenig Luft.

Keine Zahl der Abgabe ändert sich.

---

## 24.11.2026 · Die Sperre des verwalteten Betriebs erreicht den Cron-Lauf nicht (Branch `s10-fragen-geklaert`)

Die beiden offenen Fragen aus [`umstellung-verwaltet.md`](umstellung-verwaltet.md)
sind beantwortet. Beim Nachsehen kamen zwei Befunde dazu, und beide brauchen
vor S-10 einen Entscheid. Geändert ist nur das Dokument; Code und Server
sind unverändert.

- **Die Sperre greift im Dienst `pipeline` nicht.** `enable-managed`
  schreibt `admin/managed.json` in das Volume `konsole`, und `pipeline` hängt
  es nicht ein. Dort meldet `storage.verwaltet` „nicht verwaltet“, und
  `srv01-datenlauf.sh` liefe nach der Umstellung weiter.
  `ENGINEERING_KONSOLE.md` und `storage-architektur.md` sagen, er scheitere.
  Das stimmt erst, wenn `pipeline` das Volume mitliest. Bis dahin schützt nur
  der Tausch der Crontab-Zeilen.
- **Die Konsolensicherung wuchs am 19.11. von 2,2 auf 830 MiB je Archiv**,
  sieben davon liegen unter `backups/control/`, zusammen 4,98 GiB. Das
  Archiv packt `admin/jobs/` ganz ein, mit dem Job-Ordner des ersten
  Kandidaten vom 18.11. Mit Wochenläufen und zwei behaltenen Job-Ordnern
  wären es rund 12 GB. Am 10.11. stand der Eimer bei 11,2 GB unter diesem
  Präfix auf nur-lesen.
- **Rückweg:** Ein Cron-Lauf setzt nach einem Release der Konsole sauber
  auf. Beide legen Releases und `AKTUELL.json` gleich ab.
- **Dauer:** Der Kandidat vom 18.11. brauchte auf `srv01` gut fünfeinhalb
  Minuten vom Einreihen bis Gold. Ein ganzer Batch dauert etwa 15 bis 25
  Minuten ohne Quellausfall.

Keine Zahl der Abgabe ändert sich.

---

## 24.11.2026 · Die Umstellung auf den verwalteten Betrieb ist vorbereitet (Branch `s10-ablauf`)

Neu ist [`umstellung-verwaltet.md`](umstellung-verwaltet.md): der Ablauf für
S-10 mit Vorprüfung, Umstellen, Sperrprobe, Probelauf, Abnahme und Rückweg.
**Entschieden ist nichts.** Die Besprechung am 27.11.2026 entscheidet, ob
`srv01` vor dem Abgabestand umgestellt wird. Auf `srv01` ist nichts geändert.

**Was beim Vorbereiten auffiel.**

- **Der 30.11. ist der fünfte Montag.** `mode_for_day` lässt ihn aus. Damit
  läuft vor dem Abgabestand kein geplanter Lauf mehr, an dem sich ein
  Konsolenlauf prüfen liesse: Der vom 7.12. ist schon der Abgabestand. Wer
  umstellt, stösst den Probelauf am Wochenende davor von Hand an.
- **Ein echter Konsolen-Batch lief auf `srv01` noch nie.** S-8 hatte einen
  leeren Probetakt, E-5 nennt die Abnahme mit einem echten Job als offen.
- **S-6 hält die Umstellung nicht auf.** Ein Wochenlauf veröffentlicht ohne
  Git (`release_flow.requires_git` gilt nur für Mapping und Einstellungen).
- **Zwei Stellen rufen nach der Umstellung den gesperrten Lauf auf:** der
  Lauf von Hand in `abgabestand.md` und der Hinweis am Ende von
  `docker/srv01-abbild-einsetzen.sh`. Sie gehören in den PR, der die
  Crontab-Zeilen tauscht, nicht in diesen.

Keine Zahl ändert sich, kein Code.

---

## 24.11.2026 · Jedes Brett rechnet einen freien Zeitraum, auch einen einzelnen Tag (Branch `dashboard-freie-zeitraeume`)

Stufe 3 von drei für den freien Zeitraum, nach den Entscheiden vom 23.11.2026.
Alle sieben Bretter, die eine Auswahl nehmen, stehen jetzt in
`FREIE_BRETTER`. Sie rechnen auf den Tag genau und über Jahresgrenzen; die
Regeln stehen einmal in `serving.dashboard.zeitraum`.

**Was sich an Zahlen ändert, und nur dort:**

- **Die Rate gilt je Jahr**, also Fälle je 1'000 Einwohner und Jahr. Der
  Nenner sind Personenjahre: Jeder Tag, für den die Stadt Daten hat, zählt
  mit den Einwohnern seines ACS-Vintage, geteilt durch die Tage seines Jahres.
  **Über ein ganzes Jahr ist das genau die Einwohnerzahl.** Die Raten der
  Dokumente bleiben also gleich: 94,5 und 124,7 für 2024, auf der Tatebene
  94,5 und 134,1. Anders sind sie über Teiljahre. März bis Mai 2024 ergab
  bisher 23,3 und 30,3, ein Viertel der Jahresrate; jetzt sind es 92,6 und
  120,5. Ebenso 2026 bis zum Datenende. Für die Tracts in »Geografie« und
  die Armutsbänder in »Soziales Umfeld« gilt dieselbe Regel.
- **Zum Vorjahr zählen Tage, nicht Monate**, und zwar die, die in beiden
  Jahren für jede gewählte Stadt vorliegen. Bisher fiel ein angebrochener
  Monat ganz heraus. Das ändert nur Zeiträume am Datenende, im Bestand 2026:
  Jan bis Dez 2026 im »Überblick« −1,7 statt −1,4 %, weil der November bis
  zum 11. jetzt mitzählt. Über mehr als ein Jahr Spanne gibt es keinen
  Vergleich, mit Begründung auf der Seite.
- **Doppelte Delikt-IDs** zählen über den ganzen Zeitraum, nicht je Monat.
  Eine ID im Januar und im Februar fiel bisher nicht auf. Im Bestand gibt es
  keine.

**Belegt:** Dieselbe Matrix aus 569 Anfragen wie am 23.11.2026, gegen die
Grundlinie von vor Stufe 1. Abweichungen gibt es genau dort, wo oben steht:

- die Raten im »Überblick« und je Tract in Teiljahren, also März bis Mai
  2024, Dezember 2025 und 2026;
- das Vorjahr im »Überblick« und in »Deliktstruktur«, nur für 2026;
- in »Geografie« die Klassengrenzen der Karte, die aus den Raten folgen, und
  in vier Fällen die Rangliste, weil die Rundung Gleichstände anders legt.

Jedes ganze Jahr von 2021 bis 2025 ist in allen Werten gleich, ebenso
»Zeitverlauf«, »Datenqualität«, »Wetter« und »Soziales Umfeld« für 2024.
Die Zählungen kommen jetzt aus den Taten statt aus `comparison_month`. Je
Stadt, Monat und Kategorie sind es dieselben 3'511 Zahlen, nachgezählt am
Release vom 20.11.2026.

**Achse nach Spanne:** bis 92 Tage je Tag, bis zwei Jahre je Woche (ab
Montag), sonst je Monat. Ganze Monate eines Jahres bleiben Monate, ein Link
auf März bis Mai zeigt weiter drei Punkte. Eine vom Zeitraum angeschnittene
Woche oder ein angeschnittener Monat ist im Diagramm hohl wie ein Teilmonat.
In der Abdeckung zählt sie dagegen als vollständig, denn es fehlen keine
Daten. Ein einzelner Tag nennt seinen Wochentag, im Vergleich »Do 4.7.2024
im Vergleich zu Di 4.7.2023«. Über weniger als ein Jahr steht an der Rate,
aus wie vielen Tagen hochgerechnet ist.

**Speicher und Zeit**, lokal mit den Grenzen von `srv01`: Spitze 420 MiB
über die Matrix (Stufe 2: 443 MiB). Die Monatssichten und die Spalte
`monat` sind aus `fakt` entfernt; die Tafel »Tag und Nacht« hält ihre
Fälle je Tag statt je Monat. Über freie Zeiträume braucht eine Anfrage im
Median höchstens 67 ms, auch über alle sechs Jahre.

**Auf `srv01` gemessen** (24.11.2026, Abbild aus `050d64a`, Release
`2026-11-23T03-36-24Z`): je nach frischem Start dieselbe Matrix über HTTP
im Container, dazu 56 Anfragen mit freien Zeiträumen (sieben Bretter, vier
Zeiträume vom einzelnen Tag bis zu allen sechs Jahren, Anzahl und Rate).
Die Spitze der cgroup stieg von 455 MiB mit Stufe 1 auf 475 MiB, bei
640 MiB Grenze. Am 23.11. lag Stufe 1 nach einem frischen Start bei 471 MiB;
rund 15 MiB sind also Schwankung. Danach belegte der Container 433 bis
460 MiB. Die Matrix brauchte je Anfrage im Median 26 statt 43 ms, höchstens
269 statt 223 ms. Die freien Zeiträume, die Stufe 1 alle ablehnte, kamen alle
mit 200 zurück, im Median nach 29 bis 32 ms, höchstens nach 190 ms. Die
Stichprobe 2024 ergab 94,4 und 124,7 über je 366 Tage. Die 94,4 statt 94,5
gehören zum neueren Release dort, nicht zu dieser Änderung.

**Wächter:**

- `tests/serving/test_dashboard_zeitraum.py`: die Körnung an ihren Grenzen
  (92/93 und 731/732 Tage); die Perioden am Rand; der hohle Rand, der keine
  Lücke ist; der Vergleich je Stadt; die Personenjahre über ein Schaltjahr
  und den Jahreswechsel; die Rate eines Tages; die Vorjahreslinie auf
  derselben Achse; eine doppelte ID über zwei Monate. Dazu jedes Brett mit
  vier freien Zeiträumen.
- `tests/serving/test_sozial.py`: die Armutsbänder je Jahr.
- `tests/serving/test_dashboard_taten.py` hält weiter fest, dass `fakt`
  alles trägt, was die alte Verdichtung trug. Die Sichten stehen jetzt dort
  statt im Dashboard.

**Mutationsprobe** in einer Kopie des Repositorys: 11 von 11 Mutationen
fielen auf. Die Armutsbänder überlebten zuerst, weil der Test im falschen
Bestand stand: Er hatte keine Armutsquoten und prüfte kein Band. Er steht
jetzt bei den Sozial-Tests und verlangt mindestens zwei geprüfte Bänder.

**Dokumente:** `README.md` (Abschnitt „Das eigene Dashboard“) nennt den freien
Zeitraum und den Vergleich über Tage. `architektur-ist-und-ziel.md` sagt, dass
die Zählungen aus Gold kommen statt aus `comparison_month`.

---

## 24.11.2026 · Die Leiste nimmt einen Zeitraum auf den Tag genau (Branch `dashboard-datumsbereich`)

Stufe 2 von drei für den freien Zeitraum (Entscheide vom 23.11.2026, siehe
den Eintrag darunter). **An den Zahlen ändert sich nichts.**

**Die Auswahl ist ein Tagesbereich.** `Auswahl` trägt `tag_von` und
`tag_bis`, beide Enden eingeschlossen. Jahr und Monate sind daraus
abgeleitet und gelten nur, solange der Zeitraum aus ganzen Monaten eines
Jahres besteht (`ganze_monate`). Die Adresse kennt zwei Schreibweisen für
dieselben Parameter:

- `jahr=2024&von=3&bis=5` wie bisher: ganze Monate eines Jahres. **Jeder
  alte Link bleibt gültig.**
- `von=2024-06-01&bis=2024-08-31`: Tage, ohne `jahr`. Nur genau in der Form
  `JJJJ-MM-TT`, damit dieselbe Auswahl nicht mehrere Adressen hat.

**Die Bretter rechnen weiter in Monaten.** Ein Brett nimmt einen freien
Zeitraum erst an, wenn es in `serving.dashboard.FREIE_BRETTER` steht. Diese
Liste ist leer; Stufe 3 trägt die Bretter einzeln ein. Bis dahin lehnt jedes
Brett einen Zeitraum ab, der nicht aus ganzen Monaten eines Jahres besteht,
mit einer sichtbaren Meldung. Auf Monate runden wäre die Alternative, und
dann zeigte ein Brett für den 1.6. bis 15.8. still Zahlen bis zum 31.8.

**In der Leiste** schaltet ein Knopf »Tage« zwischen Monaten und zwei
Datumsfeldern um. Dazu kommen Vorgaben, gerechnet vom letzten Tag mit Daten:
letzter Tag, letzte 7 und 30 Tage, letzte 12 Monate, laufendes Jahr, der
letzte ganze Sommer, der ganze Bestand. Der Knopf erscheint auf Brettern
aus `FREIE_BRETTER` und auf jedem Brett, dessen Adresse schon Tage trägt.
Bis Stufe 3 ist er im Alltag also nicht zu sehen. `/api/optionen` liefert
dafür `frei`, das Tagesfenster und die Vorgaben.

**Belegt, dass sich keine Zahl ändert.** Dieselbe Matrix wie am 23.11.2026,
569 Anfragen am lokalen Release, gegen die Grundlinie von vor Stufe 1. Alle
515 verschiedenen Antworten sind gleich, bis auf die neuen Felder: in der
Auswahl `tag_von`, `tag_bis`, `ganze_monate` und `tage`, in den Optionen
`frei`, `tage` und `vorgaben`.

**Wächter.** `tests/serving/test_dashboard_zeitraum.py`, 37 Tests:

- Ein alter Link und derselbe Zeitraum als Daten liefern auf fünf Brettern
  **byteweise dieselbe Antwort**.
- Ungültige Daten werden abgelehnt: `20240101`, `2024-W01-1`, `2024-1-1`,
  der 30. Februar, gemischte Schreibweisen, verkehrte Reihenfolge, ein Jahr
  ohne Daten.
- Jedes der sieben Bretter lehnt einen freien Zeitraum ab, solange es nicht
  in `FREIE_BRETTER` steht.
- Die Vorgaben werden an einem Bestand mit bekanntem Fenster nachgerechnet.

**Mutationsprobe** in einer Kopie des Repositorys: 7 von 8 Mutationen
fielen auf. Die achte prüft nur einen Strich in `von` statt in beiden
Feldern. Sie ist gleichwertig, weil ein Datum allein in `bis` im
Monatszweig an `int()` scheitert. Eine frühere Fassung prüfte die Form
doppelt; das zeigte die Probe, und die Stelle ist jetzt einfacher.

---

## 23.11.2026 · Das Dashboard hält die Taten im Speicher, nicht mehr nur Monatssummen (Branch `dashboard-faktentabelle`)

Stufe 1 von 3 für einen freien Zeitraum im Dashboard: auf den Tag genau und
über alle Jahre, auch ein einzelner Tag. Entschieden am 23.11.2026
(Christian): Die Rate über einen freien Zeitraum gilt je 1'000 Einwohner und
Jahr. Der Nenner geht je Tag mit dem Vintage dieses Tages ein, nur über Tage
mit Daten der Stadt. Der Vergleich nimmt bis zu einem Jahr Spanne denselben
Zeitraum ein Jahr früher, darüber fällt er weg. Die Achse zeigt bis 92 Tage
je Tag, bis zwei Jahre je Woche, sonst je Monat. Die Stufen 2 (Auswahl und
Oberfläche) und 3 (Bretter) kommen vor der Abgabe.

**Warum nicht einfach je Tag verdichten.** Bisher legte das Dashboard beim
Laden sieben Tabellen je Stadt und Monat an. Gemessen am lokalen Release
`2026-11-20T10-08-03Z` (1'895'123 Taten), je Variante in einem eigenen
Prozess:

| Variante | Zeilen | DuckDB | Spitze des Prozesses |
| --- | ---: | ---: | ---: |
| sieben Tabellen je Monat (bisher) | 0,9 Mio. | 89 MiB | 394 MiB |
| dieselben je Tag | 2,9 Mio. | 252 MiB | 612 MiB |
| eine schlanke Faktentabelle | 1,9 Mio. | 97 MiB | 244 MiB |

Je Tag verdichtet Tract × Tag × Kategorie kaum noch: 1,6 Mio. Zeilen aus
1,9 Mio. Taten. Bei 640 MiB Grenze auf `srv01` trägt das nicht.

**Was gebaut ist.** `serving.dashboard.taten` legt `fakt` an: je Tat Stadt,
Tag, Monat, Tract, Kategorie, Vintage, Fall, Stunde, Platzhalter,
Verortung, Zuordnung, Ortszeit und Quellcode, aber kein Text. Stadt,
Kategorie, Verortung und Zuordnung sind Aufzählungstypen. Tract und
Quellcode sind Nummern in je einem Verzeichnis (`tract_nr`, `quelle`). Die
sieben Monatstabellen heissen weiter so, sind jetzt aber Sichten über
`fakt`, mit denselben Spalten und Typen. Die Bretter sind unverändert.
`monate` kommt weiter aus `serving/comparison_month`. `doppelte` bleibt eine
Tabelle, weil `fakt` die Delikt-ID nicht führt. `fenster` ist eine Tabelle,
weil es an keiner Auswahl hängt.

**Belegt, dass sich keine Zahl ändert.** Am lokalen Release habe ich eine
Matrix aus 569 Anfragen vorher und nachher gestellt: sechs Bretter mal drei
Städte, neun Zeiträume und drei Kategoriefilter, dazu Mass und Ebene,
Sozialdaten und Quellbewegung. Alle Antworten sind **zeichengleich**, keine
Anfrage scheiterte. Die Grundlinie lief zweimal in eigenen Prozessen und war
ebenfalls gleich.

**Speicher und Zeit, mit den Grenzen von `srv01`** (`DUCKDB_MEMORY_LIMIT=256MB`,
zwei Threads), lokal über die 569 Anfragen:

- **Spitze:** 413 MiB vorher, 423 MiB nachher.
- **Je Anfrage:** vorher rund 4 ms, nachher im Median 1 bis 63 ms je Brett,
  höchstens 71 ms. Die Sichten verdichten bei jeder Anfrage neu.
- **Zwei Massnahmen** haben die Zeit gedrittelt: `monat` steht als Spalte in
  `fakt` statt als Ausdruck, und die Sichten wandeln Aufzählungstypen nicht
  mehr in Text zurück. Nur so zieht DuckDB die Filter der Bretter vor die
  Verdichtung.
- **Ohne die Grenzen** (14 Threads) lag die Spitze bei 728 MiB. Jeder Thread
  hält eigene Hashtabellen. Auf `srv01` gelten die Grenzen, siehe
  `docker-compose.srv01.yml`, FR-61.

**Auf `srv01` gemessen** (23.11.2026, Abbild aus `4230e86`): dieselbe
Matrix über HTTP im Container, je nach frischem Start. Die Spitze der
cgroup stieg von 421 auf 471 MiB, bei 640 MiB Grenze. Nach der Matrix
belegte der Container 459 statt 308 MiB, davon 371 statt 289 MiB anonym:
DuckDB behält Puffer bis zur Grenze von 256 MB. Je Anfrage im Median
54 statt 12 ms, höchstens 243 statt 206 ms. Alle 515 verschiedenen
Antworten auf dem Release von `srv01` sind vorher und nachher gleich
(SHA-256).

**Wächter.** `tests/serving/test_dashboard_taten.py`: Jede der acht Sichten
ist zeilengleich mit der alten Verdichtung, die dort wörtlich steht, und hat
deren Spalten und Typen. Der Testbestand enthält genau die Fälle, an denen
ein Verzeichnis kippen kann:

- eine Tat ohne Tract, eine mit einem Tract, den `dim_tract` nicht führt;
- eine Tat ohne NIBRS-Code, eine mit unbekanntem Code;
- ein Quellcode mit zwei Bezeichnungen, ein `NULL` in jedem Schlüssel;
- die Platzhalter-Tatzeiten und 12:00:30;
- eine mehrdeutige Ortszeit ohne Wert.

Eine Mutationsprobe in einer Kopie des ganzen Repositorys hat vier Fehler
eingebaut, und jeder wurde gefangen:

- ein `=` statt `IS NOT DISTINCT FROM`;
- ein `JOIN` statt `LEFT JOIN` auf `dim_tract`;
- ein fehlendes `coalesce`;
- `max` statt `min`.

Ein erster Versuch mit `PYTHONPATH` auf die Kopie prüfte nichts:
`pyproject.toml` setzt `pythonpath` und stellt damit den echten Quellcode
nach vorn.

**Zahlen.** 3'366 → **3'386 Tests**, Standardlauf 3'255 → **3'275**. Im
Linux-CI-Lauf hochgerechnet 3'170 → 3'190; die neuen Tests brauchen weder
Daten noch Netz. Die Code-Referenz ist neu erzeugt.

## 23.11.2026 · Ein Textvorschlag beantwortet die LN1-Rückmeldung Punkt für Punkt (Branch `fr-58-textvorschlag`)

P1 ist der einzige Pflichtbestandteil ohne Fundstelle, weil kein Dokument
sagt, was aus der Rückmeldung zu LN1 wurde (FR-58, Artan). Neu liegt
`docs/intern/textvorschlag-fr-58.md`: für jeden der sieben Kritikpunkte eine
Antwort mit Beleg und Grenze, dazu ein Absatz für den Abgabetext. Fünf
Punkte sind behoben, einer ist eine bewusste Kursänderung (Kibana), einer
bleibt offen (Deliktschwere).

- Der Vorschlag ist **keine Fundstelle**. P1 bleibt auf „fehlt“, bis die
  Stelle im Abgabetext steht. FR-56 und FR-58 bleiben, wie sie sind.
- Die Kritikpunkte sind sinngemäss wiedergegeben. Der Wortlaut ist vor der
  Abgabe gegen die Rückmeldung selbst zu halten.
- Je eine Zeile in `docs/README.md` und `ln2_konzept.md` 11.5.

Am Code und an den Zahlen ändert sich nichts.

## 23.11.2026 · Jeder Pflichtbestandteil hat eine Fundstelle, oder es steht, dass sie fehlt (Branch `fr-56-pflichtbestandteile`)

FR-56 verlangt zu jedem der sechs Pflichtbestandteile von LN2 eine benannte
Fundstelle. Bis hierher stand nirgends, wo sie liegen, und `fr-stand.md`
führte FR-56 als „nicht geprüft“.

- **Neues Register** [`pflichtbestandteile.md`](pflichtbestandteile.md): je
  Bestandteil der Wortlaut der Folie, ein Stand (belegt, teilweise, fehlt),
  die Fundstelle als Link mit Anker und ein Satz, was dort steht.
- **Ergebnis:** Vier belegt (P3 bis P6), einer teilweise, einer fehlt.
  - **P2 teilweise:** Die sechs Phasen stehen in `ln2_konzept.md` 5.1 und
    5.3, aber Kapitel 5 nennt sich selbst „der Entwurf“. Das ist FR-57.
  - **P1 fehlt:** Kein Dokument sagt, was aus der Rückmeldung zu LN1
    wurde. Das ist FR-58, offen bei Artan.
- **Neuer Wächter** `tests/test_pflichtbestandteile.py`. Er prüft:
  - Alle sechs Bestandteile stehen genau einmal da.
  - Jede Datei und jeder Anker existiert; der Anker wird so gebildet, wie
    GitHub ihn bildet.
  - Ein „belegt“ zeigt auf keine Überschrift mit „Entwurf“ oder „Vorschlag“.
  - FR-56 steht in `fr-stand.md` genau dann auf erfüllt, wenn nichts mehr
    fehlt.
  - Der Wortlaut entspricht dem PRD; diese Prüfung entfällt ohne PRD, also
    in CI.
- **FR-56 bleibt ◐**, jetzt mit Beleg statt „nicht geprüft“: 5 von 6.
- Eine Zeile im Wegweiser `docs/README.md` und eine in `ln2_konzept.md`
  11.5, das der Wegweiser-Wächter gegen den Wegweiser hält.

**Zahlen.** 3'359 → **3'366 Tests**, Standardlauf 3'248 → **3'255**. Im
Linux-CI-Lauf hochgerechnet 3'164 → 3'170, weil die PRD-Prüfung dort
übersprungen wird (85 statt 84 übersprungen).

## 23.11.2026 · S-1 ist geschlossen, die alten Fassungen waren schon weg (Branch `offene-punkte-s1`)

`offene-punkte.md` führte S-1 noch als offen: 3,91 GiB alte Fassungen im
Eimer `urban-crime`. Entfernt hatte sie aber schon das Aufräumen vom
10.11.2026. Der Trockenlauf vom 23.11.2026 auf `srv01` zeigt, was heute
noch daliegt:

| Was | Anzahl | Grösse |
| --- | ---: | ---: |
| alte Fassungen (gold, silver, releases) | 28 | 169,5 MB |
| Löschmarkierungen (`backups`) | 8 | – |
| entbehrliche Releases (17.10. bis 2.11.) | 7 | 1'278 MB |
| entbehrlicher Lauf (NOAA vom 2.11.) | 1 | 24,6 MB |

**Bewusst nicht gelöscht.** `--fassungen` geht nur zusammen mit
`--loeschen --auch-fern`, und das nähme die sieben Releases mit. Rund 1,5 GB
sind auf `srv01` kein Druck, und vor der Abgabe bringt das Löschen nichts,
was gebraucht wird. Aufgeräumt wird nach der Abgabe. Die gepinnten Releases
(LN1, LN2, Referenzstand) und die letzten acht bleiben ohnehin.

**Zahlen.** Keine Änderung an Tests oder Daten.

## 22.11.2026 · Die Änderungen auf srv01 an CLI und Betriebsblick sind committet (Branch `offene-punkte-s2-s3`)

Seit dem 18.10.2026 lagen auf `srv01` zwei Änderungen ungesichert, von
denen der Betriebsblick abhängt (S-2, S-3). Ein `git checkout` im
Infrastruktur-Repository `/srv/docker` hätte sie still verworfen. Danach
hätte `doctor` wieder bei jedem Lauf „No valid Restic snapshot found“
gemeldet, und Prometheus hätte den Job `urbancrime` nicht mehr abgefragt.

- **S-2, die `srv01`-CLI** (Commit `fad61f3`): `health.py` klappt die
  gruppierte Ausgabe von `restic snapshots --group-by host,tags` auf.
  `util.py` schreibt die Fehlermeldung eines gescheiterten Befehls ins
  Protokoll. Neu dabei sind zwei Tests, die am alten Code scheitern.
- **S-3, der Monitoring-Stapel** (Commit `26a855b`): der Scrape
  `urbancrime`, die Alarmregeln und das Grafana-Brett aus diesem
  Repository. `promtool` und `docker compose config` sind gegengeprüft.

Beide Commits liegen auf dem Branch `infra/urbancrime-monitoring` von
`datenwerft/srv01-infrastructure`, abgezweigt von dessen `main` und
gepusht. Der laufende Stapel ist unverändert, denn die Dateien auf `srv01`
hatten diesen Inhalt schon. Fremde Änderungen im selben Arbeitsstand sind
nicht mitcommittet (cAdvisor, SeaweedFS, Homepage, Docmost).

**Zahlen.** Keine Änderung an Tests oder Daten in diesem Repository.

## 22.11.2026 · Das Brett »Datenqualität« zeigt die NIBRS-Zuordnung je Quellcode (Branch `dashboard-zuordnung-detail`)

Das Dashboard zeigte die Zuordnung nur verdichtet, als Anteile je Stadt.
Welcher Quellcode wohin fällt, war nirgends zu sehen. Über alle Jahrgänge
sind es rund 470 Kombinationen aus Stadt, Quellcode und NIBRS-Code. Das ist
eine handliche Tabelle.

- **Neue Tafel „NIBRS-Zuordnung im Detail“** unter der Grafik „NIBRS-Zuordnung
  je Stadt“. Spalten: Stadt, Quellcode (IUCR oder MICR), Quellbezeichnung,
  NIBRS-Code und -Bezeichnung, Kategorie, Zuordnung als farbige Marke,
  Taten und Anteil an der Stadt. Sortiert nach Taten. Die ersten 50 Zeilen
  stehen sofort da, darunter „alle zeigen“.
- **Filter:** Knöpfe Alle, Exakt, Auffang 90Z, Mehrdeutig und Ohne Zuordnung,
  je mit der Zahl der Quellcodes. Dazu ein Suchfeld über Code, Bezeichnung
  und Kategorie. Stadt, Zeitraum und Kategorie der Leiste gelten mit.
- **Ein Klick auf einen Abschnitt der Grafik** setzt Status und Stadt der
  Tafel und springt dorthin. „nur Detroit ✕“ hebt die Stadt wieder auf.
- **Daten:** eine Verdichtung `zuordnung` beim Laden, je Stadt, Monat,
  Kategorie, Quellcode, NIBRS-Code und Status. Gezählt werden Taten wie in
  der Grafik darüber. Die Zeilen der Tafel ergeben zusammen genau die Taten
  der Auswahl, und das prüft ein Test.
- **Im Browser geprüft**, lokal mit `STORAGE_BACKEND=local`, Jahrgang 2024.
  Ein Klick auf „Mehrdeutig“ bei Detroit ergibt einen Quellcode, MICR 3072
  „Embezzlement“ zu NIBRS 26A mit 998 Taten. „Auffang 90Z“ ergibt 71
  Quellcodes, die Suche „gun“ drei Chicagoer Codes zu „Gun Offender“.

Nicht dabei sind die Begründung einer mehrdeutigen Zuordnung (`match` und
`note` im Crosswalk) und die Herkunft „Crosswalk oder Korrektur“. Beides
steht nicht in Gold und bräuchte eine Vertragsänderung. Das ist eine eigene
Entscheidung, nach dem Abgabestand.

**Zahlen.** 3'356 → **3'359 Tests**, Standardlauf 3'245 → **3'248**. Im
Linux-CI-Lauf hochgerechnet 3'161 → 3'164.

## 22.11.2026 · Das Dashboard filtert nach mehreren Kategorien, und ein gesetzter Filter ist zu sehen (Branch `dashboard-kategorien-auswahl`)

Die Leiste bot bei „Kategorie“ nur „Alle“ oder eine einzige Deliktkategorie.
Jetzt funktioniert das Feld wie die Städte: eine Aufklappliste mit „Alle“ und
je Kategorie einem Häkchen.

- **Mehrere Kategorien.** In der Adresse steht `kategorie=alle` oder eine
  Liste mit `|`, etwa `Robbery|Arson`. Ein Komma taugt nicht als Trenner,
  weil NIBRS „Family Offenses, Nonviolent“ kennt. Alle Bretter filtern über
  einen gemeinsamen Ausdruck `kategorie IN $kat` (`Auswahl.kat_sql`,
  `kat_param`) statt acht einzelner `kategorie = $kat`. Die Auswahl heisst
  kanonisch: Die Folge richtet sich nach der Häufigkeit, und sind alle
  gewählt, heisst das `alle`. Alte Links mit einer einzelnen Kategorie
  bleiben gültig.
- **Ein gesetzter Filter ist zu sehen.** Ist nicht „Alle“ gewählt, erscheint
  das Feld blau. Es zeigt bis zu zwei Namen und dann „+N“, etwa
  „Diebstahl, Körperverletzung +1“. Der volle Text steht im Tooltip. Das gilt
  ebenso für die Städte.
- **„Alle“ setzt oder entfernt jedes Häkchen.** Sonst müsste man für eine
  von rund vierzig Kategorien 39 Häkchen einzeln entfernen. Solange nichts
  gewählt ist, steht „Bitte wählen“ im Feld, und das Brett lädt nicht neu.
  Wer die Liste so schliesst, bekommt die letzte gültige Wahl zurück.
- Die Ratentafel im Überblick zeigt bei mehreren Kategorien „N Kategorien“
  statt einer Liste von Namen, die nicht auf den Balken passt.
- **Gemeinsamer Baustein.** `mehrfachwahl` in `gemeinsam.js` ersetzt
  `staedtewahl` und dient beiden Feldern.
- **Im Browser geprüft**, lokal mit `STORAGE_BACKEND=local`. Diebstahl,
  Körperverletzung und Raub gewählt: Das Feld zeigt den aktiven Filter, die
  Zahlen folgen der Auswahl, und „Deliktstruktur“ vergleicht genau diese
  drei. Alle sechs Bretter mit Kategorie antworten mit der Liste korrekt.

**Zahlen.** 3'350 → **3'356 Tests**, Standardlauf 3'239 → **3'245**. Im
Linux-CI-Lauf hochgerechnet 3'155 → 3'161.

## 22.11.2026 · Die Städte stehen in einer Aufklappliste (Branch `dashboard-staedte-dropdown`)

Nachtrag zu #278 auf Christians Wunsch. Die Checkboxen standen offen in der
Leiste. Jetzt liegen sie in einer Liste, die aussieht wie die Auswahlfelder
daneben.

- Zu sehen ist die Zusammenfassung: „Alle“, „Chicago“ oder „Chicago,
  Detroit“. Ein Klick öffnet die Liste mit „Alle“ oben und darunter je Stadt
  ein Häkchen.
- Die Liste bleibt beim Wählen offen, damit sich mehrere Städte nacheinander
  setzen lassen. Ein Klick daneben oder die Escape-Taste schliesst sie.
- Gebaut mit `<details>`, damit Tastatur und Vorleser es kennen. Das Verhalten
  aus #278 bleibt: `stadt=alle` oder eine Liste in der Adresse, und die
  letzte Stadt lässt sich nicht abwählen.
- Im Browser geprüft, lokal mit `STORAGE_BACKEND=local`.

**Zahlen.** 3'349 → **3'350 Tests**, Standardlauf 3'238 → **3'239**. Im
Linux-CI-Lauf hochgerechnet 3'154 → 3'155.

## 22.11.2026 · Das Dashboard wählt Städte mit Checkboxen, und »Alle« ersetzt »Beide« (Branch `dashboard-staedte-auswahl`)

Die Leiste bot bisher ein Auswahlfeld mit „Beide“, „Chicago“ und „Detroit“.
Bei einer dritten Stadt passt „Beide“ nicht mehr, und Städte lassen sich
nicht frei kombinieren.

- **Je Stadt eine Checkbox, dazu „Alle“.** Die Wahl steht in der Adresse als
  `stadt=alle` oder als Liste, etwa `stadt=chicago,detroit`. „Alle“ setzt
  jedes Häkchen. Die letzte Stadt lässt sich nicht abwählen, weil eine leere
  Auswahl kein Brett hat. Die Checkboxen entstehen aus `/api/optionen`, eine
  neue Stadt erscheint also von selbst. Das gilt auf allen acht Brettern,
  auch auf „Quellbewegung“, das einen eigenen Filter hatte.
- **Alte Links bleiben gültig.** `stadt=beide` und die vollständige Liste
  heissen jetzt `alle`, eine einzelne Stadt bleibt sie. Eine unbekannte Stadt
  ist wie bisher ein Fehler 400.
- **`STAEDTE` leitet sich aus `STUDIENSTAEDTE` ab** (FR-43). Bis heute stand
  es fest im Dashboard, und eine dritte Stadt, die dort fehlte, wäre auf
  allen Brettern still herausgefallen. `dritte-stadt.md` 3a führt damit zehn
  statt elf Stellen, die eine dritte Stadt still falsch behandeln.
- Im Browser geprüft, lokal mit `STORAGE_BACKEND=local`: Detroit abwählen
  zeigt nur Chicago, die letzte Stadt bleibt gewählt, und „Alle“ wählt beide
  wieder. Quellbewegung und Geografie mit `stadt=detroit` zeigen nur Detroit.
  Bei zwei Städten bleibt das Verhalten der Bretter gleich.

Teil 2 kommt erst mit einer dritten Stadt: Farben, die Ranglistenbehälter
in Geografie und der Paartest der Quellbewegung (`dritte-stadt.md` 3a).

**Zahlen.** 3'337 → **3'349 Tests**, Standardlauf 3'226 → **3'238**. Im
Linux-CI-Lauf hochgerechnet 3'142 → 3'154.

## 22.11.2026 · Die Drift-Tabelle legt ihre drei Abfragen wirklich zusammen (Branch `c-1-drift-zusammenfuehren`)

Nachtrag zu C-1, gefunden am selben Tag im Brett auf `srv01`. Die Spalte
„Toleranz“ stimmte: `detroit_rate` stand oben in Rot. Die Spalten
„Abweichung“ und „Abweichung (%)“ blieben aber leer, und jede Grösse stand
weiter unten noch einmal ohne Wert. Der Inspektor des Panels zeigte den
Grund: Jede Abfrage liefert ihr eigenes `__name__`. `merge` verbindet nur
Zeilen, in denen alle gemeinsamen Felder gleich sind, und `__name__` ist es
nie.

- Die drei Abfragen lauten jetzt `max by (groesse) (…)`. Damit bleibt nur
  das Label `groesse`, und je Grösse entsteht eine Zeile. `max` verändert
  keinen Wert, weil es je Grösse genau eine Reihe gibt.
- `test_die_drift_tabelle_sagt_welche_groesse_reisst` verlangt die
  aggregierte Form. Der Namenssammler in `tests/test_grafana_brett.py` liest
  `by (…)` als Labels, nicht als Messwerte.

Gelernt: Die Tests prüfen Namen und Form des Bretts, nicht wie Grafana die
Rahmen zusammenlegt. Erst der Blick ins Brett hat das gezeigt.

## 22.11.2026 · Der Betriebsblick zeigt, welche Grösse die Toleranz reisst (Branch `c-1-drift-groesse`)

C-1 aus `offene-punkte.md`. Das Panel „Abweichung je Groesse“ im
Grafana-Brett zeigte nur `drift_prozent`. Detroits Rate stand dort am
19.10.2026 mit 0,23 % und sah harmlos aus. Sie riss die Toleranz trotzdem,
weil die Toleranz für Raten absolut gilt (0,1 je 1'000). `drift_ueberschritten`
gab `serving.betriebsstand` schon aus, nur zeigte es kein Panel.

- Das Panel führt jetzt drei Abfragen über die Grösse zusammen:
  `drift_ueberschritten`, `drift` und `drift_prozent`. Die Spalte „Toleranz“
  zeigt „haelt“ grün und „reisst“ rot, und die gerissenen Grössen stehen oben.
- Die Beschreibung nennt beide Regeln: Raten absolut mit 0,1, Zählungen in
  Prozent mit 1 %. `test_die_beschreibung_nennt_die_toleranzen_des_codes`
  hält die Zahlen gegen `orchestration.drift.MAX_RATE` und `MAX_PROZENT`.
- Die drei Metriken tragen in Prometheus auf `srv01` dieselben Labels
  (`groesse`, `instance`, `job`), am 22.11.2026 abgefragt. Das Brett ist
  auf `srv01` aus dem Repository eingehängt und wird nach einem `git pull`
  dort wirksam. Wie es aussieht, ist erst danach zu sehen.

**Zahlen.** 3'335 → **3'337 Tests**, Standardlauf 3'224 → **3'226**. Im
Linux-CI-Lauf hochgerechnet 3'140 → 3'142.

## 22.11.2026 · Kibana räumt verwaiste Kacheln auf, der PR-Wächter nennt seine Grenze (Branch `c-3-c-4`)

**C-3: `build_kibana` löschte nie.** `overwrite` ersetzt nur Objekte, die
denselben Namen behalten. Eine umbenannte Kachel blieb deshalb als verwaistes
Objekt in Kibanas Liste. In der Vorführung wäre das die Kachel, nach der
niemand fragen soll.

- `raeume_auf` löscht nach dem Anlegen alle eigenen Objekte, die im neuen
  Stand nicht mehr vorkommen. Eigene erkennt es an der Kennung `crime-`,
  `lens-crime-` oder `karte-crime-`. Was von Hand angelegt ist, bleibt stehen.
- Es läuft nur aus `main` und erst, wenn das Anlegen und die Verweise
  geklappt haben. In `lege_an` steckt es bewusst nicht: Die Live-Tests legen
  dort ein Probebrett an, und ein Aufräumen darin löschte jedes echte Brett.
- Drei neue Tests, gegen ein nachgebildetes Kibana. An einem laufenden
  Kibana ist es noch nicht erprobt; der nächste Start der Probe in Google
  Cloud zeigt es.

**C-4: Der Wächter über PR-Nummern sah die höchste nicht.** Die Obergrenze
steht jetzt fest auf #152 und wird selbst geprüft. Eine Probe am Text, mit
dem Eintrag zu #152 auf #151 gesetzt, macht den Test rot. Dabei fiel etwas
Grösseres auf: Ab #153 nennen die Überschriften den Branch statt der Nummer,
und für diese Pull Requests prüft der Wächter nichts. Den Abgleich über die
Titel der Squash-Commits auf `main` habe ich versucht und verworfen. Von 112
Pull Requests ab #153 fanden 32 keinen Eintrag mit ähnlichem Titel, auch
solche, die sicher einen haben. Der Docstring sagt das jetzt. Für die Zeit
danach gilt die Regel aus `AGENTS.md`: Jede Änderung bekommt einen Eintrag,
und kein Test fordert ihn ein, nur seine Form.

**Zahlen.** 3'332 → **3'335 Tests**, Standardlauf 3'221 → **3'224**. Im
Linux-CI-Lauf hochgerechnet 3'137 → 3'140.

## 22.11.2026 · Der Auslagerungstest hat Abstand zur Grenze (Branch `c-8-c-5`)

C-8 aus `offene-punkte.md`. `test_ausgelagert_laeuft_was_sonst_am_speicher_scheitert`
fiel am 30.10.2026 einmal auf CI mit „failed to pin block (142,8 von
143 MiB)“, obwohl er ausgelagert hatte. Beim Neustart lief er grün, und
lokal war er immer grün.

- **Gemessen, je drei Versuche mit Auslagerung:** Mit zwei Threads scheitert
  die Abfrage bis 130 MB immer, bei 140 MB zweimal von drei und ab 150 MB
  nie. Die alte Grenze von 150 MB lag also genau auf der Kante. Jeder Thread
  hält eigene Puffer, die sich nicht auslagern lassen. Mit einem Thread kommt
  die Abfrage ab 90 MB durch.
- **Jetzt ein Thread und 250 MB.** Das ist fast das Dreifache dessen, was
  die Abfrage mit Auslagerung braucht. Ohne Auslagerung scheitert sie dort
  weiter sicher, weil sie rund 1 GB sortiert. Die Zusage bleibt dieselbe:
  Mit Auslagerung läuft, was ohne sie scheitert.

C-5 ist im Register abgehakt. Der gewichtete Anteil war schon am 4.10.2026
aus dem Test entfallen. Entdoppelt steht die Abdeckung im Manifest von
`gold/fact_offense`.

Am Code der Strecke und an den Zahlen ändert sich nichts.

## 22.11.2026 · Kein Dokument führt eine zweite Hypothesenmenge, ohne es zu sagen (Branch `fr-54-hypothesen-durchsicht`)

FR-54 stand auf ◐, weil die Durchsicht aller Dokumente fehlte. Sie ist am
22.11.2026 gemacht. Gesucht wurde in `docs/`, im README und in den Notebooks
nach H1 bis H8 und FF1 bis FF3.

- **Ein Satz im Konzept war die H2 des Vorschlags.** `ln2_konzept.md` 3.3
  sagte: „H2 zeigt an Chicagos absichtlich überlappenden Delta-Läufen, dass
  der Überlapp nur Duplikate erzeugt.“ So hiess H2 im Vorschlag vom 8.9.2026.
  Die abgegebene H2 misst Idempotenz, und Notebook 36 sagt ausdrücklich, dass
  sie die Delta-Läufe *nicht* zeigt. Der Satz trennt jetzt beides: H2 als
  Idempotenz, die Duplikate als Befund aus 8.3.
- **`leistungsnachweise.md` führt den Vorschlag** mit FF1 bis FF3 und H1 bis
  H8. Abschnitt 2.2 sagte das schon. Die Kopftabelle und der Absatz darunter
  nannten die Hypothesen aber noch offen, und 2.3 und 2.5 trugen keinen
  Hinweis. Alle drei Stellen sagen es jetzt.
- **Ohne Befund:** `README.md`, `ausblick.md`, `datenhistorie.md`,
  `forschungsfragen.md` und die Notebooks 32 und 36. Notebook 32 nannte die
  alte H3 schon als „früheren Entwurf“.
- **Neu bewacht:** `tests/test_eine_hypothesenmenge.py`. Wer H7, H8 oder FF1
  bis FF3 nennt, muss die Vorschlagsmenge kennzeichnen, und der Satz zu H2
  darf nicht zurückkommen.
- **Register:** C-9 ist abgehakt. Seine beiden letzten Reste, der
  Kibana-Tunnel und die Konsole auf der Einstiegsseite, waren schon erledigt,
  nur nicht vermerkt.
- `fr-stand.md`: FR-54 auf ●, 51 erfüllt und 4 teilweise.

**Zahlen.** 3'330 → **3'332 Tests**, Standardlauf 3'219 → **3'221**. Im
Linux-CI-Lauf hochgerechnet 3'135 → 3'137.

## 22.11.2026 · Jede Tabelle schreibt ihre Zeilen in einer festen Ordnung (Branch `c-2-feste-ordnung`)

C-2 aus `offene-punkte.md`. Sechs der acht `publish`-Aufrufe schrieben ohne
`ordnung`: Gold, `comparison`, `place`, `tract`, `weather_day` und
`source_change`. `COPY` schrieb damit die physische Ordnung der Tabelle, und
die hängt am Abfrageplan, an `threads` und an `preserve_insertion_order`.
Gemessen am 3.10.2026 an Gold: gleicher Inhalt, 14'947'218 gegen 15'001'199
Bytes. Für H2 und H5 („byteweise gleich“) ruhte das auf einem Zufall, und der
Abgabestand am 8.12. wird neu gebaut.

- **Je Tabelle ein eindeutiger Schlüssel**, am Bestand vom 21.11.2026
  gemessen: `gold_pipeline.build_gold.ORDNUNG` für die sieben Gold-Tabellen,
  `serving.build_comparison.ORDNUNG` für die fünf Serving-Tabellen, `geoid`
  für `place` und `tract`, `city, date` für `weather_day`, und für
  `source_change` das Paar samt `offense_id`, `art` und `feld`.
- **`publish` prüft die Eindeutigkeit selbst.** Ein Schlüssel, der zwei
  Zeilen teilen, bricht den Bau ab, statt die Folge innerhalb der Gruppe
  offen zu lassen. `NULL` zählt wie ein Wert.
- **Gemessen:** zwei Neubauten in getrennten Prozessen, einmal mit
  `DUCKDB_THREADS=1` und einmal mit 8. Alle 24 Parquet-Dateien in Silver,
  Gold und Serving waren byteweise gleich.
- **Neu bewacht:** `tests/test_publish_ordnung.py`. Kein Aufruf kommt ohne
  `ordnung` dazu, ein mehrdeutiger Schlüssel bricht ab, und `NULL` im
  Schlüssel ist ein Wert.

Am Inhalt ändert sich nichts. Die Bytes der betroffenen Tabellen ändern sich
einmal, weil die Zeilen jetzt sortiert geschrieben werden.

**Zahlen.** 3'326 → **3'330 Tests**, Standardlauf 3'215 → **3'219**. Im
Linux-CI-Lauf hochgerechnet 3'131 → 3'135.

## 21.11.2026 · Tracts am Chicagoer Seeufer gehören zur Stadt, Gold-Vertrag 10 (Branch `fix-tract-landanteil`)

**Der Befund.** Auf dem Brett »Geografie« schienen in Chicago Tracts zu
fehlen. Gezeichnet wurde jeder zugeordnete Tract. Es fehlte die Zuordnung
selbst: Die Mehrheitsregel rechnete den Anteil auf die **ganze**
Tractfläche. Ein TIGER-Tract am Seeufer reicht aber in den Michigansee, und
die TIGER-Grenze von Chicago endet am Ufer. Ein solcher Tract kam nie über
50 %, auch wenn sein ganzes Land in der Stadt lag. Streeterville
(Tract 814.03, 10'291 Einwohner) stand bei 22 %.

**Detroit geprüft, in Ordnung.** Die leeren Flächen mitten in Detroit sind
Highland Park und Hamtramck. Beide sind eigene Städte und von Detroit
umschlossen. Die TIGER-Grenze hat dort ihr einziges Loch, und die beiden
füllen es ganz aus (59 und 41 %). 2024 liegen 11 Detroiter Fälle darin.

**Der Fix.** Der Anteil wird auf die Landfläche umgerechnet: Anteil der
Gesamtfläche × (Land + Wasser) / Land, höchstens 1. Ein Tract ohne Land
gehört zu keiner Stadt. Kein bisher zugeordneter Tract verliert seine Stadt.
`city_area_share` trägt seither den Landanteil. Gold-Vertrag 10, neu bewacht
von `test_ein_tract_am_seeufer_gehoert_zur_stadt` und
`test_ein_tract_ohne_land_gehoert_zu_keiner_stadt`.

**Was sich verschiebt.** Lokal neu gebaut am 21.11.2026 mit
`STORAGE_BACKEND=local`, Jahrgang 2024:

| | Vertrag 9 | Vertrag 10 |
| --- | ---: | ---: |
| Chicago, Tracts | 782 | 793 |
| Chicago, Einwohner | 2'661'953 | 2'713'800 |
| Chicago, Fälle innerhalb der Stadt | 251'483 | 256'317 |
| Chicago, Fälle ausserhalb der Stadt | 6'010 | 1'176 |
| Chicago, Fälle je 1'000 | 94,5 | 94,4 |
| Detroit | unverändert | unverändert |

**Die Dokumente bleiben vorerst beim Zwischenstand.** Ihre Zahlen beschreiben
das Release vom 20.11.2026, und das ist mit Vertrag 9 gebaut. Für dieses
Release stimmen sie weiter. Sie ziehen mit dem nächsten Stand nach, der mit
Vertrag 10 entsteht. `abgabestand.md` nennt dafür jetzt zwei Dinge. Erstens
die Voraussetzung, dass das Abbild mit Vertrag 10 vor dem 7.12. auf `srv01`
läuft. Zweitens zwei Stellen in `ln2_konzept.md`, die der Befund überholt und
die kein Wächter sieht: die Erklärung des Abstands zum Zensus und die
Limitation in Kapitel 9 mit den 5'249 Delikten.

**Zahlen.** 3'324 → **3'326 Tests**, Standardlauf 3'213 → **3'215**. Im
Linux-CI-Lauf hochgerechnet 3'129 → 3'131.

## 21.11.2026 · Der Ausblick nennt die drei Bremsen mit Beleg und die Grenzen von DuckDB richtig (Branch `fr-59-60-bremsen`)

`ausblick.md` Abschnitt 3 behauptete, die Strecke setze in DuckDB weder
`memory_limit` noch `threads`. Das war seit dem 3.10.2026 falsch. Der
Wächter darüber blieb trotzdem grün: Er suchte im Code nach
`SET memory_limit`, `storage.duckdb` setzt die Grenzen aber als
`SET {name}=?`.

- **Bremse 3, der Speicher:** Der Abschnitt sagt jetzt, dass beide Grenzen
  seit dem 3.10.2026 aus der Umgebung kommen, auf `srv01` und in Google
  Cloud 896 MB und zwei Threads. Dazu kommt die Messung, die die Bremse
  belegt: der Abbruch von `silver crime_offense` am 16.10.2026 an 854 MiB.
  Der neue Wächter `test_duckdb_grenzen_kommen_aus_der_umgebung` prüft das
  Verhalten von `storage.duckdb.grenzen` und die beiden Compose-Dateien statt
  einer Schreibweise.
- **Bremse 1, der Vollneubau:** Neben dem Ausgangswert vom 13.9. (ein
  Jahrgang) steht jetzt die Messung mit sechs Jahrgängen aus dem Nachweis
  vom 14.11.2026: Median 24,2 s für 1'909'461 Silver-Zeilen. Die Zeile ist
  in `test_dokumentzahlen.py` als datierte Messung geschützt.
- **Bremse 2, der räumliche Join:** Die 348'000 Punkte sind als Messung mit
  einem Jahrgang gekennzeichnet; heute sind es rund 1,9 Mio.
- **FR-59:** „fünfmal `ST_GeomFromWKB`" stimmte nicht mehr, im Code sind es
  elf Zeilen. Genannt sind jetzt die Funktionen, ohne Zählung.
- `fr-stand.md`: FR-59 und FR-60 auf ●, 50 erfüllt und 5 teilweise.
- `abgabestand.md` Schritt 4: Im Text zu H6 in Notebook 36 stehen noch die
  Werte mit einem Jahrgang (27 s, Faktor 22). Die Ausgabe im Nachweis zeigt
  24,2 s. Korrigiert wird das mit dem Fix an Notebook 34, vor dem neuen
  Nachweis.

Am Code und an den Zahlen der Strecke ändert sich nichts.

## 21.11.2026 · Die Nähte und die Asymmetrien für eine dritte Stadt stehen an einem Ort (Branch `fr-41-42-naehte`)

Welle 7 ist damit abgeschlossen. Beides stand bisher verstreut im Code, und
`fr-stand.md` verwies für FR-41 auf eine Zeile in
`architektur-ist-und-ziel.md`.

- **FR-41, die vier Nähte:** `dritte-stadt.md` Abschnitt 3 beginnt jetzt mit
  einer Tabelle. Sie nennt `STUDIENSTAEDTE`, den Eintrag in
  `config/quellen.toml`, den Crosswalk nach NIBRS und
  `build_source_change.QUELLEN`, und zu jeder Naht, was die Stadt dort
  einträgt. Die Abfrage je Stadt in Silver gehört nicht dazu. Sie ist Code
  und steht als Code da.
- **FR-42, die vier Asymmetrien:** Abschnitt 3b, eine Tabelle mit
  Lademodus, Zeitschlüssel, Bronze-Form und Identitätsschlüssel samt
  Granularität. Je Zeile stehen der Wert in Chicago und in Detroit, die eine
  Stelle, an der der Unterschied aufgefangen wird (meist `manifeste.Lauf`),
  und die Frage, die eine dritte Stadt beantworten muss.
- `fr-stand.md`: FR-41 und FR-42 stehen auf ●, 48 erfüllt und 7 teilweise.

Am Code und an den Zahlen ändert sich nichts.

## 21.11.2026 · Die Stellen, die genau zwei Städte voraussetzen, sind benannt (Branch `fr-43-zwei-staedte`)

FR-43 verlangte, jede Stelle zu benennen und im Code zu kommentieren, die
„genau zwei Städte" voraussetzt. Ob es solche Stellen gibt, war ausdrücklich
nicht geprüft. Gesucht wurde nach Stellen, die mit einer dritten Stadt still
ein falsches Ergebnis liefern. Stellen, die abbrechen und die Stadt nennen,
zählen nicht dazu; sie stehen schon in `dritte-stadt.md` Abschnitt 3.

- **Elf Stellen**, jede mit einem Kommentar „FR-43" im Code und einer Zeile
  in der neuen Tabelle in `dritte-stadt.md` Abschnitt 3a. Vier davon liegen
  in Silver (`build_crime_offense.py`): die Crosswalk-Abfrage, die
  Zonenprüfung, deren `ELSE` Detroit meint, die Prüfung „nicht mehr Ergebnis
  als Quelle" und `comparability`. Zwei liegen in der Konsole, fünf im
  Dashboard. Am Verhalten ändert sich an diesen Stellen nichts.
- **Eine Stelle war ein Fehler und ist behoben.** Kibana baute seine Karten
  aus `KARTE_JE_STADT` selbst. Eine Stadt ohne Ausschnitt bekam deshalb still
  keine Karte. Der Kommentar an `KARTE_JE_STADT` und Punkt 13 der Anleitung
  versprachen einen Abbruch, der so nie anschlagen konnte. Jetzt kommen die
  Karten aus `STADT_SCHLUESSEL`. Für Chicago und Detroit sind die
  Kibana-Objekte dieselben. Neu bewacht in `tests/serving/test_build_kibana.py`.
- `fr-stand.md`: FR-43 steht auf ●, offen sind neun statt zehn.

**Zahlen.** 3'322 → **3'324 Tests**, Standardlauf 3'211 → **3'213**. Im
Linux-CI-Lauf hochgerechnet 3'127 → 3'129; die beiden neuen Tests brauchen
weder Daten noch Netz.

Am Silver-Ergebnis ändern Kommentare nichts, und an den Zahlen auch nichts.

## 21.11.2026 · Das Konzept nennt den Neuaufbau in einer zweiten Umgebung (Branch `docs/h5-zweite-umgebung`)

Die Hypothesentabelle in `ln2_konzept.md` 3.3 zitiert Kapitel 11 von LN1 und
sagt bei H5 deshalb „zweite Umgebung offen". Das war zur Abgabe richtig. Seit
dem Neuaufbau in Google Cloud vom 15.11.2026 ist es überholt, und gesagt hatte
das bisher nur `storage-architektur.md` Abschnitt 17. Die LN1-Rückmeldung hatte
genau diesen Neuaufbau vermisst.

- Die Tabelle bleibt wörtlich, weil sie die Abgabe zitiert. Darunter steht neu
  ein Absatz mit dem Befund: dasselbe Abbild und dasselbe Bronze, 12 von 13
  Tabellen byteweise gleich, `source_movement` leer wegen der Teilkopie. Dazu
  die Grenze: Es war ein Neuaufbau aus Bronze, nicht aus den Quellen.
- `forschungsfragen.md` bleibt unverändert. Der Generator zieht den Wortlaut
  aus dem abgegebenen PDF, und der Wächter hält ihn.

Am Code und an den Zahlen ändert sich nichts.

## 20.11.2026 · Das Konzept sagt nicht mehr, Kapitel 3 sei Entwurf (Branch `docs/konzept-entwurf-und-offen`)

Zwei Sachkorrekturen in `ln2_konzept.md`. Aufbau und Ton bleiben.

- **Kopf, „Was Entwurf ist und was gebaut“.** Dort stand, Kapitel 3 sei
  Entwurf, „weil der Entscheid offen ist“, und die Gold-Tabellen seien nur
  entworfen. Beides ist seit LN1 überholt. Kapitel 3 ist der abgegebene
  Wortlaut (F1 bis F6, H1 bis H6), gemessen in Notebook 36. Gold ist gebaut.
  Kapitel 5.2 nennt den Entwurf weiter, weil LN1 ihn verlangt, und daneben
  das Gebaute.
- **Schluss, „Offen für LN1“.** Die Liste nannte das Hypothesen-Notebook als
  fehlend und gleich darunter als erledigt. Der Abschnitt heisst jetzt „Was
  aus LN1 offen war“ und führt beide Punkte als erledigt, mit dem Verweis auf
  die Nachweise.

## 20.11.2026 · Der Ablauf für den Abgabestand steht fest (Branch `docs/abgabestand-ablauf`)

**Warum.** Der Stand vom 20.11. ist ausdrücklich ein Zwischenstand. Der
Abgabestand kommt später und wird gepinnt, und ein Pin lässt sich nicht
zurücknehmen. Damit am Tag selbst nichts improvisiert wird, steht der Ablauf
jetzt in [`abgabestand.md`](abgabestand.md). Die Befehle sind dieselben wie
beim Zwischenstand vom 20.11. und beim Pin `LN2` vom 12.11.

**Was darin festgehalten ist, das vorher nirgends stand:**

- Vor der Abgabe gibt es keinen Volllauf mehr. Der Verteiler in
  `docker/srv01-datenlauf.sh` fährt den Volllauf am Montag zwischen dem
  8. und 14. Am 30.11. läuft nichts, am 7.12. ein Delta. Der Vorschlag ist der
  Montagslauf vom 7.12., entscheiden wird Christian.
- `aufraeumen --pinnen` pinnt nur Läufe. Die Zeile für das Release kommt von
  Hand dazu.
- Auf `srv01` gilt der Pin erst mit einem Abbild, das das neue Register
  trägt, denn `/app/config` kommt aus dem Abbild.
- Die Korrektur an Notebook 34 und der neue Nachweis gehen in denselben
  Pull Request (`deferred-work.md`, 19.11.).

Am Code und an den Zahlen ändert sich nichts.

## 20.11.2026 · Zwei Wächter prüfen, was ihr Satz meint (Branch `waechter-delta-rueckkehr`)

Am Zwischenstand vom selben Tag blieben zwei Referenzstand-Wächter rot. Keiner
meldete eine falsche Zahl. Beide prüften eine Aussage an etwas anderem als dem,
was die Aussage meint.

**Rückkehr über ein Delta.** Der Wächter
`test_was_source_change_als_verschwunden_fuehrt_ist_weg_oder_umdatiert` fand
Chicago-Fall 14289652 gleichzeitig »verschwunden« und in `crime_offense`. Der
Fall fehlte im Vollabzug vom 10.11. und kam mit dem Delta vom 20.11. zurück.
Silver liest den jüngsten Vollabzug und die Deltas danach, `source_change`
vergleicht aber nur Vollabzüge. Der Wächter lässt eine solche Zeile jetzt durch,
allerdings nur, wenn sie **nachweislich** in einem Delta desselben Jahrgangs
steht, das nach dem Paar begann und aus dem Silver gelesen hat. Fehlt ein
solcher Lauf lokal, bleibt der Wächter rot und nennt den Lauf. Dass er das tut,
ist geprüft: Mit dem Delta vom 20.11. beiseitegelegt wurde er rot und nannte
genau diesen Lauf. Die 60 Deltas, auf denen Silver ruht, liegen dafür jetzt
auch lokal. Deshalb steigt Bronze in `platzbedarf.md` und in der Grössentabelle
von 614,8 auf 633,0 MB.

**Ein historischer Satz an heutigen Daten.** In `zaehlperspektiven.md` stand
»bis zum 18.9.2026 … enthielt jeder Schnappschuss alle 501'146 Zeilen«. Bis zum
18.9. hatte Detroit aber nur den Jahrgang 2024. Die Zahl hiess anfangs richtig
88'686. Dann zog der Wächter sie gegen alle Detroiter Zeilen in Silver und
damit ab dem 4.10. auf sechs Jahrgänge (491'725, dann 501'146), die kein
Schnappschuss je enthielt. Der Satz nennt jetzt »alle Zeilen des Jahrgangs 2024
(88'685 und 88'686)«. Der Wächter misst sie an den fünf vollen Läufen vom 11.
bis 18.9., die gepinnt sind (LN1 und `stand-2026-10-03`).

Beide Wächter bleiben unter `referenzstand`. Am Standardlauf ändert sich
nichts.

## 20.11.2026 · Die Dokumente nennen den Zwischenstand vom 20.11. (Branch `daten/zwischenstand-2026-11-20`)

**Ein Zwischenstand, nicht der Abgabestand.** Der Delta-Lauf auf srv01 vom
20.11. hat das Release `2026-11-20T10-08-03Z` gebaut, das erste mit Gold-Vertrag 9.
Gepinnt ist nichts, `config/referenzstand.csv` bleibt unverändert, und vor der
Abgabe wird noch einmal nachgezogen. Silver und Gold kommen lokal aus dem
Arbeitsvolume von srv01, also genau die Bytes, aus denen das Release entstand.
Danach `release holen --einsetzen`.

**Was sich bewegt hat, gegen den Stand vom 10.11.:**

| | vorher | jetzt |
| --- | ---: | ---: |
| `silver/crime_offense` | 1'909'461 | **1'917'351** |
| `gold/fact_offense` | 1'887'009 | **1'895'123** |
| Chicago Fälle 2024 | 251'482 | **251'483** (Rate bleibt 94,5) |
| Detroit Fälle 2024 | 79'614 | **79'615** (Rate bleibt 124,7) |
| Detroit Taten 2024 | 85'557 | **85'660** (Tatrate 134,0 → **134,1**) |

Woher die 103 zusätzlichen Detroiter Taten von 2024 kommen, ist nicht
belegt. Die Prüfsumme von `config/mapping_overrides.csv` hat sich mit der
Korrektur aus der Konsole vom 18.11. geändert, das ist die naheliegende
Ursache. Die übrigen Zuwächse sind die Deltas seit dem 10.11. (fünf je
Jahrgang und Stadt). Die Läufe hinter Silver sind deshalb jetzt 36 je Stadt
statt sechs.

**Nachgezogen** sind README, `ln2_konzept.md`, `zaehlperspektiven.md`,
`eine-zahl.md`, `architektur-ist-und-ziel.md`, Einseiter, `ausblick.md`,
`sternschema-und-wuerfel.md`, `projektabsprache.md`, `leistungsnachweise.md`,
`datenhistorie.md` und der Kopf dieser Datei. Nachgezogen wurden auch
abgeleitete Prosazahlen ohne Wächter. Zwei waren schon vorher falsch:

- In `ln2_konzept.md` hiess es „Anklagen gegen Taten −4,8 %“, richtig waren
  −4,5 %.
- „mehr Taten als Fälle“ stand mit 5,6 %, richtig waren damals 6,0 %.

Neu erzeugt sind `feldkatalog.md`, `einstieg.html` und `platzbedarf.md`. Die
Nachweise der Notebooks **nicht**: Sie gehören zum Abgabestand, und die
Korrektur an Notebook 34 wartet weiter (`deferred-work.md`). Die Zahlen, die
die Messung von Notebook 34 zitieren, bleiben deshalb ebenfalls stehen.

**Wächter.**

- `test_dokumentzahlen.SCHUTZ` nimmt fünf Fehlalarme auf, jeden mit Grund:
  - zwei Speicherangaben in MiB,
  - die Tage *mit* Wetter,
  - Detroits verworfene Taten, die Chicagos `ambiguous` um fünf verfehlen.
- `test_der_manifesteintrag_nennt_die_zahl_der_laeufe` liest die Zahl auch als
  Ziffer. Sie wächst jetzt mit jedem Delta, und ein Zahlwort veraltete jede
  Woche.

**Zwei Wächter bleiben rot**, beide unter `-m referenzstand`. Keiner davon meldet
eine falsche Zahl:

- `test_alle_detroit_zeilen_stehen_in_beiden_schnappschuessen` hält die
  historische Aussage „bis zum 18.9. enthielt jeder Schnappschuss alle
  501'146 Zeilen“ gegen den heutigen Detroiter Bestand (503'235). Der Satz
  stimmt für den Referenzstand und wäre mit der neuen Zahl falsch.
- `test_was_source_change_als_verschwunden_fuehrt_ist_weg_oder_umdatiert`
  meldet Chicago-Fall 14289652:
  - Er fehlte im Vollabzug vom 10.11.
  - Das Delta `run_20261120T100145932674Z` hat ihn wieder geliefert.
  - Silver hat also recht. Der Wächter vergleicht nur das jüngste Paar von
    Vollabzügen und sieht die Rückkehr über ein Delta nicht.

Beide stehen in `deferred-work.md`.

## 19.11.2026 · Tag und Nacht: Sonnenstand in Gold, Aufteilung der Fälle im Dashboard (Branch `tag-nacht-aufteilung`)

Die LN1-Rückmeldung nannte „Licht- und Tageslängendaten nicht nachgewiesen“.
Die Stundenheatmap zeigt Uhrzeiten, aber keine Uhrzeit sagt, ob es hell war —
das hängt an Jahreszeit und Ort.

**Gold, Vertrag 9.** `dim_city_day` trägt je Stadt und Tag `sunrise_utc`,
`sunset_utc` und `daylight_hours`. Gerechnet wird in SQL nach NOAA „General
Solar Position Calculations“ (Zenit 90,833°), am Schwerpunkt der Ortsgrenze
aus `silver/place` — keine Koordinate im Code, eine dritte Stadt bringt ihren
Ort mit. Gegen die Tabelle des NOAA Solar Calculator (gml.noaa.gov, 2024, an
denselben Schwerpunkten) liegen Auf- und Untergang am 21.6. und 21.12.2024
für beide Städte höchstens 56 Sekunden daneben (Detroit, Aufgang 21.12.).
An Tagen ohne NOAA-Wetter trägt `quality_flags` das Flag `no_weather` statt
`NULL` — ClickHouse lässt `Array(String)` nicht in `Nullable` stehen. Dafür ist die Tabelle jetzt ein
**Gerüst** aus der Spanne der Falldaten × jeder Studienstadt, das Wetter
kommt per LEFT JOIN (Entscheid 19.11., Christian). Lokal heisst das 4'290
statt 4'272 Zeilen: Die Falldaten reichen bis zum 15.11., das Wetter bis zum
6.11.; an diesen neun Tagen je Stadt sind die Wetterspalten `NULL`, der
Sonnenstand ist gefüllt. Ein Tag ohne Sonnenstand bricht den Bau ab
(`pruefe_sonnenstand`). Das Brett »Wetter« liess Tage mit `tmax IS NULL`
schon vorher aus.

**Dashboard.** »Zeitverlauf« hat unter der Heatmap die Tafel „Tag und Nacht“:
je Stadt die Fälle (`counts_case`) in Tageslicht, Dunkelheit und „Uhrzeit
unsicher“ — dieselben Platzhalter wie in der Heatmap, Ortszeit genau 00:00:00
oder 12:00:00. Die Regel steht jetzt einmal als
`serving.dashboard.PLATZHALTER_SQL`. Dazu die Fälle je heller und je dunkler
Stunde, geteilt durch die Stunden mit und ohne Licht im Datenfenster der
Stadt (Dunkelstunden = 24 − `daylight_hours`, die Tage der Zeitumstellung
vernachlässigt), und der Dunkel-Anteil je Kategorie für die acht häufigsten.
Eine Dämmerungsklasse gibt es nicht. Ein Release mit Vertrag 8 oder älter
lädt weiter; die Tafel nennt dann den Grund.

Gemessen am lokalen Gold, Jahrgang 2024: Chicago 52,6 % hell, 41,4 % dunkel,
6,0 % unsicher, 30,6 gegen 24,9 Fälle je Stunde; Detroit 51,5 / 43,0 / 5,5 %,
9,3 gegen 8,0. Über alle Jahrgänge ist Detroits Fahrzeugdiebstahl zu 62,5 %
dunkel. Keine dieser Zahlen steht in einem Abgabedokument.

**Was nicht angefasst ist.** Die Zahl 4'272 in `ln2_konzept.md` 5.2 bleibt.
Ihr Wächter `test_dim_city_day_in_52_zaehlt_die_tage_mit_wetter` zählt jetzt
die Zeilen **mit** Wetter — bis Vertrag 8 war das dasselbe wie alle Zeilen.
`docs/platzbedarf.md` und `einstieg.html` hängen an der Entscheidung zum
Datenstand und bleiben ebenfalls. `docs/feldkatalog.md` ist neu erzeugt und
nennt damit die Zeilenzahlen des lokalen Stands vom 18.11. Notebook 34
bleibt unverändert, obwohl seine Abfrage „warme gegen kalte Tage“ jetzt eine
Gruppe `NULL` für die Tage ohne Wetter zeigt: Der Nachweis
`2026-11-14_1a77e8b` hält den Code des Notebooks per Hash fest, und die
Korrektur gehört zur nächsten Erneuerung der Nachweise (`deferred-work.md`).

**Wächter.** In `tests/gold_pipeline/test_build_gold.py`: vier Bezugswerte
(beide Städte, Sommer und Winter), der Untergang am UTC-Folgetag, die
Tageslänge, das Gerüst ohne Wetter, der Abbruch ohne Ort in `silver/place`
und keine Koordinate im Quelltext. Neu `tests/serving/test_tag_nacht.py`
(UTC-Tageswechsel, Platzhalter, 12:00:30, Summe gleich den Fällen des Bretts,
Normierung je Stunde, Kategorien, altes Release, API) und in
`tests/serving/test_wetter.py` ein Tag ohne Wetter.

**Zahlen.** 3'297 → **3'322 Tests**, Standardlauf 3'186 → **3'211**. Im
Linux-CI-Lauf hochgerechnet 3'102 → 3'127; die neuen Tests brauchen weder
Daten noch Dienste.

## 19.11.2026 · Der Platzbedarf misst auch ein Release der Konsole (Branch `platzbedarf-konsolen-release`)

Das erste Release, das die Engineering-Konsole freigab
(`approved-9d265b70…-435090e1`, 18.11.2026), liess die Hochrechnung des
Platzbedarfs abbrechen: „Keine Regel fuer 'approval.json'". Ein solches
Release trägt neben Gold, Serving und `silver/crime_offense` einen Ordner
`admin/` mit der Freigabe, der Konfiguration, mit der gebaut wurde, und dem
Impact-Bericht. Für keinen dieser Einträge stand eine Regel in
`orchestration.platzbedarf.REGEL_JE_QUELLE`, und `tools/build_platzbedarf.py`
lief auf diesem Stand gar nicht mehr. Aufgefallen ist es beim
Referenzstand-Lauf gegen das neue Release.

Jetzt hat jeder Eintrag eine Regel. Die sechs Dateien des Impact-Berichts und
`approval.json` wachsen mit den Taten: eine Zeile je geänderter Tat, je Tag
oder Monat und je Partition, nie mehr als der Bestand. `admin/config` ist
konstant. Zusammen waren es im ersten Release rund 2,7 MB von 359 MB. Die
Liste dieser Dateien stand bisher nur in der Schleife, die sie kopiert. Jetzt
ist sie eine Konstante (`platform_admin.candidates.RELEASE_ADMIN_FILES`),
und ein Test hält sie gegen die Regeln.

Die Zahlen in `docs/platzbedarf.md` ändern sich mit diesem Eintrag nicht. Das
Dokument wird aus `data/` erzeugt und steht auf dem Stand vom 12.11.; es
nachzuziehen gehört zur Entscheidung, auf welchem Datenstand die Abgabe
zählt.

**Wächter.** In `tests/orchestration/test_platzbedarf.py`:
`test_ein_release_der_konsole_wird_mitgemessen` (ein Release mit `admin/`
wird gemessen, mit den Regeln Taten und konstant) und
`test_jede_datei_der_konsole_im_release_hat_eine_regel`.

**Zahlen.** 3'295 → **3'297 Tests**, Standardlauf 3'184 → **3'186**. Im
Linux-CI-Lauf hochgerechnet 3'100 → 3'102; beide Tests brauchen weder Daten
noch Dienste.

## 18.11.2026 · Die Konsole führt Aufträge nach höchstens einer Minute aus (Branch `konsole-takt-jede-minute`)

„An Antragsteller retournieren“ wirkte erst nach rund drei Minuten. Die
Schaltfläche reiht nur einen Auftrag `git-withdraw` ein; ausgeführt wird er
vom Worker, und den startete cron auf `srv01` alle fünf Minuten. Jeder Klick,
der einen Auftrag einreiht (Pull Request anfordern, mergen, zurückziehen),
wartete deshalb bis zu fünf Minuten.

Jetzt kommt der Takt jede Minute (`deploy/cron/urbancrime.crontab`). Ein
leerer Takt dauerte am 18.11. auf `srv01` rund 3 Sekunden (Start bis Ende des
Containers); die gemeinsame Sperre mit dem Datenlauf ist damit etwa 5 % der
Zeit belegt. Der Montagslauf wartet bis zu sechs Stunden auf sie, ein Lauf von
Hand mit `flock --wait 60` ebenfalls lange genug. Ein leerer Takt schreibt
weiterhin kein Laufprotokoll. Der Worker bleibt ein Stapellauf, sein Speicher
ist nur während eines Takts belegt (FR-13). Gleich bleibt auch: ein Auftrag je
Takt, und eine belegte Sperre lässt den Takt ausfallen.

Eine fehlgeschlagene Tagessicherung versucht der Worker in jedem Takt neu,
jetzt also bis zu jede Minute statt alle fünf.

Auf `srv01` steht der Crontab nicht unter Git; die Takt-Zeile dort wird von
Hand angepasst.

**Wächter.** `test_der_takt_kommt_jede_minute` hält die fünf Zeitfelder der
Takt-Zeile und die Aussage in `ENGINEERING_KONSOLE.md` und
`storage-architektur.md`.

**Zahlen.** 3'294 → **3'295 Tests**, Standardlauf 3'183 → **3'184**. Im
Linux-CI-Lauf hochgerechnet 3'099 → 3'100; der neue Test liest nur Dateien
aus dem Repository.

## 17.11.2026 · Kibana aus der Probe zeigt den aktuellen Code (Branch `nur-kibana-aktueller-stand`)

Die Sichtprobe von FR-27 zeigte zwei Lücken, beide nicht im Code der
Strecke, sondern im Weg zu Kibana.

- **Kibana zeigte den Code von vor FR-27 und meldete „stimmt“.**
  `docker/gcp-starten.sh --nur-kibana` baute Kibana mit dem Abbild, das die
  `.env` der VM per Digest pinnte, und `serving.pruefe_stand` vergleicht nur
  das Release. Jetzt schlägt das Skript auf der VM die Marke `:aktuell` des
  Abbilds aus `PIPELINE_IMAGE` nach, wie `docker/srv01-abbild-einsetzen.sh`.
  Ist der Digest neu, sichert es die `.env` als `.env.vor-abbild-<UTC-Zeit>`,
  schreibt den Digest über eine temporäre Datei und `mv` hinein (600, root)
  und nennt alt, neu und `GIT_COMMIT` des Abbilds. Danach lädt es
  Elasticsearch und Kibana neu, auch wenn `pruefe_stand` „stimmt“ meldet.
  Gepinnt bleibt der Digest, die Marke dient nur dem Nachschlagen. Gleicher
  Digest und stimmiger Stand laden wie bisher nichts. Scheitert das Ziehen,
  etwa ohne `docker login`, bricht es vor jeder Änderung der `.env` ab. Der
  Weg mit `--env` für den Vergleich (FR-47) bleibt, wie er war.
- **Cloudflare hielt eine kaputte Fassung eines Kibana-Bundles.** Kibana
  brach über `urbancrime-kibana.datenwerft.ch` mit „Definition of plugin
  urlForwarding not found“ ab, auch im privaten Fenster, bis der Cache
  geleert war. Kibana schickt seine Bundles mit `immutable` für ein Jahr.
  `docs/intern/vorfuehrung.md` beschreibt jetzt eine Cache-Regel, die den
  Kibana-Host am Edge-Cache vorbeiführt, und das Leeren als Abhilfe. Die
  Regel richtet Christian selbst ein; aus dem Repository wird Cloudflare
  nicht verändert, und Kibana und Traefik bleiben unverändert.

**Abweichung vom Plan.** Der Plan nennt das Abbild beim Namen. Das Skript
liest es stattdessen aus `PIPELINE_IMAGE` der `.env` der VM (ohne Digest und
Marke): Der Name der Registry-Organisation steht auf der Liste von
`test_keine_srv01_namen`, und die Probe nennt keinen Server.

**Wächter.** In `tests/test_gcp_stapel.py` die vier Zeilen der I/O-Matrix
über den VM-Befehl mit falschem `sudo` (`FAKE_DIGEST`, `FAKE_PULL`,
`FAKE_COMMIT`): neues Abbild (`.env` gesetzt, gesichert, Modus 600, kein
Geheimnis in der Ausgabe, neu geladen trotz „stimmt“), gleiches Abbild und
stimmiger Stand (nichts angefasst), gleiches Abbild und neues Release
(geladen), gescheitertes Ziehen (Abbruch mit Hinweis auf `docker login`,
`.env` unverändert). Dazu im Trockenmodus: Der Abbildschritt steht nach dem
Start von Kibana und vor dem Holen des Release. Verglichen wird nur der
Digest, nicht `repo:marke@digest` als Ganzes; ein scheiterndes Lesen von
`GIT_COMMIT` bricht nichts ab. `--env` und `--nur-kibana` zusammen lehnt
das Skript ab (Exit 64): `--nur-kibana` stellte die `.env` sofort wieder
auf `:aktuell`. Vor einem Vergleich (FR-47) setzt deshalb erst wieder
`--env` den Digest von `srv01` (so auch in `.env.gcp.example`).

Noch offen: die Cloudflare-Regel einrichten und am Antwortkopf
`cf-cache-status: BYPASS` oder `DYNAMIC` prüfen; beim nächsten Start auf der
VM „unveraendert“ ablesen.

**Zahlen.** 3'286 → **3'294 Tests**, Standardlauf 3'175 → **3'183**. Im
Linux-CI-Lauf hochgerechnet 3'091 → 3'099; die acht neuen Tests brauchen
nur `bash`.

## 17.11.2026 · Jede Kibana-Kachel nennt Frage, Nenner und Ausschlüsse (Branch `fr-27-alle-kacheln`)

FR-27 verlangt, dass jedes Szenario auf dem Dashboard seine Frage, seinen
Nenner und seine Ausschlüsse nennt. Die ES|QL- und Kartenkacheln taten das
seit dem 11.10.2026; für die **18 Lens-Kacheln** in Überblick,
Datenqualität, Volltext, Zeitverlauf und Deliktstruktur war es
zurückgestellt. Jetzt gilt es für alle 25 Kacheln, und FR-27 steht in
`fr-stand.md` auf ●.

**Was dabei auffiel: Drei Kacheln hiessen „Fälle" und zählten Taten.**
„Fälle je Monat", „Fälle je Jahrgang und Stadt" und „Fälle je Deliktfamilie
und Stadt" zählten jede Zeile von `fact_offense`; der Lens-Zustand trug
`"query": ""`. Sie filtern jetzt `counts_case: true` (Entscheid Christian,
17.11.2026). Gemessen am lokalen
Elasticsearch (Release `2026-11-10T13-47-23Z`), Jahrgang 2024 nach `reporting_city`:
Detroit **80'248 Fälle** statt 86'236 Taten, Chicago 259'656 statt 259'686.

- **Die Prüfung ist eine für alle Arten.** `Tafel._pruefe_fr27` lässt keine
  Kachel ohne Frage, Nenner und Ausschluss entstehen. Eine reine Zählung
  nennt als Nenner „keiner, eine absolute Zahl" und daneben den Vorbehalt,
  dass erst die Rate die Städte vergleichbar macht. Ein Anteil nennt das
  Ganze, auf das er sich bezieht. Der Ring zeigt zum Beispiel die Delikte
  der 8 häufigsten Familien.
- **Jeder Lens-Ausschluss hat einen Beleg**, wie bei ES|QL in der Abfrage.
  Neu ist dafür ein KQL-Filter je Kachel (`Tafel.filter`), der im Lens-Zustand
  steht und nicht als Panel-Filter. Erlaubt ist nur die Form `feld: wert`,
  weil sie sich exakt als Elasticsearch-Abfrage nachrechnen lässt. Hat eine
  Kachel keinen Filter, nennt sie, was ihre Eimer weglassen: Zeilen ohne den
  gruppierten Wert und bei `terms` alles jenseits der obersten N. Die Zahl N
  steht im Text.
- **Delikte bleiben Delikte.** Überblick, Datenqualität und Volltext zeigen
  den Datenbestand und bleiben auf der Tatebene. Dasselbe gilt für die
  NIBRS-Codes in der Deliktstruktur. Diese Kachel heisst jetzt „… (alle
  Delikte)", und alle diese Kacheln sagen es im Vorbehalt.
- **Der Jahrgang ist das lokale Tatdatum.** „Fälle je Jahrgang" teilte bisher
  nach dem UTC-Jahr von `occurred_at_utc`. Für 2024 landeten dabei 179
  Chicagoer Fälle von Silvesterabenden in 2025. Die Kachel gruppiert jetzt
  nach `date`, wie `dim_date`. Ein Vorbehalt nennt die Grenze: Kibana teilt
  in der Zeitzone des Browsers, und westlich von UTC fiele der 1. Januar ins
  Vorjahr.
- **Warum die Kachel nicht die Zahl der Startseite zeigt.** Die Startseite
  nennt 251'482 und 79'614. Sie zählt nur Fälle in Tracts der Stadt, die
  Kachel zählt nach `reporting_city`. Das steht als Vorbehalt an der Kachel.
- **Anteile je Deliktart bleiben auf der Tatebene.** „Anteil je Stadt" in der
  Deliktstruktur filtert nicht nach Fällen, wie E5 es für Anteile je
  Deliktart verlangt: Nur auf der Tatebene addieren sich Kategorien. Der
  Plan sah zuerst die Fallebene vor; Christian hat das am 17.11.2026
  zurückgenommen. Die Kachel sagt im Vorbehalt, dass Detroits Säule auch die
  weiteren Delikte eines Falls enthält.
- **Absolute Zahlen sagen es, bei jeder Art.** Auch die beiden
  ES|QL-Zählungen („Tracts ohne Einwohner", die Heatmap) tragen jetzt den
  Vorbehalt, dass erst die Rate die Städte vergleichbar macht.
- **Ein Beleg ist nie leer, und bei Lens ist er gleich, nicht enthalten.**
  Ein leerer Beleg galt vorher als vollzogen, weil `"" in text` immer wahr
  ist; `Ausschluss` lehnt ihn jetzt ab. Bei Lens muss der Beleg genau ein
  Filterteil, ein Eimerbeleg, die gezählte Spalte oder das Zeitfenster sein.
  Eine Teilzeichenkette wie `counts` genügt nicht mehr.

**Wächter.** `test_jede_kachel_nennt_frage_nenner_und_ausschluesse` gilt
jetzt für alle Kacheln; bisher hielt er für Lens die Rückstellung fest. Neu
sind: Bautests für Lens ohne Frage, Nenner oder Ausschluss, für einen
Ausschluss ohne Beleg, für einen leeren Beleg, für einen Lens-Beleg, der nur
als Teilzeichenkette passt, und für einen Eimer ohne Grösse im Text;
`test_jede_kachel_die_faelle_nennt_zaehlt_faelle`;
`test_jede_absolute_zahl_sagt_dass_erst_die_rate_vergleicht` über alle Arten.
Der Lens-Zweig des FR-27-Wächters leitet die erwarteten Belege selbst aus
Filter und Eimern her und nicht aus dem geprüften Code;
`test_eine_lens_kachel_zaehlt_keine_rate`, weil der Vintage-Hinweis für 2025
und 2026 nur an Raten hängt. Gegen ein lokales Elasticsearch laufen
`test_jede_gefilterte_kachel_zaehlt_wie_ihre_gegenrechnung` (die drei
Fälle-Kacheln und „Anteil je Stadt" gegen von Hand geschriebenes ES|QL) und
`test_faelle_je_jahrgang_2024_entspricht_der_esql_rechnung`. Ohne
Elasticsearch überspringen sie sich selbst.

Noch offen ist die Sichtprobe in Kibana: `docker/gcp-starten.sh --nur-kibana`
starten und „Fälle je Jahrgang" für 2024 gegen die ES|QL-Rechnung ablesen.

**Zahlen.** 3'161 → **3'286 Tests**, Standardlauf 3'050 → **3'175**. Im
Linux-CI-Lauf ohne Elasticsearch **hochgerechnet** 2'971 → 3'091, weil fünf
der 125 neuen Tests Elasticsearch brauchen; gemessen ist das nicht, es ist am
PR-Lauf zu bestätigen.

## 16.11.2026 · Die Startseite sieht aus wie das Dashboard (Branch `startseite-wie-dashboard`)

Die Startseite (`docs/einstieg.html`, auf srv01 `urbancrime-start`) hatte eine
eigene Gestaltung: Serifen-Überschriften in IBM Plex von Google Fonts,
Petrol-Akzent, eckige Kästen. Jetzt trägt sie die des Dashboards: denselben
dunkelblauen Kopf mit Logo, „Urban Crime · Start“ und rechts eine Plakette
mit der Release-Kennung, die Systemschrift, den grauen Grund, weisse,
abgerundete Karten, blaue Knöpfe. Inhalt, Zahlen, Abschnitte und Verweise
beider Fassungen (`lokal`/`server`) sind unverändert.

- **Eine Quelle für die Farben.** `serving.build_einstieg` liest den
  `:root`-Block aus `serving/dashboard/static/dashboard.css` und das Logo aus
  `index.html` (über `importlib.resources`) und setzt beide ein. Ändert das
  Dashboard eine Farbe, trägt die nächste Startseite sie mit; ein Wächter hält
  jede Farbvariable gegen die Seite.
- **Keine Webschriften mehr.** Die Seite lädt nichts von aussen und verweist
  nicht auf `/static/` (nginx liefert sie aus einem anderen Host aus). Damit
  fällt die einzige Ausnahme im FR-44-Wächter (`fonts.googleapis.com`) weg.
- Die Plaketten heissen `plakette` statt `marke` — `marke` ist im Kopf des
  Dashboards Logo und Name. Der Wächter „keine Zustandsmarke bei den Diensten“
  prüft beide Namen.
- Auf 360 px gibt es keinen waagrechten Bildlauf; die Tabellen scrollen in
  ihrem Rahmen.

Sichtprobe nebeneinander am 16.11.2026 bei 1280 und 360 px (die Startseite
lokal als Datei, das Dashboard gegen die lokalen Daten): Kopf, Farben und
Karten stimmen überein.

**Zahlen.** 3'156 → **3'161 Tests**, Standardlauf 3'045 → **3'050**, im protokollierten Linux-CI-Lauf 2'966 → **2'971**.

## 16.11.2026 · Die ganze Dauer des Montagslaufs ist gemessen (Branch `fr-16-ganze-dauer`)

Am 14.11.2026 liess sich die Dauer eines Delta-Laufs nur bis zur letzten
Python-Logzeile ablesen (4,7 bis 5,1 min); Drift und Sicherungssatz danach
trugen keinen Zeitstempel. Seitdem stempelt `srv01-datenlauf.sh` Beginn und
Ende. Der erste so gestempelte Lauf, Montag 16.11.2026:

| Abschnitt | Zeit | Dauer |
| --- | --- | ---: |
| Beginn (`delta run started`) | 04:30:01 | |
| `run_all`, 41 Stufen, Release `2026-11-16T03-35-10Z` | | 306 s |
| Drift und Sicherungssatz (189,1 MB geholt, das vorige Release entfernt) | | rund 1 min |
| Ende (`run ended with exit 0`) | 04:36:12 | **6 min 11 s** |

Nachgefasst wurde nicht; jede Quelle kam beim ersten Versuch. Bis zum
frühesten Restore-Test am Monatsersten (05:00) bleiben knapp 24 Minuten.
Die Entscheidung vom 14.11. (am Ersten nicht nachfassen) bleibt die Grenze
für den Fall mit einer ausgefallenen Quelle. Nachgetragen in `fr-stand.md`
(FR-16) und `storage-architektur.md` Abschnitt 16.

**Zahlen.** Tests unverändert (3'156).

## 15.11.2026 · Kibana über srv01 ist im Browser belegt, die Handgriffe stehen in einer Datei (Branch `vorfuehrung-kibana`)

Zweite Probe am Abend des 15.11.2026, mit der Grenze von 256 MiB:
`docker/gcp-starten.sh --nur-kibana` war nach **2 min 44 s** fertig. Das
Release lag schon in Cloud Storage, `pruefe_stand` meldete „stimmt“, und das
Laden wurde übersprungen. Christian hat Kibana über
`https://urbancrime-kibana.datenwerft.ch` geöffnet und die Dashboards
angesehen. Solange die VM lief, antwortete Traefik 390-mal mit 200 und nie
mit 502. Der Tunnel lag in der Spitze bei 77,8 von 256 MiB, ohne Neustart.
Die drei 403 im Log sind Kibanas interne Abfragen für Produkthinweise
(`intercepts`); die Dashboards betreffen sie nicht.

- **`docs/intern/vorfuehrung.md`** (neu): Kibana starten, prüfen und stoppen,
  der Rückfallweg ohne `srv01` (`ssh -L 5601`), Dauer und Kosten. Den Ablauf
  der Vorführung selbst (FR-62 bis FR-65) gibt es noch nicht; er gehört
  dorthin. Verwiesen aus `docs/README.md` und `storage-architektur.md`
  Abschnitt 17.
- **`gcp-starten.sh` nennt den nächsten Abendstopp.** Bisher stand fest „stoppt
  um 20:00“, auch nach dem Start um 20:49, der bis zum nächsten Abend lief.
  Jetzt „heute“ oder „erst morgen“, gelesen aus `GCP_ABENDSTOPP`.

**Zahlen.** 3'153 → **3'156 Tests**, Standardlauf 3'042 → **3'045**, im protokollierten Linux-CI-Lauf 2'963 → **2'966**.

## 15.11.2026 · Der Kibana-Tunnel hat eine gemessene Grenze (Branch `kibana-tunnel-grenze`)

Die erste Probe von `urbancrime-kibana.datenwerft.ch` am Abend des 15.11.2026
zeigte im Browser „Elastic did not load properly“. Traefik meldete für einen
Teil der Dateien des ersten Ladens 502 nach rund 7 s, und der Tunneldienst
startete einmal neu (`RestartCount 1`). Die Ursache war die Grenze: Die
128 MiB waren lokal geschätzt, an einem einzelnen gcloud-Aufruf. Auf `srv01`
gemessen braucht der Tunnel im Leerlauf 57–59 MiB, und wenn Kibana beim
ersten Laden rund 80 Dateien gleichzeitig holt, in der Spitze **139,7 MiB**.
Um 19:43:45 stand er bei 127,8 MiB, genau in der Sekunde mit den 502.

Mit vorübergehend 512 MiB (`docker update`) kam derselbe Seitenaufruf dreimal
vollständig durch, ohne Neustart. Die Grenze steht jetzt auf **256 MiB**, die
Spitze mal 1,8. Direkt am Tunnel, ohne Traefik, kamen 96 gleichzeitige kleine
Anfragen alle durch. Was die Spitze treibt, sind die grossen Bündel.

Bestätigt hat die Probe ausserdem:
- `--nur-kibana` hat das neuere srv01-Release `2026-11-14T09-09-47Z` erkannt,
  kopiert, eingesetzt und geladen (vorher stand der Probenstand vom Mittag
  da). `pruefe_stand` danach: Gold, Elasticsearch, Kibana „stimmt“.
- Kibana über den Tunnel aus dem Netz `proxy`: `/api/status` 200 in 0,2 s.
- Das Tunnelkonto auf Port 22: IAP antwortet `4033: 'not authorized'`.

**FR-13 nachgerechnet:** 640 + 160 + 32 + 256 = **1'088 MiB** dauernd, mit
dem grösseren Zeitweiligen **2'368 von 4'325 MiB**.

**Zahlen.** Tests unverändert (3'153).

## 15.11.2026 · Kibana aus Google Cloud ist über srv01 beschrieben (Branch `gcp-kibana-ueber-srv01`)

Kibana und Elasticsearch passen seit dem 1.11.2026 nicht mehr ins
Speicherbudget von `srv01` (C-9). In der Probe-VM laufen sie, waren dort aber
nur über `ssh -L` erreichbar, und der Start fuhr den ganzen Stapel samt
Dashboard hoch. Entscheid Christian vom 15.11.2026: ein IAP-Tunnel von
`srv01` auf Port 5601 der VM, nicht SSH mit fester IP und nicht ein
Rücktunnel; der Tunneldienst läuft dauernd, und gezeigt wird das aktuelle
Release von `srv01`. **Beschrieben und getestet, noch nicht ausgeführt** —
kein Aufruf gegen Google Cloud, `srv01` oder GHCR in dieser Arbeit.

- **`docker/gcp-starten.sh --nur-kibana`**: startet die VM, kopiert das
  aktuelle Release mit `tools/kopiere_release.py` (`quelle.env` →
  `hmac.env`), stoppt auf der VM das Dashboard (es käme nach einem vollen
  Start mit `unless-stopped` bei jedem Boot wieder), startet nur
  `elasticsearch` und `kibana` und setzt **immer zuerst** mit `holen aktuell
  --einsetzen` das Release ein — `pruefe_stand` misst gegen das lokal
  eingesetzte Release in `arbeitsdaten` und sähe ein neueres im Eimer sonst
  nicht. Erst danach entscheidet `pruefe_stand`: Stimmt der Stand, entfallen
  `load_elasticsearch` (4,5 Minuten) und `build_kibana`. Fehlt das Release,
  bricht es mit Hinweis ab, und die VM läuft weiter. Die Schlussausgabe nennt
  nur Kibana (`-L 5601` und `https://urbancrime-kibana.datenwerft.ch`).
- **`tools/kopiere_release.py --release aktuell`**: prüft vor jedem Holen,
  dass keine Datei des Release im Ziel anders liegt (sonst Abbruch, nichts
  geschrieben). Liegt `release.json` dort byteweise gleich, genügt die Grösse
  je Datei — ein zweiter Aufruf lädt nur zwei JSON-Dateien; sonst wird jede
  Datei gleicher Grösse gehasht. Dann holt es mit `storage.release.hole` gegen `release.json`
  geprüft in ein Temporärverzeichnis, publiziert es mit
  `storage.release.publiziere` und legt im Ziel `AKTUELL.json` um.
  Identische Dateien überspringt es, derselbe Eimer wird abgelehnt,
  `--trocken` prüft nur.
- **`docker/gcp-aufbauen.sh`**: eine zweite Firewall-Regel
  `urbancrime-probe-kibana-iap` (`tcp:5601` nur aus `35.235.240.0/20`) und
  das Tunnelkonto `urbancrime-probe-tunnel` mit genau zwei Rollen:
  `roles/iap.tunnelResourceAccessor` mit der Bedingung
  `destination.port == 5601` (im Projekt, weil `gcloud` die Rolle nicht auf
  einer einzelnen Tunnel-Instanz setzt) und `roles/compute.viewer` auf der
  VM. Sein Schlüssel geht nach
  `~/.config/urbancrime-probe/tunnel-schluessel.json` (600), nie auf den
  Bildschirm. `gcp-abbauen.sh` nimmt Regel, Rolle und Konto mit; die Rolle
  auch dann, wenn das Konto schon fehlt, und ebenso eine Bindung
  `deleted:serviceAccount:…?uid=…`.
- **`docker-compose.gcp.yml`**: Kibana bindet `5601:5601` statt
  `127.0.0.1:5601`, damit der Tunnel es erreicht; das Dashboard bleibt an
  `127.0.0.1`.
- **`docker-compose.srv01.yml`**: ein Dienst `kibana`, der **kein** Kibana
  ist. Er läuft im gcloud-Abbild `google-cloud-cli:592.0.0-alpine`, per
  Digest des Multi-Arch-Index gepinnt (am 15.11.2026 abgelesen), und startet
  [`docker/srv01-kibana-tunnel.sh`](../../docker/srv01-kibana-tunnel.sh):
  Schlüssel aus `GCP_TUNNEL_SCHLUESSEL` (base64, `.env`) ins tmpfs, dorthin
  auch die gcloud-Konfiguration, dann `exec gcloud compute start-iap-tunnel
  … --local-host-port=0.0.0.0:5601 --iap-tunnel-disable-connection-check`.
  Fehlt der Schlüssel, endet der Container mit dem Namen der Variable.
  `CLOUDSDK_CORE_DISABLE_FILE_LOGGING=true`: keine Protokolldateien im
  kleinen tmpfs.
  `read_only`, `cap_drop: ALL`, `no-new-privileges`, rotierende Protokolle,
  Labels nach dem Muster des Dashboards. Die Route `urbancrime-kibana` wird
  damit wiederverwendet statt entfernt (C-9).
- **Die Grenze: 128 MiB**, lokal gemessen am 15.11.2026: Spitze 59 MiB je
  gcloud-Aufruf im selben Abbild, ohne Anmeldung. Der laufende Tunnel ist auf
  `srv01` nachzumessen. Im selben Abbild lokal nachgestellt: `read_only`,
  tmpfs und `cap_drop: ALL` tragen das Skript bis zur Anmeldung bei Google.
- **FR-13 nachgerechnet:** 640 + 160 + 32 + 128 = **960 MiB** dauernd, mit
  dem grösseren Zeitweiligen **2'240 von 4'325 MiB**.
- `.env.example` nennt `GCP_TUNNEL_SCHLUESSEL`.
- `docs/bilder/architektur-kontext.svg` neu gebaut: 15 statt 14 Werkzeuge unter `tools/`.

Neu bewacht: in `tests/test_gcp_stapel.py` die zweite Regel, die beiden Rollen
des Tunnelkontos samt Bedingung (keine Rolle, mit der es SSH öffnen könnte),
der Schlüssel mit Modus 600 und nie in der Ausgabe, `--nur-kibana` im
Trockenmodus und gegen das falsche `gcloud` (kopiert nach dem Start, ohne
Release Abbruch ohne Stopp), der Befehl auf der VM gegen ein falsches `sudo`
(erster Start spielt ein, zweiter nicht) und der Abbau. In
`tests/test_srv01_compose.py` der Tunneldienst: kein Elastic-Abbild, Digest,
tmpfs, nur `proxy`, das Skript gegen ein falsches `gcloud`; der Test
„Elasticsearch und Kibana nie auf srv01" heisst jetzt „Elasticsearch nie,
Kibana nur als Tunnel". Dazu `tests/test_kopiere_release.py`.

**Offen, in dieser Reihenfolge, jeder Schritt nach Freigabe:**
`gcp-aufbauen.sh` (legt Regel und Konto an), Schlüssel nach `srv01`,
Einsetzen, `--nur-kibana`, Aufruf über die URL, Speicher des Tunnels messen.

**Zahlen.** 3'125 → **3'153 Tests**, Standardlauf 3'014 → **3'042**, im protokollierten Linux-CI-Lauf 2'935 → **2'963**.

## 15.11.2026 · In Google Cloud ergibt dasselbe Bronze dieselben Tabellen (Branch `fr-44-47-google-cloud`)

FR-44 („der Wechsel der Zielumgebung ist Konfiguration, kein Code") steht auf
◐, FR-47 („die Portierung wird einmal trocken belegt") ist zurückgestellt.
Christian will beide belegt, mit einem ganzen Stapel samt Elasticsearch und
Kibana in Google Cloud, Projekt `urbancrime`, Region `europe-west6` (Zürich).
Der Stapel ist am 15.11.2026 einmal gelaufen; der Beleg steht am Ende des
Eintrags. FR-44 und FR-47 stehen damit auf ●.

- **`docker-compose.gcp.yml`**: Pipeline (Stapellauf), Dashboard,
  Elasticsearch 8.19.22 und Kibana 8.19.22. Die beiden fremden Abbilder sind
  per Digest des Multi-Arch-Index gepinnt (am 15.11.2026 abgelesen), das
  eigene kommt ohne Vorgabe aus `PIPELINE_IMAGE`: derselbe Digest wie auf
  `srv01`, damit der Vergleich einer der Umgebung ist und nicht einer zweier
  Bauten. Die Grenzen sind die auf `srv01` gemessenen, zusammen 4'736 MiB auf
  8 GB. Ports nur an `127.0.0.1` der VM, Dashboard und Kibana; kein Traefik,
  kein externes Netz. Die Pipeline trägt dieselben DuckDB-Grenzen wie auf
  `srv01`.
- **`.env.gcp.example`**: was gegenüber `srv01` anders ist, ohne Werte.
  `S3_ENDPOINT=storage.googleapis.com`, HMAC-Schlüssel, Eimer, und
  `AWS_REQUEST_CHECKSUM_CALCULATION=when_required` samt
  `AWS_RESPONSE_CHECKSUM_VALIDATION`. botocore setzt seit 1.36 nachgestellte
  CRC32-Prüfsummen, die die XML-Schnittstelle von Cloud Storage nicht
  annimmt. **Gemessen am 15.11.2026** mit botocore 1.43.93: Mit der Vorgabe
  `when_supported` lehnt Cloud Storage ein `PutObject` mit
  `SignatureDoesNotMatch` ab, mit `when_required` geht es durch. Die beiden
  Zeilen bleiben.
- **`docker/gcp-aufbauen.sh`**, `gcp-starten.sh`, `gcp-stoppen.sh`,
  `gcp-abbauen.sh`, dazu `gcp-gemeinsam.sh` (Namen, Vorgaben, Trockenmodus)
  und `gcp-startup.sh` (Startskript der VM: `vm.max_map_count`, Docker aus
  den Ubuntu-Paketen, das Repository nach `/opt/urbancrime`, bei **jedem**
  Start geholt und vorgespult). Den Zweig setzt `gcp-starten.sh --zweig` als
  Metadatum der VM; bis `docker-compose.gcp.yml` auf `main` liegt, ist das
  `fr-44-47-google-cloud`. Der Aufbau legt
  an: ein eigenes Netz mit einer einzigen Regel (SSH aus dem IAP-Bereich),
  den Eimer ohne Versionierung und mit `--soft-delete-duration=0`, ein
  Dienstkonto mit Rechten nur auf dem Eimer (Bindung und Schlüssel mit
  Wiederholung, weil IAM ein neues Konto erst nach Sekunden zeigt), dessen
  HMAC-Schlüssel nach `~/.config/urbancrime-probe/hmac.env` (600, nie auf
  dem Bildschirm; ein neuer, wenn keiner `ACTIVE` ist oder die Datei fehlt), den
  Abendstopp um 20:00 Europe/Zurich samt der Rolle, ohne die ein Zeitplan
  nichts stoppt, die VM (`e2-standard-2`, 30 GB, ohne Dienstkonto, am Ende
  gestoppt) und ein Budget über 60 $ mit Schwellen bei 15, 30 und 45 $.
  Das Budget zählt **ohne** Gutschriften, sonst stünde der Verbrauch mit dem
  Studienguthaben bis zum letzten Dollar auf null. Jeder Schritt fragt zuerst,
  ob es die Ressource schon gibt; `--trocken` zeigt nur, was geschähe. Der
  Abbau löscht nur, wenn die Projekt-ID eingetippt oder mit `--bestaetige`
  genannt wird, und nimmt dann auch die Rolle des Compute-Dienstagenten und
  `~/.config/urbancrime-probe/` mit. `gcp-starten.sh --env` verlangt für
  `PIPELINE_IMAGE` einen `@sha256:`-Digest; `gcp-stoppen.sh` hält nur
  `TERMINATED` für gestoppt (eine `SUSPENDED`-VM zahlt weiter).
- **Wo die Schlüssel liegen** (Entscheid vom 15.11.2026, nach der Review):
  unter `~/.config/urbancrime-probe/`, Modus 600, nie im
  Repository-Verzeichnis. `hmac.env` (vom Aufbau) beschreibt den Eimer in
  Cloud Storage, `quelle.env` (von Hand, nur lesend) den Eimer, gegen den
  verglichen wird, `vm.env` (aus `.env.gcp.example`) geht mit
  `gcp-starten.sh --env` auf die VM. Die beiden Werkzeuge nehmen
  `quelle.env` und `hmac.env` als Vorgabe.
- **`tools/vergleiche_releases.py`**: der Vergleich für FR-47. Er liest je
  Seite nur `release.json` aus dem Eimer, den eine eigene `.env`-Datei
  beschreibt, und stellt je Gold- und Serving-Tabelle Abdruck und SHA-256
  nebeneinander. Ein abweichender Abdruck oder eine fehlende Tabelle ergibt
  Exit 1. Abweichende Bytes bei gleichem Abdruck sind ein Befund mit dem
  Grund, der sich aus den Manifesten ablesen lässt, sonst „nicht erklärt".
  Ein Eimer gegen sich selbst wird abgelehnt.
- **`tools/kopiere_laeufe.py --release <id>`**: der Kopierschritt davor. Er
  liest `release.json` und jedes Manifest im Release aus dem Quelleimer,
  sammelt die Läufe aus ihrer Herkunft (`*_bronze_runs`, Einträge mit
  `run_id`; Raw nur, wenn die Herkunft es nennt), sucht ihre Verzeichnisse
  `run_<id>` unter `bronze/` und kopiert je Lauf alle Objekte, Manifest
  zuletzt. Gleiche Objekte im Ziel überspringt er, abweichende lässt er
  liegen und bricht ab; gelöscht wird nie, derselbe Eimer wird abgelehnt,
  `--trocken` zeigt nur. Die Herkunft nennt **nicht** jeden Lauf, den der
  Lauf liest (siehe Befund 1 unten); für Referenzquellen ergänzt das
  Werkzeug deshalb je Partition ohne genannten Lauf den jüngsten fertigen.
- `.gitignore` hält jetzt auch `.env.*` heraus, ausser den beiden Vorlagen,
  falls doch eine im Repository-Verzeichnis landet.
- `docs/bilder/architektur-kontext.svg` neu gebaut: 14 statt 12 Werkzeuge unter `tools/`.

Neu bewacht: `tests/test_gcp_stapel.py` (Compose, Skripte im Trockenmodus und
gegen ein falsches `gcloud`, das jeden Aufruf protokolliert: ohne Projekt
oder Abrechnung kein `create`, ein zweiter Aufbau legt nichts doppelt an,
Abbau ohne Bestätigung ohne einen Löschbefehl; dazu der FR-44-Wächter, der
unter `src/` nach `gcp`, `gcs` und `google` in Zeichenketten und Bezeichnern
sucht, mit einer Ausnahme für die Webschriften der Startseite; die Vorlage und
die Compose-Variablen in beiden Richtungen, sodass `S3_USE_SSL`, das keinen
Container erreichte, herausgefallen ist), `tests/test_vergleiche_releases.py`
und `tests/test_kopiere_laeufe.py`.

**Der Beleg (15.11.2026).** Bronze aus dem srv01-Release
`2026-11-14T09-09-47Z`, 74 Läufe, 148 Objekte, nach Cloud Storage kopiert;
auf der VM dasselbe Pipeline-Abbild wie auf `srv01`
(`sha256:254762531db3…`), dann `run_all --ohne-ingestion --jahre 2021-2026`,
`release holen aktuell --einsetzen`, die beiden Lader und `pruefe_stand`.

| Schritt | Dauer | Ergebnis |
| --- | ---: | --- |
| Stapel hochfahren (Abbilder ziehen, alle drei Dienste gesund) | 3 min 48 s | Dashboard, Elasticsearch, Kibana |
| `run_all --ohne-ingestion` | 3 min 22 s | 16 Stufen, Release `2026-11-15T13-22-32Z`, 29 Dateien, 184,6 MB |
| `load_elasticsearch` | 4 min 26 s | 8 Aliase, `fact_offense` 1'889'775 Zeilen |
| `build_kibana` | 2 s | 36 Objekte, 7 Dashboards |
| `pruefe_stand` | 3 s | Gold, Elasticsearch, Kibana: „stimmt" |

`tools/vergleiche_releases.py` gegen das srv01-Release: **13 von 13
Tabellen mit gleichem Eingabe-Abdruck, 12 davon byteweise gleich**, dieselbe
Abdeckung. Die eine ist `serving/source_movement`: 113'745 Zeilen auf
`srv01`, 0 in Cloud Storage. Sie vergleicht aufeinanderfolgende
Bronze-Schnappschüsse derselben Quelle, und kopiert war je Partition nur der
Lauf des Release – kein Paar, keine Bewegung. Das liegt an der Teilkopie,
nicht an der Umgebung. Dashboard und Kibana über `ssh -L` von Christian
angesehen.

Was sich gegenüber `srv01` in der `.env` unterscheidet, und nur das:
`S3_ENDPOINT=storage.googleapis.com`, `S3_BUCKET`, die HMAC-Schlüssel,
`AWS_REQUEST_CHECKSUM_CALCULATION` und `AWS_RESPONSE_CHECKSUM_VALIDATION`
(beide `when_required`), ein eigener `XPACK_ENCRYPTEDSAVEDOBJECTS_ENCRYPTIONKEY`.
**Am Code unter `src/` brauchte Cloud Storage nichts** (FR-44).

Zwei Befunde, beide generisch gelöst und je mit Test:

1. **Das Release nennt nicht jeden Lauf, den `run_all` liest.** Gold nennt
   `tiger_place` nur für Vintage 2024 (`RATENJAHR`), Silver baut aber jeden
   Vintage; der erste Lauf brach bei `silver · place_2021` ab.
   `kopiere_laeufe` ergänzt jetzt je Partition einer Referenzquelle
   (`bronze/dataset=…`) ohne genannten Lauf den jüngsten fertigen – sechs
   Läufe. Die Stadtdaten bleiben aussen vor: Dort ist jede Partition ein
   eigener Lauf, und die Regel holte alte Läufe, die Silver nie liest.
2. **Auf einem frischen Datenträger fehlte `duckdb-tmp`.**
   `silver · crime_offense` legt seine Baudatenbank mit
   `TemporaryDirectory(dir=…)` im Auslagerungsverzeichnis an, und das legt
   das Elternverzeichnis nicht an. Auf `srv01` lag es aus früheren Läufen.
   Der Bau legt es jetzt selbst an. Für die Probe selbst wurde es auf der VM
   von Hand angelegt, weil dort das gepinnte srv01-Abbild lief; der Fix
   kommt mit dem nächsten Abbild. Ein Neuaufbau von `srv01` wäre am selben
   Punkt gescheitert.

Dazu ein Hinweis in `gcp-starten.sh`: `orchestration.vorpruefung` verlangt
`CENSUS_API_KEY`, den ein Lauf ohne Ingestion nicht braucht; sie steht dort
nicht mehr als Schritt.

**Kosten.** Die VM lief 43 Minuten (13:03–13:46 UTC, e2-standard-2, etwa
0,07 $), dazu eine Minute beim Aufbau; Disk (30 GB) und Eimer (793 MiB)
liegen weiter, zusammen unter 2 $ im Monat. Gestoppt mit `gcp-stoppen.sh`.

**Zahlen.** 3'012 → **3'125 Tests**, Standardlauf 2'901 → **3'014**, im protokollierten Linux-CI-Lauf 2'822 → **2'935**.

## 14.11.2026 · Nichts im Abbild setzt srv01 voraus (Branch `fr-46-abbild-ohne-srv01`)

FR-46 stand auf ◐ „nicht geprüft". Die Prüfung fand vier Annahmen im Code,
der ins Abbild geht, und keine davon fiel auf `srv01` auf, weil sie dort
stimmen:

1. `storage.config` hatte die Vorgabe `S3_ENDPOINT=s3.datenwerft.ch`. Ein
   Lauf in `s3` oder `hybrid` ohne Endpunkt griff still auf den Eimer von
   `srv01` zu. **Jetzt gibt es keine Vorgabe mehr**: `s3` und `hybrid`
   ohne `S3_ENDPOINT` ergeben `StorageConfigError` mit dem Namen der
   Variable, `local` braucht ihn nicht.
2. Die Fassung `server` der Startseite (`serving.build_einstieg`) hatte
   die Hostnamen `urbancrime-<dienst>.datenwerft.ch` und die Befehle mit
   `docker-compose.srv01.yml` und `docker/srv01-datenlauf.sh` fest im Code.
   Jetzt kommen sie aus `EINSTIEG_ADRESSMUSTER`, `STAPEL_COMPOSE` und
   `STAPEL_DATENLAUF`. `docker-compose.srv01.yml` setzt die drei Werte
   den Diensten `pipeline` und `worker`. Fehlt einer, bricht der Bau mit
   Exit 1 ab und nennt ihn. Mit den Werten aus der Beschreibung ist die
   Serverseite **byte-gleich** zur vorigen (lokal verglichen an einem
   erfundenen Release). Die Fassung `lokal` liest keinen der drei Werte,
   `docs/einstieg.html` bleibt unverändert.
3. Die Abhilfetexte von `serving.pruefe_stand` zum Dashboard nannten
   `docker-compose.srv01.yml`.
4. Die Meldung der Vorprüfung nannte `srv01`. Beide nennen jetzt
   `STAPEL_COMPOSE`, wenn es gesetzt ist, und sonst nur `docker compose`.

Kommentare und Docstrings, die `srv01` als Beispiel oder Geschichte nennen,
bleiben stehen. Sie setzen nichts voraus.

**Vor dem Einsetzen auf `srv01` zu prüfen:** `docker-compose.srv01.yml`
reicht `S3_ENDPOINT` ohne Wert aus der `.env` des Stapels durch. Steht er
dort nicht, lief `srv01` bisher über die Vorgabe und bricht mit diesem
Stand ab, mit einer Meldung, die `S3_ENDPOINT` nennt. Nach dem Einsetzen
die ausgelieferte Startseite mit der vorigen vergleichen (`diff`).

Neu bewacht: `tests/test_abbild_ohne_srv01.py` durchsucht die Zeichenketten
in `src/crime/**/*.py` und `docker/jupyter_server_config.py` (ohne Docstrings
und Kommentare) und die Anweisungen beider Dockerfiles nach `srv01`,
`datenwerft`, `/srv/` und `urbancrime-`. Zwei Selbsttests prüfen, dass er
ein Literal mit Zeile findet und Docstrings und Kommentare übergeht. Dazu
kommen die Matrix in `tests/storage/test_config.py` (s3/hybrid ohne
Endpunkt, local ohne) und in `tests/test_einstieg.py`: Fehlt einer der drei
Werte, endet der Aufruf mit Exit 1, ohne zu schreiben. Ein Muster ohne
`{dienst}` gilt als Fehler. Eine fremde Umgebung ergibt eine Seite ohne
`srv01`. Die Tests der Serverfassung lesen ihre Werte aus
`docker-compose.srv01.yml` selbst. Die Abhilfetexte prüfen
`test_die_abhilfe_nennt_den_stapel_aus_der_umgebung` und
`test_die_meldung_nennt_den_stapel_aus_der_umgebung`. FR-46 steht in
`fr-stand.md` auf ● (42 erfüllt, 11 teilweise).

**Zahlen.** 2'988 → **3'012 Tests**, Standardlauf 2'877 → **2'901**, im protokollierten Linux-CI-Lauf 2'798 → **2'822**.

## 14.11.2026 · Die Dauer der Montagsläufe ist gemessen (Branch `fr-16-laufdauer`)

FR-16 verlangt, dass der Datenlauf nicht mit der Wartung auf `srv01`
zusammentrifft. Gelöst und bewacht war der gemeldete Fall: Der Volllauf
liegt auf dem zweiten Montag, nie auf einem Monatsersten. Offen war, ob ein
**Delta**-Lauf, der montags um 04:30 beginnt, über den Restore-Test am
Monatsersten (05:00) hinausläuft.

**Gemessen am 14.11.2026** aus `logs/scheduled-pipeline.log` auf `srv01`.
Die Python-Logzeilen stehen in UTC und sind hier in Ortszeit
(Europe/Zurich) umgerechnet:

| Lauf | Art | Beginn → letzte Logzeile | Dauer |
| --- | --- | --- | ---: |
| Mo 19.10. | Delta | 04:30 → 04:34 | 4,7 min |
| Mo 26.10. | Delta | 04:30 → 04:35 | 5,1 min |
| Mo 2.11. | Delta | 04:30 → 04:34 | 4,7 min |
| Mo 12.10. | Voll (2. Montag) | 04:30 → 05:01 | 31,1 min, gescheitert |
| Mo 9.11. | Voll (2. Montag) | 04:30 → 04:48 | 18,7 min, gescheitert |
| Di 10.11. | Voll, von Hand | 13:59 → 14:47 | 47,2 min |

Die Wartung kommt aus systemd-Timern (`systemctl cat`): `srv01-backup`
täglich 02:30 mit `RandomizedDelaySec=30m`, `srv01-repository-check`
sonntags 04:00 mit 1 h, `srv01-restore-test` am Monatsersten 05:00 mit 1 h;
zuletzt lief er am 1.11. um 05:39. Die letzte Logzeile eines Delta-Laufs
liegt also um 04:35, 25 Minuten vor dem frühesten Restore-Test; das wahre
Ende etwas später (unten).

**Der Fall, den die Messung nicht zeigt** (gefunden in der Review): Fällt
eine Quelle aus, fasst `run_all` nach 30 und 60 Minuten nach, und der Lauf
endet nach 06:00 — an einem Ersten mitten im Restore-Test. Am 9.11. fiel
Socrata so aus. Entschieden (Christian): **Am Monatsersten fasst der
Delta-Lauf nicht nach.** `delta_nachfassen` in `srv01-datenlauf.sh` hängt
dort `--nachfassen` ohne Werte an. Eine gescheiterte Quelle macht den Lauf
sofort rot (`LaufGescheitert`), und der nächste Montag holt nach.
Der nächste Montag, der auf einen Ersten fällt, ist der **1.2.2027**. Der
Volllauf (bis 47 Minuten) liegt nie auf einem Ersten und nie auf einem
Sonntag.

**Was die Messung nicht sieht:** Drift und Sicherungssatz am Ende des Laufs
schreiben keinen Zeitstempel, das wahre Ende liegt also etwas nach der
letzten Logzeile. Mit dieser Änderung schreibt `srv01-datenlauf.sh` Beginn
und Ende selbst mit Zeit (`Urban Crime: delta run started at …`,
`… completed … at …`, bei einem Abbruch `run ended with exit … at …` aus dem
`EXIT`-Trap). Wirksam wird das, sobald diese Fassung auf `srv01` liegt
(`git pull`; das Skript läuft aus dem Repository, nicht aus dem Abbild).
Danach misst jeder Montagslauf seine ganze Dauer.

Das gilt für den Weg über `cron`. Nach der Umstellung auf den verwalteten
Betrieb (S-10) reiht `srv01-konsole-datenlauf.sh` den Montag als Batch ein,
und der Konsolen-Worker fährt ihn; dort sind Dauer und Nachfassen neu zu
prüfen.

Neu bewacht: `test_beginn_und_ende_tragen_einen_zeitstempel`,
`test_am_monatsersten_wird_nicht_nachgefasst` (sechs Tage),
`test_ohne_werte_schaltet_nachfassen_ab` am echten Parser von `run_all` und
`test_der_naechste_montag_am_ersten_steht_richtig_in_den_dokumenten`, der das
Datum 1.2.2027 nachrechnet und in allen drei Dokumenten verlangt. FR-16
steht in `fr-stand.md` auf ● (41 erfüllt, 12 teilweise).

**Zahlen.** 2'979 → **2'988 Tests**, Standardlauf 2'868 → **2'877**, im protokollierten Linux-CI-Lauf 2'789 → **2'798**.

## 14.11.2026 · Die Referenz entsteht aus frischem Bytecode (Branch `fix-referenz-hashseed`)

Der erste CI-Lauf, der den Referenz-Wächter wirklich ausführte (Job
`referenz`, #241), war rot. Vier Seiten wichen ab: `platform_admin/auth.html`,
`platform_admin/gitops.html`, `serving/load_clickhouse.html` und `search.js`,
jeweils nur in der Reihenfolge einer Menge — abgelegt `{'reviewer',
'operator', …}`, frisch `{'operator', 'reviewer', …}`.

`tools/build_referenz.py` startete schon mit `PYTHONHASHSEED=0` neu. Das
reichte nicht: Ein Mengen-Literal aus Konstanten wird beim Kompilieren als
`frozenset` in die `.pyc` geschrieben, in der Reihenfolge des Seeds, der beim
**Kompilieren** galt. Lokal lag im `__pycache__` eine `.pyc` aus einem Prozess
mit Zufalls-Seed, die CI kompiliert frisch. Unter Seed 0 ergeben Linux
(srv01, Python 3.13.18) und macOS (3.13.0) dieselbe Reihenfolge, nachgemessen.

Jetzt kompiliert der Neustart in ein eigenes, leeres Verzeichnis
(`PYTHONPYCACHEPREFIX`). Die vier Seiten sind damit neu abgelegt, zwei Läufe
hintereinander sind byte-gleich. Der Wächter hat damit beim ersten Lauf eine
Nichtbestimmtheit gefunden, die lokal nie sichtbar war — genau dafür ist er da.

## 14.11.2026 · Der Referenz-Wächter läuft auf jedem Pull Request (Branch `ci-referenz-waechter`)

`tests/test_referenz.py::test_ein_zweiter_lauf_liefert_dieselben_dateien`
vergleicht `docs/referenz/` mit einem frischen pdoc-Bau. Er tut das nur unter
der Python-Version, pdoc-Version und Plattform, mit denen die Seiten abgelegt
sind (`docs/referenz/erzeugt-mit.json`: 3.13, 15.0.4, posix), denn pdocs
Ausgabe unterscheidet sich zwischen Versionen. In der CI passte kein Job
dazu: `pruefung` läuft mit 3.11, `windows` unter `nt`. Der Wächter übersprang
sich überall, und #236 und #239 kamen mit veralteten Referenzseiten auf
`main`; aufgefallen ist es erst lokal. Sein Docstring behauptete einen
3.13-Job unter Ubuntu „auf jedem Push“, den es seit dem Zuschnitt vom
3.10.2026 nicht mehr gab.

Die übrigen Überspringer der CI brauchen Daten, Dienste oder ungetrackte
Dateien. Das ist gewollt. An der Plattform hängen sonst nur die drei
PDF-Reproduktionen und die `bash`-Tests: Unter Windows überspringen sie sich,
im Linux-Job `pruefung` laufen sie aber. Gemessen am `main`-Lauf 43617586946.
Der Referenz-Wächter war der einzige, der in **keinem** Job lief.

Jetzt gibt es den Job **`referenz`** in `.github/workflows/tests.yml`, auf
Pull Requests und `main`: Ubuntu, Python 3.13, Lockfile aus dem pip-Cache,
nur diese eine Testdatei. Mit `REFERENZ_PFLICHT=1` ist ein Überspringen dort
ein Fehler. Neu bewacht: `tests/test_workflow_referenz.py` hält Job-Python,
`pdoc` im Lockfile und die Marke zusammen. Wird die Referenz mit einer neuen
Version abgelegt, ist er rot, bis der Job mitzieht. Dazu prüft `test_workflow_shell`
die beiden neuen `run`-Blöcke wie jeden anderen. `REFERENZ_PFLICHT=1` greift bei jedem
Grund, nicht zu vergleichen: andere Version, fehlendes pdoc, fehlende
abgelegte Referenz.

**Nebenbei berichtigt:** README, `architektur-ist-und-ziel.md`,
`ln2_konzept.md` und `leistungsnachweise.md` sagten, die Suite laufe auf
jedem Pull Request unter Linux **und Windows** mit 3.11 **und** 3.13. Seit
dem 3.10.2026 läuft Windows nur auf `main`. Jetzt steht dort: auf Pull
Requests Linux mit 3.11 plus der Referenz-Wächter unter 3.13, auf `main`
zusätzlich Windows mit 3.13.

**Zahlen.** 2'976 → **2'979 Tests**, Standardlauf 2'865 → **2'868**, im protokollierten Linux-CI-Lauf 2'786 → **2'789**.

## 14.11.2026 · Host und Container ergeben denselben Eingabe-Abdruck (Branch `fr-8-abdruck-host-container`)

FR-8 verlangt, dass ein Lauf im Container denselben Eingabe-Fingerabdruck
erzeugt wie einer auf dem Host. `fr-stand.md` führte das als ◐ „nicht
geprüft": Es gab keinen Vergleich, nur die Regel in `manifeste.kennzeichen`,
nach der Pfad und Bauzeit aus dem Abdruck fallen.

Jetzt gibt es den Vergleich: `python tools/abdruck_host_container.py
<release-id>` liest aus dem Eimer die Gold-Manifeste eines Release, das auf
`srv01` im Container gebaut wurde, prüft, dass das Silver oben noch **dasselbe**
ist (`input_fingerprint` je Silver-Stand gleich dem im Release, sonst Abbruch:
„Silver ist seit dem Release weitergezogen"), holt es in eine eigene Wurzel
ausserhalb des Repositorys und baut dort Gold als Unterprozess mit
`STORAGE_BACKEND=local`. Dann stehen die Abdrücke je Gold-Tabelle
nebeneinander, bei einer Abweichung mit dem ersten abweichenden
Herkunftsschlüssel. Vorher sagt das Werkzeug, ob sich `config/` zwischen dem
Commit des Release und dem Host unterscheidet. Der Eimer wird nur gelesen,
`AKTUELL.json` bleibt unberührt, unter `data/` wird nichts gebaut, und der
Container wird nicht gestartet.

**Probe am 14.11.2026** auf dem Entwicklungsrechner gegen das Release, auf
das `AKTUELL.json` zeigt. Belegt sind für den Container nur der Ort (srv01,
Modus `s3`), der Commit aus `release.json` (`abda4e0`) und die DuckDB-Version
aus dem Feld `tool` der Gold-Manifeste; für die Architektur gilt die
Serverbeschreibung im PRD (§5: srv01 ist x86-64). Host: `63cd20c` mit den noch
nicht eingecheckten Änderungen dieses Branches — sie betreffen `tools/`,
`tests/` und `docs/`, `src/` und `config/` sind gegenüber `63cd20c`
unverändert. Exit 0:

```
Release      2026-11-14T09-09-47Z
Release-Code abda4e00561a1f15a8b104bdd082050ad19a3858
Release-Bau  duckdb 1.5.5 mit spatial (laut Gold-Manifest)
Host-Code    63cd20c457717dffeb482930a866752ba87d7505 (mit Aenderungen)
Host-Bau     arm64, duckdb 1.5.5
config/      gleich zwischen Release und Host
Silver       7 Staende, 14 Objekte -> …/abdruck-host-container-a06og76o/silver
Host-Lauf    build_gold --vintage 2024 --acs-vintages 2021,2022,2023,2024 (STORAGE_BACKEND=local)

Tabelle        Container                                                         Host                                                              Ergebnis
dim_city_day   4c9aeda74a652b4d0bc799af7fae592303e1d2514f6d5b53776d64eed6fb6a16  4c9aeda74a652b4d0bc799af7fae592303e1d2514f6d5b53776d64eed6fb6a16  gleich
dim_date       000a882486c09750c0fa2fa13f58b66f0b40f34d66055b5687d43b938a17e525  000a882486c09750c0fa2fa13f58b66f0b40f34d66055b5687d43b938a17e525  gleich
dim_offense    9d895f59d73102c92f5763d013a4dde2e387805bbc4fdc3519e76a03708ce0e0  9d895f59d73102c92f5763d013a4dde2e387805bbc4fdc3519e76a03708ce0e0  gleich
dim_tract      87e4e152376449b637090f6e85b3fa8e082577f3d03737064f2e7b0ada086c60  87e4e152376449b637090f6e85b3fa8e082577f3d03737064f2e7b0ada086c60  gleich
dim_tract_acs  3d12639561c480c17c75affa1bfcb285a159f93cef24e6e28f22f772b5310ac4  3d12639561c480c17c75affa1bfcb285a159f93cef24e6e28f22f772b5310ac4  gleich
dim_tract_geo  12a37ab6b79f16c70df4e9553cd6750cd7ff06430148aa80f855302159d0e75c  12a37ab6b79f16c70df4e9553cd6750cd7ff06430148aa80f855302159d0e75c  gleich
fact_offense   000a882486c09750c0fa2fa13f58b66f0b40f34d66055b5687d43b938a17e525  000a882486c09750c0fa2fa13f58b66f0b40f34d66055b5687d43b938a17e525  gleich

7 von 7 Gold-Tabellen gleich.
```

Die Herkunft im Container nennt das Silver als `s3://urban-crime/silver/…`,
die auf dem Host als Pfad unter dem temporären Verzeichnis, und die Bauzeiten
liegen Stunden auseinander — der Abdruck ist trotzdem derselbe. Damit steht
FR-8 in `fr-stand.md` auf ●.

**Was dabei auffiel und nicht FR-8 ist: Die Bytes sind nicht gleich.** Eine
**einmalige Handmessung vom 14.11.2026**, nicht bewacht und nicht
nachgezogen: Alle sieben Parquet-Dateien des Host-Baus hatten eine andere
SHA-256 als die in `release.json`, bei gleichen Zeilenzahlen. Je Tabelle lief
in DuckDB, in beide Richtungen,

```sql
SELECT count(*) FROM (
  SELECT * FROM read_parquet('<release>.parquet', hive_partitioning=false)
  EXCEPT ALL
  SELECT * FROM read_parquet('<host>.parquet', hive_partitioning=false))
```

Leer war das für sechs Tabellen; in `dim_tract` blieben 488 von 6'282 Zeilen,
und zwar allein in `city_area_share` (je Spalte `IS DISTINCT FROM` über
`geoid` verbunden), mit `max(abs(x - y))` = 7,8·10⁻¹⁶ — die letzte Stelle
einer Gleitkommazahl aus `ST_Area(ST_Intersection(…))`, vermutlich x86-64
gegen arm64. NFR-1 („zweiter Lauf, gleiche Prüfsummen") meint den zweiten
Lauf am selben Ort und bleibt davon unberührt; über Architekturen hinweg gilt
die Byte-Gleichheit nicht, und das steht hier, damit es niemand behauptet.

Neu bewacht:

- `test_ein_zweiter_lauf_liefert_dieselben_bytes` (`referenzstand`) vergleicht
  zusätzlich den `input_fingerprint` je Tabelle aus zwei Wurzeln mit
  verschiedenen absoluten Pfaden — der Abdruck hängt nicht am Ort.
- `test_derselbe_stand_traegt_an_jedem_ort_denselben_abdruck` in
  `tests/manifeste/test_manifeste.py`, im Standardlauf: dieselbe Herkunft mit
  POSIX-, Windows- und `s3://`-Pfaden und verschiedenen Bauzeiten ergibt
  denselben Abdruck, eine andere Prüfsumme einer `config/`-Datei einen anderen.
- sechzehn Tests in `tests/test_abdruck_host_container.py` mit `FakeS3Client`
  und einem Mini-Stern: die Fälle der Matrix (gleich, Silver weitergezogen,
  Abweichung mit erstem Unterschied, Release unbekannt, ohne Eimer), dazu
  Silver ohne Manifest, nicht fertig oder ohne Abdruck im Release, ein Release
  aus geändertem Baum, die Arbeitswurzel (Repository, Datenwurzel, Datei), der
  Unterprozess und der `config/`-Vergleich gegen `HEAD`.

Eine Mutationsprobe (in einer Kopie mit eigenem `pyproject.toml`, `path` aus
`manifeste.FLUECHTIG` genommen) liess vier dieser Tests fallen.

Mit dem Werkzeug liegen zwölf Dateien unter `tools/`; `architektur-kontext.svg` ist neu gebaut (seine Beschriftung heisst jetzt „12 Werkzeuge unter tools/“ und „darunter: …“ statt „Generatoren“ und „erzeugt mit:“, weil nicht jedes davon etwas erzeugt — dieses vergleicht nur).

**Zahlen.** 2'959 → **2'976 Tests**, Standardlauf 2'848 → **2'865**, im protokollierten Linux-CI-Lauf 2'769 → **2'786** ausgeführt (die siebzehn neuen Tests brauchen keine Daten). `fr-stand.md`: 39 → **40** erfüllt, 14 → **13** teilweise.

## 14.11.2026 · Die Löschregel für Job-Daten läuft auch unter Windows (Branch `fix-job-daten-windows`)

Seit #232 war der Windows-Lauf auf `main` rot, und niemand sah es, weil er
auf Pull Requests nicht läuft. `platform_admin.job_data.prune()` löschte
`jobs/<id>/data` mit `rmtree`, während es die Sperre dieses Ordners hielt —
und die Sperrdatei `.analyse/zugriff.lock` liegt in genau diesem Ordner.
Linux löscht eine offene Datei, Windows nicht (`WinError 32`). Fünf Tests in
`tests/platform_admin/test_job_data.py` scheiterten, und auf einem
Windows-Rechner wäre jeder Takt der Konsole beim Aufräumen gescheitert.

Jetzt löscht `prune` unter der Sperre alles ausser der Sperrdatei, gibt die
Sperre frei und entfernt dann den leeren Rest. Neu bewacht:
`test_die_loeschregel_loescht_keine_gehaltene_sperrdatei` bildet das
Windows-Verhalten auf jedem Betriebssystem nach — eine gehaltene Sperrdatei
lässt sich nicht löschen — und war vor dem Fix rot. Er prüft auch, dass beim
Freigeben nur noch die Sperrdatei lag, die Daten also unter der Sperre gingen.
Der Windows-Lauf lief vor dem Merge per `workflow_dispatch` auf dem Branch und
war grün (Lauf 43613103771: 2'718 bestanden, 130 übersprungen).

**Zahlen.** 2'958 → **2'959 Tests**, Standardlauf 2'847 → **2'848**, im protokollierten Linux-CI-Lauf 2'768 → **2'769**.

## 14.11.2026 · Ein publiziertes Release lässt sich zurücknehmen (Branch `fr-20-release-zuruecknehmen`)

FR-20 verlangt, dass ein grüner Lauf, der einen falschen Stand publiziert,
rückholbar ist: welcher Befehl, wer löst aus, woran merkt man es.
`fr-stand.md` nannte den Mechanismus „steht", gemeint war
`release holen <kennung> --einsetzen` — und der legt nur den **lokalen**
Zeiger um. `releases/AKTUELL.json` im Eimer, nach dem sich Dashboard,
Notebooks und Analysten richten, setzte kein Befehl auf ein früheres Release
zurück.

Jetzt: `python -m orchestration.release zuruecknehmen <kennung> --grund "…"`
(`storage.release.zuruecknehmen`). Der Befehl prüft, dass `release.json` des
Ziels und **jede** darin genannte Datei in der genannten Grösse oben liegen
(im Modus `local`: lokal), und bricht sonst ab, bevor der Zeiger sich bewegt.
Dann ersetzt er den Zeiger als ein Objekt, in `hybrid` dazu einen
vorhandenen lokalen; `hybrid` ohne Publizieren bewegt wie `local` nur den
lokalen. Der Zeiger trägt wie bisher `release_id`,
`created_at_utc`, `path`, `bytes` und neu `zurueckgenommen: {von, grund,
am_utc}`; wer nur `release_id` liest, merkt keinen Unterschied. Gelöscht oder
umgeschrieben wird nichts, `--grund` ist Pflicht, und dieselbe Sperre wie bei
`erstellen` und `holen` gilt. Wieder vor geht es mit demselben Befehl.

**Bewusst kein Alarm auf Drift** (Christian, 14.11.2026): Der Ablauf in
`docs/storage-architektur.md` 6a („Ein falsches Release zurücknehmen") nennt
wer (Christian, auf `srv01`), woran (Ampel
`urbancrime_drift_innerhalb_toleranz` und Drift-Panel in Grafana, der Stand
im Dashboard, ein Hinweis von Artan) und was danach (auf `srv01` genügt der
Zeiger oben für das Dashboard; Einstiegsseite, Notebooks und ClickHouse-Lader
hängen am lokalen Zeiger und zeigen den alten Stand, und `holen --einsetzen`
entwertet den Analysenachweis bis zum nächsten Lauf, ist also nur bewusst zu
wählen; der nächste Montagslauf publiziert wieder — Ursache beheben oder den
Takt bewusst aussetzen).

**Auf `srv01` erprobt, 14.11.2026** (Abbild `14a6ade`, Modus `s3`), mit
`docker compose -f docker-compose.srv01.yml run --rm --no-deps pipeline
python -m orchestration.release …`. Zeiten in UTC:

| Zeit | Schritt | Zeiger | Dashboard (`stand.release`) |
| --- | --- | --- | --- |
| 15:11:17 | Ausgangsstand | `2026-11-14T09-09-47Z` | `2026-11-14T09-09-47Z` |
| 15:11:44 | `zuruecknehmen 2026-11-14T08-06-10Z --grund "FR-20 Probe"` | `2026-11-14T08-06-10Z`, Vermerk `von 2026-11-14T09-09-47Z` | — |
| 15:12:02 | erste Abfrage danach | — | `2026-11-14T08-06-10Z` |
| 15:12:12 | `zuruecknehmen 2026-11-14T09-09-47Z --grund "FR-20 Probe zurück"` | `2026-11-14T09-09-47Z`, Vermerk `von 2026-11-14T08-06-10Z` | — |
| 15:13:11 | vierte Abfrage danach | — | `2026-11-14T09-09-47Z` |

Beide Male Exit 0, und `release aktuell` nannte Kennung, Herkunft und Grund.
Das Dashboard folgte nach 18 und 59 Sekunden, also innerhalb seines
Nachlade-Intervalls von einer Minute. Der Analysenachweis
(`/app/data/.analyse/stand.json`) blieb unberührt, weil kein `holen
--einsetzen` lief. Der Vermerk der Probe steht bis zum nächsten Montagslauf im
Zeiger; der publiziert neu und schreibt ihn ohne Vermerk. FR-20 steht damit
in `fr-stand.md` auf ●. Dort ist auch FR-58 berichtigt: Die LN1-Rückmeldung
kam am 3.11.2026 (Note 5.75), eingearbeitet ist sie noch nicht (bleibt ○).

Neu bewacht: zehn Tests `test_zuruecknehmen_*` in
`tests/storage/test_release.py`, je einer für eine Zeile der I/O-Matrix (s3,
hybrid, hybrid ohne Publizieren, local, unbekannt, unvollständig, schon aktuell, wieder vor, ohne
Grund) und einer für die Kommandozeile.

**Zahlen.** 2'948 → **2'958 Tests**, Standardlauf 2'837 → **2'847**, im protokollierten Linux-CI-Lauf 2'758 → **2'768** ausgeführt (die zehn neuen Tests brauchen keine Daten).

## 14.11.2026 · Das Dashboard nennt die Fallebene vorn (Branch `c-11-dashboard-fallebene`)

Seit E-2 (12.11.2026) führen die Dokumente die **Fallebene** vorn, die Tafel
»Delikte je 1'000 Einwohner« im Überblick rechnete aber weiter auf der
Tatebene: Detroit 2024 stand dort mit 134,0, in den Dokumenten mit 124,7
(C-11). Jetzt heisst sie **»Fälle je 1'000 Einwohner«** und zählt Fälle
(`count(*) FILTER (counts_case)`), wie `raten_je_stadt.rate_fallebene`. Die
**Tatebene steht daneben**, als zweite, blasse Balkenzeile »Delikte
(Tatebene)« im selben Massstab, und ein Hinweis nennt den Grund aus E5:
Detroit erfasst jedes Delikt eines Falls, Chicago nur das schwerste.

| 2024, Release vom 10.11.2026 | Chicago | Detroit |
| --- | ---: | ---: |
| Balken (Fallebene) | 94,5 | **124,7** (vorher 134,0) |
| blasse Zeile (Tatebene) | 94,5 | 134,0 |

**Keine Zeilen je Kategorie mehr in dieser Tafel.** Bisher standen unter
»Alle« die vier häufigsten Kategorien; auf der Fallebene zählte ein Fall dort
nur in der Kategorie seines schwersten Delikts. Nach E5 rechnen Kategorien
aber auf der Tatebene, weil sie sich nur dort addieren — die Rate je
Kategorie steht deshalb nur noch in »Registrierte Delikte nach Kategorie«
(Schalter »Rate«), auf der Tatebene und mit „Delikte" im Titel. Ist oben eine
Kategorie gewählt, zeigt die Tafel die Fallrate dieser Kategorie und die
blasse Zeile deren Tatebene. Entschieden von Christian am 14.11.2026.

Neu bewacht: `test_die_balken_stehen_auf_der_fallebene_die_tatebene_daneben`
— eine Folgeanklage zählt nur in der Tatebene, beide Werte stehen gegen
`raten_je_stadt` (`rate_fallebene` und `rate`), und die Kategorieansicht
»Rate« bleibt auf der Tatebene.

**Zahlen.** 2'942 → **2'943 Tests**, Standardlauf 2'831 → **2'832**, im frischen Klon 2'753 → **2'754**.

## 14.11.2026 · Rate und Armut zoomen gemeinsam (Branch `karten-gekoppelt`)

Auf »Soziales Umfeld« stehen je Stadt die Fallrate und die Armutsquote
nebeneinander — der Sinn des Paars ist, denselben Ausschnitt zu vergleichen.
Seit dem Zoom (Eintrag darunter) liessen sich die beiden Karten aber getrennt
bewegen. Jetzt sind sie **gekoppelt**: Wer eine zoomt, verschiebt oder auf
»Ganze Stadt« setzt, nimmt die andere mit. Chicago und Detroit bleiben
voneinander unabhängig; die bivariate Ansicht hat je Stadt nur eine Karte.

Umgesetzt als `kopplung()` in `static/karte.js`; beide Karten eines Paars
teilen dieselben Karteneinheiten, der Zustand (Massstab, Versatz) geht
unverändert hinüber.

Keine Zahl und kein Test ändert sich — das Verhalten ist im Browser geprüft,
nicht bewacht.

## 14.11.2026 · Die Tract-Karten liegen auf einer Stadtkarte und lassen sich zoomen (Branch `karte-hintergrund-und-zoom`)

Die Karten auf »Geografie« und »Soziales Umfeld« zeigten die Tracts als
Flächen ohne Hintergrund; wo ein Tract liegt, liess sich nur an der Form
der Stadt erraten. Jetzt liegen sie halb durchsichtig auf den
**Standardkacheln von OpenStreetMap** (entfärbt, damit nur die Tracts Farbe
tragen), und jede Karte lässt sich **zoomen und verschieben**: Mausrad,
Doppelklick (mit Umschalt heraus), Ziehen sowie die Knöpfe +, − und »Ganze
Stadt«. Massstabsleiste und Nordpfeil stehen fest und rechnen mit; die
Leiste wählt eine runde Strecke von 100 m bis 20 km.

- **Projektion:** `geografie.pfade` rechnet jetzt in **Web-Mercator** statt
  Länge × cos(Mittelbreite), sonst lägen die Tracts neben den Kacheln. Für
  eine Stadt ändert das die Form kaum; die Karten liefern zusätzlich
  `x0`, `y0` und `massstab`, aus denen der Browser die Kacheln rechnet.
- **Content-Security-Policy:** Sie erlaubt jetzt **Bilder** von
  `https://tile.openstreetmap.org` — und nur Bilder. Skripte, Stile und
  Abrufe bleiben bei `'self'`. Die Aussage vom 1.11. („die
  Content-Security-Policy bleibt bei `'self'`") gilt damit nur noch für
  diese drei.
- **Referrer-Policy:** `no-referrer` → `strict-origin`. Die Kachelserver von
  OpenStreetMap verlangen einen Referer; gesendet wird nur der Ursprung, nie
  Pfad oder Filterauswahl.
- **Was der Kachelanbieter sieht:** welche Ausschnitte von Chicago und
  Detroit jemand ansieht, und von welchem Ursprung. Keine Falldaten — die
  Tracts und Raten kommen weiter nur vom eigenen Server.
- **CARTO verworfen:** Der erste Versuch nahm CARTOs helle Kacheln; sie
  liefern seit 2025 ohne API-Schlüssel nur noch ein Bild „API KEY
  REQUIRED".

Neu bewacht: `test_die_pfade_liegen_auf_den_kacheln` (ein Eckpunkt führt über
`x0`, `y0` und `massstab` dorthin zurück, wo Web-Mercator ihn hinlegt) und
`test_die_kacheln_kommen_von_dem_host_den_die_csp_erlaubt` (Kachel-URL in
`karte.js` und CSP in `app.py` stehen an zwei Orten; laufen sie auseinander,
bliebe der Hintergrund still leer).

**Zahlen.** 2'940 → **2'942 Tests**, Standardlauf 2'829 → **2'831**, im frischen Klon 2'751 → **2'753**.

## 14.11.2026 · Die Notebooks finden den Job des aktiven Release, und alte Job-Daten gehen (Branch `feature/job-zeiger-und-loeschregel`)

**Was fehlte.** Im verwalteten Betrieb liegen die Daten eines Release im Ordner
seines Kandidaten-Jobs (`admin/jobs/<Job-ID>/data/`). Welcher Job zum aktiven
Release gehört, musste der Betreiber bisher selbst heraussuchen und in
`CRIME_ANALYSIS_ROOT` eintragen. Gelöscht wurde ein Job-Ordner nie: Jeder trug
eine vollständige Kopie seiner Eingaben, und alle gingen jeden Tag mit in die
Kontrollsicherung. Beides war als Teil von S-10 offen (E-5, Rückmeldung Artan
vom 13.11.2026).

**Was sich ändert.**
- **Job-Zeiger.** `finish_publication` trägt beim Aktivieren eines Release
  dessen Job in `admin/jobs/ANALYSE.json` ein
  (`platform_admin.job_data.set_pointer`). Die Datei liegt in `jobs/`, weil
  Jupyter nur diesen Teil des Konsolen-Volumes sieht.
- **Auflösung in der Startzelle.** `orchestration.analyse.waehle_analysebestand`
  liest das Release aus `releases/AKTUELL.json` und schlägt es im Zeiger nach.
  Nach einem Zurückschalten sind es also die Daten des älteren Release.
  - Ein Konsolen-Release (`approved-…`) ohne Eintrag oder ohne Ordner ist ein
    Fehler, kein Rückfall auf einen anderen Stand.
  - Jedes andere Release liest weiter die Datenwurzel.
  - Die Sitzung prüft, dass der Nachweis im Job-Ordner den Kandidaten des
    aktiven Release nennt.
  - Die Notebooks 34 und 37 lesen danach `analyse.root`.
- **Löschregel.** Der Worker entfernt in jedem Takt vor der Sicherung
  `jobs/<Job-ID>/data/` aller Jobs, die niemand mehr braucht
  (`job_data.prune`). Die Nachweise daneben bleiben. Geschützt sind:
  - eingereihte und laufende Jobs, laufende Freigaben und Publikationen;
  - Kandidaten im Review, solange ihre Basis das aktive Release ist;
  - das aktive und das zuletzt aktivierte Release davor
    (`ADMIN_JOB_DATA_KEEP`, Vorgabe 2).

  Einen Ordner, den eine Analysesitzung liest, lässt der Takt bis zum nächsten
  stehen. Der Job des aktiven Release bleibt auch ohne Zeiger-Eintrag.
- `python -m platform_admin prune-job-data --dry-run` zeigt, was ginge, mit
  Grund und Grösse.
- Neue Tests in `tests/platform_admin/test_job_data.py`: Zeiger, Zurückschalten,
  Fehlerfälle, jede Schutzregel, die Sperre und die Reihenfolge im Takt.
- Die Nachweise der Notebooks sind neu gebaut, weil sich ihr Code geändert hat.
- Handbuch (`ENGINEERING_KONSOLE.md`, „Notebooks 34 und 37“ und „Aufräumen und
  Backup“) samt PDF und `notebook-analysesitzungen.md` sind nachgezogen.

**Zahlen.** 2'924 → **2'940 Tests**, Standardlauf 2'813 → **2'829**, im frischen Klon 2'735 → **2'751**.

---

## 14.11.2026 · E-5 ist auf srv01 für den Cron-Datenlauf abgenommen (Branch `docs/e5-abgenommen`)

**Was geschah.** Nach #228–#230 liefen auf `srv01` die Notebooks 34 und 37
vollständig und fehlerfrei, auf Release `2026-11-14T09-09-47Z` (Commit
`abda4e0`). Notebook 37 wertete dabei echte Quelländerungen aus (113'745 Zeilen,
47'681 Delikte).

**Was sich ändert.** `e5-pruefnachweis.md` hält die Abnahme fest: die drei
Fehler, den Lauf und die Kernzahlen. In `offene-punkte.md` bleibt von E-5 nur
die Abnahme mit einem echten Konsolen-Job; sie ist als letzter Schritt bei S-10
vermerkt. Nur Dokumente, keine Testzahl ändert sich.

---

## 14.11.2026 · Fehlende Analysetabellen kommen vor dem Bestätigen aus dem Eimer (Branch `fix/analysetabellen-aus-dem-eimer`)

**Was geschah.** Nach #229 lief auf `srv01` ein Delta-Lauf. Der Nachweis blieb
nach dem Einsetzen stehen, und Notebook 34 startete. Notebook 37 meldete:
„Benoetigte Daten fehlen im Nachweis:
`silver/dataset=source_change/part-0001.parquet`“. Die Stufe hatte „0 Paare
neu“ gefunden und nichts gebaut, also entstand keine lokale Kopie. Die alte
Kopie hatte der Lauf vom 13.11. noch weggeräumt, damals ohne Schalter.

**Was sich ändert.**
- `orchestration.analyse.benoetigte_dateien(notebook)` führt die Liste der
  Pflichtdateien, die die Sitzung bisher inline prüfte.
- `hole_fehlende_analysetabellen(ablage)` holt jeden Tabellenordner aus dieser
  Liste, der lokal fehlt, aus dem Eimer. Erst kommt er in einen `.part`-Ordner,
  dann in einem Zug an den festen Pfad. Was lokal liegt, bleibt unberührt.
- `run_all` ruft es mit `STORAGE_ANALYSEBESTAND_LOKAL` vor dem Bestätigen auf
  und protokolliert jede geholte Tabelle.
- Zwei Tests: Eine fehlende Tabelle kommt samt Manifest, und Notebook 37 startet
  danach. Eine lokale Tabelle wird nicht überschrieben. Der Reihenfolgetest in
  `test_run_all` verlangt das Holen vor dem Bestätigen.

**Zahlen.** 2'922 → **2'924 Tests**, Standardlauf 2'811 → **2'813**, im frischen Klon 2'733 → **2'735**.

---

## 13.11.2026 · srv01 behält Silver und Gold als Analysebestand (Branch `fix/analysebestand-auf-srv01`)

**Was geschah.** Nach #228 lief auf `srv01` ein Delta-Lauf. `stand.json`
fehlte danach immer noch, und das Einsetzen meldete „Herkunftsnachweis
entwertet". Der Grund: Im Modus `s3` entfernt `run_all` nach dem Release die
18 lokalen Kopien von Silver und Gold und bestätigt erst danach. Der Nachweis
erfasste also nur Bronze. Das Einsetzen legte Gold wieder hin, und die
Prüfsummen stimmten nicht mehr. `/app/data/silver` war leer, und die Notebooks
34 und 37 konnten dort seit dem Wechsel auf `s3` nie starten.

**Was sich ändert.**
- Neuer Schalter `STORAGE_ANALYSEBESTAND_LOKAL` (`Config.analysebestand_lokal`,
  Vorgabe `false`). Ist er gesetzt, lässt `run_all` die Arbeitskopien nach dem
  Release liegen. Gelesen wird weiter aus dem Eimer.
- `docker-compose.srv01.yml` setzt ihn in `pipeline` und `worker`.
- `docs/storage-architektur.md` beschreibt ihn in der Variablentabelle und in
  einem eigenen Abschnitt. `notebook-analysesitzungen.md` nennt ihn für
  `srv01`.
- Drei Tests:
  - Die Vorgabe ist aus, und der Modus liest auch mit gesetztem Schalter
    nicht lokal.
  - Der Schalter steht im Räumzweig von `run_all`, vor dem Bestätigen.
  - Die Pipeline auf `srv01` setzt ihn.

**Platz.** Silver und Gold belegen auf `srv01` ein paar hundert MB im Volume
`arbeitsdaten`; frei sind 104 GB.

**Zahlen.** 2'919 → **2'922 Tests**, Standardlauf 2'808 → **2'811**, im frischen Klon 2'730 → **2'733**.

---

## 13.11.2026 · Das Einsetzen des eigenen Release entwertet den Analysenachweis nicht mehr (Branch `fix/nachweis-nach-einsetzen`)

**Was geschah.** Auf `srv01` fehlte `data/.analyse/stand.json` seit dem
Volllauf vom 10.11.2026, und die Notebooks 34 und 37 brachen dort mit „Kein
bestaetigter Aufbau" ab. `docker/srv01-datenlauf.sh` ruft nach `run_all`
noch `release holen aktuell --einsetzen` auf. Weil das Einsetzen Gold
ersetzen kann, löschte es unter der Schreibsperre den Nachweis, den `run_all`
eben geschrieben hatte. Dabei setzte es dasselbe Release mit denselben
Bytes ein. Danach schrieb niemand einen neuen Nachweis. Gefunden beim Prüfen
von E-5 mit Artan.

**Was sich ändert.**
- `storage.analysesitzung.schreibzugriff` löscht den alten Nachweis nicht
  mehr sofort, sondern legt ihn bis zum Ende der Sitzung als
  `stand.vorher.json` beiseite. Danach verfällt er, auch nach einem Fehler.
- Das neue `bewahre_nachweis(root, release_id=…)` setzt ihn unter derselben
  Sperre zurück, aber nur, wenn er dasselbe Release nennt und jede erfasste
  Datei dieselbe Prüfsumme hat. `release holen --einsetzen` ruft es nach dem
  Einsetzen auf und sagt, ob der Nachweis bleibt.
- Fünf Tests in `tests/storage/test_release.py` decken beide Fälle ab:
  - Dasselbe Release behält den Nachweis.
  - In vier Fällen bleibt der Bestand gesperrt: eine andere Release-ID, ein
    Nachweis ohne Release-ID, abweichende Prüfsummen und ein gescheitertes
    Einsetzen.
- Nicht enthalten: der Zeiger vom aktiven Release auf seinen Job und die
  Löschregel für Job-Ordner. Beides nimmt Artan für S-10 auf.

**Zahlen.** 2'914 → **2'919 Tests**, Standardlauf 2'803 → **2'808**, im frischen Klon 2'725 → **2'730**.

---

## 12.11.2026 · Die Fallebene steht vorn (Branch `docs/e2-fallebene-vorn`)

**Entschieden (E-2).** Beschlossen war es seit dem 5.10.2026 (E5 im PRD), die
Dokumente führten trotzdem die Tatebene vorn. Jetzt nennen sie zuerst den
**Fall** — je Vorfall das schwerste Delikt nach der Hierarchieregel des UCR
Handbook, für beide Städte dieselbe (`counts_case`) — und die Tatebene daneben.

| Jahrgang 2024, je 1'000 | Chicago | Detroit |
| --- | ---: | ---: |
| **Fallebene** (vorn) | **94,5** | **124,7** |
| Tatebene | 94,5 | 134,0 |

**Was sich ändert.**
- Die Kopftabellen hier, im README und in `architektur-ist-und-ziel.md`:
  Die Stadtzeilen nennen Fälle und Fallrate, eine Zeile „Tatebene" darunter
  Taten und Tatrate beider Städte (vorher stand dort nur die Detroiter
  Fallrate).
- `orchestration.drift` liest dieselben Zeilen mit neuen Mustern und misst
  jetzt auch Chicagos Fallrate; die Schlüssel bleiben, was sie messen.
- Konzept 5.2 nennt den Entscheid mit seinen zwei Auflagen: Die Regel wirkt
  ungleich (Detroit 5,6 % der Taten verworfen, Chicago 0,013 %), und Anteile
  je Deliktart rechnen auf der Tatebene. Die Ratentabelle in 5.4 zählt Fälle,
  Kapitel 9 sagt nicht mehr „zu entscheiden".
- **Eine falsche Prämisse ist gestrichen.** In 5.2 stand „Chicagos Zählweise
  ist das Fallebene". Nativ ist die Fallebene für keine der beiden Quellen;
  in Chicago fallen beide Masse nur fast zusammen, weil die Quelle je Vorfall
  in aller Regel eine Zeile führt.
- `eine-zahl.md` rechnet in Stufe 1 mit den Fällen (251'482 / 2'661'953 ×
  1000 = 94,47), der Titel bleibt 94,5. Einseiter, Ausblick,
  `leistungsnachweise.md` und die Einstiegsseite (`serving.build_einstieg`,
  neu erzeugt) ziehen mit.

**Offen (C-11).** Das Dashboard rechnet seine Rate weiter auf der Tatebene
und zeigt für Detroit 134,0. Das README sagt das jetzt; umgestellt ist es noch
nicht.

---

## 12.11.2026 · Die Geo-Lücke und die Gegenprobe stehen auf dem Sechs-Jahres-Stand (Branch `docs/h1-sechs-jahrgaenge`)

**Was nicht stimmte.** Notebook 34 rechnet seit dem Mehrjahresbau vom
4.10.2026 über den ganzen Bestand, sein Text sprach weiter vom Einjahresbau.
Zwei Stellen waren davon betroffen:

- **§5.2, die Geo-Lücke** (Befund zu H1, Konzept 8.7): Der Text nannte
  Sexualdelikte beim 12,0- und 5,2-Fachen des Stadtschnitts und Betrug mit
  3,78 % gegen 0,19 %, „Faktor 20". Die Zelle darunter gab 7,5×, 3,7× und
  6,90 % gegen 0,10 % aus.
- **§3.2, die Gegenprobe der Stadtzuordnung**: Hier war die Rechnung falsch,
  nicht der Text. Die Zelle teilte sechs Jahre Taten durch die Einwohner eines
  Jahres und gab 509,7 je 1'000 aus, wo der Text 94,5 sagte.

**Was sich ändert.**
- §3.2 zählt jetzt den Ratenjahrgang (`year(f.date) = RATENJAHR`) und gibt
  wieder 5'249 Fälle, 94,5 gegen 95,6 und 12 Detroiter Fälle aus. Text und
  Ausgabe stimmen überein; nachgezogen sind 134,0 statt 132,7 (42 % statt
  40 % Abstand) und 251'512 statt 251'516.
- §5.2 bleibt beim ganzen Bestand, weil ein Anteil keinen Einwohner-Nenner
  braucht, und sagt das jetzt. Neu ist ein Befund: **Drogendelikte** fehlen in
  Chicago beim 4,6-Fachen, in Detroit beim 1,5-Fachen. Betrug liegt jetzt bei
  einem Faktor von fast 70 statt 20, auf 28 Detroiter Fällen.
- Konzept 8.7, Kapitel 9 und 5.x und `leistungsnachweise.md` stehen auf
  denselben Werten: Stadtschnitt 1,47 % gegen 0,14 % (vorher 0,81/0,29 und
  1,48/0,15), nicht verortet 2024 0,83 % gegen 0,28 % (vorher 0,70/0,29),
  ausserhalb der Städte 1,8 % (vorher 2,9 %). `leistungsnachweise.md` hält
  den alten Stand als Nachmessung fest.
- **Neuer Nachweis** `docs/nachweise/2026-11-12_6eae64d/`: alle sechs
  belegenden Notebooks auf dem Release `2026-11-10T13-47-23Z`, ohne
  Fehlerausgabe. Der vom 7.11. bleibt liegen.

**Nicht angefasst.** Die Notebooks 03, 11 und 13 nennen 0,81 % und 0,29 %.
Das ist dort richtig: Sie beschreiben die Quelle eines geladenen Jahrgangs,
nicht den Bestand.

---

## 12.11.2026 · Die Versionierung des Eimers ist ausgesetzt (Branch `docs/e3-versionierung-ausgesetzt`)

**Entschieden (E-3).** Der Eimer `urban-crime` auf `srv01` versioniert nicht
mehr: `s3.bucket.versioning -name urban-crime -suspend`, danach meldet
`weed shell` „Versioning: Suspended". Keine Objektsperre, kein Alarm auf der
Metrik `srv01_seaweedfs_bucket_versioning_status` (sie meldet jetzt 1 statt 2).

**Warum.** Läufe und Releases überschreiben nichts. Überschrieben werden nur
Silver und Gold, bei jedem Neubau, und genau dort legte die Versionierung jedes
Mal eine alte Fassung ab: 3,91 GiB bis zum 18.10.2026, und nach dem Aufräumen
vom 10.11. wären sie wieder nachgewachsen.

**Was bleibt.** Ganz abschalten kennt S3 nicht, nur aussetzen. Fassungen von
davor liegen weiter, bis `aufraeumen --fassungen --auch-fern` sie entfernt.
Das Modul zeigt sie deshalb weiter, und `FakeS3Client` versioniert vorgabemässig
weiter mit. Geändert sind nur Docstrings in `storage.backend` und
`orchestration.aufraeumen`, `storage-architektur.md` und `offene-punkte.md`.

---

## 12.11.2026 · Kein Test entwertet mehr den echten Analysenachweis (Branch `fix/tests-ohne-echtes-data`)

**Was geschah.** Nach jedem Lauf der Suite fehlte `data/.analyse/stand.json`,
und Notebook 34 brach mit „Kein bestaetigter Aufbau" ab. Gesucht mit einem
Plugin, das nach jedem Test nachsieht: Vier Tests der Detroit-CLI und
`test_nachpublizieren_im_local_modus_sagt_nein` riefen `main()` ohne
`--data-root` auf. Die Ablage nimmt dann `data` relativ zum
Arbeitsverzeichnis, also den echten Bestand, und jede Stufe entwertet mit
`schreibzugriff` dessen Nachweis. Dieselben Aufrufe nahmen auch die echte
Datensperre: Während einer Analysesitzung wären sie gescheitert.

**Was sich ändert.**
- `tests/conftest.py` lässt jeden Schreibzugriff auf das echte `data/` mit
  einem Fehler durchfallen, der den Test nennt (`_echte_daten_unberuehrt`).
  Gesucht wird also nicht mehr jeder Aufruf einzeln.
- Die fünf Tests laufen in einem tmp-Verzeichnis.
- Ein neuer Test prüft, dass der Wächter greift.

**Zahlen.** 2'913 → **2'914 Tests**, Standardlauf 2'802 → **2'803**, im frischen Klon 2'724 → **2'725**.

---

## 12.11.2026 · Die Dokumente stehen auf dem Stand vom 10.11.2026 (Branch `docs/referenzstand-nachziehen`)

**Warum.** Der GitHub-Datenlauf vom 11.11. war bis auf einen Schritt grün:
die Drift. Detroits Rate lag bei 134,0 statt der dokumentierten 133,1 je
1'000, die Zeilenzahlen 1,9 % über dem Kopf dieser Datei. Entschieden (E-1):
Die Dokumente gehen auf den Serverstand.

**Welcher Stand.** Der Volllauf auf `srv01` vom 10.11.2026, Release
`2026-11-10T13-47-23Z`: je Stadt und Jahrgang ein Vollschnappschuss, noch
kein Delta danach. Lokal aus genau diesen Läufen nachgebaut (`storage holen`,
dann `run_all --ohne-ingestion`); `silver/crime_offense` trägt denselben
Eingabeabdruck `b90a1fe4…` wie auf dem Server, und jede Gold-Tabelle dieselbe
Zeilenzahl wie das Release.

| | vorher | jetzt |
| --- | ---: | ---: |
| `silver/crime_offense` | 1'875'374 | **1'909'461** |
| `gold/fact_offense` | 1'851'946 | **1'887'009** |
| Chicago 2024, Delikte · Rate | 251'513 · 94,5 | 251'512 · **94,5** |
| Detroit 2024, Delikte · Rate | 84'987 · 133,1 | 85'557 · **134,0** |
| Detroit 2024, Fälle · Rate | 79'587 · 124,6 | 79'614 · **124,7** |
| `silver/weather_day` | 55'497 | 55'573 |

**Was mitging.**
- Jede Zahl, die ein Wächter mit `referenzstand` hält (104 grün), dazu
  die ungeprüften Folgezahlen, die ein Vergleich gegen das alte Release
  `2026-11-07T13-12-32Z` fand: die sechs häufigsten NIBRS-Codes und der
  Auffang in `ln2_konzept.md`, Taten je Fall (1,060), die 509,7 für sechs
  Jahre auf einem Jahr Nenner, 33'654 Fälle ausserhalb in `ausblick.md`.
- `eine-zahl.md` verfolgt die Zahl jetzt über den Vollschnappschuss 2024 vom
  10.11. (`run_20261110T131057453169Z`, 259'686 Zeilen) statt über den
  LN1-Lauf vom 5.9.; `tests/test_eine_zahl.py` zeigt mit `LAUF` dorthin.
- `zaehlperspektiven.md`: Der Ladetag war ein Dienstag, die letzte Woche hat
  also **zwei** Tage. Der Meldeverzug steht deshalb an der letzten vollen
  Woche (1'417 Taten gegen 6'246 im Median); der Wächter prüft beides.
- `datenhistorie.md`: `3072` trägt jetzt **weniger** Zeilen (6'730 statt
  7'076) — Detroit hat weiter umcodiert.
- Feldkatalog, Platzbedarf und Einstiegsseite neu erzeugt; die
  Grössentabelle in Architekturtext und Einseiter übernommen.
- 19 Läufe und das Release als `LN2` in `config/referenzstand.csv` gepinnt.
  Die LN1-Pins bleiben.

**Was nicht mitging, mit Absicht.** Datierte Messungen („Nachgemessen am …",
der Schnappschussvergleich vom 11./12.9., die 55,9 % vom 18.9.) und die
Historie in dieser Datei. Zwei Zahlen, die `serving/source_movement` nur
ähnlich sehen, stehen jetzt in `SCHUTZ` von `test_dokumentzahlen.py`.

**Was offen bleibt.**
- `silver/source_change` hängt an der Lauf-Historie: lokal 95'484 Zeilen, auf
  `srv01` am 10.11. 79'801 (`serving/source_movement` im Release). Das
  Aufräumen vom 10.11. hat die Läufe gelöscht, aus denen der Serverwert
  entstand; nachbauen lässt er sich nicht mehr. Der Feldkatalog beschreibt
  die lokalen Manifeste, die Einstiegsseite das Release.
- Abschnitt 8.7 des Konzepts und Notebook 34, Abschnitt 5.2, nennen für die
  Geo-Lücke noch die Werte des Einjahresbaus (Sexualdelikte 12,0×, Betrug
  3,78 % gegen 0,19 %, „Faktor 20"); das Notebook rechnet seit dem 4.10. über
  sechs Jahrgänge und gibt heute 7,5×, 6,90 % gegen 0,10 % aus. Älter als
  dieser Stand, und eine Aussage zu H1 — nicht hier angefasst.

---

## 12.11.2026 · `aufraeumen` entfernt die alten Fassungen zuletzt (Branch `fix/aufraeumen-reihenfolge`)

**Was geschah.** Beim Aufräumen auf `srv01` am 10.11.2026
(`--loeschen --fassungen --auch-fern`) entfernte das Werkzeug zuerst die
alten Fassungen und löschte danach sechs Releases. In einem versionierten
Eimer setzt dieses Löschen nur Markierungen: Die 530 MB der Releases blieben
als 140 alte Fassungen liegen, und erst ein zweiter Durchgang gab sie frei.

**Was sich ändert.** Die Fassungen gehen jetzt als letzter Schritt weg, nach
Läufen, halben Releases und Releases — und unabhängig davon, ob der Bericht
vor dem Löschen welche gefunden hatte, denn das Löschen erzeugt sie erst. Ein
Durchgang lässt oben keine Reste mehr.

**Zahlen.** 2'912 → **2'913 Tests**, Standardlauf 2'801 → **2'802**, im frischen Klon 2'723 → **2'724**.

---

## 12.11.2026 · Eine gescheiterte Quelle wird nachgefasst, statt den Lauf zu fällen (Branch `feature/ingestion-nachfassen`)

**Was geschah.** Am Montag, 9.11.2026, antwortete Socrata vormittags nicht.
Chicago 2021 stand als erste Stufe vorn, der Lauf brach ab, und Detroit,
Census und Wetter luden gar nicht erst — auf `srv01` wie im GitHub-Datenlauf.
Das Wochenrelease fehlte. Am Nachmittag lief derselbe Abruf glatt durch. #218
macht den einzelnen Abruf zäher; fällt er trotzdem, fiel bisher alles.

**Was sich ändert.**
- Die Ingestion fährt jede Quelle, auch nach einem Fehler — die Quellen
  hängen nicht voneinander ab. Was scheitert, kommt nach **30** und nach
  weiteren **60 Minuten** noch einmal dran (`run_all --nachfassen`, Vorgabe
  `30 60`; ohne Wert kein zweiter Versuch). Das Protokoll in
  `pipeline_run.json` nennt je Stufe `versuche`.
- **Abgeleitet wird weiterhin nur, wenn am Ende jede Quelle da ist.** Bleibt
  eine rot, entsteht kein Silver, kein Gold und kein Release — die Zusage
  „kein halber Stand" gilt unverändert. Innerhalb der Ableitung bricht die
  erste gescheiterte Stufe ab wie bisher.
- Der Volllauf auf `srv01` (`docker/srv01-datenlauf.sh full`) ruft die
  Quellen nicht mehr einzeln mit `set -e`, sondern über `laden` mit denselben
  Pausen; ein Test hält beide Pausenlisten gleich.

**Was das kostet.** Ein roter Lauf dauert bis zu anderthalb Stunden länger.
Der GitHub-Datenlauf brauchte am 11.11. 36 Minuten, mit dem Nachfassen
höchstens gut zwei Stunden — unter seiner Grenze von 180.

**Zahlen.** 2'900 → **2'912 Tests**, Standardlauf 2'789 → **2'801**, im frischen Klon 2'711 → **2'723**.

## 10.11.2026 · Die Konsolensicherung packt keine Releases mehr ein, die der Eimer schon hält (Branch `feature/konsolensicherung-schlank`)

**Was geschah.** Am 10.11. war der Eimer `urban-crime` über seinem
Kontingent und schreibgeschützt; der Volllauf des Tages scheiterte daran, und
die Konsole versuchte ihre Sicherung seit Mitternacht alle fünf Minuten
vergeblich. Unter `backups/control/` lagen **11,2 GB** — zwölf tägliche
Sicherungen seit dem 31.10., jede inzwischen **1,74 GB** gross, weil
`object_store.backup` alle lokalen Releases in den Tarball packte. Dieselben
Releases liegen ohnehin unter `releases/` im Eimer. Gelöscht wurde keine
Sicherung, und `aufraeumen` kennt das Präfix nicht.

**Was sich ändert.**
- Ein lokales Release kommt nur noch ins Archiv, wenn der Eimer es nicht
  schon hält: `releases/<Kennung>/release.json` mit denselben Bytes.
  `release.json` geht immer zuletzt hoch, das Release ist dann vollständig
  dort. `backup.json` nennt `releases_in_bucket` und `releases_archived`;
  beim Wiederherstellen holt `python -m orchestration.release holen` die
  ersten. Im lokalen Modus kommt weiterhin jedes Release mit.
- Nach jeder geprüften Sicherung bleiben die neuesten **`ADMIN_BACKUP_KEEP`
  (Vorgabe 7)**; ältere werden samt allen Fassungen endgültig gelöscht, die
  gerade geschriebene nie, fremde Schlüssel unter dem Präfix nie.

**Folge beim Einsetzen.** Die erste Sicherung nach dem Einsetzen behält
sich selbst und die sechs neuesten alten und löscht den Rest endgültig — auf
srv01 die sechs vom 31.10. bis 5.11., zusammen 3,4 GB (je 0,50 bzw. 0,63 GB,
am 10.11. gemessen). Die übrigen sechs alten mit 7,8 GB fallen in den sechs
Tagen danach nacheinander weg; dann liegt unter `backups/control/` nur noch
eine Woche schlanker Sicherungen.

**Zahlen.** 2'889 → **2'900 Tests**, Standardlauf 2'778 → **2'789**, im frischen Klon 2'700 → **2'711**.

## 9.11.2026 · Der Chicago-Abruf hält eine Überlast von Socrata aus (Branch `feature/chicago-abruf-robust`)

Der Montagslauf auf srv01 brach am 9.11. um 04:48 ab, ein Nachholversuch um
11:34 ebenso. Beide Male lieferte data.cityofchicago.org minutenlang
Timeouts und 503. Der Abruf gab nach fünf Versuchen auf, mit 60 s Lesefrist
und zusammen 31 s Pause. Danach liefen Detroit, Census, Wetter, Silver, Gold
und das Release wegen `set -e` nicht mehr. Derselbe Timeout steht auch im
roten GitHub-Datenlauf vom 2.11.

`chicago_pipeline.download_chicago` wartet jetzt länger:
- **Getrennte Fristen:** 15 s für den Verbindungsaufbau, 180 s für das
  Lesen. Ein toter Host fällt weiter schnell auf, eine langsame Seite darf
  drei Minuten dauern.
- **Acht statt fünf Versuche:** Die Pause verdoppelt sich (Faktor 2,
  gedeckelt bei 120 s), zusammen gut sechs Minuten statt 31 s.
- Das gilt für 429/5xx ebenso wie für Timeouts.
- **Die Seite wird neu angefragt:** Bricht die Verbindung erst beim Lesen
  der Antwort ab, wiederholt urllib3 nicht mehr, weil die Kopfzeilen schon
  da sind. So scheiterte der zweite Nachholversuch am 9.11. um 22:08 bei
  Chicago 2023 mit „Connection reset by peer", nachdem 2021 und 2022 schon
  durch waren. `fetch_raw` fragt dann die ganze Seite neu an, bis zu
  dreimal, nach 60 s und 120 s Pause. Ebenso nach einem Verbindungsfehler,
  wenn die urllib3-Versuche aufgebraucht sind. Ein HTTP-Fehler und kaputtes
  JSON lösen keinen neuen Versuch aus.

Die Seitengrösse bleibt bei 10'000. Kleinere Seiten hätten die Raw-Schicht
anders geschnitten, eine Datei je API-Antwort. Was geladen wird, bleibt
gleich, deshalb steigt kein Ladevertrag.

Neu gewacht: 8 Tests in `tests/chicago_pipeline/test_download_chicago.py`.
- Die Pausen überbrücken mindestens fünf Minuten.
- Verbinden und Lesen haben getrennte Fristen.
- Nach einem abgerissenen Körper, einem Verbindungsfehler oder einem Timeout
  wird die Seite neu angefragt, die Pause verdoppelt sich, und nach dem
  letzten Versuch bricht der Abruf ab.
- Nach einem HTTP-Fehler oder erschöpften 5xx-Versuchen wird die Seite
  nicht neu angefragt.

Nicht in diesem PR: Ein Ausfall von Chicago reisst weiterhin den ganzen
Datenlauf mit.

**Zahlen.** 2'881 → **2'889 Tests**, Standardlauf 2'770 → **2'778**, im frischen Klon 2'690 → **2'700** (am 10.11. gemessen; #219 hatte diese Zahl nicht nachgeführt).

## 8.11.2026 · Die Ingestion liest ihre Quellen aus einer Datei (Branch `feature/ingestion-konfigurierbar`)

Bisher waren beide Ingester fest auf ihre Stadt geschrieben: Adresse,
Datensatz, Feldnamen, Zeitzone und das gepinnte Schema standen als Konstanten
im Code. Jetzt stehen sie je Stadt in **`config/quellen.toml`**. Gelesen wird
die Datei von **`storage.quellen`**, und zwar streng: Ein unbekannter,
fehlender oder falsch getippter Schlüssel bricht ab.

**Die Adapter:**
- **Socrata:** `chicago_pipeline.download_chicago`. Mit `--source <name>`
  lädt er einen anderen Socrata-Eintrag.
- **ArcGIS:** `detroit_pipeline.detroit_arcgis` mit `extract_detroit`, mit
  derselben Option `--source <name>`.

Die Modulnamen und die bisherigen Konstanten (`API_URL`, `FIELDS`,
`DETROIT_LAYER_URL`, `SOURCE_TIMEZONE`, …) bleiben. `use_source` setzt sie auf
die gewählte Quelle, und alle Funktionen lesen sie zur Laufzeit. Ein Prozess
lädt eine Quelle.

**Warum `storage.quellen` und kein eigenes Paket:** Ein zwölftes Paket hätte
das Architekturbild und die Paketzahl in den Abgabedokumenten geändert, nur
wegen eines Lesers von gut hundert Zeilen. `storage` liest schon die
Ablage-Konfiguration, und alle Ingester benutzen es.

**Nachweis, dass sich nichts ändert:** Dieselben Läufe wurden aus festen
Eingaben einmal mit dem Code von `main` und einmal mit diesem Branch gebaut,
jeweils in einem eigenen Prozess:
- **Chicago:** Raw-Seiten, Bronze-Parquet und beide Manifeste (ohne
  Zeitstempel) waren byteweise gleich, für Voll- und Delta-Lauf.
- **Detroit:** Manifest, Zeilen, Raw-Antworten, Schema, Zeitfenster und
  `where`-Ausdrücke waren gleich, für alle vier Laufarten.

Kein Ladevertrag steigt deshalb, und kein gepinnter Lauf wird berührt.

**Keine dritte Stadt.** Was eine bräuchte, steht neu in
`docs/intern/dritte-stadt.md`: welche der zehn grössten US-Städte in Frage
kommen, mit Plattform, Deliktcode und Änderungsstempel, am 8.11. direkt an
den APIs erhoben. Dazu, was Schicht für Schicht noch fehlt. Eingetragen im
Wegweiser und in Konzept 11.5.

Neu gewacht:
- `tests/storage/test_quellen.py` (22 Tests): die abgelegten Werte beider
  Städte, die strenge Prüfung und dass beide Studienstädte beschrieben sind.
- 5 Tests in `tests/chicago_pipeline/test_download_chicago.py`.
- `tests/detroit_pipeline/test_quelle_detroit.py` (6 Tests): Eine andere
  Quelle ändert jeden stadtgebundenen Wert, und eine unbrauchbare bricht
  beim Aufruf ab.

**Zahlen.** 2'846 → **2'879 Tests**, Standardlauf 2'735 → **2'768**, im frischen Klon 2'657 → **2'690**.

## 8.11.2026 · Das Dashboard zeigt Fallrate und Armut (Branch `feature/brett-sozial`)

Die ACS-Werte zu Armut und Einkommen liegen seit Gold-Vertrag 6 je Tract und
Vintage in `dim_tract_acs`, aber kein Brett zeigte sie. Das neue Brett heisst
**»Soziales Umfeld«** (`/sozial`) und steht nach »Geografie«. Es hat dieselbe
Leiste wie die »Geografie« und zählt Fälle.

- **Karten** in zwei Arten, umschaltbar:
  - **Nebeneinander:** je Stadt die Fallrate (blau, dieselben Klassen wie auf
    der »Geografie«) und die Armutsquote (orange).
  - **Übereinander:** eine **bivariate** Karte mit 3×3 Farben. Die Stufen sind
    Terzile über beide Städte zusammen, Palette nach Joshua Stevens.
- **Rate nach Armutsband**, mit gemeinsamen Bändern (unter 10 %, 10–20,
  20–30, 30–40, ab 40 %). Fünftel je Stadt hätten Ungleiches verglichen:
  Detroits ärmstes Fünftel beginnt bei 45 %, Chicagos bei 29 %.
- **Streudiagramm** der Tracts, Armutsquote gegen Rate (logarithmisch).
- **Je Stadt:** der Faktor zwischen dem ärmsten und dem reichsten Band,
  Spearmans Rangkorrelation mit Armut und Einkommen, und wie viele Tracts
  kein Einkommen haben.

Die Rate je Tract kommt aus derselben Funktion wie auf der »Geografie«
(`geografie.geografie`). Ein Wächter hält beide gleich.

**Erster Befund** (lokal, 2024, Fälle je 1'000):
- **Chicago** steigt von 72,6 (unter 10 % Armut) auf 160,1 (30–40 %); die
  Rangkorrelation beträgt 0,52.
- **Detroit** bleibt fast flach (112–147), liegt aber schon bei geringer
  Armut höher als Chicago; die Rangkorrelation beträgt 0,22.

Die Zahlen sind nicht bewacht und stehen in keinem Abgabedokument.

Ein Release ohne Armutsspalten lädt weiter, das Brett zeigt dann keine
Armut.

Neu gewacht: `tests/serving/test_sozial.py` (9 Tests), dazu `/sozial` in den
Seiten- und Reitertests.

**Zahlen.** 2'834 → **2'846 Tests**, Standardlauf 2'723 → **2'735**, im frischen Klon 2'645 → **2'657**.

## 8.11.2026 · Das Dashboard zeigt das Wetter (Branch `feature/brett-wetter`)

Das Konzept führt das Wetter als „dritte Zeitachse“ (`gold/dim_city_day`).
Bisher zeigte es kein Brett. Das neue Brett heisst **»Wetter«** (`/wetter`)
und hat dieselbe Leiste wie »Zeitverlauf«: Stadt, Zeitraum, Kategorie.
Gezählt werden Fälle (`counts_case`).

**Die Jahreszeit ist die Falle.** Im Sommer ist es warm, und im Sommer
geschieht mehr. Über alle Tage 2021–2025 hängen Höchsttemperatur und Fälle je
Tag mit r = 0,56 (Chicago) und 0,59 (Detroit) zusammen. Misst man jeden Tag
am Mittel seines Monats, bleibt r = 0,39 und 0,33. Das Brett zeigt deshalb
beides:

- **Kennzahl je Stadt:** wie viel Prozent mehr Fälle ein Tag je Grad über
  seinem Monatsmittel hat, mit 95-%-Intervall. Das Intervall ist eher zu
  schmal, weil aufeinanderfolgende Tage sich ähneln. 2024: Chicago
  +0,64 %, Detroit +0,60 %.
- **Die Jahreszeit:** Temperatur und Fälle je Tag nach Monat.
- **Roh:** Fälle je Tag nach Temperaturband. Hier steckt die Jahreszeit mit
  drin.
- **Bereinigt:** Abweichung vom Monatsmittel nach Temperaturabweichung, und
  für trocken, leicht, nass (ab 5 mm) und Schnee. 2024: Schneetage liegen in
  Chicago 3,5 %, in Detroit 5,6 % unter dem Monatsmittel.

**Zwei Regeln für die Tage:**
- Ein Tag nach dem Datenende einer Stadt zählt nicht als Tag ohne Fall.
- Ein Tag ohne Fall innerhalb des Fensters zählt als Null.

Ein Release ohne `dim_city_day` lädt weiter. Die Zahlen hier sind lokal
gemessen und nicht bewacht. Sie stehen im Code, nicht in den
Abgabedokumenten.

Neu gewacht: `tests/serving/test_wetter.py` (10 Tests), dazu `/wetter` in den
Seiten- und Reitertests.

**Zahlen.** 2'821 → **2'834 Tests**, Standardlauf 2'710 → **2'723**, im frischen Klon 2'632 → **2'645**.

## 8.11.2026 · Die Filter der Quellbewegung sind ohne Daten gesperrt (Branch `fix/quellbewegung-filter-ausgrauen`)

Auf `srv01` standen Jahrgang und Beobachtungszeitraum nach dem Einsetzen von
#213 leer und liessen sich nicht bedienen. Der Grund: Das aktive Release vom
7.11. führt `source_movement` noch nicht, das Brett hat also keine Paare, aus
denen es die Auswahl füllen könnte.

Jetzt sind die Felder in diesem Fall gesperrt, grau und zeigen „keine
Daten“. Ein Hinweis beim Darüberfahren nennt den Grund. Ein gesperrtes Feld
schickt das Formular nicht mit; die Anfrage nimmt dann die Vorgabe.

Neu gewacht: `test_ohne_paare_sind_die_filter_gesperrt_statt_leer`.

**Zahlen.** 2'820 → **2'821 Tests**, Standardlauf 2'709 → **2'710**, im frischen Klon 2'631 → **2'632**.

## 8.11.2026 · Das Dashboard zeigt die Quellbewegung (Branch `feature/brett-quellbewegung`)

Was die Quellen nachträglich ändern und löschen, stand bisher nur in
`silver/source_change` und in Notebook 37 — kein Brett zeigte es. Jetzt gibt
es ein sechstes: **»Quellbewegung«** (`/quellbewegung`). Es beantwortet vier
Fragen:

- Welche Felder ändern sich und wie oft? Je Stadt, weil die Felder anders
  heissen. Zeitstempel sind zuschaltbar.
- Wie oft wird derselbe Eintrag geändert?
- Welche Einträge verschwinden und welcher Deliktsart waren sie? Das zeigt
  das Brett auf NIBRS gebracht und neben dem Anteil der Kategorie an allen
  Taten.
- Löscht oder ändert eine Stadt auffallend mehr?

Für die letzte Frage zählt das Brett je 10'000 Einträge und Monat, weil die
Vergleichspaare zwischen drei Stunden und 28 Tagen auseinanderliegen.
Geprüft wird mit dem exakten bedingten Test auf gleiche Poisson-Raten.

Dafür war dreierlei nötig:

1. **`silver/source_change` Vertrag 4.** Jede Zeile trägt jetzt `quellcode`
   und `quellkategorie`, jedes Paar `bestand_vorher` und `bestand_nachher`.
   - Vorher trug eine verschwundene Zeile nur ihren Schlüssel. Ihr Inhalt
     steht in keinem späteren Stand mehr; was gelöscht wurde, war damit nicht
     mehr zu sagen.
   - Beides klebt wie die Datierung.
   - Dazu der `jahrgang` des Paares. Er stammt aus dem Manifest des Laufs,
     nicht aus der Datei, und wird nachgetragen, ohne einen schon gezählten
     Bestand zu verlieren.
   - Für die 17 Paare im Eimer wird es beim nächsten Lauf nachgetragen. Die
     Vorgänger-Schnappschüsse aller 13 Löschungen liegen noch dort (geprüft am
     8.11.2026 auf `srv01`).
2. **`serving/source_movement`** (neu, `serving.build_source_movement`, Vertrag
   1). Die Tabelle bringt die Bewegung ins Release, übersetzt die Arten,
   markiert Zeitstempel und setzt `nibrs_code` über den heute gültigen
   Crosswalk. `event_year` trägt den Jahrgang.
   - Serving statt Gold: Die Tabelle beschreibt die Quelle, nicht die Taten.
     Im Stern hinge sie an keinem Tag und keinem Tract, und eine achte
     Sterntabelle hätte einen ES-Index und viele Dokumentstellen verlangt.
   - Ohne `silver/source_change` entsteht sie leer und mit Vermerk.
   - Neue Stufe in `run_all` (jetzt sechzehn), in `VOLLSTAENDIG`, im
     Platzbedarf (Taten) und im Feldkatalog. In der Konsole hat die Stufe ein
     Etikett und bekommt `--config-root`.
3. **Das Brett** (`serving.dashboard.quellbewegung`, HTML, JS).
   - Ein älteres Release ohne die Tabelle lädt weiter; das Brett sagt dann,
     dass sie fehlt.
   - `starteBrett` kommt jetzt ohne Jahr- und Kategoriewahl aus.
   - **Zwei Filter**, auf Christians Wunsch am selben Tag:
     - **Jahrgang** (Tatjahr): Mit ihm misst der Anteil an den Taten nur
       diesen Jahrgang.
     - **Beobachtungszeitraum** von–bis Monat: Er wählt die Paare nach dem
       Monat ihres jüngeren Abzugs. Eine Bewegung geschah irgendwann zwischen
       den beiden Abzügen, sie lässt sich nur ihrem Paar zuordnen, keinem Tag.
   - Ein Release ohne `event_year` lädt weiter; der Jahrgangsfilter bleibt dann
     leer.
   - Die Jahrgangs-Spalten gehören noch zu Vertrag 4 und Vertrag 1. Beide
     waren nur auf diesem Branch und sind nie ausgeliefert worden.

**Erster Befund, lokal** (ein Chicago-Paar, vier Detroit-Paare): Chicago hat
5 Einträge entfernt, drei davon Sexualdelikte (NIBRS 11D, 36A), dazu
Pornografie (370) und ein Fahrzeugdiebstahl. Detroit hat keinen entfernt.
Das ist **nicht auffällig**: Bei gleicher Rate wären 4,6 der 5 Löschungen in
Chicago zu erwarten (p = 1,0), weil Chicago elfmal mehr Eintragsmonate hat.
Auffällig ist dagegen Detroits Änderungsrate. Meist ist es `case_status`
(`ACTIVE → INACTIVE` 495-mal); Chicago ändert vor allem `arrest`.

Neu gewacht: 9 Tests in `test_build_source_change.py` (Deliktsart je Art,
Bestand, Jahrgang, Kleben, Nachtrag aus Vertrag 3) und `tests/serving/test_quellbewegung.py`
(33 Tests: Test auf gleiche Raten, Filter, Bau, Brett, API); die übrigen kommen aus Parametern, die aus den Registern abgeleitet sind (Seiten, Vertragsversionen, Stufen).

**Zahlen.** 2'770 → **2'820 Tests**, Standardlauf 2'659 → **2'709**, im frischen Klon 2'581 → **2'631**.

## 7.11.2026 · Der Nachweis ist an sein Release gebunden (Branch `docs/nachweis-mit-release`)

`docs/nachweise/2026-11-07_6a36360/` ist vom `main`-Commit des Merges von
#211 erzeugt und auf dem lokalen Release `2026-11-07T13-12-32Z` gebaut. Er
meldet **„Release passt: ja“**: Silvers Fingerabdruck `cac64863…` steht im
`derived_from` dieses Releases. Wer die Hashes des Releases nachrechnet,
kann damit auch die Ausgaben der Notebooks einordnen.

Der vorige Nachweis (`…_7dd8f89`) ist entfernt. Er war mit dem falschen
Vergleich entstanden („nein“) und ist überholt; der Ordner bleibt in der
Geschichte von #210.

**Nebenbei gefunden:** Zwei Nachweise vom selben Tag ordnete der
Ordnername nach dem Commit-Hash, und `6a36360` stand vor `7dd8f89`. Der
Wächter hätte also den älteren für den jüngsten gehalten. Werkzeug und
Wächter sortieren jetzt nach `erstellt_utc`
(`build_nachweise.nach_erstellung`).

Neu gewacht: `test_der_juengste_nachweis_ist_an_sein_release_gebunden`. Ohne
Release-Bindung ist der jüngste Nachweis rot.

**Zahlen.** 2'769 → **2'770 Tests**, Standardlauf 2'658 → **2'659**, im frischen Klon 2'580 → **2'581**.

## 7.11.2026 · Der Datenlauf baut alle Jahrgänge, der Nachweis erkennt sein Release (Branch `fix/datenlauf-und-release`)

**Der GitHub-Datenlauf war seit dem 21.9.2026 rot**, sieben Läufe in Folge.
Es gab zwei Ursachen und einen echten Befund:
- **Die Strecke baute nur 2024.** Ohne `--jahre` gilt `VORGABE_JAHRE`. Die
  Drift-Prüfung hielt 348'378 Zeilen gegen die dokumentierten 1'875'374 und
  meldete −81 %. Jetzt baut der Lauf `--jahre 2021-<heute>`, wie
  `docker/srv01-datenlauf.sh`. Die Zeitgrenze steigt von 60 auf 180 Minuten;
  2024 allein brauchte knapp sieben.
- **Notebook 36 las einen gepinnten LN1-Lauf**, den ein frischer Lauf nicht
  hat. Es läuft dort nicht mehr. Belegt wird es über `docs/nachweise/`, und
  `tests/test_datenlauf_workflow.py` hält beides: nicht im Datenlauf, aber
  im Nachweiswerkzeug.
- **Detroits Rate driftet tatsächlich:** frisch 133,8 je 1'000 gegen
  dokumentierte 133,1, über der Toleranz von 0,1. Das ist E-1 und bleibt
  rot, bis E-1 entschieden ist. Die Drift-Prüfung ist dafür da.

Damit ist der Datenlauf ausserdem ein vollständiger Neuaufbau aus den
Quellen in einer zweiten Umgebung (Linux-Runner statt macOS), wie ihn
LN1-Punkt 2 vermisste.

**Der Nachweis verglich die falschen Fingerabdrücke.** `release_passt_zum_arbeitsstand`
hielt Silvers `input_fingerprint` gegen den des ganzen Releases, der über
alle Eingaben geht. Er hätte also nie „ja“ gesagt. Richtig ist der Eintrag
`derived_from` → `silver/crime_offense` im `release.json`. Für den
nächsten Nachweis ist das korrigiert.

**Lokales Release `2026-11-07T13-12-32Z`:** mit dem Code von `74a1a3f` aus
den vorhandenen Bronze-Läufen gebaut (`run_all --ohne-ingestion --jahre
2021-2026 --release`, `STORAGE_BACKEND=local`), mit denselben Zahlen.
Nachgezogen sind die Einstiegsseite, `platzbedarf.md` und die
Releases-Grösse in beiden Architekturdokumenten (935,0 → 1'116,3 MB, ein
Release mehr). Der Nachweis darauf folgt vom `main`-Commit dieses Merges.

**Zahlen.** 2'767 → **2'769 Tests**, Standardlauf 2'656 → **2'658**, im frischen Klon 2'578 → **2'580**.

## 7.11.2026 · Die Konsolentests starten von der Vorgabe (Branch `docs/nachweis-auf-main`)

Seit #209 liegt `config/platform_admin_settings.json` in Git, mit sechs Jobs
und 2021–2026. Das ist richtig, denn die Konsole hält vor einem Impact die
aktiven Einstellungen gegen `main`. Die Konsolentests legen ihren Store aber
aus dem echten Projektordner an und sind um `DEFAULT_SETTINGS` gebaut: um
die Positionen der Jobs, den Zeitraum 2024 und dessen neun Baubefehle. Mit
der echten Datei scheiterten **87 von 224**. Auf `main` war die PR-Prüfung
damit rot, und jeder Pull Request erbte das, weil GitHub gegen den
zusammengeführten Stand prüft.

- `store.repository_settings(project)` liest die Datei, sonst gilt die
  Vorgabe. Bisher stand das inline in `Store.initialize`; das Verhalten ist
  unverändert.
- `tests/platform_admin/conftest.py` setzt dafür in jedem Konsolentest die
  Vorgabe ein.
- `tests/test_konsole_einstellungen.py` (3 Tests) steht ausserhalb davon und
  prüft die echte Datei: Sie ist gültig, der Store übernimmt sie als Basis,
  und ihr Zeitraum ist 2021–2026.

**Für `srv01`:** Die Änderung liegt in `src/`. Das eingesetzte Abbild
(`7927864`) entspricht danach nicht mehr `main`, und ein Impact scheitert an
der Attestierung, bis das neue Abbild eingesetzt ist.

**Zahlen.** 2'764 → **2'767 Tests**, Standardlauf 2'653 → **2'656**, im frischen Klon 2'575 → **2'578**.

## 7.11.2026 · Die Notebooks liegen ausgeführt bei (Branch `feature/notebook-nachweise`)

Die Beurteilung von LN1 (3.11.2026) sagt dreimal dasselbe: Der Replay in
Notebook 36 und die Benchmarks in 31 und 33 seien als Code vorhanden, *„seine
wiederholte Ausführung aber nicht durch gespeicherte Notebook-Ausgaben
belegt“*. Die Notebooks bleiben trotzdem ohne Ausgaben
(`tests/test_notebooks.py`). Neu liegen sie **daneben ausgeführt**:
`docs/nachweise/<datum>_<commit>/` enthält je Notebook eine HTML-Datei mit
allen Ausgaben, lesbar ohne Python und ohne Daten. Dazu kommt
`nachweis.json` mit Commit, Umgebung, Laufzeit und Datenstand.

**`tools/build_nachweise.py`** führt die Notebooks 31 und 33–37 aus:
- **in einer Kopie des Projekts:** Code aus `git archive` des Commits,
  `data/` per `cp -c` geklont, `STORAGE_BACKEND=local`, keine `.env`.
  `PYTHONPATH` und `PROJECT_ROOT` zeigen auf die Kopie, sonst fände
  `import orchestration` über `pip install -e` das echte Repository. Das
  prüft das Werkzeug vor dem ersten Schritt.
- **nach einem Neubau:** In der Kopie läuft zuerst `run_all --ohne-ingestion`
  mit den Jahrgängen des vorhandenen Baus. Die Notebooks 34, 35 und 37 lesen
  nur einen bestätigten Bestand (E-5), und so belegt der Nachweis zugleich,
  dass der Commit aus den vorhandenen Bronze-Läufen durchbaut. Der Neubau
  ergab dieselben Zahlen wie die Dokumente: 1'875'374 Zeilen Silver,
  1'851'946 Gold.
- **nur von einem sauberen Stand:** `notebooks/`, `src/`, `config/` und
  `tools/` müssen dem Commit entsprechen. Ein Ordner wird nie überschrieben.
- **ohne Rechnerpfade:** Kopie, Repository, Temp-Verzeichnis und
  Heimverzeichnis werden in den Ausgaben ersetzt.

**Erster Nachweis** `2026-11-07_7dd8f89`, 2,3 MB, erzeugt vom `main`-Commit des Merges. Der zuerst abgelegte Nachweis nannte den Branch-Commit `cbf3a95`, den es nach dem Squash auf `main` nicht gibt; ersetzt. Beide Läufe ergaben denselben Datenstand (`cac64863…`):
- Notebook 36: alle drei Neubauten mit `Inhalt identisch: True` und
  gleichem Eingabeabdruck, Median 22,9 s, Spannweite 22,7 bis 23,4 s.
- Notebook 33: vier Abfragen auf beiden Wegen identisch.

Das lokale Release `2026-10-17T08-38-50Z` trägt einen anderen
Eingabe-Fingerabdruck als der Arbeitsstand. Der Nachweis sagt das
ausdrücklich („Release passt: nein“) und behauptet keine Bindung, die nicht
besteht. Vor der LN2-Abgabe deshalb das Abgabe-Release bilden und den
Nachweis erneuern.

**Nebenbei gefunden, in Notebook 36:** Der Replay rief `run_all
--ohne-ingestion` ohne `--jahre` auf, baute also nur 2024 und schrieb ins
echte `data/`. Lokal hätte das den Stand 2021–2026 ersetzt und den Vergleich
scheitern lassen. Jetzt nimmt es die Jahrgänge aus `pipeline_run.json`.

**Weiter offen:** Der wöchentliche GitHub-Datenlauf (`datenlauf.yml`) ist seit
dem 21.9.2026 rot. Notebook 36 liest in Zelle 5 einen gepinnten
Chicago-Lauf, den die CI nicht hat.

Neu gewacht: `tests/test_nachweise.py` (16 Tests). Er hält den Abdruck der
**Codezellen** je Notebook gegen den jüngsten Nachweis. Ändert sich Code,
ist der Nachweis veraltet und der Test rot; Markdown darf sich ändern. Er
prüft ausserdem die HTML-Hashes, die Abwesenheit von Rechnerpfaden und
`docs/nachweise/README.md` als Erzeugnis. Nachgezogen: Wegweiser,
Konzept 11.3, README und die Architekturbilder (12 Generatoren).

**Auf Windows** checkte Git die HTML-Dateien zuerst mit CRLF aus, und alle sechs
Hashes waren dort falsch (Lauf 42364142333). #207 war schon gemergt, bevor
die Korrektur kam; sie folgt im Branch `docs/nachweis-auf-main`. `.gitattributes` legt
`docs/nachweise/**` jetzt mit LF fest, das Werkzeug schreibt mit
`newline="\n"`, und ein Test hält die Regel.

**Zahlen.** 2'736 → **2'764 Tests**, Standardlauf 2'625 → **2'653**, im frischen Klon 2'547 → **2'575**. Davon 17 aus diesem Eintrag und 11 aus dem darunter (#208), der die Zahlen nicht nachgezogen hatte.

## 7.11.2026 · Mapping-Basis und Image werden getrennt attestiert (lokale Korrektur)

Der erneute Impact-Lauf auf `srv01` meldete vier Mapping-Dateien als von Main
abweichend. Die erzeugten CSV-Dateien enthalten CRLF; der Import in die
Konsolen-Datenbank liest sie als Text mit LF. Die bisherige Attestierung
ersetzte die Image-Hashes durch Hashes dieses Datenbanktexts und verglich
dadurch unterschiedliche Bytes trotz gleichem Mapping-Inhalt.

Die Prüfung behält nun die Originalbytes des Images für den Abgleich mit
Git-Main. Zusätzlich muss die gespeicherte Mapping-Basis zu den CSV-Dateien
des Images passen; nur ein führender UTF-8-BOM und Zeilenenden werden für
diesen Textvergleich vereinheitlicht. Andere Inhalte sowie zusätzliche oder
fehlende Dateien bleiben gesperrt. Während des Builds werden beide Prüfungen
erneut ausgeführt. Bestehende Datenbankrevisionen und erzeugte CSV-Dateien
werden nicht umgeschrieben; eine Datenbankmigration ist nicht erforderlich.

Nach einer veröffentlichten Mapping-Änderung muss für den nächsten
Kandidatenlauf das Image den entsprechenden Mapping-Stand tragen. Die
Korrektur benötigt ein neues Worker-Image und dessen Deployment; sie ist
hier zunächst nur lokal integriert. Regressionstests prüfen CRLF/LF,
BOM, echte Inhaltsabweichungen, fehlende Dateien und Änderungen während
des Builds sowie den vollständigen `capture`-Pfad mit SQLite-Revisionen.

---

## 6.11.2026 · Elasticsearch und Kibana sind auf srv01 gelöscht (Branch `docs/es-kibana-geloescht`)

C-9, letzter Handgriff auf dem Server. Seit dem 1.11.2026 standen beide
gestoppt als Rückweg. Der erste Datenlauf ohne sie (2.11.2026) war grün,
und das Dashboard hat sein Release von selbst nachgeladen. Darum sind am
6.11.2026 auf Christians Ja gelöscht worden:

| Was | Grösse |
| --- | ---: |
| Container `urbancrime-elasticsearch-1`, `urbancrime-kibana-1` | — |
| Datenträger `urbancrime_elasticsearch-daten` | 1,69 GB |
| Datenträger `urbancrime_kibana-daten` | 36 B |
| Abbilder Elasticsearch und Kibana 8.19.22 und 8.15.0 | 9,06 GB |

Die Platte ging von 134 auf 124 GB belegt. Die vier Dauerdienste blieben
gesund. Compose meldet beim Takt keine Waisen-Container mehr.

Nachgezogen sind die Kommentare in `docker-compose.srv01.yml`, die README,
`storage-architektur.md` Abschnitt 16 und C-9 in `offene-punkte.md`.

**Auch erledigt (6.11.2026):** Christian hat in `/srv/docker/config/srv01.yaml`
(ausserhalb des Repositorys) den Pflicht-Datenträger `urbancrime_kibana-daten`
und die beiden erwarteten Container herausgenommen. `srv01 doctor` meldet
danach nichts mehr zu Urban Crime. Offen bleibt nur die Route
`urbancrime-kibana` (Christian).

Keine Zahl geändert.

## 5.11.2026 · Das Abbild trägt, was die Konsole attestiert (Branch `fix/impact-abbild-attestierbar`)

Der erste Impact-Job auf `srv01` (3.11.2026) scheiterte sofort mit
`Builddatei fehlt: requirements.txt`. Bevor ein Impact baut, prüft die
Konsole, dass der Worker genau den Stand von `main` trägt
(`release_flow.capture`). Dazu vergleicht sie jede Datei aus `src/crime/`
und `config/` sowie die Baudateien mit dem Git-Baum. Das Strecken-Abbild hat
`requirements.txt`, `requirements.lock` und `Dockerfile` aber nie nach
`/app` kopiert. Lokal fiel das nicht auf, weil dort die Projektwurzel das
Repository selbst ist.

Auf `srv01` am Abbild von `60f29f2` nachgemessen: Ausser diesen drei Dateien
stimmte jede Datei mit Git überein. Im Abbild lag zusätzlich nur das
`egg-info`, das `pip install -e` anlegt. Die Attestierung hätte also auch
nach der ersten Fehlermeldung nicht bestanden.

- `Dockerfile` kopiert die drei Baudateien nach `/app`.
- `release_flow.in_scope` lässt `*.egg-info` aus.
- `release_flow.source_inventory` und `tree_mismatch` trennen die Bestandsaufnahme
  von der Konsolendatenbank. `python -m platform_admin.release_flow /app`
  liest `git ls-tree -r` von stdin und nennt jede Abweichung.
- `abbilder.yml` führt genau das am frisch gebauten Abbild aus. Ein Abbild,
  das die Konsole nicht attestieren kann, fällt damit beim Bau auf und nicht
  erst, wenn jemand einen Impact anstösst.

Neu gewacht: `tests/platform_admin/test_image_attestation.py` (7 Tests) und
`test_das_abbild_wird_gegen_den_git_baum_gehalten`.

**Wann es greift:** mit dem nächsten Abbild-Bau und dem Einsetzen auf `srv01`.
Danach den Impact erneut anstossen.

**Zahlen.** 2'727 → **2'736 Tests**, Standardlauf 2'616 → **2'625**, im frischen Klon 2'538 → **2'547**.

## 1.11.2026 · Teilmonate gelten je Stadt (Branch `fix/c10-fenster-je-stadt`)

`serving/comparison_*` steigt auf **Vertrag 3** (C-10). `days_in_window`
misst am Fenster der jeweiligen meldenden Stadt, nicht mehr am gemeinsamen
beider Städte. Chicagos Daten enden am 26.9.2026, Detroits am 4.10. Mit dem
gemeinsamen Fenster hiess Chicagos September deshalb vollständig, obwohl vier
Tage fehlten. Ein Vergleich „September gegen August“ hätte für Chicago einen
Rückgang gezeigt, den es nicht gibt.

Lokal neu gebaut, die Teilmonate sind jetzt:

| Stadt | Monat | im Fenster | Tage |
| --- | --- | ---: | ---: |
| Chicago | September 2026 | 26 | 30 |
| Detroit | Oktober 2026 | 4 | 31 |

Vorher war nur Detroits Oktober eine Teilperiode. Summen und Zeilen ändern
sich nicht, nur die beiden Fensterspalten.

**Wann es greift:** Auf `srv01` ab dem nächsten Release. Das Dashboard liest
das aktive Release und rechnet sein Fenster deshalb weiter selbst je Stadt;
ein Release mit Vertrag 2 trägt noch das gemeinsame Fenster.

Neu gewacht: `test_das_fenster_gilt_je_stadt`. Zwei bestehende Erwartungen
sind mit Absicht geändert. In ihrer Vorrichtung liegen Detroits Daten nur am
1.1.2024, also sind Detroits erste Woche und sein Januar jetzt Teilperioden.
Der Feldkatalog ist aus seinem Generator nachgezogen, das Register unter
„Vertragsversionen“ ebenso.

**Zahlen.** 2'726 → **2'727 Tests**, Standardlauf 2'615 → **2'616**, im frischen Klon 2'537 → **2'538**.

## 1.11.2026 · Die Einstiegsseite führt zur Admin-Konsole (Branch `fix/einstieg-konsole`)

Die Seite nannte die Admin-Konsole „künftig“ und schrieb „Den Dienst gibt es
noch nicht“, obwohl die Konsole seit dem 31.10.2026 auf `srv01` läuft. Jetzt
ist sie ein Zugang. Auf dem Server führt ein Knopf zu
`urbancrime-admin.datenwerft.ch`. Lokal nennt die Karte
`python -m platform_admin serve`, weil die lokale Konsole ihre Adresse erst
beim Start samt Einmal-Token ausgibt.

Damit hat die Seite lokal sechs Zugänge, auf dem Server vier. Der Wächter
`test_die_admin_konsole_ist_ein_zugang` ersetzt den alten, der „künftig“
verlangte. Er prüft auch die abgelegte `docs/einstieg.html`. Die README-Stelle
dazu ist nachgezogen; sie sagte ausserdem noch, `start` sei „nicht in
Betrieb“. Die Testzahl bleibt.

## 1.11.2026 · Das Dashboard läuft auf srv01 (Branch `docs/dashboard-eingesetzt`)

Eingesetzt um 13:12. Elasticsearch und Kibana sind gestoppt und starten
nicht mehr von selbst. Container und Datenträger stehen als Rückweg.

- **Gemessen auf `srv01`:** Das erste Laden aus dem Eimer dauerte 11 s, alle
  fünf Bretter antworten. Die Spitze lag bei **429 MiB** von 640 (im
  Sekundentakt abgelesen), danach 299–319 MiB. Verfügbar auf der Maschine
  sind 3'963 statt 2'320 MiB.
- **`pruefe_stand`** findet Gold und Dashboard auf dem Release
  2026-10-26T03-35-21Z.
- **Die Einstiegsseite** ist mit den Serveradressen neu gebaut: Dashboard,
  DuckDB, Jupyter, Admin-Konsole.
- **Die Route** `urbancrime-dashboard.datenwerft.ch` antwortet mit 302 auf
  das Anmeldetor. Gemessen ist das vor dem Ursprung; was dahinter antwortet,
  zeigt es nicht.
- **Dokumente:** `storage-architektur.md` §16 und das README sagen jetzt
  „eingesetzt“, mit der Messung vom Server. In `architektur-ist-und-ziel.md`
  und im Einseiter ist eine offene Frage entschieden: Die Aggregationen
  kommen nicht aus Elasticsearch (B.4).

## 1.11.2026 · Auf srv01 ersetzt das Dashboard Elasticsearch und Kibana (Branch `feature/dashboard-auf-srv01`)

Beschrieben, **noch nicht eingesetzt** (C-9). Kibana war für fünf Bretter zu
schwer: Elasticsearch und Kibana belegten zusammen 2'816 MiB Dauerbetrieb,
und daneben blieben vom Budget 37 MiB frei. Entschieden ist **nur der
Server**. Lokal bleiben `docker-compose.yml`, `load_elasticsearch` und
`build_kibana`, wie sie sind.

- **`docker-compose.srv01.yml`:** Neu ist der Dienst `dashboard` auf dem
  Strecken-Abbild: gunicorn mit einem Prozess und vier Threads, Traefik auf
  `urbancrime-dashboard.datenwerft.ch`, `mem_limit: 640m`, DuckDB auf 256 MB
  und zwei Threads. Er liest den Eimer und hängt keinen Datenträger ein.
  `elasticsearch` und `kibana` sind entfernt. Ihre Datenträger bleiben auf
  `srv01` als Rückweg, denn Compose löscht sie nicht. Im Dauerbetrieb sind
  jetzt **832 statt 3'008 MiB** verplant, mit dem grössten zeitweiligen
  Dienst 2'112 von 4'325 MiB.
- **Datenlauf und Konsolen-Worker** laden nichts mehr in Elasticsearch und
  bauen kein Kibana mehr. Der Datenlauf startet `dashboard` statt der beiden.
  Der Worker liest dafür `SERVING_BETRIEB=server`, dieselbe Variable wie
  `pruefe_stand`.
- **`pruefe_stand --betrieb server`** prüft Gold und das Dashboard: Es hält
  das geladene Release gegen `AKTUELL.json`. Das Dashboard lädt höchstens
  eine Minute nach dem Publizieren nach. Die Prüfung fragt deshalb bis zu
  sechsmal im Abstand von 20 Sekunden, bevor sie eine Abweichung meldet.
  Lokal bleibt der Bericht, wie er war.
- **Das Dashboard liest das aktive Release, nicht die Arbeitsschicht.**
  Aufgefallen beim Probelauf gegen den Eimer: Im Modus `s3` liegt
  `serving/comparison_month` dort nur im Release, und das Dashboard antwortete
  503. Jetzt sagt `releases/AKTUELL.json`, was gilt. Das ist derselbe
  Massstab wie bei `load_elasticsearch` und `pruefe_stand`. Nachgeladen wird,
  sobald der Zeiger auf ein anderes Release zeigt. Lesend gegen den Eimer
  geprüft: in 14 Sekunden geladen, alle fünf Bretter antworten mit 200, der
  Prozess hält danach 294 MiB, und `pruefe_dashboard` erkennt das richtige
  und ein falsches Release.
- **Die Einstiegsseite** hat lokal fünf Zugänge, das Dashboard ist neu
  dabei. Auf dem Server sind es drei (Dashboard, DuckDB, Jupyter), ohne
  Karte und ohne Satz zu Elasticsearch.
- **`srv01-abbild-einsetzen.sh` startet jetzt `admin` und `dashboard` neu.**
  Bisher lief die Konsole nach einem Einsetzen auf dem alten Abbild weiter,
  bis jemand `up -d admin` tippte. Ein Test liest die Dauerdienste auf dem
  Strecken-Abbild aus der Compose-Datei.
- **Dokumente:** `storage-architektur.md` §16, README 2.6 samt Abschnitt zum
  Dashboard, `fr-stand.md` (FR-11, FR-14) und der Cron-Text.
  `architektur-ist-und-ziel.md` und der Einseiter folgen nach dem Einsetzen,
  weil sie den Ist-Stand beschreiben.

**Ein Wächter weniger, mit Grund.** `test_betriebsstand.py` verlangte den
Satz „Einzurichten bleibt“ für den Elasticsearch-Datenträger in der
Serversicherung. Der Posten ist nicht eingerichtet worden, er ist
**entfallen**: Die Sicherung nahm ihn am 18.10.2026 heraus, und den Dienst
gibt es auf `srv01` nicht mehr. `test_beide_fassungen_binden_dieselbe_elastic_version`
hat seinen Gegenstand verloren. An seine Stelle tritt
`test_srv01_traegt_weder_elasticsearch_noch_kibana`.

**Zahlen.** 2'717 → **2'726 Tests**, Standardlauf 2'606 → **2'615**, im frischen Klon 2'528 → **2'537**.

## 1.11.2026 · Das Dashboard bekommt »Datenqualität«, damit stehen alle fünf Bretter (Branch `feature/dashboard-datenqualitaet`)

Das letzte Brett nach Artans Entwurf `dashboard_sind_die_daten_bereit.png`:
vier Kennzahlen, die Monatsabdeckung je Stadt, die NIBRS-Zuordnung je Stadt
und eine Tabelle mit Prüfungen und Abhängigkeiten.

- **Dieselben Schwellen wie das Publish-Gate.** Sie kommen aus
  `gold_pipeline.GATE_MINDESTENS` und `GATE_HOECHSTENS`: mindestens 85 %
  exakt, mindestens 90 % im Stadtgebiet, höchstens 1 % ohne Zuordnung.
  Das Gate misst global, das Brett misst die Auswahl und hält dieselben
  Schwellen daneben. Gezählt werden Taten, wie im Gate. Für 2024 stimmt
  „im Stadtgebiet“ mit dem am Gate gemessenen Wert überein, 97,45 %.
- **Die vier Zuordnungen, die Gold kennt:** `exact`, `fallback_90Z`,
  `ambiguous`, `unmapped`. Der Entwurf zeigt „Admin Review“. Das ist hier
  eine Herkunft (`mapping_overrides.csv`), kein Status. Eine korrigierte
  Zuordnung ist danach `exact`. Kommt in Gold ein Status dazu, bricht das
  Modul beim Import ab, statt ihn im Balken still wegzulassen.
- **Doppelte Delikt-IDs werden gezählt**, nicht angenommen.
- **„Noch nicht erschienen“ statt „fehlt“** für Monate nach der jüngsten
  Tat im ganzen Bestand. Fehlt ein Monat nur einer Stadt, während die
  andere ihn hat, bleibt er eine Lücke: Chicagos Oktober 2026 ist rot,
  November und Dezember sind grau.
- **Referenzdaten und Release:** das ACS-Vintage des Jahres, die
  Kategorien, die Umrisse je Stadt und das Release aus `AKTUELL.json`.
- **Der Knopf zur Engineering-Konsole** erscheint nur, wenn
  `DASHBOARD_KONSOLE_URL` gesetzt ist.

Damit stehen alle fünf Bretter. Kibana auf `srv01` abzulösen ist der
nächste Schritt (C-9).

Neu gewacht: sieben Tests mehr in `tests/serving/test_dashboard.py`. Sie
prüfen die Anteile über Taten, die Schwellen aus dem Gate, doppelte IDs,
späte Monate gegen Lücken, die Referenzdaten und den Weg zur Konsole. Die
Mutationsprobe lief im kopierten Baum, alle Mutanten fallen auf.

**Nachgemessen unter Last** (gunicorn wie auf `srv01`, 270 Anfragen über
alle Bretter). Dabei fielen zwei Fehler auf, die kein Einzeltest sah:

- **Die ersten Anfragen luden den Bestand viermal nebeneinander.** Bei
  vier Threads kommen die ersten Anfragen zusammen, und `daten()` lud ohne
  Sperre. Jetzt liegt eine Sperre darüber, und `aktuell()` prüft nur in
  einem Thread. `test_gleichzeitige_erste_anfragen_laden_den_bestand_einmal`
  ist ohne die Sperre rot: viermal geladen statt einmal.
- **»Datenqualität« antwortete 500 bei jeder Kategorie ausser »Alle«.** Die
  Abfrage nach doppelten IDs bekam den Kategorie-Parameter mit, filtert aber
  nicht nach ihm, und DuckDB lehnt überzählige Parameter ab.
  `test_jedes_brett_nimmt_jede_kategorie` fragt jetzt jedes Brett mit einer
  Kategorie ab.

Die Spitze liegt bei 476 MiB, und sie entsteht beim Verdichten der 1,85 Mio.
Taten. Danach hält DuckDB 71 bis 87 MB. Die Grenze auf `srv01` setzt C-9.

**Zahlen.** 2'702 → **2'717 Tests**, Standardlauf 2'591 → **2'606**. Zwei
davon zählt `tests/test_ablagezugriff.py` für die neue Quelldatei.

## 1.11.2026 · Das Dashboard bekommt »Deliktstruktur« (Branch `feature/dashboard-deliktstruktur`)

Das vierte Brett nach Artans Entwurf `dashboard_welche_delikte_ändern_sich.png`.
Es zeigt die fünf grössten Kategorien je Stadt und ihren Anteil an 100 %,
dazu eine Tabelle der zehn grössten Kategorien. Die Tabelle nennt je
Kategorie die häufigsten NIBRS-Delikte und die Veränderung zum Vorjahr je
Stadt.

- **Fälle vorn, Delikte auf Wunsch** (Entscheid E5). Der Entwurf beginnt mit
  Delikten. Chicago erfasst je Fall aber nur das schwerste Delikt, Detroit
  jedes. Ein Strukturvergleich auf Tatebene misst also den
  Erfassungsunterschied mit. Wer auf Delikte umschaltet, sieht genau das als
  Hinweis über dem Brett.
- **Zum Vorjahr je Stadt** über die Monate, die in beiden Jahren für *diese*
  Stadt vollständig vorliegen. Unter 20 Fällen im Vorjahr bleibt die Zelle
  leer: Aus 3 gegen 6 würden +100 %, und das sagt nichts.
- **Die NIBRS-Beispiele sind die drei häufigsten Delikte der Kategorie** im
  ganzen Bestand, keine Auswahl von Hand.

Der Umschalter Chicago/Detroit/Beide aus dem Entwurf fehlt, weil die Leiste
die Stadt schon wählt. Der Umschalter in `gemeinsam.js` ist jetzt
allgemein: `data-param` sagt, welchen Parameter er setzt.

Behoben: Ein Hinweis mit der Klasse `.hinweis` blieb trotz `hidden`
sichtbar, weil `display: flex` das Attribut schlug. `[hidden]` gilt jetzt
vorrangig.

Neu gewacht: sieben Tests mehr in `tests/serving/test_dashboard.py`. Bei
der Mutationsprobe waren zwei Mutanten zuerst gleichwertig. Der Vorgabewert
der Dataclass wird nie benutzt, weil `auswahl()` einen eigenen setzt. Und im
Test-Stern war das häufigste Delikt zufällig auch alphabetisch das erste.
Die Probe greift jetzt an `auswahl()` an, und der Stern dreht die
Häufigkeit um. Alle fünf Mutanten fallen auf.

**Zahlen.** 2'693 → **2'702 Tests**, Standardlauf 2'582 → **2'591**. Zwei
davon zählt `tests/test_ablagezugriff.py` für die neue Quelldatei.

## 1.11.2026 · Das Dashboard bekommt »Geografie« (Branch `feature/dashboard-geografie`)

Das dritte Brett nach Artans Entwurf `dashboard_räumliche_verteilung.png`.
Es zeigt je Stadt eine Karte mit jedem Tract nach seiner Rate eingefärbt,
dazu die fünf Tracts mit den höchsten Raten und die Hinweise zur Deutung.

- **Fälle je 1'000 Einwohner nach `gold_pipeline.raten_je_tract`.** Für 2024
  stimmen alle 1'045 Tract-Raten auf die Nachkommastelle mit Gold überein.
  Der Entwurf rechnet Delikte je 100'000. Wir bleiben bei der Fallebene und
  der Einheit von Kibana und den Dokumenten.
- **Unter 500 Einwohnern ist die Basis gering.** Diese Tracts sind
  schraffiert und fehlen in der Rangliste; 2024 sind es 14 von 1'055.
  Tracts ohne Einwohner bekommen keine Rate, auch keine Null.
- **Die Klassen sind Quantile über beide Städte**, gerundet auf zwei
  gültige Stellen. Feste Grenzen wie im Entwurf passten zu einem Zeitraum
  und nicht zum nächsten. Je Stadt eigene Klassen hätten dieselbe Farbe in
  Chicago und Detroit zu zwei verschiedenen Zahlen gemacht.
- **Was keinen Ort in der Stadt hat, wird gezählt statt verschwiegen.**
  Chicago hat 2024 8'133 solche Fälle (3,1 %), davon 2'122 ohne Koordinate
  und 6'011 ausserhalb. Detroit hat 645 (0,8 %).
- **Kein Kartenhintergrund.** Die Umrisse kommen aus `gold/dim_tract_geo`
  (TIGER) und werden beim Laden zu SVG-Pfaden, 228 KB für beide Städte.
  Strassen und Wasser kämen von einem Kachelserver, und die CSP erlaubt nur
  `'self'`.

Die Auswahl „Gebietsebene“ aus dem Entwurf fehlt, weil es nur Tracts gibt.
Ein Feld, das nichts bewirkt, würde eine Auswahl vortäuschen.

Neu gewacht: neun Tests mehr in `tests/serving/test_dashboard.py`. Sie
prüfen die Rate gegen Gold, die geringe Basis, die Null für einen Tract
ohne Fall, die Kategorie, die Klassen und die Umrisse. Der Test-Stern setzt
`geo_status` jetzt wie Gold, nur bei passender Stadt `inside_city`. Vorher
überlebte der Mutant ohne den Filter `inside_city`, weil keine Tat in einem
Tract der anderen Stadt lag. Alle sieben Mutanten fallen jetzt auf.

**Zahlen.** 2'682 → **2'693 Tests**, Standardlauf 2'571 → **2'582**. Zwei
davon zählt `tests/test_ablagezugriff.py` für die neue Quelldatei.

## 1.11.2026 · Das Dashboard bekommt »Zeitverlauf« (Branch `feature/dashboard-zeitverlauf`)

Das zweite Brett nach Artans Entwurf `dashboard_zeitliche_muster_erkenn.png`
hat drei Teile:

- **Je Stadt die monatlichen Fälle**, gegen dieselben Monate des Vorjahrs
  punktiert. Hier zählen Fälle (`counts_case`), nicht Taten, wie es der
  Entwurf will und die Dokumente vorn zeigen.
- **Wochentag × lokale Uhrzeit**: durchschnittliche Fälle je Stunde, geteilt
  durch die Zahl dieser Wochentage im Bestand.
- **Ein Index**, bei dem der erste vollständige Monat 100 ist. Der Entwurf
  setzt „Januar = 100“; ein angebrochener Januar als Basis machte jeden
  Folgemonat zum Anstieg.

**Genau 00:00 und 12:00 fehlen in der Heatmap.** Dort häufen sich
Platzhalter für eine unbekannte Tatzeit. In Chicago sind es 2024 9'445
Fälle um 00:00 gegen 1'967 um 00:01. Kibana zeichnet sie mit und vermerkt
es; der Entwurf verlangt, fehlende Tatzeiten getrennt auszuweisen. Das Brett
nimmt sie heraus und nennt ihre Zahl, für Jan–Sep 2025 Chicago 11'078
(6,1 %) und Detroit 2'932 (5,0 %). Echte Taten um genau 00:00 fehlen dann
mit; die Zahl daneben macht das sichtbar.

**Ein Fehler, der auch »Überblick« betraf.** `comparison_month` misst Teilmonate
am gemeinsamen Fenster beider Städte. Chicagos Daten enden am 26.9.2026,
Detroits am 4.10., also galt Chicagos September als vollständig. Das
Dashboard rechnet das Fenster jetzt je Stadt aus Gold. Für Jan–Dez 2026,
alle Kategorien, zeigt »Überblick« deshalb 8 statt 9 vollständige Monate und
„Zum Vorjahr“ −1,5 % über 8 Monate. Die Tabelle selbst bleibt vorerst, wie
sie ist (C-10 in `offene-punkte.md`): Sie zu korrigieren hebt ihre
Vertragsversion an.

Korrigiert im Eintrag darunter: Die dort genannten −19,5 % galten für den
Filter „Raub“, nicht für alle Kategorien.

Umgebaut: Das JavaScript ist jetzt geteilt, in `gemeinsam.js` für Leiste,
Zahlformat, Linien und Balken und in ein Modul je Brett. Die Reiter nehmen
die Auswahl mit auf das nächste Brett. Ein neuer Test hält die Reiterleiste
auf allen Seiten gleich.

Neu gewacht: acht Tests mehr in `tests/serving/test_dashboard.py`. Sie
prüfen das Fenster je Stadt, den Nenner der Heatmap, die Platzhalter, die
Kategorie, Fälle statt Taten und die Indexbasis. Die Mutationsprobe lief im
kopierten Baum, und alle sechs Mutanten fallen auf. Einer überlebte zuerst
(Taten statt Fälle); erst eine zweite Anklage im Test-Stern machte den
Unterschied sichtbar.

**Zahlen.** 2'672 → **2'682 Tests**, Standardlauf 2'561 → **2'571**. Zwei
davon zählt `tests/test_ablagezugriff.py` für die neue Quelldatei.

## 1.11.2026 · Ein eigenes Dashboard, das erste Brett ist »Überblick« (Branch `feature/eigenes-dashboard-ueberblick`)

Kibana erweist sich als zu schwer. Zusammen mit Elasticsearch belegt es auf
`srv01` 2,75 GiB, und das Speicherbudget ist bis auf 37 MiB ausgeschöpft.
Dabei liegen die Antworten auf die Fragen dieses Projekts längst
vorberechnet in `serving/comparison_month`. Neu ist `serving.dashboard`:
Flask, DuckDB und eigene SVG-Diagramme. Es braucht keinen Suchindex, keine
Diagrammbibliothek und kein CDN, und die Content-Security-Policy bleibt bei
`'self'`. Das erste Brett folgt Artans Entwurf »Kriminalität im Überblick«.

Was das Brett zusagt, und warum:

- **Gezählt wird nach meldender Stadt**, aus `comparison_month`. Das ist
  dieselbe Zahl wie in Kibana.
- **Die Rate je 1'000 folgt `gold_pipeline.raten_je_stadt`**: nur Taten in
  Tracts der Stadt, der Nenner aus dem Vintage des Jahres. 2024 ergibt das
  94,5 und 133,1, wie in den Dokumenten. Der Entwurf rechnet je 100'000;
  übernommen hätte das eine zweite Einheit neben Dokumenten, Kibana und
  Hypothesen bedeutet.
- **Ein Zeitraum liegt in einem Jahr.** Über die Jahresgrenze gäbe es zwei
  Nenner.
- **Ein Monat ohne Daten ist eine Lücke, keine Null.** Ein Teilmonat
  erscheint als hohler Punkt. Im ersten Bild fiel 2026 am rechten Rand auf
  null, also genau der Einbruch, vor dem `build_kibana._TEILJAHR` warnt.
- **„Zum Vorjahr“ vergleicht nur Monate, die in beiden Jahren vollständig
  vorliegen.** Zuerst stand dort −26,4 % für Jan–Dez 2026: neun Monate gegen
  zwölf. Jetzt nennt die Kachel die Zahl der vergleichbaren Monate.
  *Korrigiert am 1.11.2026:* Hier standen „−19,5 % über neun Monate“. Diese
  Zahl galt für den Filter „Raub“, nicht für alle Kategorien. Den Stand für
  alle nennt der Eintrag zu »Zeitverlauf«.
- **Die Restgruppe heisst „Übrige Kategorien“**, nicht „Übrige Straftaten“,
  denn so hiesse auf Deutsch auch NIBRS 90Z. Alle 43 NIBRS-Kategorien haben
  einen deutschen Namen.

Beim Start verdichtet das Dashboard 1,85 Mio. Taten auf rund 3'500 Zeilen
(lokal 0,6 s). Danach braucht eine Anfrage 3 ms. Einen neuen Stand lädt es
selbst nach, höchstens einmal je Minute geprüft.

Auf `srv01` läuft es noch nicht: neben Kibana ist kein Platz. Das ist C-9 in
`offene-punkte.md`, zusammen mit den übrigen vier Brettern.

Neu gewacht: `tests/serving/test_dashboard.py` mit 21 Tests auf einem
kleinen Stern, aus dem `build_comparison` die Vergleichstabelle baut. Die
Mutationsprobe lief im kopierten Baum. Drei Fehler fallen auf: Null statt
Lücke, das ganze Vorjahr statt der vergleichbaren Monate, und die meldende
Stadt statt der Tract-Stadt in der Rate.

**Zahlen.** 2'645 → **2'672 Tests**, Standardlauf 2'534 → **2'561**. Davon
21 in der neuen Datei. Die übrigen sechs kommen aus
`tests/test_ablagezugriff.py`, das je Quelldatei sammelt.

## 31.10.2026 · Die Handbuch-Kennung ist auf Windows dieselbe (Branch `fix/handbuch-kennung-crlf`)

Der `main`-Lauf von #192 war auf Windows rot, bei #193 genauso, und
niemand hat es bemerkt. Der Windows-Job läuft nur auf `main`, nicht im
Pull Request. `test_das_pdf_ist_aus_dem_heutigen_markdown_erzeugt` meldete
dort „das PDF ist aelter als das Markdown“. Ursache: Ein Windows-Checkout
legt `ENGINEERING_KONSOLE.md` mit CRLF ab, und die Kennung hashte die rohen
Bytes. `kennung` rechnet jetzt über LF-Zeilenenden, wie
`tests/test_referenz.py` es für die Code-Referenz schon tat. Auf macOS und
Linux bleibt die Kennung gleich, das PDF muss nicht neu gebaut werden.
`test_die_kennung_haengt_am_inhalt` hält den CRLF-Fall fest.

Keine Zahl geändert.

## 31.10.2026 · Die Konsole streamt Impact-Downloads (Branch `s9-impact-download-streamt`)

S-9, auf `srv01` nachgemessen. Im Ruhebetrieb mit laufendem Takt belegt
`admin` **52 MiB**, die Spitze seit dem Start lag bei **66 MiB**. Die
160 MiB reichen dafür.

Den Impact-Download konnte `srv01` nicht messen, weil es noch keinen Impact
gibt. Darum lokal nachgebaut, und zwar der ungünstigste Fall: der erste
Lauf ohne Vergleichsstand. Darin erscheint jede der 1'875'374 Taten als
`added` samt ihrer JSON-Zeile. `impact_records.parquet` wird so **250 MB**
gross, das ZIP **173 MiB**. Die Konsole hielt beides ganz im Speicher:
`zip_bytes` puffert in `BytesIO` und kopiert mit `getvalue()` noch einmal,
`/api/impact-artifact` liest die Datei mit `read_bytes()`. Gemessen am
echten Prozess stieg die Spitze beim Download von 46 auf **223 MiB**. Bei
160 MiB hätte das den Webdienst beendet. Das ist der Fall, in dem man den
Nachweis am dringendsten braucht.

Eine höhere Grenze hätte das Problem nur verschoben. Stattdessen streamen
jetzt beide Routen: Das Archiv entsteht in einer unverlinkten temporären
Datei, das Artefakt wird direkt aus der Datei gesendet. Derselbe Download
bleibt bei **46 MiB**. Die Grenze bleibt bei 160 MiB, die Kommentare nennen
jetzt die Messung auf `srv01`.

Neu gewacht: `test_impact_downloads_stream_instead_of_buffering` prüft, dass
beide Routen streamen und dieselben Bytes liefern.
`test_large_impact_archive_downloads_in_flat_memory` lädt 32 MB nicht
komprimierbarer Daten und verlangt eine Spitze unter 8 MiB. Mit dem alten
Code ist er rot.

**Zahlen.** 2'643 → **2'645 Tests**, Standardlauf 2'532 → **2'534**.

## 31.10.2026 · Die Notebooks 34 und 37 lesen einen nachgewiesenen Bestand (Branch `feature/e5-notebook-analysesitzungen`)

Artans Lösung für E-5. Die Notebooks 34 und 37 waren nach dem Import der
Konsole leer geblieben, weil ein Ergebnis-Release nicht alle Dateien enthält,
die sie brauchen. Jetzt wählen sie die Datenwurzel ausdrücklich
(`CRIME_ANALYSIS_ROOT`, Vorgabe `data/`) und prüfen vor der ersten Abfrage
einen Herkunftsnachweis: `.analyse/stand.json`, geschrieben von `run_all` und
dem Kandidatenbau der Konsole. Er enthält Aufbau-ID, Code-Commit und die
SHA-256 aller Parquet-Dateien und Manifeste aus Bronze, Silver und Gold. Jeder
schreibende Einstieg entwertet den Nachweis, bevor er schreibt, und hält eine
gemeinsame Ausführungssperre (`storage.analysesitzung`). So liest kein
Notebook, während eine Pipeline schreibt. Neu sind `orchestration.analyse`
für die Startzelle, zwei Dokumente (`notebook-analysesitzungen.md`,
`e5-pruefnachweis.md`) und `docker/*.sh` mit `eol=lf`.

Beim Eröffnen des PR war die Prüfung rot, 11 Tests aus vier Gründen.
Behoben auf demselben Branch:

- **Ein Trockenlauf von `aufraeumen` legte die Sperrdatei an.** Damit war das
  Versprechen gebrochen, dass ein Trockenlauf nichts verändert; vier Tests
  vergleichen den Bestand byteweise. Die Sperre nimmt jetzt nur, wer
  tatsächlich löscht oder pinnt. Die Ablehnung von `--auch-fern` ohne S3 steht
  vor der Sperre, damit ein abgelehnter Lauf nichts hinterlässt.
  `test_pipelines_hybrid` lässt `.analyse` aus, denn dort schreibt die
  Pipeline wirklich, und die Sperre gehört dazu.
- **`.gitattributes`:** Der Kommentar „# Bewusst nur hier“ ist die Trennmarke
  des Wächters gegen eine eol-Regel über `config/`. Er war umbenannt, und der
  Wächter prüfte darum die ganze Datei. Der Wortlaut ist wieder da, die neue
  Regel für `docker/*.sh` bleibt.
- **Erzeugte Dateien:** Handbuch-PDF, Referenz (zwei neue Module) und
  Architekturbilder sind neu gebaut.
- **Testzahlen** nachgezogen.

Eine inhaltliche Durchsicht fand drei weitere Stellen derselben Art.
Ebenfalls behoben:

- **`release liste` und `release aktuell`** lesen nur, nahmen aber die
  exklusive Sperre. Bei offener Analysesitzung scheiterten sie, und ein
  Konfigurationsfehler kam als Traceback statt als Satz. Gesperrt wird jetzt
  nur bei `erstellen` und `holen`.
- **`--trocken`** von `build_kibana`, `load_elasticsearch` und
  `build_source_change` nimmt keine Sperre mehr.
- **Serving entwertete den Herkunftsnachweis.** Die sechs Serving-Einstiege
  löschten `stand.json`, obwohl sie Bronze, Silver und Gold nicht anfassen.
  Jeder einzelne Serving-Lauf hätte die Notebooks bis zum nächsten
  Gesamtlauf gesperrt. Sie halten die Sperre weiter, lassen den Nachweis aber
  stehen.

Zehn neue Wächter halten das. `release liste` läuft dabei echt gegen eine
gehaltene Sperre und scheitert ohne den Fix.

Dazu zwei Entscheidungen von Christian:

- **Untätige Kernel enden nach zwei Stunden** (`docker/jupyter_server_config.py`,
  auch bei offenem Tab, rechnende Kernel nicht). Eine Analysesitzung hält die
  exklusive Sperre bis zum Kernel-Ende, nach einem Zellfehler absichtlich.
  Ein vergessener Tab hätte den Datenlauf am Montag sofort scheitern lassen.
  Der Takt der Konsole wartet dagegen und meldet `BLOCKED`.
- **`release erstellen` entwertet den Nachweis nicht mehr**, denn es schreibt
  nur nach `releases/`. Nur noch `holen --einsetzen` entwertet ihn, weil es
  Gold ersetzt.

Nicht geändert: Nach jedem Gesamtlauf hasht `run_all` alle lokalen Bronze-,
Silver- und Gold-Dateien. Auf `srv01` sind das 83 MB, weil im s3-Modus
lokal fast nur Gold liegt, also wenige Sekunden.

**Zahlen.** 2'597 → **2'643 Tests**, Standardlauf 2'486 → **2'532**,
Referenzwächter unverändert **111**. Frischklon gemessen: **2'454 von
2'532**, 78 übersprungen, grün.

## 31.10.2026 · Der Takt der Konsole läuft, und sie prüft die CI über Actions (Branch `docs/konsole-takt-an`)

Nach dem Merge von #190 ein neues Abbild gebaut (`abbilder.yml` auf
`554fd02`) und mit `docker/srv01-abbild-einsetzen.sh` eingesetzt, `admin`
neu gestartet. Der Probetakt lief grün und schrieb die Kontrollsicherung
`backups/control/…tar.gz` — genau die Datei, an der der erste Takt mit
HEAD 403 gescheitert war. Danach die Takt-Zeile im `crontab` einkommentiert;
die Datenlauf-Zeile bleibt, `enable-managed` (S-10) ist nicht gelaufen.

**Die Merge-Prüfung liest jetzt Workflow-Läufe statt Check-Runs.** Im
Entwicklungsmodus fragte `gitops.check_protection` die Check-Runs des PR-Heads
ab. Diesen Endpunkt nimmt GitHub nur mit App-Tokens an; ein Fine-grained-Token
bietet das Recht „Checks“ gar nicht (Artan beim Erstellen, bestätigt in der
REST-Dokumentation). Auf dem privaten Repository hätte die Konsole damit jeden
Merge verweigert. Sie liest jetzt `/actions/runs?head_sha=…`, das ein
Fine-grained-Token mit **Actions Lesen** darf; die Regel bleibt: alle Läufe
fertig, keiner gescheitert, mindestens einer erfolgreich. Ein neuer Test hält,
dass grüne Läufe eines anderen Commits nicht zählen und kein Check-Run-Aufruf
mehr erfolgt.

Das Token kommt von Artan, weil das Repository seinem persönlichen Konto
gehört und ein Fine-grained-Token nur an Repositories des eigenen Kontos
reicht: Contents und Pull requests Lesen und Schreiben, Actions Lesen;
Administration Lesen erst ab `produktiv`. S-6, §16 der Speicherarchitektur
und das Handbuch (samt PDF) nennen das; S-8 steht unter „Erledigt“.

**Zahlen.** 2'596 → **2'597 Tests**, Standardlauf 2'485 → **2'486**,
Referenzwächter unverändert **111**. Frischklon gemessen: **2'408 von
2'486**, 78 übersprungen, grün.

## 31.10.2026 · Die Konsole fragt S3 nicht mehr mit HEAD (Branch `feature/konsole-ohne-head`)

Beim Einrichten auf `srv01` scheiterte der erste Probetakt des Workers an der
täglichen Sicherung des Kontrollzustands: `HeadObject` mit **403 Forbidden**.
Kein Rechteproblem und keine Drosselung — gemessen:

| Anfrage, signiert | `x.json` | `x.tar.gz` |
| --- | --- | --- |
| `HEAD` | 404 | **403** |
| `GET` mit `Range: bytes=0-0` | 206 / 404 | **SignatureDoesNotMatch** |
| `GET` | `NoSuchKey` | `NoSuchKey` |

Unabhängig vom Präfix, mit und ohne Pausen. `s3.datenwerft.ch` liegt hinter
Cloudflare, und Endungen, die Cloudflare für statische Dateien hält (`.gz`,
`.tar`, `.zip`, `.csv`, `.pdf` …), laufen dort einen anderen Weg
(`cf-cache-status: BYPASS` statt `DYNAMIC`), auf dem `HEAD` und `Range` die
Signatur nicht überleben. Die Strecke selbst merkte es nie: `publish_files`
prüft über `list`, und ihre Endungen (`.parquet`, `.json`, `.duckdb`,
`.geojson`) gehören nicht dazu. Artans `object_store` fragte vor jedem
Hochladen mit `HEAD`, und die Kontrollsicherung ist eine `.tar.gz`.

`Objects.metadata` liest Existenz und Metadaten jetzt mit einem schlichten
`GET`, dessen Inhalt ungelesen geschlossen wird. Auf `srv01` nachgeprüft:
Hochladen und schlichtes `GET` einer `.tar.gz` funktionieren (Probeobjekt
danach samt Fassungen entfernt). Das Testdoppel verhält sich wie der Weg
durch Cloudflare.

**Eingerichtet auf `srv01` am 31.10.:** Abbild mit dem Konsolen-Code
(`c313578`), Checkout auf `main`, `.env` mit Access-Werten, Metrik-Token und
Rollen für Christian und Artan, `init` mit 2021–2026, `urbancrime_konsole` in
`backup.volumes`, `admin` gesund (55 MiB von 160). Offen: Tunnel-Route (S-5),
GitHub-Token (S-6), Takt nach diesem Fix (S-8). Der Cron-Datenlauf bleibt
zuständig; umgestellt wird später (S-10).

**Zahlen.** 2'592 → **2'596 Tests**, Standardlauf 2'481 → **2'485**,
Referenzwächter unverändert **111**. Frischklon gemessen: **2'407 von
2'485**, 78 übersprungen, grün.

---

## 30.10.2026 · Das Handbuch der Konsole entsteht aus einer Quelle (Branch `feature/konsole-4-doku`)

Vierter und letzter Schritt der Übernahme aus `feature/engineering-console-import`:
die Dokumente. Artans Handbuch vom 26.10. beschrieb in vier Abschnitten einen
Stand, den es nach den ersten drei Schritten nicht mehr gab — Mappings in den
Crosswalks, ein eigenes Abbild, eine eigene Compose-Datei mit Secret-Dateien,
Notebooks über das Release, ein Lieferpaket.

**`docs/intern/ENGINEERING_KONSOLE.md`** ist auf den heutigen Stand gebracht:
Korrekturen in `mapping_overrides.csv`, `ADMIN_GIT_SCHUTZ` mit dem Wechsel auf
`produktiv`, Betrieb auf `srv01` (Webdienst dauernd, Worker getaktet), die
Einrichtung als S-5 bis S-10 und die Umstellung auf den verwalteten Betrieb,
Wochenläufe über das Qualitätstor. §1, §3 und §7 bleiben Artans Text. Es liegt
unter `intern/`, nicht bei den Abgabedokumenten: Es ist eine Betriebsanleitung
wie die Detroit-Anleitung.

**Zwei Stellen, die Schaden angerichtet hätten.** Die lokale Anleitung führte
`enable-managed` auf `data/` aus — danach sperrt `storage.verwaltet` dort
`run_all` und alle Pipelines, also den gewohnten Arbeitsbestand. Sie nimmt
jetzt einen eigenen Ordner `data-konsole`, und `.gitignore` trägt ihn und
`data/admin/`, damit kein Konsolenzustand versehentlich committet wird. Und
auf `srv01` setzte `init` ohne Einstellungsdatei den Zeitraum auf **2024
allein**; S-8 verlangt jetzt `docs/console-settings.example.json` (2021–2026)
vorher, und ein Test hält das Beispiel gültig.

**Das PDF wird erzeugt** (Entscheidung Christian, 30.10.). Artans PDF kam aus
einem ReportLab-Skript, das nie im Repository lag — neu erzeugen konnte es
niemand. `tools/build_konsole_pdf.py` macht es jetzt aus dem Markdown, mit dem
Markdown-Leser aus pdoc und demselben headless Chrome wie die
Dashboardbilder. Byteweise gleich sind zwei Läufe nicht (Chrome schreibt das
Datum hinein); deshalb trägt der Titel des PDFs die ersten 16 Zeichen des
SHA-256 des Markdowns, und `tests/test_konsole_handbuch.py` vergleicht ihn
mit dem heutigen. Wer das Markdown ändert und das PDF vergisst, sieht es
dort — am Inhalt, nicht an einem Datum. Beim ersten Bau fiel dabei auf, dass
zwei Pfade mit `<Auftrags-ID>` als HTML-Tag verschluckt wurden; sie stehen
jetzt als Code.

**Nicht übernommen:** `INTEGRATION_2026-10-26.md`, `TESTNACHWEIS_KONSOLE.md`,
`LIEFERUMFANG_KONSOLE.json`, `testnachweise-console/` und `LIESMICH_KONSOLE.md`.
Es sind Momentaufnahmen der Lieferung ohne Wächter, und vieles darin ist
inzwischen anders; was übernommen wurde und warum, steht in den vier
Einträgen vom 30.10. hier.

**Zahlen.** 2'589 → **2'592 Tests**, Standardlauf 2'478 → **2'481**,
Referenzwächter unverändert **111**. Frischklon gemessen: **2'403 von
2'481**, 78 übersprungen, grün.

---

## 30.10.2026 · Der Worker übernimmt den Datenlauf (Branch `feature/konsole-3b-datenlauf`)

Entscheidung Christian, 30.10.: **Der Konsolen-Worker übernimmt alles**, was
`docker/srv01-datenlauf.sh` tut (bisher E-4 in `offene-punkte.md`). Das musste
vor `enable-managed` stehen: Danach sperrt `storage.verwaltet` den Cron-Lauf,
und was nur dort geschah, hörte still auf.

**Was fehlte, und was jetzt da ist.**

- **Drift und Sicherungssatz** laufen nach jedem erfolgreichen Serving
  (`serving_export.follow_up`). Beide fällen den Lauf nicht — im Cron stehen
  sie hinter `|| echo WARNUNG`, hier enden sie als `WARNING` in der Übersicht.
  Nach einem gescheiterten Serving laufen sie nicht, wie im Cron.
- **Laufprotokoll und Betriebsstand.** `pipeline_run.json` schrieb nur
  `run_all`, und `run_all` ist unter der Konsole gesperrt; das Brett hätte den
  letzten Cron-Lauf für immer gezeigt, grün. Jetzt schreibt der Worker das
  Protokoll **im selben Format** nach jedem Takt, der etwas ausgeführt hat,
  auch nach einem Fehler, und rendert danach `serving.betriebsstand`
  (`platform_admin.run_protocol`). Ein leerer Takt schreibt nichts — er kommt
  alle fünf Minuten und überschriebe sonst den letzten echten Lauf.
- **Der Montagsrhythmus.** Die Zeitpläne der Konsole kennen nur „täglich
  HH:MM". `docker/srv01-konsole-datenlauf.sh` reiht montags einen Batch ein
  und liest den Rhythmus aus **derselben** Funktion `mode_for_day` des
  Datenlaufs, statt ihn abzuschreiben. Die Crontab-Zeile ist auskommentiert;
  getauscht wird sie mit `enable-managed` (S-10).
- **Wochenläufe ohne Person** (Entscheidung Christian, 30.10.). Der Cron-Lauf
  veröffentlichte jede Woche ohne Review; ein Konsolen-Kandidat braucht sonst
  eine zweite Person. Jetzt gibt `platform_admin.auto_approval` einen Kandidaten
  frei, wenn ein geplanter Batch ihn eingereiht hat (`origin: batch`) und das
  Qualitätstor besteht — über dasselbe `decide` wie jede Freigabe, also mit
  allen Prüfungen dort, und unter einem eigenen Bearbeiter
  (`quality-gate (automatic)`), nie unter einer Person. Was eine Person
  vorschlägt oder anstösst, braucht weiter vier Augen; besteht ein Kandidat
  das Tor nicht, wartet er auf eine.

**Was der Worker nicht kann:** `compose up -d --wait elasticsearch kibana
start` — im Container gibt es kein Docker. Die Dienste laufen
`unless-stopped`.

**Ein Wächter über die Parität.** Jedes Modul, das `srv01-datenlauf.sh`
aufruft, muss im Worker vorkommen oder mit Grund ausgenommen sein (`run_all`
und `release`, die die Konsole durch eigene Wege ersetzt). Drift,
Sicherungssatz und Betriebsstand waren genau solche Schritte.

**Nachgeholt:** Die offenen Punkte zur Einrichtung (E-5, S-5 bis S-9, C-7)
standen in einem Commit, der nach dem Merge des dritten Schritts auf dessen
Branch kam und `main` nie erreichte. Hier übernommen; E-4 steht jetzt unter
„Erledigt", S-10 (umstellen) ist neu.

`platform_admin` importiert jetzt `serving` (für den Betriebsstand): 32 statt
31 Kanten, vierzehn gezeichnete Pfeile.

**Zahlen.** 2'568 → **2'589 Tests**, Standardlauf 2'457 → **2'478**,
Referenzwächter unverändert **111**. Frischklon gemessen: **2'400 von
2'478**, 78 übersprungen, grün.

---

## 30.10.2026 · Die Konsole hat einen Platz auf srv01 (Branch `feature/konsole-3-betrieb`)

Dritter von vier Schritten: wie die Engineering-Konsole auf `srv01` läuft.
Beschrieben, nicht eingerichtet — was dort vor dem ersten Start zu tun ist,
steht in `storage-architektur.md` Abschnitt 16 unter „Was die
Engineering-Konsole zusätzlich braucht".

**Webdienst dauernd, Worker getaktet** (Entscheidung Christian, 30.10.). Artans
Entwurf liess beide dauernd laufen; der Worker erbte dabei die 1'280 MiB der
Pipeline, weil er deren Bauten ausführt. Das lag rund **1,3 GiB über** dem
Budget von FR-13, in dem im Dauerbetrieb 197 MiB frei waren. Jetzt ist nur
`admin` dauernd, mit **160 MiB** — am 30.10. lokal gemessen 92 MiB nach 210
Anfragen, plus Reserve für das Impact-Archiv, das ganz im Speicher gezippt
wird; auf `srv01` nachzumessen. `worker` ist ein Stapellauf wie die Pipeline,
alle fünf Minuten angestossen von `docker/srv01-konsole-takt.sh`, über
**dieselbe Sperre** wie der Datenlauf, aber ohne zu warten. Verplant sind
damit **4'288 von 4'325 MiB**.

**Beide Dienste stehen in `docker-compose.srv01.yml`**, nicht in Artans
eigener `docker-compose.console.yml` — dort hätten die gut dreissig Wächter
über Grenzen, Labels, Protokollrotation und Geheimnisse sie nicht gesehen. Neu
gewacht: Der Worker trägt jede Variable der Pipeline mit demselben Wert; nur
er hält das GitHub-Token; Webdienst und Worker stehen unter demselben
`ADMIN_GIT_SCHUTZ` (`entwicklung`); der Kontrollzustand liegt im eigenen
Datenträger `konsole`, der in die Serversicherung gehört; die öffentliche
Adresse ist die geroutete; der Healthcheck bekommt ohne Anmeldung eine Antwort.

**Nicht übernommen:** `Dockerfile.admin` und `requirements-admin.lock` — seit
dem zweiten Schritt stehen Flask, PyJWT und gunicorn in `requirements.lock`,
das Pipeline-Abbild trägt sie schon; ein zweites Abbild wäre ein zweiter
Digest, der hinterherhinken kann. `tools/package_console.py` (das Lieferpaket
mit `LIEFERUMFANG_KONSOLE.json`), Artans Cron-Einstieg (ersetzt durch den
Takt; die Zeitpläne prüft jeder Takt über die Konsole selbst) und das
Grafana-Brett samt Prometheus-Ziel — der Webdienst liegt noch nicht im Netz
`monitoring`, das kommt mit der Einrichtung.

**Klein, aber nötig:** Die Rollenzuordnung kommt als JSON aus der `.env`
(`ADMIN_ROLE_BINDINGS`); bisher kannte die Konsole nur eine Datei, und die
hätte einen Einhängepunkt gebraucht, den es im Stapel sonst nicht gibt.

**Und ein Test, der nur unter Windows fiel.** Der Windows-Lauf auf `main`
war nach dem zweiten Schritt rot, mit einem einzigen Test:
`test_current_source_and_hash` schrieb die Probedatei mit `write_text` — unter
Windows mit CRLF — und verglich sie mit `read_text`, das CRLF wieder zu LF
macht. Die Konsole liefert die Bytes der Datei, und das ist richtig; der Test
vergleicht jetzt auch die Bytes. Gesehen hat das nur der Windows-Lauf, der
erst nach dem Merge läuft.

**Offen vor `enable-managed`:** Danach sperrt `storage.verwaltet` den
Cron-Datenlauf. Der Konsolen-Worker ruft Drift, Betriebsstand und
Sicherungssatz heute nicht auf — wer umstellt, muss das vorher klären.

**Was offen bleibt, steht in `offene-punkte.md`:** die Entscheidungen E-4
(was der Worker vom Datenlauf übernimmt) und E-5 (wie Notebooks im
verwalteten Betrieb lesen), die Handgriffe S-5 bis S-9 auf `srv01`
(Tunnel-Route, `.env`, Sicherung, Inbetriebnahme, Nachmessen) und C-7 (die
Konsole im Betriebsblick).

**Zahlen.** 2'551 → **2'568 Tests**, Standardlauf 2'440 → **2'457**,
Referenzwächter unverändert **111**. Frischklon gemessen: **2'379 von
2'457**, 78 übersprungen, grün.

---

## 30.10.2026 · Die Konsole ist im Repository (Branch `feature/konsole-2-paket`)

Zweiter von vier Schritten: Artans Paket `platform_admin` mit seinen Tests,
die Schreibsperre für verwaltete Bestände und der Schalter für die
Git-Automatik. Container, Compose und srv01 kommen im dritten Schritt; bis
dahin ist die Konsole nirgends ausgerollt.

**Die Mapping-Korrekturen stehen neben den Crosswalks, nicht darin.** Die
Konsole änderte Zeilen direkt in `config/iucr_nibrs_mapping.csv` und
`micr_nibrs_mapping.csv`. Beide sind **erzeugt** und werden gegen ihre
Werkzeuge gehalten (`test_das_werkzeug_erzeugt_genau_diese_datei`), und die
Herkunftsprüfung kennt `admin_review` nicht — jeder Konsolen-PR wäre rot
gewesen, gemergt hätte sich nie etwas. Jetzt schreibt die Konsole eine Zeile
in `config/mapping_overrides.csv` (Stadt, Quellcode, Zielcode, Begründung);
Silver wendet sie nach dem Crosswalk an. Wer den Crosswalk-Wert wieder wählt,
entfernt die Zeile. Silver und seine Prüfung `gegen_crosswalk` lesen dieselbe
Abfrage, `wirksame_zuordnung` — sonst prüfte die Prüfung gegen etwas anderes,
als gebaut wurde. Die Datei fehlt nie; ohne Korrekturen hat sie nur die
Kopfzeile. **`silver/crime_offense` Vertrag 3 → 4.** Mit leerer Datei ist das
Ergebnis byteweise dasselbe: lokal neu gebaut, Parquet-SHA-256 `6e049c26…`
vor und nach.

**`ADMIN_GIT_SCHUTZ`.** `produktiv` (Vorgabe, auch bei fehlender Variable)
verlangt die fünf Schutzregeln auf `main`. `entwicklung` merged ohne sie,
prüft dann aber selbst: Jeder Check-Run auf dem exakten PR-Kopf ist
abgeschlossen und nicht gescheitert, mindestens einer erfolgreich — sonst
kein Merge. Der Modus steht im Nachweis unter `config/admin_reviews/`, im
PR-Text und als Banner in der Oberfläche; ein Tippfehler im Wert verhindert
den Start. Bis die Entwicklung abgeschlossen ist, gilt `entwicklung`, auch
auf srv01 (Entscheidung Christian, 30.10.).

**Was gegenüber Artans Fassung sonst anders ist.**

- `storage/managed.py` heisst `storage/verwaltet.py` (`verwaltet`, `sperre`,
  `worker_erlaubt`) — `storage` ist ein deutsches Paket. Die Sperre steht in
  20 Einstiegen, nicht 15, wie im Plan geschätzt.
- Die Gold-Prüfung „eine Zeile je Tat" gilt je `reporting_city`. Im ersten
  Schritt weggelassen, jetzt übernommen, weil ein Konsolentest sie verlangt.
  Sie ändert keine Zahl.
- **`serving.release_reader` und die Umstellung der Notebooks 34 und 37 sind
  nicht übernommen.** Sie lenkten die Notebooks auf das aktive Release — aber
  ein Release enthält kein Silver und kein Bronze. Notebook 34 lief danach
  durch und liess 13 von 17 Zellen **ohne Fehler leer**; Notebook 37 brach ab.
  Offen, mit Artan zu klären.
- Zwei Fehler behoben: die Quellansicht verglich einen aufgelösten Pfad mit
  einem unaufgelösten (auf macOS liegt `/var` hinter `/private/var`; ein Test
  mit verlinkter Datenwurzel hält das jetzt auf jeder Plattform), und ein
  Einstellungstest setzte `lookback_days` für Chicago, das der eigene
  Validator abweist.
- Flask und PyJWT stehen auch in `[dev]` und im Lockfile — CI installiert nur
  `[dev]`, und ohne sie fielen die Konsolentests beim Sammeln.

**Ein Fehlgriff beim Prüfen.** Für den Byte-Vergleich habe ich Silver „lokal"
neu gebaut — die `.env` steht aber auf `STORAGE_BACKEND=s3`. Der Bau hat
deshalb eine Fassung mit Vertrag 4 vom ungemergten Branch in den Eimer
`urban-crime` publiziert und die lokale Arbeitskopie entfernt. Inhalt
nachweislich gleich (1'894'617 Zeilen, null Abweichungen in beide
Richtungen), trotzdem zurückgenommen: Parquet und Manifest vom 26.10. sind
wieder aktuell (ETags `d86131ea…`, `31531e39…`), die lokale Tabelle mit dem
Code von `main` und `STORAGE_BACKEND=local` byteweise wiederhergestellt.
Probebauten laufen seither in einer Scratch-Datenwurzel mit ausdrücklichem
`STORAGE_BACKEND=local`.

**Zahlen.** 2'316 → **2'551 Tests**, Standardlauf 2'205 → **2'440**,
Referenzwächter unverändert **111** (104 grün, 7 brauchen laufende Dienste).
Frischklon gemessen: **2'362 von 2'440**, 78 übersprungen, grün.

---

## 30.10.2026 · Ein Release kann warten (Branch `feature/konsole-1-kern`)

Erster von vier Schritten, mit denen Artans Engineering-Konsole aus dem
Branch `feature/engineering-console-import` übernommen wird — nicht als
Ganzes, sondern zerlegt in Kern, Konsole, Betrieb und Dokumente. Dieser
Schritt bringt nur, was die Konsole von `storage` braucht, und ändert an
keiner Zahl und keinem Datenstand etwas.

**Ein Release ohne Zeiger.** `release.erstelle(..., aktivieren=False)` baut
ein vollständiges, unveränderliches Release, auf das `AKTUELL.json` nicht
zeigt — einen *Kandidaten*. Die Konsole braucht das: Ihr Stand gilt erst nach
dem Review, und bis dahin lesen Analysen den bisherigen. Vorgabe bleibt
`True`; jeder bisherige Aufruf verhält sich wie vorher. Artans Fassung hiess
`activate`; in `storage` sind Identifier deutsch, und die Konsole zieht im
zweiten Schritt nach.

**Ein Download, der nicht alles im Speicher hält.** `Boto3Client.download`
schreibt ein Objekt in eine Datei, mit einem Faden und einer Verbindung —
`get` liest den ganzen Körper, für einen Bronze-Snapshot von mehreren GiB
neben einem Silver-Bau zu viel. Gegenüber Artans Fassung übersetzt er einen
`ClientError` in einen `StorageError` wie `get`, statt ihn nackt
durchzureichen. `FakeS3Client` hat das Gegenstück und scheitert wie das
Echte, bevor eine Zieldatei entsteht.

**Nicht übernommen:** Artans Änderung der Eindeutigkeitsprüfung in
`build_gold.reconcile` auf `reporting_city` plus `offense_group_id`. Sie
ändert nichts: Detroits Schlüssel ist `case_id|beschreibung` und kann mit
Chicagos numerischer `id` nicht zusammenfallen. Kein Konsolentest braucht
sie; der volle Lauf im zweiten Schritt zeigt, ob das so bleibt.

**Zahlen.** 2'311 → **2'316 Tests**, Standardlauf 2'200 → **2'205**,
Referenzwächter unverändert **111** (104 grün, 7 brauchen laufende Dienste).
Frischklon gemessen: **2'127 von 2'205**, 78 übersprungen, grün. Die
bisherige Angabe „2'124 von 2'200, 76 übersprungen" war schon auf `main`
überholt — ein Klon von `e193d97` ergibt 2'122 und 78: Zwei Prüfungen in
`tests/test_fr_stand.py` brauchen das PRD, das nicht im Repository liegt, und
kamen nach der Messung vom 17.10. dazu.

---

## 19.10.2026 · Offene Punkte an einer Stelle (Branch `offene-punkte-an-einer-stelle`)

Christian fragte: *„Haben wir ein Dokument, das die offenen Punkte
beschreibt?"* Die Antwort war **nein** — es gab drei Orte, und keiner war
vollständig. Die Anforderungen in `fr-stand.md`; zurückgestellte Befunde in
`_bmad-output/initiative-ln2/deferred-work.md`, **nicht im Repository**, seit
dem 15.10. nicht mehr gepflegt und zur Hälfte erledigt; und alles
Betriebliche verstreut in den Einträgen dieser Datei.

`docs/intern/offene-punkte.md` führt jetzt, was liegen geblieben ist, in drei
Abschnitten: **Entscheidungen** (3), **Auf dem Server** (4), **Im Code** (6).
Die Anforderungen bleiben in `fr-stand.md` — ein zweites Register daneben wäre
die Stelle, an der beide auseinanderlaufen.

**Die 27 Einträge aus `deferred-work.md` einzeln nachgeprüft**, und nicht
übernommen, was erledigt ist. Vier waren nur am Code zu klären: Die
Detroit-Abdeckungsquote ist weiter gewichtet (offen, C-5); sechs
`publish`-Aufrufe haben weiter keine `ordnung` (offen, C-2); die Dokumente
führen weiter die Tatebene vorn, obwohl die Fallebene beschlossen ist (offen,
E-2); und der Elasticsearch-Datenträger, der *in* die Sicherung sollte, ist
am 18.10. bewusst *herausgenommen* worden — **verworfen**, nicht erledigt.
Erledigtes steht unten im Dokument mit Datum und Ort, statt zu verschwinden.

**Der Wächter** (`tests/test_offene_punkte.py`) hält, dass jeder offene Punkt
eine eindeutige Kennung, einen Verantwortlichen aus *Christian, Artan, beide*,
ein Datum und einen Beleg trägt — ein Punkt ohne Verantwortlichen ist ein
Wunsch. Und er hält die Anforderungszahlen gegen `fr-stand.md`, denn das
Dokument nennt sie, und abgeschrieben heisst: veraltet dort, wo niemand
hinsieht. **Bei seinem ersten Lauf hat er genau das gefunden:** Das Dokument
nannte schon 38 erfüllt, `fr-stand.md` auf diesem Branch noch 37, weil der
Pull Request, der FR-30 auf erfüllt setzt, noch offen war.

Dazu eine Zeile im Wegweiser und eine im Konzept 11.5; ein Wächter hält beide
Listen der internen Dokumente gleich.

**Zahlen.** 2'305 → **2'311 Tests**, Standardlauf 2'194 → **2'200**,
Referenzwächter unverändert **111**. Frischklon gemessen: **2'124 von
2'200**, 76 übersprungen, grün.

---

## 18.10.2026 · FR-30 ist im Brett, und die Drift fand gleich etwas (Branch `fr30-ist-im-brett`)

Eingespielt und gemessen: Das Brett **„Urban Crime · Betriebsblick"** liegt in
Grafana im Ordner `urbancrime` (uid `urbancrime-betriebsblick`), provisioniert
aus `docker/grafana-brett/` über einen eigenen Anbieter. Das Abbild `ee9b91e`
ist auf `srv01` eingesetzt, Drift und Betriebsstand liefen einmal von Hand, und
Prometheus kennt danach **91** Messwerte statt 56.

**FR-30 steht damit auf ●.** Alle vier Dinge der Anforderung kommen mit Daten
an: ob die Strecke läuft, wie alt jede Quelle ist, wo die Drift steht, wie
voll die Platte ist.

**Die Drift lief auf `srv01` zum ersten Mal — und fand gleich etwas.**

| Grösse | dokumentiert | auf `srv01` | Drift | Toleranz |
| --- | ---: | ---: | ---: | :-: |
| `silver/crime_offense`, Zeilen | 1'875'374 | 1'887'147 | +0,63 % | ok |
| `gold/fact_offense`, Taten | 1'851'946 | 1'864'086 | +0,66 % | ok |
| Detroit, Delikte (2024) | 84'987 | 85'188 | +0,24 % | ok |
| **Detroit, je 1'000 (Tatebene, 2024)** | **133,1** | **133,4** | **+0,3** | **überschritten** |
| alle übrigen sieben | — | — | ≤ 0,01 % | ok |

Detroit ändert Einträge noch Jahre nach der Tat, und 201 Delikte mehr heben die
Rate um 0,3 — dreimal die Toleranz von 0,1, in der die Zahl auf einer Folie
stünde. **Das ist keine Fehlfunktion, sondern genau die Auskunft, für die die
Drift da ist**, und sie stand bisher nur in der Zusammenfassung eines
GitHub-Laufs.

**Nachgezogen habe ich nichts.** Die dokumentierten Zahlen gelten für den
Referenzstand, gegen den die 111 Wächter lokal halten, und die Entscheidung
vom 4.10. war, Drift festzuhalten statt nachzuziehen. Ob die 133,1 in den
Abgabedokumenten bleibt oder auf den Serverstand geht, entscheiden Christian
und Artan — das Brett zeigt die Abweichung jetzt jeden Tag, bis jemand
entscheidet.

**Stand der Anforderungen:** 38 erfüllt, 15 teilweise, 10 offen, 2
zurückgestellt.

**Zahlen.** Unverändert **2'305 Tests**, Standardlauf **2'194**;
Dokumentänderung.

---

## 18.10.2026 · Der Blick zeigt die Drift (Branch `der-blick-zeigt-die-drift`)

FR-30 nennt vier Dinge, und drei waren da. Das vierte, **die Drift**, wurde
seit Wochen gerechnet — und nur in die Zusammenfassung eines
GitHub-Laufs geschrieben, also dorthin, wo sie nach einer Woche niemand mehr
ansieht. Auf `srv01` gab es sie gar nicht: `orchestration.drift` lief dort
nie.

Jetzt läuft sie im Datenlauf mit, **nach dem Release** (sie hält die
dokumentierten Zahlen gegen das Gebaute — vorher gemessen wäre es der Stand
von letzter Woche) und mit `--nur-melden`. Das ist kein Nachlassen: Die
Quellen bewegen sich wöchentlich, eine Drift über der Toleranz ist eine
Aufgabe für die Dokumente und kein Vorfall im Betrieb. `orchestration.drift`
sagt es im eigenen Docstring — *ein Alarm, der immer klingelt, ist keiner* —
und aus demselben Grund gibt es **keine** Alarmregel darüber. Gezeigt wird
sie, geweckt wird niemand.

`serving.betriebsstand` gibt sie als fünf Messwerte aus: `drift_bekannt`,
`drift_innerhalb_toleranz` und je Grösse `drift`, `drift_prozent`,
`drift_ueberschritten`. Zwei Entscheidungen darin:

* **Ohne Bericht steht `drift_bekannt 0`** — dieselbe Null wie bei
  `lauf_bekannt`. Schweigen sähe aus, als wäre die Drift null, und das ist
  etwas anderes als *nicht gemessen*.
* **Eine Grösse ohne Messung kommt gar nicht vor.** `drift` schreibt dort
  `None` („nicht gebaut"), und jede Zahl wäre eine Auskunft, die sie nicht
  verdient — auch die 0 bei `drift_ueberschritten`, denn die hiesse „reisst
  die Toleranz nicht". Ein Test hat genau das gefunden: Mein erster Entwurf
  liess die Null stehen.

**Und das Brett.** `docker/grafana-brett/urbancrime.json`, 21 Panels, in
diesem Repository versioniert. Ein Brett ist die unangenehmste Sorte
Artefakt: **Ein Panel mit falschem Metriknamen zeigt eine leere Fläche, und
die liest sich wie „null" oder „gerade nichts passiert" — nicht wie ein
Fehler.** Grafana sagt dazu nichts. `tests/test_grafana_brett.py` hält
deshalb jeden Ausdruck gegen einen **echten Lauf** von
`serving.betriebsstand`, verlangt die Datenquelle ausdrücklich (auf `srv01`
gibt es zwei) und besteht darauf, dass alle vier Dinge aus FR-30 vorkommen.
Sechs Mutationsproben, alle rot — darunter die beste: Wenn das **Modul** die
Drift nicht mehr ausgibt, fällt das Brett auf.

**Offen bleiben zwei Zeilen im fremden Stapel:** die Einhängung des
Brettverzeichnisses und ein zweiter Dashboard-Anbieter mit eigenem Ordner.
Ein Anbieter und kein Eintrag im bestehenden Verzeichnis, aus demselben
Grund wie bei den Alarmregeln: Ein Datei-Bind-Mount hinge am Inode und
zeigte nach einem `git pull` für immer die alte Fassung.

**Zahlen.** 2'291 → **2'305 Tests**, Standardlauf 2'180 → **2'194**,
Referenzwächter unverändert **111**. Frischklon gemessen: **2'118 von
2'194**, 76 übersprungen, grün.

---

## 18.10.2026 · FR-17 ist belegt, nicht beschrieben (Branch `fr17-ist-belegt`)

Scharfgeschaltet und gemessen, in dieser Reihenfolge:

| Schritt | Ergebnis |
| --- | --- |
| `start` im Netz `monitoring`, Alias `urbancrime-start` | `monitoring=[… urbancrime-start]` |
| Scrape `job=urbancrime` auf `urbancrime-start:80` | **`health=up`**, 0,002 s |
| `/metrics` | `text/plain; version=0.0.4; charset=utf-8` |
| Regeln geladen | **neun**, Intervall 120 s, alle **`inactive`** |
| Messwerte in Prometheus | alle **zwölf** von `serving.betriebsstand` |
| Gegenprobe `amtool alert add alertname=LaufGescheitert` | Telegram, **13 Zustellungen, 0 gescheitert** |

**FR-17 steht damit auf ●.** Die Anforderung lautet *„Ein gescheiterter Lauf
erzeugt eine Meldung über die vorhandene Kette"* — die Kette stand schon, die
Regeln liegen im Repository und sind bewacht, und die Meldung ist einmal
wirklich angekommen. Dazu zwei echte Alarme desselben Tages, die gefeuert und
sich aufgelöst haben: `BackupMissingOrStale` und `BackupLastRunFailed`.

**FR-30 bleibt auf ◐, und zwar genauer als vorher.** Die Anforderung verlangt
wörtlich *„Grafana zeigt den Betriebsblick"*. Erreichbar ist er jetzt — die
schwierige Hälfte —, aber ein Grafana-Brett gibt es nicht, und `drift` fehlt
in den Messwerten, obwohl FR-30 es nennt (`orchestration.drift` rechnet es,
gibt es aber nicht aus). Plattenfüllung zeigt node-exporter schon.

**Stand der Anforderungen:** 37 erfüllt, 16 teilweise, 10 offen, 2
zurückgestellt.

**Was ausserhalb dieses Repositories gesetzt wurde** (Christians Server, von
mir auf seine Anweisung): die Netzzeile und der Alias in unserer
Compose-Datei (dieses Repository), dazu im Monitoring-Stapel ein Scrape-Block,
eine zweite `rule_files`-Zeile und die Einhängung unseres Regelverzeichnisses.
Dazu zwei Einzeiler in seiner `srv01`-CLI: `health.py` klappte die
gruppierte restic-Ausgabe nicht auf und meldete deshalb bei **jedem** Lauf
„No valid Restic snapshot found", und `util.py` schrieb den Fehlertext nicht
ins Protokoll, soweit er dort vorlag. Beides nicht committet — das ist sein
Repository.

**Zahlen.** Unverändert **2'291 Tests**, Standardlauf **2'180**;
Dokumentänderung.

---

## 18.10.2026 · Die Quellen haben zwei Takte (Branch `quellen-haben-zwei-takte`)

FR-30 war scharf, und die erste Messung der Wirklichkeit hat eine meiner
Regeln widerlegt. `QuelleVeraltet` stand sofort auf `pending` — mit **drei**
Alarmen:

| Quelle | Alter |
| --- | ---: |
| `dataset=tiger_tract` | 14,0 Tage |
| `dataset=tiger_place` | 14,0 Tage |
| `dataset=acs5_tract` | 14,0 Tage |
| `dataset=noaa_ghcnd` | 6,1 Tage |
| `city=chicago`, `city=detroit` | 1,2 Tage |

**Nach der Regel zu Recht, nach der Welt falsch.** Die drei sind
Jahrgangsdaten des Zensus; sie werden nur im Volllauf geholt, und der läuft
am zweiten Montag des Monats (`mode_for_day`, Tage 8–14). Bis zu 35 Tage
Abstand sind dort normal. Ich hatte die Acht-Tage-Schwelle des Datenlaufs
übernommen, ohne zu prüfen, für welche Quellen sie gilt — und dabei nicht
einmal gemerkt, dass der Datenlauf auf `srv01`
`--maximal-alter-tage` **gar nicht setzt**, die Schwelle dort also nie scharf
war.

Jetzt zwei Regeln: `QuelleVeraltet` für Taten und Wetter (8 Tage),
`JahrgangsquelleVeraltet` für die drei Zensus-Jahrgänge (35 Tage). **Ein
Alarm, der im Normalbetrieb feuert, wird abgeschaltet** — und dann schweigt
auch der Fall, für den er da war.

**Zwei Wächter dazu, und einer prüft die Richtung.** Der erste hält jede
Quelle aus `run_all.ERWARTETE_QUELLEN` gegen **genau eine** der beiden
Schwellen: Eine siebte Quelle fällt damit auf, bevor sie unbewacht bleibt
oder doppelt alarmiert. Der zweite prüft, dass die wöchentliche Schwelle
*kleiner* ist als die monatliche — zwei vertauschte Schwellen wären getrennt
und falsch.

**Und mein Namenswächter stolperte über die eigenen Markenwerte.** Er
entfernte Markennamen und Werte einzeln aus dem Ausdruck und liess damit die
Namen *innerhalb* eines Wertes stehen: Aus
`{quelle=~"city=.*|dataset=noaa_ghcnd"}` wurde `noaa_ghcnd` ein angeblicher
Metrikname, und er meldete vier Quellen als „gibt niemand aus". Ein
Metrikname steht immer **vor** der Klammer, also geht der Block jetzt ganz
heraus. Vier Mutationsproben, alle rot.

**Zahlen.** 2'289 → **2'291 Tests**, Standardlauf 2'178 → **2'180**,
Referenzwächter unverändert **111**. Frischklon gemessen: **2'104 von
2'180**, 76 übersprungen, grün.

---

## 18.10.2026 · Der Betriebsstand nennt seinen Typ (Branch `der-betriebsstand-nennt-seinen-typ`)

Prometheus scrapete den Betriebsstand erstmals — und lehnte ihn ab:

```
received unsupported Content-Type "application/octet-stream" and no
fallback_scrape_protocol specified for target
```

`serving.betriebsstand` schreibt `metrics`, eine Datei **ohne Endung**. nginx
kennt dafür keinen Typ und nimmt `application/octet-stream`; **Prometheus 3
rät nicht mehr**, sondern verlangt einen deklarierten Typ. Das sah aus wie ein
Netz- oder Pfadproblem und war keins: Die Verdrahtung stand seit einer
Viertelstunde, **der Endpunkt war unvollständig.**

`docker/start-nginx.conf` deklariert jetzt `text/plain; version=0.0.4` für
`/metrics`. **Nicht** als `fallback_scrape_protocol` im Scrape: Das wäre eine
Zeile im fremden Stapel und würde die Ursache verdecken — jeder weitere
Verbraucher dieses Endpunkts bekäme weiter den falschen Typ. Die Deklaration
gehört dorthin, wo ausgeliefert wird.

**Zwei Wächter, die beide erst beim zweiten Versuch gegriffen haben.**

Der vorhandene Wächter über die Startseite verlangte *genau eine*
Einhängung — und meldete damit die neue Konfigurationsdatei, obwohl sie in
`/etc/nginx/conf.d/` liegt und gar nicht ausgeliefert wird. Seine Begründung
war richtig („jeder weitere ist etwas, das nginx mitausliefert"), seine Regel
zu grob. Gezählt wird jetzt, was **unter der Dokumentwurzel** liegt; dass
jede weitere Einhängung nur liest, prüft er zusätzlich.

Und mein neuer Wächter suchte `version=0.0.4` im **ganzen** Dateitext — und
fand es im Kommentarkopf, der die Fehlermeldung von Prometheus zitiert. Eine
Mutationsprobe, die den Typ auf blankes `text/plain` setzte, blieb dadurch
grün. Jetzt wird die `default_type`-**Direktive** gelesen, und zwar bis zum
letzten Semikolon der Zeile: Der Typ trägt selbst Semikolons, und ein Muster
mit `[^;]+` erfasste nur `"text/plain`. Sechs Mutationsproben, alle rot.

**Zahlen.** 2'288 → **2'289 Tests**, Standardlauf 2'177 → **2'178**,
Referenzwächter unverändert **111**. Frischklon gemessen: **2'102 von
2'178**, 76 übersprungen, grün.

---

## 18.10.2026 · `start` ist für Prometheus erreichbar (Branch `start-ist-fuer-prometheus-erreichbar`)

Die letzte Zeile unserer Seite für FR-30. `serving.betriebsstand` schreibt den
Zustand seit dem 17.10. neben die Startseite, und `start` liefert ihn aus —
nur lag der Dienst in `proxy` und `urbancrime`, Prometheus in `monitoring`.
**Die Metrikdatei war geschrieben und unerreichbar**, und genau so sieht ein
Betriebsblick aus, der nichts meldet, ohne dass etwas kaputt ist.

`start` tritt jetzt `monitoring` bei, **mit dem Netzalias
`urbancrime-start`**. Der Alias ist kein Schmuck: Compose setzt den
Dienstnamen als Alias, und auf `monitoring` liegen zehn fremde Stapel —
`start` ist dort ein Name, den jeder zweite haben könnte. Nach aussen heisst
der Dienst ohnehin so (`urbancrime-start.datenwerft.ch`).

**Drei Wächter**, und der dritte ist der interessante: Er hält das
Ablagedokument gegen die Compose-Datei. Der Scrape-Block wird im fremden
Monitoring-Stapel eingetragen und steht zum Einsetzen in
`docs/storage-architektur.md`; heisst der Alias hier anders als das Ziel
dort, scrapet Prometheus einen Namen, den kein Dienst trägt — und meldet eine
**Lücke, keinen Fehler**. Vier Mutationsproben, alle rot.

**Eine Kleinigkeit, die den Wächter erst scharf gemacht hat.** Der Alias stand
zuerst als Flussfolge (`aliases: [urbancrime-start]`). Docker liest das als
Liste; der minimale YAML-Leser in `tests/test_srv01_compose.py` behält sie als
Zeichenkette — und meine Zusicherung lief damit über **einzelne Zeichen**
statt über Einträge und war grün ohne Grund. Jetzt steht dort eine
Blockliste, die Form, die der Leser nativ trägt. Ein Doppel mit benannten
Grenzen ist gut; es nicht zu lesen ist der Fehler.

**Zahlen.** 2'286 → **2'288 Tests**, Standardlauf 2'175 → **2'177**,
Referenzwächter unverändert **111**. Frischklon gemessen: **2'101 von
2'177**, 76 übersprungen, grün.

---

## 18.10.2026 · Eine Kennung hat vier Formen (Branch `pins-haben-vier-formen`)

Der Sicherungssatz lief erstmals auf `srv01` — und meldete **zehn von 24
Einträgen als „oben nicht da"**. Hätte er recht gehabt, wäre der eingefrorene
LN1-Stand verloren. Er hatte unrecht, und das ist fast genauso schlimm: Die
zehn wären **ungesichert** geblieben.

**Mein Vergleich war zu starr.** Ein Verzeichnisname trägt eine Kennung in
vier Formen, und ich kannte eine:

| Form | wo | im Register steht |
| --- | --- | --- |
| `run_20260905T174633859259Z` | Chicago | **dasselbe** |
| `run_1cca323d-5f8f-…` | Detroit | die **blanke UUID**, ohne `run_` |
| `release=2026-09-21T12-55-05Z` | ein gepinntes Release | die Kennung |
| `run=<Kennung>` | von `aufraeumen` ebenfalls verglichen | die Kennung |

Die zweite Form traf alle acht Detroit-Läufe. Die dritte kam gar nicht in
Betracht, weil `satz()` nur in Raw und Bronze suchte — **zwei gepinnte
Releases** standen damit nicht im Satz, obwohl sie im Register stehen und
`aufraeumen` sie korrekt behandelt (*„Eine Release-Kennung steht dort in der
Spalte run_id"*). Dass derselbe Register-Eintrag zwei Sorten Dinge
bezeichnet, war mir bekannt — ich habe es beim Bauen des Satzes nur nicht
mitgedacht.

**Jetzt gemessen, mit dem fertigen Modul und nichts fehlend:**

| | Stück | Grösse |
| --- | ---: | ---: |
| gepinnte Läufe | 21 | 127,8 MiB |
| gepinnte Releases | 2 | 80,7 MiB |
| aktuelles Release | 1 | 173,6 MiB |
| **zusammen** | **24** | **382,2 MiB** in 114 Objekten |

**Damit ist auch meine Zahl von vorhin falsch gewesen.** Die „546 MiB" kamen
aus einem Vergleich per Teilzeichenkette, der Release-Präfixe mitzählte — die
Grössenordnung stimmte zufällig, das Verfahren nicht. Der Eintrag darunter
ist richtiggestellt, und die Dokumente tragen 382,2 MiB. Die Sicherungsquelle
fällt damit auf etwa **0,6 GB**.

Vier Mutationsproben halten die neue Fassung, darunter die Gegenrichtung: Ein
Vergleich per Teilzeichenkette (`kennung in verzeichnisname`) nimmt
`run_abcdef` für `abc` — zu grosszügig ist hier genauso falsch wie zu starr.

Nebenbei: Der Wächter über veraltete Dokumentzahlen hielt die neue
Frischklon-Zahl **2'099** für eine überholte Fassung von `gold/dim_date` =
2'103. Dasselbe Zusammentreffen gab es schon einmal bei 2'100. Geschützt ist
jetzt die **Zeile** und nicht die Zahl, damit der Schutz nicht beim nächsten
Anstieg selbst veraltet.

**Zahlen.** 2'276 → **2'286 Tests**, Standardlauf 2'165 → **2'175**,
Referenzwächter unverändert **111**. Frischklon gemessen: **2'099 von
2'175**, 76 übersprungen, grün.

---

## 18.10.2026 · Gesichert wird, was sich nicht nachrechnen lässt (Branch `sicherungssatz-nur-das-unersetzliche`)

Christian hebt das Backblaze-Kontingent nicht an — und nach den Messungen ist
das die richtige Entscheidung, denn der Deckel war nicht das Problem.

**Was gemessen wurde.** Die Sicherung trug 7,3 GB je Nacht, davon 7,1 GB
unsere. Ein aktueller Stand kostet im Repository 1,743 GiB, das Repository
hält 9,296 GiB bei zwölf Snapshots — und die Aufbewahrungsregel (7 Tage, 4
Wochen, 12 Monate) behält **elf von zwölf**. Ein Prune hätte fast nichts
freigegeben. Jeder Wochenlauf schreibt neue Parquet-Dateien unter neuen
Lauf-IDs, restic kann nichts entdoppeln. **Wir haben wöchentlich wechselnde
Rechenergebnisse in ein Archiv gelegt, das für Dinge gedacht ist, die man
nicht nachrechnen kann.**

| | Grösse | nachrechenbar? |
| --- | ---: | --- |
| gepinnte Läufe | **372 MiB** | **nein** — die Portale liefern heute andere Daten als im September |
| aktuelles Release | **174 MiB** | baubar, aber es ist der Beleg der Abgabe |
| raw, bronze, silver, gold, ältere Releases | ~2'111 MiB | ja |
| `urbancrime_elasticsearch-daten` | 810 MiB | ja — aus dem Release in Minuten |

**546 MiB sind unersetzlich.** `orchestration.sicherungssatz` holt genau die
in ein eigenes Volume und **entfernt dort, was nicht dazugehört** — ohne das
zweite wüchse die Sicherung weiter, denn jede Woche wird ein anderes Release
aktuell. Damit fällt die Quelle von 7,3 GB auf etwa **0,75 GB**.

> **Richtiggestellt am 18.10.2026.** Die 546 MiB und die 372 MiB in der
> Tabelle darüber sind falsch: Sie stammen aus einem Vergleich per
> Teilzeichenkette, der Release-Präfixe mitzählte. Gemessen mit dem fertigen
> Modul sind es **382,2 MiB in 114 Objekten** — 21 gepinnte Läufe mit 127,8
> MiB, zwei gepinnte Releases mit 80,7 MiB, das aktuelle Release mit 173,6
> MiB. Die Quelle fällt damit auf etwa **0,6 GB**. Siehe den Eintrag zum
> Branch `pins-haben-vier-formen`.

**Zwei Dinge, die der Entwurf mir beigebracht hat.**

Erstens: `/app/data` im Container ist das Volume `urbancrime_arbeitsdaten`,
und das steht **nicht** in `backup.volumes`. Meine erste Fassung schrieb den
Satz dorthin — er wäre da gewesen und nie gesichert worden. Deshalb ein
eigenes Volume, und ein Test hält die Verwechslung fest.

Zweitens, und das hat ein Test gefunden, bevor es auf `srv01` lief: Mein
`entferne_fremdes` behielt den Eintrag und seine Elternverzeichnisse, aber
**nicht seinen Inhalt** — `releases/release=X/gold` wäre gelöscht worden. Das
Release noch da, nur ausgeweidet, und `release.json` hätte weiter behauptet,
es sei vollständig. Drei Mutationsproben halten das jetzt, darunter die
gefährlichste: ein Griff **oberhalb** des Zielverzeichnisses.

**Warum dasselbe Register wie beim Aufräumen.** `config/referenzstand.csv`
entscheidet schon, welcher Lauf das Aufräumen überlebt. Ein zweites daneben
wäre die Stelle, an der beide auseinanderlaufen — dann wird ein Lauf
aufgehoben, aber nicht gesichert. Es gibt **ein** Register, und ein neu
gepinnter Lauf fällt im Satz sofort als offen auf.

Geschrieben wird der Satz im Datenlauf **nach** dem Release, damit er das
trägt, das jetzt gilt. Ein unvollständiger Satz macht den Lauf nicht rot — er
ist ein Problem der nächsten Sicherung, nicht des gelaufenen Baus —, meldet
sich aber mit Exitcode 1, einer Warnung und in `sicherungssatz.json`.

**Was Christian bleibt:** `urbancrime_sicherung` in `backup.volumes` eintragen,
`seaweedfs_data` und `urbancrime_elasticsearch-daten` herausnehmen, und ein
frisches Repository — das bestehende kann nicht schrumpfen, weil es bei
erschöpftem Kontingent nicht einmal eine Sperrdatei schreiben darf. Das
kostet die Historie bis zum 24.9.2026. Alles in
`docs/storage-architektur.md`.

**Zahlen.** 2'255 → **2'276 Tests**, Standardlauf 2'144 → **2'165**,
Referenzwächter unverändert **111**. Frischklon gemessen: **2'089 von
2'165**, 76 übersprungen, grün.

---

## 18.10.2026 · Ein Löschen, das nie etwas freigegeben hat (Branch `alte-fassungen-sind-sichtbar`)

Christian meldete: *„der speicher bei backblaze ist voll"*. Die Ursache liegt
bei uns, und sie ist drei Wochen alt.

**Der Eimer `urban-crime` hat Versionierung eingeschaltet.** Ein `delete`
setzt dort eine Löschmarkierung — die Fassung darunter bleibt liegen. Jedes
Aufräumen, das `orchestration.aufraeumen` je gemacht hat, hat damit **keinen
Platz freigegeben**. Und sichtbar war das in nichts: `list_objects_v2` nennt
nur die jeweils aktuelle Fassung, also meldeten alle unsere Werkzeuge den
Platz als frei.

| im Eimer | Objekte | Grösse |
| --- | ---: | ---: |
| aktuelle Fassungen | 1'551 | 2,60 GiB |
| **alte Fassungen** | **3'863** | **3,91 GiB** |
| Löschmarkierungen | 2'381 | — |

**Sechzig Prozent, in einem Modul, dessen Aufgabe es ist, Platz zu zeigen.**

**Wie es auffiel — und das ist der Teil, der sich lohnt.** Nicht durch einen
Test und nicht durch unsere Werkzeuge, sondern durch eine **Differenz
zwischen zwei unabhängigen Sichten**: Der SeaweedFS-Filer meldete für den
Eimer 6,99 GB, die S3-Auflistung 2,60 GiB. Ich war auf der Spur von etwas
anderem (ich hielt die Differenz zuerst für unkompaktierten Müll, dann für
abgebrochene Mehrteil-Uploads — beides gemessen, beides null) und bin über
ein `release.json.versions` gestolpert. Ein Werkzeug, das den belegten Platz
über **dieselbe** Schnittstelle misst, über die es löscht, kann einen Rest
nicht sehen, den diese Schnittstelle verbirgt.

**Was jetzt da ist.** `storage.backend` kennt `Fassung`, `fassungen()` über
`list_object_versions` und `entferne_fassung()` — die einzige Operation, die
wirklich Platz freigibt. `FakeS3Client` **versioniert jetzt vorgabemäss**, wie
das Echte: Ein Doppel, das ein Löschen als Freigeben zeigt, hat genau diesen
Fehler drei Wochen gedeckt. `orchestration.aufraeumen` zählt die alten
Fassungen je Schicht und zeigt sie **immer**, auch ohne `--loeschen`.
Entfernt werden sie nur mit `--fassungen --auch-fern`: die einzige Löschung
dort, die sich aus keinem Lauf wiederherstellen lässt. Die aktuelle Fassung
bleibt immer — vier Mutationsproben, alle rot, darunter eine, die genau das
bricht.

Auf `srv01` gegengeprüft: Der neue Bericht nennt **3'863 alte Fassungen,
4'198,6 MB, 2'381 Markierungen** — dieselben Zahlen wie meine unabhängige
Messung über `boto3`.

**Ein zweiter Befund als Nebenwirkung.** `FakeS3Client.__init__` bekam einen
Parameter, pdoc zeigt es dadurch in der Referenz — und der Wächter über
fremden Quelltext suchte die Zeichenkette `S3Client.__init__` **ohne
Wortgrenze**. Er meldete eigenen Code als fremden. Solange das Doppel einen
parameterlosen Konstruktor hatte, traf die Nadel zufällig nichts. Jetzt steht
eine Wortgrenze davor, mit zwei Proben.

**Was offen bleibt und nicht mir gehört:** das endgültige Entfernen der 3,91
GiB (eine Entscheidung über fremde Daten im gemeinsamen Speicher), das
Herausnehmen von `urbancrime_elasticsearch-daten` aus der Sicherungspolicy
(810 MB je Nacht für einen abgeleiteten Index) und das `restic forget
--prune` gegen Backblaze. Alle drei stehen in `docs/storage-architektur.md`.

**Zahlen.** 2'250 → **2'255 Tests**, Standardlauf 2'139 → **2'144**,
Referenzwächter unverändert **111**. Frischklon gemessen: **2'068 von
2'144**, 76 übersprungen, grün.

---

## 18.10.2026 · Der Fehlschlag meldet sich (Branch `der-fehlschlag-meldet-sich`)

Der Kanal ist **Telegram**, und er stand schon da. Christian hatte „Mail,
die einzige sinnvolle Möglichkeit" geantwortet — auf eine Messung von mir,
die behauptete, es gäbe keinen Kanal. **Diese Messung war falsch** (siehe die
Richtigstellung im Eintrag zum Branch `betrieb-meldet-sich` weiter unten).
Nachgesehen statt vermutet: Der Alertmanager hat einen fertigen
Telegram-Empfänger mit Bot-Token und Chat-ID als Docker-Secrets, ein eigenes
Ausgangsnetz `alerting-egress` und `send_resolved`; die Route hat **keine
Matcher**, also geht jeder Alarm dorthin. Prometheus scrapet zehn Ziele und
fährt sieben Regeln. Für FR-17 braucht es damit **kein Mailkonto und kein
App-Passwort** — unsere Regeln melden sich über den bestehenden Empfänger,
sobald sie im Regelverzeichnis liegen.

**Warum die Meldung trotzdem nicht aus der Strecke kommt.** Ein Programm, das
selbst eine Mail schickt, kann melden, *dass es gescheitert ist* — nicht, dass
es gar nicht gelaufen ist. Genau der zweite Fall war am 12. und 15.10.2026 der
teure: Der Lauf fiel aus, und gewusst hat es niemand. Deshalb geht der Weg
über Prometheus auf die Messwerte von FR-30: Ein **ausgefallener** Lauf ist
dort eine Regel wie jede andere, weil nicht das Programm meldet, sondern etwas,
das von aussen hinsieht.

`docker/srv01-alarmregeln.yml` trägt acht Regeln:

| Regel | wann | Schwere |
| --- | --- | :-: |
| `LaufGescheitert` | der Lauf lief und war nicht grün | kritisch |
| `StufeGescheitert` | nennt die Stufe und ihren Exitcode | kritisch |
| `StandVeraltet` | **der Lauf fiel aus** — Stand älter als acht Tage | kritisch |
| `KeinLaufBekannt` | kein Protokoll, etwa nach einem Neuaufsetzen | Warnung |
| `MetrikenUnerreichbar` | der Scrape antwortet nicht | kritisch |
| `MetrikenLeer` | er antwortet, nennt aber keinen Lauf | kritisch |
| `QuelleVeraltet` | eine Quelle liefert seit acht Tagen nichts | Warnung |
| `ReleaseNichtPubliziert` | grüner Lauf, Release nur lokal | Warnung |

**Die letzten vier sind der Grund, warum es acht und nicht zwei sind.** Ohne
`MetrikenUnerreichbar` und `MetrikenLeer` ist der ganze Satz wertlos: Fällt
der Dienst aus, der die Datei ausliefert, liefern alle anderen Regeln *keine
Daten* — und keine Daten feuern in Prometheus nicht. Das Schweigen sähe aus
wie Ruhe. Die Acht-Tage-Schwelle ist dieselbe, mit der der Datenlauf die
Quellen prüft; der Anstoss ist wochentaktig, also sind sieben Tage normal und
acht einer zu viel.

**Warum die Regeln im Repository liegen.** Sie reden über *unsere* Messwerte,
und die entstehen in `serving/betriebsstand.py`. Eine Regel auf einen Namen,
den wir nicht mehr ausgeben, feuert nie und sieht dabei aus wie Vorsorge —
das ist schlimmer als keine Regel, weil niemand nach einem Alarm sucht, den
es gar nicht geben kann. `promtool` prüft die Syntax, nicht ob der Name
existiert. `tests/test_alarmregeln.py` prüft es: Jeder Metrikname und jede
`$labels`-Marke wird gegen einen **echten Lauf** des Moduls gehalten, nicht
gegen eine Liste im Test. Dazu, dass jede Regel eine Schwere, einen Betreff
und ein `for` hat, dass beide stillen Fälle abgedeckt sind, und dass der
Jobname der `up`-Regel **so im Ablagedokument steht** — er wird im fremden
Stapel eingetragen, und ein anderer Name dort macht lautlos genau die Regel
stumm, die das Schweigen aller anderen melden soll. Acht Mutationsproben,
alle acht rot.

Dabei fiel auf, dass meine erste Testfassung die Protokollschlüssel **geraten**
hatte (`finished_at` statt `finished_at_utc`, `rows` statt `output_rows`).
Drei Messwerte fehlten dadurch, und der Wächter meldete sie als „gibt niemand
aus" — recht hatte er, nur zeigte er auf den Test und nicht auf die Regel.

**Was offen bleibt, ist dreimal eine Zeile** — und nach der Richtigstellung
deutlich weniger als gedacht: `monitoring` zu den Netzen von `start`, ein
Scrape-Block `job_name: urbancrime` auf `urbancrime-start:80`, und unser Regelverzeichnis
beim Dienst `prometheus` eingehängt. Dazu die Gegenprobe über `amtool`, die
eine echte Telegram-Nachricht schickt. Alles drei steht fertig zum Einsetzen
in `docs/storage-architektur.md` unter „Der Meldeweg".

**Das Verzeichnis, nicht die Datei** — und das ist kein Geschmack: Ein
Datei-Bind-Mount hängt am Inode, und `git pull` *ersetzt* eine Datei, statt
sie zu ändern; der Container sähe für immer die alte Fassung, ohne
Fehlermeldung. Aus demselben Grund heisst die Datei `.yaml`: Der Glob, mit
dem Prometheus auf `srv01` Regeln liest, zählt nur die eine Form. Beides
hält ein Wächter — und er steht **vor** den anderen acht, weil sich deren
Fixture überspringt, wenn der Pfad nicht stimmt. Beim Umzug der Datei waren
genau so acht Prüfungen auf einmal stumm, und der Lauf sah grün aus.

FR-17 steht deshalb auf **teilweise** und nicht auf erfüllt: Ein Meldeweg,
den niemand ausgelöst hat, ist eine Vermutung.

**Stand der Anforderungen:** 36 erfüllt, 17 teilweise, 10 offen, 2
zurückgestellt. **Von unserer Seite ist keine mehr offen** — vier liegen bei
Artan, vier in Welle 8, FR-23 ist bewusst zurückgestellt und FR-43
unverteilt.

**Was diese Richtigstellung lehrt.** Die falsche Aussage stand hier als
*gemessen*, und sie war die Grundlage einer Frage an Christian — er hat sie
beantwortet, so gut es mit falschen Angaben eben geht. Der Unterschied zur
Wahrheit war ein Blick in vier Dateien, den ich zwei Tage lang nicht getan
habe: `alertmanager/alertmanager.yaml`, `prometheus/prometheus.yaml`,
`compose.yaml` und `ls secrets/`. Was ich stattdessen hatte, war wohl die
Vorgabe aus dem Abbild statt der eingehängten Datei. **„Gemessen" heisst, die
Stelle gelesen zu haben, an der es steht** — nicht, einen Befehl laufen
gelassen zu haben, der plausibel aussieht.

Nebenbefund, der Christian unabhängig von diesem Projekt angeht: Es lagen
beim Nachsehen **zwei Alarme aktiv** an, `BackupMissingOrStale` („no
successful backup in the last 48 hours") und `BackupLastRunFailed`, beide
seit dem 18.10. morgens. Ob sie auf Telegram angekommen sind, weiss nur er —
und genau das ist auch die Gegenprobe für unseren Weg.

**Zahlen.** 2'240 → **2'250 Tests**, Standardlauf 2'129 → **2'139**,
Referenzwächter unverändert **111**. Frischklon gemessen: **2'063 von
2'139**, 76 übersprungen, grün.

---

## 18.10.2026 · Windows läuft mit (Branch `windows-laeuft-mit`)

Mit dem grünen CI wurden vier Fehlschläge sichtbar, die drei Wochen im
Rauschen eines dauerhaft roten Laufs lagen. Alle vier haben **eine** Ursache,
und es ist keine, die Linux zeigen kann: Ein Pfad, der **woanders** gilt,
wurde wie einer von hier behandelt.

`Path` ist auf Windows `WindowsPath`. Dort ist `/app/data/duckdb-tmp` ohne
Laufwerksbuchstaben **nicht absolut**, und `/app/arbeit` hat die Eltern
`\app`. Beide Werte sind richtig — sie gelten in einem Linux-Container, und
beide stehen in Dateien, die wir selbst schreiben:
`docker-compose.srv01.yml` und `Dockerfile.jupyter`.

**Zwei verschiedene Korrekturen, weil es zwei verschiedene Fehler sind.**

In `storage/duckdb.py` lag er im **Code**: Die Pflichtprüfung auf einen
absoluten Pfad fragte die Konvention *dieser* Maschine. Ein Wert, der für
einen Container bestimmt ist, wurde damit auf einem Windows-Rechner
abgelehnt — ein falsches Nein, und es traf auch die zwei Tests, die die
echte Compose-Datei lesen. Geprüft wird jetzt gegen **beide** Konventionen.
Gegen den Fehler, den die Prüfung abwehren soll, schützt das gleich gut: Ein
führender Schrägstrich hängt auf Windows am Laufwerk, nie am Verzeichnis,
und `duckdb-tmp` ist unter beiden relativ.

In `test_jupyter_abbild.py` und `test_abbild.py` lag er im **Test**: Dort
gehört `PurePosixPath` hin, weil der Gegenstand ein Containerpfad ist. Fünf
Stellen nachgezogen.

**Der Wächter ist der eigentliche Gewinn.** Der Windows-Job läuft nur auf
`main`, also nach dem Merge — ein Fehler dieser Art wird dort gefunden, wo
er teuer ist. `tests/test_containerpfade.py` findet ihn jetzt auf jeder
Plattform: Wer einen Pfad **zu** einem Dockerfile oder einer Compose-Datei
baut, darf die Pfade **daraus** nicht in `Path()` wickeln. Dazu in
`tests/storage/test_duckdb.py` vier Fälle, die beide Konventionen durchgehen
— die zwei Tests davor nahmen je einen POSIX-Pfad und wären auf Linux grün
geblieben, egal wie die Prüfung aussieht.

**Die erste Fassung des Wächters meldete Richtiges**, und das ist die Sorte,
die abgeschaltet wird: Sie nahm jede Datei, in der das Wort „Dockerfile"
irgendwo stand, und traf damit `test_architektur_dokument.py`, wo es im
Kommentar steht und die beiden `Path`-Griffe echte Pfade dieser Maschine
sind. Erkannt wird jetzt am **Pfadbau**, nicht am Vorkommen. Sieben
Mutationsproben in einer Kopie, vier rot — darunter eine, die die Erkennung
selbst stilllegt: Dann meldet die Mindestzahl, dass der Wächter nichts mehr
prüft, statt leer grün zu werden.

**Der Beweis liegt vor, und zwar vor dem Merge.** Der Windows-Job läuft
sonst nur auf `main` — der Workflow kennt aber `workflow_dispatch`, also von
Hand auf dem Branch angestossen: **alle drei Jobs grün**, Windows und der
Kanarienvogel (Python 3.x) eingeschlossen. Der erste vollständig grüne Lauf
der ganzen Matrix seit dem 29.9.2026.

**Und dabei fiel auf, dass der Lauf seine eigene Zahl verschwieg.** Die
Workflows riefen `python -m pytest -q -rs` — `addopts` in `pyproject.toml`
setzt aber schon ein `-q`, und zwei zusammen machen pytest **doppelt** still:
Die Schlusszeile „N passed, M skipped, K deselected" fällt weg. Drei Wochen
lang meldeten vier Wächter eine Abweichung von der Testzahl, und im
Protokoll stand sie nicht. Dasselbe hat mich heute im Arbeitsbaum eine
Viertelstunde gekostet, bis ich das zweite `-q` als Ursache erkannte und
nicht einen kaputten Reporter. Das zweite ist aus allen vier Aufrufen
entfernt, und ein Wächter hält es: `-q`, `-qq` und `--quiet` — die zweite und
dritte Form kamen erst durch eine Mutationsprobe dazu, die erste Fassung
suchte nur `-q` und liess beide durch.

**Was das Protokoll jetzt hergibt, ist der Beleg für die Zusage von vorhin:**

| Job | bestanden | übersprungen | abgewählt | gesammelt |
| --- | ---: | ---: | ---: | ---: |
| `pruefung` (Linux, 3.11) | 2'050 | 79 | 111 | **2'240** |
| `kanarienvogel` (Linux, 3.x) | 2'050 | 79 | 111 | **2'240** |
| `windows` (Windows, 3.13) | 2'005 | 124 | 111 | **2'240** |

Dreimal dieselbe Summe. Genau das sagt
`tests/test_sammelzeit_abhaengigkeiten.py` zu — dass die gesammelte Zahl
nicht an der Umgebung hängt —, und bis heute war sie auf Linux 23 höher als
in CI. Windows überspringt 45 mehr: 8 für `bash`, der Rest sind
Reproduktionen, die gegen `poppler-utils` unter Linux definiert sind.

**Zahlen.** 2'233 → **2'240 Tests**, Standardlauf 2'122 → **2'129**,
Referenzwächter unverändert **111**. Frischklon gemessen: **2'053 von
2'129**, 76 übersprungen, grün. Ob Windows damit ganz grün ist, sagt der
nächste `main`-Lauf — die vier Fehlschläge sind erklärt und behoben, weitere
hat dieser Lauf nicht gezeigt.

---

## 18.10.2026 · Die Seite sagt, was ihre Zahlen nicht sagen (Branch `grenzen-auf-der-seite`)

Die Startseite zeigt eine Rate je 1'000 Einwohner und stellt zwei Städte
nebeneinander — die einladendste Zahl des Projekts, falsch gelesen zu werden.
Was sie **nicht** hergibt, stand bis heute nirgends darauf. FR-33 verlangt
genau das, und zwar auf der Seite und nicht in einem Dokument daneben.

Der Abschnitt „Was diese Zahlen nicht sagen" steht jetzt **unmittelbar hinter
dem Städtevergleich** und nennt drei Grenzen:

- **Erfassung ist nicht Kriminalität.** Beide Quellen sind Verwaltungsdaten
  einer Polizeibehörde. Unterschiedliches Anzeigeverhalten, unterschiedliche
  Polizeipräsenz und unterschiedliche Erfassungsregeln sehen in derselben
  Tabelle aus wie unterschiedliche Kriminalität — bei zwei Städten mit zwei
  Behörden und zwei Codesystemen ist das der Normalfall, nicht die Ausnahme.
- **Tatort ist nicht Wohnort.** Der Nenner der Rate sind Einwohner, der
  Zähler alle Anwesenden. Ein Geschäftsviertel bekommt deshalb eine hohe
  Rate, ohne dass dort mehr passiert als zu erwarten wäre.
- **Ökologischer Fehlschluss.** Die Zahlen gelten für Flächen, nicht für
  Menschen.

**Die Zahlen waren bewacht, ihre Lesart nicht** — und eine bewachte Zahl,
die falsch gelesen wird, ist nicht besser als eine falsche. Vier Wächter
halten das jetzt: dass alle drei Grenzen dastehen, dass sie **zusammen** in
einem Abschnitt stehen (drei Sätze an drei Stellen erfüllen den Buchstaben
und nicht den Zweck), dass sie dem Städtevergleich *unmittelbar* folgen und
nicht im Fuss landen, und dass ihre Titel **dieselben** sind wie in
`ln2_konzept.md` 11. Der letzte ist der wichtigste: Dieselbe Aussage an zwei
Stellen veraltet sonst an der unbewachten — am 11.10.2026 auf einmal
achtfach. Geprüft wird nur eine Richtung; eine Limitation entsteht im
Konzept, nicht auf der Seite. Fünf Mutationsproben in einer Kopie, vier rot,
die Gegenprobe (Überschrift umbenannt) grün: Wie der Abschnitt heisst, bleibt
frei.

**Stand der Anforderungen:** 36 erfüllt, 16 teilweise, 11 offen, 2
zurückgestellt. Von den elf trägt Artan vier, Welle 8 vier, Christian **eine**
— FR-17, und die wartet auf die Entscheidung über den Benachrichtigungskanal.
(Am 18.10.2026 erledigt: Der Kanal stand schon, siehe oben.)

**Nachtrag am selben Tag: dieselbe Lücke, ein Register weiter.** Der
Pull-Request-Lauf wurde mit PyYAML in `pyproject.toml` grün — und der
Windows-Lauf auf `main` meldete eine Stunde später **dieselben 23 fehlenden
Tests**. Grund: Die beiden CI-Jobs installieren aus **verschiedenen**
Registern. Der Pull-Request-Lauf nimmt die Bereiche aus `pyproject.toml`
unter Python 3.11, der Windows-Lauf das `requirements.lock` unter 3.13. Wer
nur das erste pflegt, repariert genau einen der beiden. PyYAML steht jetzt in
beiden, und `tests/test_sammelzeit_abhaengigkeiten.py` hält sie gegeneinander
— drei Mutationsproben, zwei rot.

Dass es überhaupt sichtbar wurde, lag an dem Wächter von eben: Er sagte auf
dem Windows-Läufer „nicht installiert, also sammelt dieser Lauf weniger Tests
als dokumentiert: yaml". Vorher hätte dort nur wieder die Testzahl nicht
gestimmt — dieselbe Meldung wie drei Wochen lang, und niemand hätte den
Unterschied gesehen.

**Die `bash`-Prüfung hat sich auf dem echten Läufer bestätigt:** 8
übersprungen, Begründung mit der UTF-16-Meldung im Klartext, keiner rot.
Offen bleiben auf Windows **vier ältere Fehlschläge**, die nichts mit diesem
Branch zu tun haben und je einen eigenen Befund brauchen: `storage/duckdb.py`
in `grenzen_setzen` (viermal), `test_srv01_compose.py` an zwei Stellen und
`test_jupyter_abbild.py`. Sie sind damit erstmals **benannt** statt im Rauschen
eines dauerhaft roten Laufs.

**Zahlen.** 2'228 → **2'233 Tests**, Standardlauf 2'117 → **2'122**,
Referenzwächter unverändert **111**. Frischklon gemessen: **2'046 von
2'122**, 76 übersprungen, grün.

---

## 17.10.2026 · Der Betrieb meldet sich selbst (Branch `betrieb-meldet-sich`)

FR-30 verlangt, dass der Zustand der Strecke von aussen ablesbar ist.
`serving.betriebsstand` schreibt dafür `pipeline_run.json` als
Prometheus-Text neben die Startseite; `srv01-datenlauf.sh` ruft ihn über
`trap … EXIT`, also **auch nach einem Abbruch** — der Fall, für den die
Zahlen gedacht sind.

**Die Unterscheidung, um die es geht.** Ein fehlendes Protokoll ergibt
`urbancrime_lauf_bekannt 0` und **keine** Zeile `lauf_erfolgreich`. Eine 0
dort hiesse „der Lauf ist gescheitert"; es gibt aber keinen. Wer eine
fehlende Reihe als Fehlschlag liest, alarmiert bei jeder frisch
aufgesetzten Maschine, und wer sie als Erfolg liest, merkt nie, dass seit
Wochen nichts läuft. Der Wächter hält beide Fälle auseinander.

**FR-17 ist damit nicht erledigt, und zwar gemessen.** Die Anforderung
verlangt eine Benachrichtigung bei Fehlschlag. Auf `srv01` existiert
**kein** Kanal dafür — kein Alertmanager-Empfänger, kein Mailversand, kein
Webhook. Es fehlt also nicht die Regel, sondern das, worüber sie meldete;
diese Entscheidung gehört Christian, weil es seine Infrastruktur ist. Die
beiden Zeilen, die es dort braucht — ein Prometheus-Ziel auf
`http://start/metrics` und die Netzzuordnung — stehen in
`docs/storage-architektur.md` und bewusst nicht in diesem Repository.

> **Richtiggestellt am 18.10.2026.** Der Absatz darüber ist falsch, und er
> stand hier als *gemessen*. Auf `srv01` liegt ein fertiger
> **Telegram**-Empfänger im Alertmanager, er ist in Prometheus eingetragen,
> und Prometheus scrapet zehn Ziele mit sieben aktiven Regeln. Richtig war
> allein, dass es keinen MTA gibt — und einen braucht es nicht. Der Eintrag
> bleibt stehen, weil er die Entscheidung erklärt, die auf ihm beruhte;
> was wirklich dort liegt, steht im Eintrag vom 18.10. zum Branch
> `der-fehlschlag-meldet-sich`.

**Der Wächter über das Muster hat sich selbst blind gemacht.** `local_path`
stand nicht in seiner Liste der Schichtadressen, also erkannte er
`datei = ablage.local_path(PROTOKOLL)` nicht als eine — und übersah damit
auch meine eigene Begründung darüber, die dadurch über nichts mehr stand.
Mit `local_path` in der Liste kamen zwei weitere Fundstellen zum Vorschein,
`orchestration.aufraeumen` und `serving.build_comparison`. Beide sind
**richtig**: Sie fragen zuerst die Ablage und greifen lokal nur dazu — das
eine, weil ein Raw-Verzeichnis ohne Manifest trotzdem Platz belegt, das
andere als Abkürzung auf ein Manifest, dessen Wahrheit oben liegt. Sie
tragen jetzt ihre Begründung. Dass der Wächter sie erst nach einer
Erweiterung sah, heisst: Seine Liste ist der Teil, der veraltet, nicht
seine Regel.

**Die Summe war bewacht, die Aufteilung darunter nicht.** `fr-stand.md`
sagte *„Artan fünf, Welle 8 vier, drei sind Christians"* — und 5+4+3 ergibt
zwölf, genau die Zahl der offenen. Richtig war der Satz trotzdem nicht: Er
zählte FR-56 mit, das nur teilweise steht, führte FR-30 als Vorhaben, obwohl
es am selben Tag gebaut wurde, und liess FR-23 und FR-43 ganz aus. Vier
Fehler, die sich zu einer richtigen Summe addierten. Die Aufteilung steht
jetzt als Tabelle und wird gegen die Statusspalte gehalten — Vereinigung,
Dopplungen und jede Anzahl gegen die Nummern daneben; sechs Mutationsproben
in einer Kopie, alle rot. **Eine Summe, die stimmt, beweist die Zerlegung
nicht.**

Dabei fielen zwei Zeichen auf, die ihrer eigenen Legende widersprechen:
FR-23 heisst im Beleg „bewusst zurückgestellt" und trägt ○, FR-19 trägt ▣
für eine Anforderung, die es im PRD nicht gibt. Beide stehen gelassen und
benannt — welches Zeichen richtig ist, ist eine Entscheidung und keine
Schreibarbeit, und sie zieht die Summentabelle mit.

**Drei Wochen rotes CI, und der Grund war ein undeklariertes Paket.** Beim
Mergen fiel auf, dass der Pull-Request-Lauf scheitert — und zwar nicht erst
jetzt: **jeder** Lauf seit dem 29.9.2026, auch die auf `main`. Immer dieselbe
Meldung, immer dieselbe Lücke von **genau 23**: „README nennt 2'204 Tests,
gesammelt werden 2'181".

`tests/test_workflow_shell.py` ruft `pytest.importorskip("yaml")` in einer
Hilfsfunktion, und die steht in den **Argumentwerten** eines `parametrize`.
Sie läuft damit nicht im Test, sondern beim *Sammeln* — und ein `Skipped`
dort nimmt nicht einen Test heraus, sondern die ganze Datei: 23 Stück.
PyYAML stand in keiner Abhängigkeitsliste; auf jedem Entwicklungsrechner war
es über irgendetwas anderes da, in GitHub Actions nie. Jetzt steht es in
`pyproject.toml`.

**Der Schaden war nicht die rote Farbe.** Die 23 schicken jeden
`run:`-Block der Workflows durch `bash -n`. Sie liefen überall — nur nicht
dort, wo diese Workflows ausgeführt werden. Dazu drei Wochen, in denen ein
rotes CI nichts mehr bedeutete: Vier Dokumentwächter meldeten eine Zahl, die
in dieser Umgebung nie stimmen konnte, und daneben wäre ein echter Fehler
nicht aufgefallen. `tests/test_sammelzeit_abhaengigkeiten.py` hält jetzt
beides: dass jedes `importorskip`, das beim Sammeln greifen kann, auf eine
**deklarierte** Abhängigkeit zeigt, und dass sie im laufenden Interpreter
auch wirklich liegt. Ein `importorskip` im Testkörper bleibt unberührt —
dort ist es richtig.

**Und ein zweiter, den das erst sichtbar macht.** Mit deklariertem PyYAML
laufen die 23 künftig auch auf dem Windows-Job — und wären dort rot. Auf den
Windows-Läufern liegt ein `bash.exe` im Pfad, der Starter von WSL; ohne
Distribution gibt er Rückgabewert 1 und seine Meldung auf **stdout** aus,
weshalb fünf Tests am 17.10. mit einer *leeren* Fehlermeldung umfielen. Die
Fixture `benutzbares_bash` fragt deshalb nicht, ob es bash *gibt*, sondern
ob er **antwortet**, und überspringt sonst — mit WSL-Platzhalter
nachgestellt: 35 übersprungen, keiner rot, und die Sammlung unverändert. Ein
Modulskip hätte die Testzahl plattformabhängig gemacht, also genau den
Fehler von oben wiederholt.

**Zahlen.** 2'208 → **2'228 Tests**, Standardlauf 2'097 → **2'117**,
Referenzwächter unverändert **111**. Frischklon gemessen: **2'041 von
2'117**, 76 übersprungen, grün. Im Arbeitsbaum überspringen sich 53 statt
18 — 45 davon sind die Serving-Tests, die ein lokales Elasticsearch,
Kibana oder ClickHouse brauchen; die frühere 18 galt mit laufendem Stapel.
`AGENTS.md` nennt jetzt beide Stände samt Grund, damit die Zahl nicht beim
nächsten Lauf wieder falsch aussieht.

---

## 17.10.2026 · Was offen ist, stand nirgends (Branch `fr-stand-gefuehrt`)

Nachgetragen: Der Pull Request ist gemergt, der Eintrag fehlte.

Christian wollte mit den offenen Stories weitermachen, und dafür musste
erst feststehen, was offen ist. Das PRD sagt, **was** zu bauen ist; was
davon steht, war über dieses Dokument und die Planungsdateien verstreut
und für 64 Anforderungen einzeln zu rekonstruieren.
`docs/intern/fr-stand.md` führt den Stand jetzt, und
`tests/test_fr_stand.py` hält ihn gegen das PRD und zählt die Summen nach —
meine erste Fassung hatte sie geraten, 29 statt 35.

**Jede Zeile nennt ihren Beleg, und „nicht geprüft" ist einer.** Eine
Statusspalte ohne Beleg ist eine Meinung. Der Unterschied kostet nichts,
solange niemand danach handelt, und alles, sobald jemand es tut: FR-16
hatte ich als offen geführt, weil ein Planungsprotokoll das sagte — der
Code kann es seit Längerem (`mode_for_day` lässt Vollläufe nur am zweiten
Montag). FR-33 umgekehrt: Die Startseite nennt die Grenzen der Aussage
**nicht**, die Wörter „Erfassung", „Grenze" und „Anzeige" kommen in ihrem
Text nicht vor.

Stand bei Anlage: **35 erfüllt, 14 teilweise, 14 offen, 2
zurückgestellt**.

---

## 17.10.2026 · Ein Wächter über das Muster, nicht über den Fall (Branch `herkunft-auch-oben`)

Neun Fälle desselben Musters an zwei Tagen — ein Modul liest eine Schicht über
einen offenen Pfad, im `local`-Modus still korrekt, und die Suite läuft im
`local`-Modus. Jeden einzeln behoben, und der nächste war schon da. Das ist
der falsche Umgang damit.

### Der neunte, beim Bauen des Wächters gefunden

```python
tract_verzeichnis = Path(tract.pfad).parent
if (tract_verzeichnis / "manifest.json").exists():
```

`tract.pfad` ist im `s3`-Modus `s3://urban-crime/…`. **`Path` macht aus dem
Doppel-Slash ein einfaches**, also war `.exists()` immer falsch: Das Manifest
blieb leer, und mit ihm fehlten Bauzeitpunkt, Eingabe-Abdruck und die eigene
Herkunft von `silver/tract`. Die Herkunftskette von `crime_offense` nach
Bronze war auf `srv01` **nicht nachvollziehbar** — und das trifft genau die
Kernthese der Arbeit.

Derselbe Griff verstümmelte dazu den Pfad, der stattdessen im Manifest stand:
`s3:/urban-crime/…` mit einem Slash. Er sieht aus wie eine Adresse und ist
keine. Gemessen auf `srv01`: oben `{"path": "s3:/…"}` und sonst nichts, lokal
vier Schlüssel mit vier Bronze-Läufen darin.

Dass es auffiel, war Glück: Ich hatte denselben Griff am selben Morgen in
einem Messskript, dort behoben und **nicht gefragt, ob er im Produktivcode
auch steht.**

### Der Wächter

`tests/test_ablagezugriff.py`, zwei Regeln und 76 Tests:

* **Kein Dateisystemgriff auf eine Schicht ohne Begründung.** Gesucht werden
  `is_file`, `is_dir`, `exists`, `glob`, `rglob`, `iterdir` auf einem
  Ausdruck, der nach einer Schicht aussieht.
* **Keine Ablageadresse in `Path()`.** Das ist der neunte Fall, und die erste
  Regel fängt ihn nicht — der Ausdruck nennt keine Schicht.

**Die Begründung steht an der Stelle, nicht in einer Liste.** Wer den Griff
braucht, schreibt „lokal mit Absicht" und den Grund darüber — dieselbe Regel,
die `AGENTS.md` für Quellenangaben setzt. Eine zentrale Liste veraltet, sobald
jemand Code verschiebt; ein Kommentar wandert mit. 22 Begründungen in elf
Dateien sind dabei entstanden, jede einzeln beurteilt.

Ausgenommen sind `storage` und `manifeste`, und zwar mit Grund: Das erste
**ist** die Ablage, das zweite liest die lokale Hälfte, die `Storage.laeufe`
ihm gibt. Die Fälle lagen nie dort, sondern bei den Aufrufern.

### Drei Mal hat der Wächter beim Bauen versagt

Jedes Mal fand es eine Mutationsprobe, und jedes Mal war es lehrreicher als
der Fall selbst:

1. **Gross-/Kleinschreibung.** Die Marke war klein geschrieben, die
   Begründungen beginnen einen Satz. Sechzehn richtige Stellen blieben rot —
   der Wächter prüfte Rechtschreibung statt Sache.
2. **Nur der unmittelbare Ausdruck.** Fall 5 war `alt = verzeichnis / …`
   und dann `alt.is_file()`. Der Empfänger trägt keine Schichtmarke; der
   teuerste Fall des Tages lief durch. Jetzt wird **eine Ebene**
   Zuweisung verfolgt.
3. **Dann 28 Fehlalarme.** Mit der Zuweisungsverfolgung galt `ablage =
   for_root(data_root)` als Pfad — und `ablage.exists(...)` ist genau der
   Aufruf, den der Wächter *verlangt*. Ein Pfad erkennt man daran, dass er
   **gebaut** wird: mit `/`, `Path(`, `local_path(` oder `.parent`.

**Die Grenze ist genannt**, damit niemand den Wächter für mehr hält: Er sieht
nicht, ob eine Zeichenkette später an DuckDB geht. Hätte bei Fall 8 nur
`read_parquet(f"{pfad}")` gestanden, wäre er blind.

### Und ein Fehler von mir, den der Frischklon fand

Beim Beheben des neunten Falls habe ich `for_root(None)` geschrieben statt die
Wurzel durchzureichen. Das nimmt die Vorgabe `data/` — lokal vorhanden, im
Frischklon nicht. **57 Tests rot**, mit einem `FileNotFoundError` auf einem
Pfad, den kein Test gesetzt hat. Ohne die Frischklon-Messung wäre es in den
Pull Request gegangen.

**Zahlen.** 2'128 → **2'204 Tests**, Standardlauf 2'017 → **2'093**,
Referenzwächter unverändert **111**. Frischklon gemessen: **2'017 von
2'093**, 76 übersprungen, grün. `AGENTS.md` trägt die Regel.

---

## 17.10.2026 · `rate_tract` liegt in Serving, nicht in Gold (Branch `rate-tract-liegt-in-serving`)

Christian meldete, die neuen Dashboards fehlten auf `srv01`. Sie fehlten
nicht, sie waren nie gebaut: `serving.build_kibana`,
`serving.load_elasticsearch` und `release holen --einsetzen` stehen im
Datenlauf-Skript **nach** `run_all`, und alle Läufe des Tages waren
`run_all --ohne-ingestion`. Elasticsearch trug deshalb noch die Daten vom
4.10. (`fact_offense` 1'851'950), und Kibana vier Dashboards statt sieben —
es fehlten genau die drei, die am 15.10. für Artans Vorlagen dazukamen.
Nachgeholt: 8 Aliase, **7 Dashboards**, Einstiegsseite neu.

### Und ein Befund, den dabei erst jemand gelesen hat

`serving.pruefe_stand` meldete:

    ! Gold (Arbeitsschicht)  nicht erreichbar  rate_tract fehlt
                             -> python -m orchestration.run_all

Die Tabelle war vollständig da. `pruefe_gold` baute den Pfad der
Arbeitsschicht selbst zusammen:

```python
arbeit = datenwurzel / "gold" / f"dataset={ziel.name}" / "part-0001.parquet"
```

Das stimmt für sieben der acht Indizes. **`rate_tract` ist keine
Gold-Tabelle** — die Rate je Tract ist eine Aggregation, und Gold aggregiert
nicht (`AGENTS.md`); sie entsteht in `serving.build_comparison` und liegt
unter `serving/`. Die Release-Seite wusste das über
`Index.quelle_im_release`, die Arbeitsschicht-Seite nicht. Ein Pfad, an zwei
Stellen gebaut, und nur eine kannte die Ausnahme.

Die Folge war ein Befund, der eine vorhandene Tabelle als fehlend meldet und
zu einem Neubau rät, der nichts ändern würde. Wie lange er das schon tat,
weiss ich nicht — gelesen hat ihn heute zum ersten Mal jemand.

### Die Testvorrichtung trug denselben Denkfehler

`lege_gold_an` legte die Arbeitskopie für **jeden** Index unter `gold/`, also
auch für `rate_tract`. Sie war gegen den Code gebaut und darum blind für ihn.
Beide nehmen jetzt `ziel.quelle_im_release` — eine Definition, zwei Seiten.

Dazu ein Test, der **von Hand** richtig legt und die Sache ausspricht:
`rate_tract` unter `serving/`, der Rest unter `gold/`, und
`gold/dataset=rate_tract` existiert ausdrücklich nicht. Zwei
Mutationsproben, beide rot.

**Zahlen.** 2'127 → **2'128 Tests**, Standardlauf 2'016 → **2'017**,
Referenzwächter unverändert **111**. Frischklon gemessen: **1'941 von
2'017**, 76 übersprungen, grün.

---

## 17.10.2026 · Das Bestehende kommt über die Ablage dazu — und 22 Paare sind verloren (Branch `bestand-ueber-die-ablage`)

Nach dem geglückten Korrekturlauf stand in `source_change` **23'078 Zeilen**,
vorher waren es 39'650. Die Tabelle **wächst** aber nur — sie soll die
Geschichte bewahren, damit die Läufe gehen können. Wenn Läufe löschen Zeilen
daraus entfernt, ist die Begründung des ganzen Aufräumens falsch.

### Der sechste Fall, an der empfindlichsten Stelle

```python
alt = verzeichnis / PARQUET_FILE
bestand = (f"SELECT … FROM read_parquet('{alt}') UNION ALL "
           if alt.is_file() else "")
```

`alt.is_file()` fragt das **Dateisystem**. Im `s3`-Modus ist die lokale
Arbeitskopie nach dem Publizieren entfernt, die Antwort war also immer „es
gibt nichts" — und das Bestehende kam **nicht** dazu. Jeder Lauf schrieb nur,
was er selbst gezogen hatte, und schob alles Ältere weg.

Der Kommentar direkt darüber sagt die Absicht: *„Das Bestehende kommt dazu,
nicht weg: Sein Rohstoff ist möglicherweise schon aufgeräumt."* Die Absicht
war richtig. `bereits_gezogen` liest seit dem 16.10. über die Ablage; diese
Stelle liegt zwanzig Zeilen daneben und wurde übersehen.

Es war nicht eine Zeile, sondern ein Block: `abgelegtes_schema`,
`abgelegter_vertrag` und `gelesene_datierung` lasen alle lokal, und die
letztere öffnete ihre DuckDB-Verbindung ohne S3. Alle vier gehen jetzt über
die Ablage.

### Was verloren ist, und das ist nicht wiederherstellbar

| | Paare | Zeilen |
|---|---:|---:|
| nach dem Lauf von 09:23 | 29 | 39'650 |
| nach dem Lauf von 09:57 | **7** | **23'078** |

Dazwischen lag mein Aufräumlauf, der 24 Bronze-Läufe entfernte — nach den
Regeln zulässig, weil Regel 4 „Unterschied gezogen" sah. Gezogen war er
auch; nur hat der nächste Lauf ihn wieder aus der Tabelle geworfen.

Die Vergleiche, deren beide Schnappschüsse noch liegen, holt der nächste Lauf
zurück: `bereits_gezogen` liest die publizierte Tabelle, findet sie nicht mehr
und zieht sie neu. **Endgültig weg sind die, deren Schnappschüsse ich
gelöscht habe.** Was das genau ist, messe ich nach dem nächsten Lauf; schätzen
hilft hier nicht.

### Ein Doppel, das anders scheiterte als das Echte

`FakeS3Client.get` warf bei einem fehlenden Schlüssel einen nackten
`KeyError`, der echte Client einen `StorageError`. Wer darauf ein `except
StorageError` schreibt, bekommt im Test einen Durchschlag und in der
Produktion nicht — genau beim Umstellen passiert. Das Doppel scheitert jetzt
wie das Echte, mit eigenem Wächter.

### Prüfung

Fünf Mutationsproben, **zwei blieben zuerst grün**. Mein erster Wächter sah
nur zu, *ob* `Storage.exists` gerufen wird — das tut `bereits_gezogen` auch,
also blieb die Probe grün, die das Lesen wieder lokal macht. Der Test legt die
abgelegte Datei jetzt **woanders** hin: Wer das Dateisystem fragt, findet
nichts; wer die Ablage fragt, findet sie. Ein echter Ferntest ginge nicht —
DuckDB liest die Parquet-Datei selbst, und `FakeS3Client` ist ein dict.

**Zahlen.** 2'124 → **2'127 Tests**, Standardlauf 2'013 → **2'016**,
Referenzwächter unverändert **111**. Frischklon gemessen: **1'940 von
2'016**, 76 übersprungen, grün.

---

## 17.10.2026 · Halbe Releases sind sichtbar, und ein Fehlschlag kostet keinen Neubau (Branch `halbe-releases-sichtbar`)

Der Korrekturlauf war **grün** — `crime_offense` 1'886'336 → **1'886'251**,
`source_change` erstmals publiziert, 84 `verschwunden` darin, genau die
gemessene Zahl. Gescheitert ist nur das Release, und zwar an SeaweedFS:

    InternalError bei PUT releases/.../serving/dataset=rate_tract/manifest.json

### Zwei Lücken, die der Fehlschlag gezeigt hat

**182,3 MB lagen unsichtbar oben.** `publiziere` schickt `release.json`
zuletzt hinauf — richtig, denn ohne es kann ein halb hochgebrachtes Release
nie für ein Release gehalten werden. Nur findet `storage.release.liste`
Releases genau an diesem Manifest, und damit fand **niemand die Reste**: 26
von 28 Objekten unter `releases/release=2026-10-17T09-28-52Z/`, für jedes
Werkzeug unsichtbar. `aufraeumen` zeigt sie jetzt als eigenen Block und räumt
sie mit `--loeschen` weg. Geschützt werden muss dabei nichts: Ein halbes
Release ist nie gepinnt und nie der Zeiger — beides hängt an einer Kennung,
die `release.json` trägt.

**Der zweite Versuch brauchte einen ganzen neuen Bau.** Gestern habe ich
geschrieben, die lokalen Kopien gingen *auch* nach einem gescheiterten Release
weg, denn „oben liegt er vollständig". Die Begründung stimmt nicht: Ist der
Upload gescheitert, liegt oben eben **nicht** alles. Zwölf Minuten Lauf, nur
um wiederherzustellen, was dalag. Jetzt bleiben sie liegen, und der Lauf sagt
warum.

### Der eigentliche Grund stand im Log des Speichers

Der zweite Lauf scheiterte schon bei Stufe 1, mit demselben
`InternalError` — viermal mit Pause wiederholt, dann sauber abgebrochen
(*„Tabelle nicht entwertet, nichts angefasst"*). SeaweedFS sagt, warum:

    read only: /buckets/urban-crime/ (e.g. bucket over quota)

    urban-crime   size: 5'437'988'768   quota: 5'368'709'120   usage: 101.29%

**Der Bucket ist 5 GiB gross und zu 101,29 % voll**, deshalb steht er auf
nur-lesen. Kein Codefehler, und `tools/build_platzbedarf.py` hat es
vorhergesagt: Die Hochrechnung dort nennt **8'698,3 MB (8,70 GB)** für den
vollen Studienzeitraum. Das Kontingent lag immer darunter.

Nebenbei hat der Manifestvergleich von heute früh sein erstes Mal bestanden:
*„Oben liegt ein anderer Stand, lokale Kopie bleibt: silver/dataset=tract/
vintage=2021 — sie ist nie hinaufgekommen."* Ohne ihn wäre die frisch gebaute
Tabelle weg gewesen.

### Prüfung

Drei Mutationsproben, alle rot — darunter die, die ganze Releases als halb
zählt, und die, die `--auch-fern` ignoriert und oben ohne Erlaubnis löscht.

**Zahlen.** 2'118 → **2'124 Tests**, Standardlauf 2'007 → **2'013**,
Referenzwächter unverändert **111**. Frischklon gemessen: **1'937 von
2'013**, 76 übersprungen, grün.

---

## 17.10.2026 · Was oben liegt, ist nicht irgendwas (Branch `was-oben-liegt-ist-nicht-irgendwas`)

Beim Nachsehen, ob die falschen 1,64 Mio. Zeilen auf `srv01` weg sind, lag
oben die **richtige** Tabelle — vom **3.10.2026**. Der Lauf von heute früh
hatte 21'384'112 Zeilen gebaut und sie nie hinaufgebracht:

    source_change: 21,384,112 Zeilen (34 Paare neu, 5 schon gezogen)
    ...
    Local working copy removed after release: silver/dataset=source_change

Zwei Fehler, und der zweite ist meiner.

### `build_source_change` publizierte nie

Jeder andere Silver-Bau ruft `publish_table`; dieser schrieb nur lokal. Im
`s3`-Modus erreichte die Tabelle SeaweedFS damit **nie** — oben lag der Stand
vom 3.10., eingefroren, während jeder Lauf unten eine neue Fassung baute und
wieder verlor. Das ist der fünfte Fall derselben Familie in drei Tagen
(Regeln 2 und 4 von `aufraeumen`, `storage.parquet`, das Release, und jetzt
dieser) und wieder derselbe Grund: Im `local`-Modus ist es still korrekt, und
die Suite läuft im `local`-Modus.

### Mein Aufräumen löschte, was es nicht beurteilen konnte

`arbeitskopien_entfernen` fragte, *ob* oben ein Manifest liegt — nicht, ob es
**dasselbe** ist. Also bestätigte es sich an der zwei Wochen alten Tabelle
und löschte die frische. 21,4 Mio. Zeilen, gebaut und verloren.

**Dass sie falsch waren, war Glück.** Die Sicherung, auf die ich gestern
stolz war, war nur halb: *„entfernt wird nur, was oben wirklich liegt"* hätte
heissen müssen *„was oben wirklich liegt und dasselbe ist"*. Richtige Zeilen
wären genauso weg gewesen, lautlos, nach einem grünen Lauf.

Verglichen werden jetzt beide Manifeste als Ganzes — nicht nur `row_count`,
denn zwei Bauten können dieselbe Zeilenzahl und verschiedene Zahlen darin
haben. Und eine **Unsicherheit** (unlesbares JSON, Netzfehler) gilt als
Abweichung: Dann bleibt die Kopie. Eine Unsicherheit darf nicht zum Löschen
führen.

### Prüfung

Drei Mutationsproben, alle rot — darunter die, die den Vergleich ganz
entfernt, und die, die aus der Unsicherheit ein „ja, löschen" macht.

**Zahlen.** 2'114 → **2'118 Tests**, Standardlauf 2'003 → **2'007**,
Referenzwächter unverändert **111**. Frischklon gemessen: **1'931 von
2'007**, 76 übersprungen, grün.

---

## 17.10.2026 · Ein Jahrgang ist die Einheit des Vergleichs (Branch `zurueckgezogenes-verschwindet`)

Christian fragte, ob man den Verdacht testen kann. Man kann, und es waren
**zwei** Fehler mit **einem** Denkfehler: Seit beide Städte am 4.10.2026
anfingen, **je Jahrgang** zu laden, sagt ein Vollabzug nicht mehr „das ist der
ganze Bestand", sondern „das ist der ganze Jahrgang 2024". Zwei Module haben
das nicht mitbekommen.

### Fehler 1: zurückgezogene Zeilen überlebten (89 auf `srv01`)

`build_crime_offense` las **alle** Läufe und entdoppelte je `id` nach dem
jüngsten `updated_on`. `updated_on` ist aber eine Eigenschaft der *Zeile*,
nicht des Laufs: Zieht die Quelle einen Datensatz zurück, bekommt er kein
neues `updated_on` — er hört auf aufzutauchen. Im Topf aus allen Läufen bleibt
dann genau **eine** Fassung von ihm, die alte aus dem überholten Vollabzug,
und die gewinnt ohne Konkurrenten. Die Auskunft *„diese id war in Lauf A und
ist in Lauf B nicht mehr"* existiert nur **zwischen** den Läufen, und der
`UNION` wirft sie weg, bevor eine Frage gestellt wird.

| Jahr | aus dem Jahrgang weg | umdatiert | wirklich weg |
|---|---:|---:|---:|
| 2021–2022 | 0 | 0 | 0 |
| 2023 | 1 | 0 | 1 |
| 2024 | 6 | 1 | 5 |
| 2025 | 2 | 0 | 2 |
| 2026 | **80** | 4 | **76** |
| | **89** | **5** | **84** |

**Alle 89 standen in `crime_offense`** — und über `fact_offense` in Gold, in
Elasticsearch, in jedem Release. Dass 2026 allein 80 trägt, ist kein Zufall:
Am laufenden Jahr korrigiert die Quelle am meisten. Und es konnte nur
wachsen — die Tabelle gewinnt Zeilen, verliert aber nie welche.

### Fehler 2: die Änderungstabelle verglich Jahrgänge gegeneinander (1,64 Mio.)

Beim Nachbauen fiel der grössere auf. `paare` bildete **eine** Kette je Stadt,
nach Zeit geordnet — und aufeinanderfolgende Abzüge sind seit dem 4.10.
verschiedene Jahrgänge:

    chicago  2024er Abzug -> 2021er Abzug   weg=259'638  neu=210'005

**1'639'919 erfundene `verschwunden` und 1'527'412 erfundene `neu`** standen so
in `silver/source_change` — in jener Tabelle, die der Gegenstand der Arbeit
ist. Der Lauf auf `srv01` hat diese 18 Paare gezogen und publiziert. Nach der
Korrektur: 4'718 Zeilen, 5 `verschwunden`, 372 `neu`.

Dass es nicht früher auffiel, hat einen Grund: Vor dem 4.10. lud Chicago nur
den Jahrgang 2024, und da war jede Kette automatisch eine Jahrgangskette.

### Die Regel

Je Stadt und Jahrgang gilt der **jüngste Vollabzug als Boden**; was darunter
liegt, ist überholt. Die Läufe danach kommen dazu, denn sie ergänzen und
aktualisieren. Verglichen wird nur innerhalb eines Jahrgangs.

**Umdatierung ist keine Löschung, und das löst sich von selbst.** Korrigiert
die Quelle ein Datum ins Nachbarjahr, verlässt die Zeile das Fenster ihres
alten Jahrgangs und erscheint im neuen — und weil die Regel je Jahrgang
greift, kommt sie über den Vollabzug ihres neuen Jahrgangs herein. Genau
deshalb steht in Detroits Manifest zu Recht `captures_source_deletions:
False`: *ein* Jahrgang allein kann die beiden Fälle nicht unterscheiden, der
Blick über alle Jahrgänge kann es. Von den 89 waren 5 solche; lokal blieb
`14286399` (Tatdatum 2023-08-08, im 2024er Abzug geladen) erhalten, die
anderen vier gingen.

`Lauf.jahrgang` liegt im **gemeinsamen** Manifestleser, nicht zweimal in zwei
Modulen — Chicago nennt ihn `event_year`, Detroit `year`, dieselbe Asymmetrie
wie bei `mode`/`extraction_mode`.

### Die Zusage, die jetzt gehalten wird

Vorher sagten zwei Tabellen derselben Schicht, aus demselben Lauf,
Verschiedenes: `source_change` führte Zeilen als `verschwunden`,
`crime_offense` hatte sie. Eine Auswertung, die beide verbindet — *„zeige mir
die verschwundenen Fälle"* — fand Zeilen, die gleichzeitig weg und da waren.

Der neue Referenzwächter hält genau das, und er ist **in zwei Stufen
entstanden**: Zuerst verlangte er, dass keine als `verschwunden` geführte
Zeile in `crime_offense` steht. Das war zu scharf — `verschwunden` heisst
„weg aus diesem Jahrgang". Jetzt verlangt er, dass eine solche Zeile, wenn
sie noch da ist, ein **anderes** Jahr trägt als das, aus dem sie verschwand.

### Prüfung

Sieben Mutationsproben, alle rot. Eine blieb zuerst grün: Kein Test fing die
Paarbildung über Jahrgänge hinweg — der **grössere** der beiden Fehler war
ungewacht. Jetzt prüft `test_zwei_jahrgaenge_werden_nicht_gegeneinander_verglichen`
nicht, *dass* Paare entstehen, sondern **welche**.

Die Fixture `schreibe_chicago` nimmt `mode`, `event_year` und
`started_at_utc` jetzt an, aber **ohne Vorgabe**: So bedeuten die siebzig
Tests, die es vorher gab, weiterhin dasselbe.

### Zahlen

`silver/crime_offense` 1'875'378 → **1'875'374**, `gold/fact_offense`
1'851'950 → **1'851'946**, Chicago 2024 251'517 → **251'513** Delikte. Rate
unverändert **94,5** je 1'000. Die Kaskade ist durchgängig −4, lokal; auf
`srv01` sind es 84 Zeilen.

2'103 → **2'114 Tests**, Standardlauf 1'993 → **2'003**, Referenzwächter
110 → **111**. Frischklon gemessen: **1'927 von 2'003**, 76 übersprungen,
grün.

Die Grösse von `releases` (795,8 → 935,0 MB) ist **kein** Projektfakt: Sie
bewegt sich, weil für die Messung ein lokales Release gebildet wurde und die
Regel „gepinnt plus die letzten acht" dann ein kleineres verdrängt. `silver`
bleibt bei 213,6 MB — `source_change` ist nach der Korrektur wieder schmal.
## 17.10.2026 · Die Speichergrenze zurück auf die gemessene Zahl (Branch `grenze-zurueck`)

Am 16.10.2026 habe ich `DUCKDB_MEMORY_LIMIT` von 896 auf 1536 MB gehoben und
`mem_limit` von 1'280 auf 2'048 MiB, weil vier Läufe bei `silver
crime_offense` an der Grenze starben und ich sie für die Ursache hielt. **Sie
war es nicht.** Die Abfrage lief als *eine* Anweisung, in der jede
Zwischenstufe gleichzeitig gepinnt ist — daher „failed to pin block", und
daher verschob das Heben nur die Wand. Gestuft und mit der Datenbank auf einer
Datei braucht derselbe Bau **256 MB**.

Zurück auf die **gemessene** Zahl, nicht auf eine neu erfundene: 896 MB gelten
für *jede* Stufe, auch für Gold mit 1,86 Mio. Zeilen und für `comparison` —
und die sind bei 896 MB durchgelaufen, bevor ich etwas anfasste. Tiefer zu
gehen hiesse, sie einzeln nachzumessen; das wäre eine eigene Messung und keine
Nebenwirkung.

Damit stimmen Compose-Datei und FR-13-Messung vom 6.10.2026 wieder überein.
## 17.10.2026 · Serving wird nicht gefragt (Branch `serving-wird-nicht-gefragt`)

Der erste Lauf mit dem neuen Aufräumen war grün und hat das Release gebildet —
und am Ende fünfmal gewarnt:

    WARNING Nicht oben, lokale Kopie bleibt: serving/dataset=comparison_day
    WARNING Nicht oben, lokale Kopie bleibt: serving/dataset=comparison_month
    … (fünf)

Die Sicherung tat genau das Richtige: Sie löscht nichts, was oben nicht liegt.
**Nur war die Frage falsch gestellt.** Keine Serving-Tabelle wird je einzeln
publiziert — `serving.build_comparison` schreibt über
`silver_pipeline.publish` lokal und ruft nie `publish_table`. Die Tabellen
reisen allein im Release mit, und ihre lokale Kopie *ist* der Bestand;
`pruefe_stand` und die Lader lesen sie dort.

Fünf richtige, harmlose Warnungen bei **jedem** Lauf. Eine Warnung, die immer
kommt, erzieht dazu, Warnungen zu überlesen — und das ist teuer, wenn einmal
eine echte dabei ist. `Storage.PUBLIZIERTE_SCHICHTEN` nennt jetzt `silver` und
`gold`; das Argument sticht die Vorgabe weiterhin.

**Damit die Liste nicht veraltet**, hält ein Wächter dagegen, dass kein
Serving-Modul anfängt, `publish_table` zu rufen. Täte es das, wäre die Liste
zu kurz — und zwar lautlos: `arbeitskopien_entfernen` schaut die Schicht dann
gar nicht an, und die Kopien blieben liegen. Der Test sagt es, statt dass das
Volume wächst. Mutationsprobe dazu: ein `publish_table` in
`build_comparison` eingesetzt, Test rot.

**Was der Lauf sonst gezeigt hat** (`2026-10-17T07-11-51Z`, 27 Dateien,
181.8 MB, publiziert):

* `crime_offense` in **117 s**, 1'886'336 Zeilen, `memory_limit=1536MB` — die
  Stufe, an der vier Läufe gestorben sind.
* **`Already published, identical`.** Die Datei ist byteweise die, die oben
  schon lag. Die Byte-Gleichheit, lokal an 1'875'378 Zeilen geprüft, hält auf
  `srv01` an 1'886'336: Zerlegung in 18 Stufen, `ORDER BY` im `COPY` und
  `preserve_insertion_order=false` haben am Ergebnis nichts verändert.
* `source_change` hat 18 Paare gezogen — die erste echte Historisierung.
* Das Volume wuchs 232 → 623 MB und fiel auf **173 MB**, also unter den
  Anfang: `crime_offense` und `weather_day` liegen jetzt auch oben statt
  unten. 18 Arbeitskopien entfernt.

**Zahlen.** 2'100 → **2'103 Tests**, Standardlauf 1'990 → **1'993**,
Referenzwächter unverändert **110**. Frischklon gemessen: **1'917 von 1'993**,
76 übersprungen, grün.

Die Testzahl ist damit **genau** `gold/dim_date` = 2'103. Dass das keine
sieben Dokumentstellen rot macht, ist dem Eintrag darunter zu verdanken.

---

## 17.10.2026 · Das Release wird gebildet, bevor aufgeräumt wird (Branch `release-vor-dem-aufraeumen`)

**Die Strecke war grün.** Alle fünfzehn Stufen durch, `crime_offense` mit der
Stufung, `source_change` mit 18 gezogenen Paaren, Gold, Serving. Gescheitert
ist allein das Release:

    es fehlt: gold/dataset=fact_offense, gold/dataset=dim_tract, … (sieben)

Sieben Tabellen, **alle oben, keine unten.** `publish_table` entfernt im Modus
`s3` die lokale Arbeitskopie sofort, und `storage.release.sammle` liest das
Dateisystem.

### Der Widerspruch stand im Dokument

Die Modus-Tabelle sagt für `s3`: *„Release: wie `hybrid`, lokale Kopie
**danach** entfernt."* Zwei Absätze weiter: *„`s3` ist als **ohne lokalen
Bestand** definiert."* Beides zugleich geht nicht — und die Umsetzung folgte
dem zweiten Satz, während das Release den ersten brauchte.

Christian hat entschieden: **aus dem lokalen Stand bilden, danach aufräumen.**
Das ist die Release-Zeile, und es kostet keinen Netzverkehr für Daten, die oben
schon liegen. Die beiden verworfenen Wege sind genannt, nicht verschwiegen:
`sammle` über die Ablage lesen lassen hätte ~230 MB herunter und wieder hinauf
bewegt und die Regel „kein automatisches Holen für Silver und Gold" gebrochen;
`srv01` auf `hybrid` umzustellen hätte den ganzen Bestand dauerhaft lokal
gehalten.

### Umgesetzt

`STORAGE_KEEP_LOCAL` schiebt das lokale Aufräumen auf. `run_all` setzt es für
die **abgeleiteten** Stufen, wenn ein Release folgt, und räumt danach in einem
Zug (`Storage.arbeitskopien_entfernen`).

**Über die Umgebung, nicht im Prozess** — jede Stufe ist ein eigener
`subprocess`, und was am Elternprozess gesetzt wäre, sähe keine von ihnen.

Zwei Grenzen gehören dazu, und beide sind geprüft:

* **Nur Tabellen, nie Läufe.** `publish_run` fragt den Schalter nicht. Ein Lauf
  ist unveränderlich und jederzeit wieder zu holen; ihn lokal zu halten häuft
  nur an — 141 Bronze-Läufe waren gestern der Grund, warum der Silver-Bau
  erstickte. Auch ein global gesetztes `STORAGE_KEEP_LOCAL` kann Raw und
  Bronze nicht lokal halten.
* **Entfernt wird nur, was oben liegt.** `arbeitskopien_entfernen` fragt je
  Tabelle das entfernte Manifest. Fehlt es, bleibt die Kopie — sonst
  verschwände eine Tabelle, deren Upload scheiterte, und wäre nirgends mehr.
  Das ist der Unterschied zwischen Aufräumen und Datenverlust; er kostet eine
  Abfrage je Tabelle.

Geräumt wird **auch nach einem gescheiterten Release**. Der lokale Stand ist
dann kein Gewinn: Oben liegt er vollständig, und ein nächster Lauf baut ihn
neu. Ihn liegen zu lassen hiesse, dass ein Modus namens *ohne lokalen Bestand*
nach jedem Fehlschlag einen behält.

### Ein Wächter, der sich an einer Zufallszahl verschluckte

`test_keine_dokumentzahl_ist_eine_veraltete_kennzahl` beanstandete die
**Testzahl**: 2'100 liegt drei Zeilen neben `gold/dim_date` = 2'103, und die
Toleranz ist drei Promille. Sieben Dokumentstellen auf einmal, alle richtig.

`SCHUTZ` wäre die falsche Antwort — dort stehen Zahlen, die veralten *sollen*.
Eine Testzahl soll das nicht, und sie hat eigene Wächter. Der Wächter sammelt
die Testzahlen jetzt selbst und zählt sie zu den gültigen. **Gegengeprüft:**
mit einer eingeschmuggelten veralteten `fact_offense`-Zahl ist er weiter rot —
die Freigabe gilt der Testzahl, nicht der Nachlässigkeit.

### Zahlen

2'091 → **2'100 Tests**, Standardlauf 1'981 → **1'990**, Referenzwächter
unverändert **110**. Frischklon gemessen: **1'914 von 1'990**, 76
übersprungen, grün. Sechs Mutationsproben, alle rot.

---

## 16.10.2026 · `storage.parquet` liest auch auf SeaweedFS (Branch `parquet-liest-ueber-die-ablage`)

**`crime_offense` ist durch.** Die Stufung hat gehalten — der Lauf kam zum
ersten Mal über Stufe 10 hinaus. Gefallen ist dann Stufe 36, `source_change`:

    OSError: Bucket 'urban-crime' not found

`storage.parquet` nahm den Pfad, wie er kam, und gab ihn an pyarrow. Bei einem
lokalen Pfad geht das. Bei `s3://urban-crime/...` löst pyarrow die Adresse über
seine **eigene** S3-Erkennung auf — ohne Endpunkt, ohne Schlüssel, ohne
Pfadstil.

**Dieselbe Krankheit wie bei den Regeln 2 und 4 von `orchestration.aufraeumen`
(#158), und sie steht in `AGENTS.md`:** Dateizugriff über `storage`, nie über
offene Pfade, sonst funktioniert nur der `local`-Modus. Dreimal in drei Tagen
dieselbe Ursache an drei Stellen. Der Grund, warum sie nicht zusammen
auffielen: Jede dieser Stellen ist im `local`-Modus still korrekt, und die
Suite läuft im `local`-Modus.

Dass es gerade `source_change` traf, ist kein Zufall: Die Stufe kam erst
vorgestern in den Bauplan und war vorher nie im `s3`-Modus gelaufen.

**Behoben, mit denselben Werten wie DuckDB.** `_ablage()` baut für einen
`s3://`-Pfad ein `S3FileSystem` aus der Konfiguration und schneidet den Präfix
ab. Endpunkt, Schlüssel und **Pfadstil** spiegeln
`storage.duckdb.secret_sql` — SeaweedFS kennt keine Bucket-Subdomains. Ein
Wächter hält beide Seiten gegeneinander: Wer einen Endpunkt oder den Pfadstil
ändert, ohne den anderen, fällt. Zwei Wege in dieselbe Ablage, die
Verschiedenes lesen, wären schlimmer als ein Fehler.

Geprüft wird **ohne Netz**, mit einem Stellvertreter. Ein Test, der wirklich
auf SeaweedFS liest, liefe in CI nicht — und auf dem Entwicklungsrechner gegen
die gemeinsame Ablage, was er nicht darf. Drei Mutationsproben, alle rot:
Pfad direkt an pyarrow, Pfadstil auf virtuell, Präfix bleibt dran.

**Nicht betroffen:** `serving.build_einstieg` liest dasselbe Modul, aber über
ein lokal eingesetztes Release — dort ist kein `s3://`-Pfad im Spiel.

**Zahlen.** 2'088 → **2'091 Tests**, Standardlauf 1'978 → **1'981**,
Referenzwächter unverändert **110**. Frischklon nachgemessen: **1'905 von
1'981**, 76 übersprungen, grün.

---

## 16.10.2026 · Die Ordnung vor den Plan, dann 256 statt 896 MB (Branch `ordnung-vor-plan`)

Fünfter Anlauf an `silver crime_offense`, und diesmal gemessen statt geraten.

### Was den Speicher hielt

Die drei Auswege, die DuckDB bei einem Speicherfehler selbst vorschlägt, waren
alle gesperrt — zwei verändern die Parquet-Bytes, der dritte war schon
zweimal gehoben. Also habe ich gemessen, wo der Speicher hingeht: jede der 18
CTEs einzeln als Tabelle materialisiert, bei einer Grenze von 256 MB.

**Jede Stufe einzeln geht durch** — auch der räumliche Verbund (1,85 Mio.
Punkte gegen 6'282 Polygone, 3,0 s) und beide Fensterfunktionen. Nur als
**eine** Anweisung kippt es. In einer Anweisung ist jede Zwischenstufe
gleichzeitig gepinnt; daher „failed to pin block", und daher half auch das
Auslagerungsverzeichnis nicht — DuckDB kann nicht ablegen, was noch gebraucht
wird.

Dazu der zweite Posten: Die Datenbank lag auf `:memory:`. Eine
`:memory:`-Datenbank **ist** der Speicher — die gebaute Tabelle und jede
Zwischenstufe liegen darin, und `temp_directory` erreicht sie nicht.

| Fassung | läuft ab |
|---|---:|
| wie bisher | 896 MB |
| Ordnung im `COPY`, Plan frei | 896 MB |
| nur Datenbank auf einer Datei | 896 MB |
| **gestuft und auf einer Datei** | **256 MB** |

Keine Hälfte genügt allein. Gemessen an 1,875 Mio. Zeilen, `threads=2`.

### Die Ordnung musste zuerst festgeschrieben werden

`publish` schrieb `COPY {relation} TO …` **ohne `ORDER BY`**: die physische
Ordnung der Tabelle. Die Abfrage hatte eine Schlusssortierung, aber wie die
sortierten Zeilen *in der Tabelle landen*, entscheiden `threads` und
`preserve_insertion_order`. Darum veränderten beide am 13.10.2026 die Bytes —
**die Reproduzierbarkeit ruhte auf einem Zufall, nicht auf einer Zusage.** Und
darum war jeder Hebel gesperrt, der den Plan anfasst, das Zerlegen inbegriffen.

`publish` nimmt jetzt eine `ordnung` und sortiert selbst. Danach hängen die
Bytes am Schlüssel, und `preserve_insertion_order=false` ist frei. Die
Schlusssortierung ist aus der Riesenanweisung heraus — sie war dort eine
Sortierung des ganzen Endergebnisses am Ende der Pipeline, also genau an der
teuersten Stelle.

**Sechs Aufrufer nennen noch keine Ordnung** (Gold, `comparison`, `place`,
`tract`, `weather_day`, `source_change`). Sie brauchen je einen eigenen
eindeutigen Schlüssel, und einen zu *raten* wäre schlimmer als die heutige
Lage: Die Ordnung bliebe dann stillschweigend offen. Eigene Änderung.

### Ein Fehler, den erst die Stufung sichtbar machte

Als Inline-CTE wandelte der Binder einen untypisierten NULL stillschweigend
nach VARCHAR; als eigene Tabelle tut er es nicht. Ein Feld, das in einem Lauf
durchgehend leer ist, kommt untypisiert zurück — pyarrow gibt ihm den
Null-Typ, DuckDB materialisiert ihn als INTEGER, und `trim(INTEGER)` bindet
nicht. 49 Tests fielen darüber. **Das wäre sonst auf `srv01` aufgefallen**, an
einem Delta-Lauf ohne einen einzigen `case_status`. Detroits Rohstufe setzt
die Typen jetzt selbst — Textfelder und Koordinaten; die beiden Epochenfelder
bleiben, ein Cast dort verschöbe Zeitpunkte. Das ist auch die Regel des
Projekts: Bronze deutet nichts, Silver setzt die Typen.

### Gegenprobe

**Byteweise dieselbe Datei**, nach jedem der vier Schritte einzeln geprüft.
Das war das Orakel für die Zerlegung: Der SQL-Text blieb Zeichen für Zeichen
derselbe, die Stufen heissen wie die CTEs, die sie ersetzen.

Sechs Mutationsproben, alle rot. **Zwei erst nach einer Nachbesserung:** Der
Wächter auf das liegengebliebene Bauverzeichnis sah unter `tmp_path` nach, wo
nie etwas lag — ohne `DUCKDB_TEMP_DIRECTORY` legt der Bau es ins System-Temp.
Und der Wächter auf die Stufung prüfte die *Form* von `build_query`; eine
Mutation, die die Stufen wieder zu einem `WITH` zusammensetzt, liess ihn grün.
Er zählt jetzt die ausgeführten `CREATE TABLE`.

### Zahlen

2'080 → **2'088 Tests**, Standardlauf 1'971 → **1'978**, Referenzwächter
109 → **110**.

**Frischklon nachgemessen**, in einem Baum ohne `data/`: **1'902 von 1'978,
76 übersprungen, grün.** Die drei Zahlen, die dort standen — 1'868, 35
übersprungene, 108 Wächter — waren alle veraltet.

---

## 16.10.2026 · DuckDB darf 1,5 GB, und das Auslagern war nicht die Rettung (direkt auf main)

Drei Läufe starben bei `silver crime_offense` an derselben Zahl:
**854.6 MiB/854.4 MiB used** — das sind genau die 896 MB aus
`DUCKDB_MEMORY_LIMIT`. Zwischen dem zweiten und dritten Lauf hat das
Aufräumen den gelesenen Bestand gedrittelt (141 → 52 Läufe, Chicago 73 → 26,
Detroit 68 → 26). **Dieselbe Wand.** Die Menge war nicht der Treiber.

`dmesg` zeigte keinen OOM-Killer, nur UFW-Blöcke. Es war nie der Host — immer
DuckDBs eigene Grenze, bei 3'726 MiB freiem Arbeitsspeicher.

**Eine Behauptung von vorgestern ist damit widerlegt.** Im Wächter zu den
Grenzen stand *„Nachgemessen: dieselbe Abfrage scheitert ohne und läuft mit
`temp_directory`"*. Sie läuft nicht. Mit gesetztem Auslagerungsverzeichnis
(`/app/data/duckdb-tmp`, im Log bestätigt) ist sie zweimal weiter an
derselben Grenze gescheitert. Auslagern hilft, wo DuckDB auslagern *kann*;
dieser Plan hat offenbar einen Operator, der es nicht kann — die
Fensterfunktion über `SELECT *` oder der räumliche Verbund sind die
Kandidaten. Das Verzeichnis bleibt verlangt: ohne ist die Grenze sicher eine
Wand, mit ist sie es manchmal.

**Gehoben.** `DUCKDB_MEMORY_LIMIT` 896MB → **1536MB**, `mem_limit` des
Dienstes 1'280 → **2'048 MiB**. Von den drei Auswegen, die DuckDB selbst
vorschlägt, ist das der einzige, der die Parquet-Bytes **nicht** ändert:
`threads` und `preserve_insertion_order` tun es, am 13.10.2026 gemessen, und
würden die Reproduzierbarkeitswächter brechen. Das Budget der Messung vom
6.10.2026 trägt es — Dauerbetrieb 2'848 MiB plus das grösste Zeitweilige
2'048 macht 4'896 von 5'116 MiB.

**Was das nicht ist: eine Lösung.** Eine Grenze zu heben verschiebt die Wand,
sie entfernt sie nicht. Der Bedarf wächst mit dem Bestand, und 2024 trägt
allein 18 Vollschnappschüsse. Offen bleibt das Zerlegen der einen grossen
`CREATE TABLE AS` in Stufen und das Verengen der Spalten vor der
Fensterfunktion — `chicago_roh` zieht heute `SELECT *` durch
`row_number() OVER (PARTITION BY id)`, und das puffert jede Spalte.

Dazu ein zweiter Verdacht, noch nicht geprüft: Weil `chicago_sources` **alle**
Vollschnappschüsse liest und die Entdoppelung den jüngsten `updated_on`
gewinnen lässt, überlebt ein an der Quelle gelöschter Datensatz. Bei einem
Vollabzug heisst Abwesenheit „gelöscht", nicht „unverändert". Das wäre ein
Fehler im Ergebnis, nicht nur im Verbrauch.

---

## 16.10.2026 · Gemessen: die Delta-Kette hält, nicht Regel 4 (direkt auf main)

Der erste Trockenlauf von `aufraeumen` auf `srv01` mit sehendem Blick nach
oben — und er widerlegt die Begründung, mit der ich zwei Stunden vorher die
Historisierung in `run_all` gehängt habe.

**158 Läufe, einer entbehrlich, 24.5 MB frei.** Die Gründe, gezählt:

| Regel | Grund | Läufe |
|---:|---|---:|
| 3 | Basis eines Delta-Laufs | **99** (97 davon selbst Deltas) |
| 0 | Referenzstand | 21 |
| 2 | von Silver genannt | 15 |
| 1 | jüngster / vorheriger Schnappschuss | 12 |
| 4 | Unterschied nicht gezogen | **10** |
| 5 | entbehrlich | 1 |

**Regel 4 hält zehn Läufe, nicht 141.** Was festhält, ist die **Delta-Kette**:
Beide Städte laden seit dem ersten Vollabzug nur Änderungen, und ein Delta,
das bleibt, hält alles darunter fest — bis zum nächsten Vollabzug
(`aufraeumen`, Regel 3). `build_source_change` laufen zu lassen gibt zehn
Läufe frei. Die Kette rührt es nicht an.

**Was die Kette bricht, ist ein Vollabzug.** `docker/srv01-datenlauf.sh` fährt
vom 8. bis 14. jeden Monats `full`. Genau diese Läufe sind am Speicher
gescheitert — deshalb liegt der jüngste Vollabzug weit zurück und alles
darüber hängt. Ein einziger durchgelaufener Vollabzug macht die 97 Deltas
darunter auf einen Schlag entbehrlich.

**Damit kehrt sich die Reihenfolge um.** Ich hatte „erst aufräumen, dann
bauen" gesagt, weil ich den Stau für die Ursache des Speicherproblems hielt.
Richtig ist: erst bauen, und das Aufräumen ist die *Folge* eines geglückten
Laufs. Aufräumen ist nicht der Hebel gegen den Speicher — 24.5 MB heute,
geschätzt 80 MB nach einer Historisierung, gegenüber 854 MB Grenze.

**Woran der Fehler lag.** Ich habe die Regelliste gelesen und die Regel
gewählt, die zur Erzählung passte, statt die Verteilung zu messen. Der
Trockenlauf, der sie zeigt, war die ganze Zeit einen Befehl weit — und `-v`
ist dabei unbrauchbar, weil es den Wurzel-Logger auf DEBUG stellt und botocore
mitredet (eigener Eintrag, sobald behoben).

Keine Codeänderung, zwei Dokumentkorrekturen: die Ursachenbehauptung im
Eintrag darunter und die geschätzte Freigabemenge im Eintrag vom
`aufraeumen-auch-fern`-Branch.

---

## 16.10.2026 · Die Historisierung läuft mit, und zwei Regeln sehen wieder (Branch `historisierung-laeuft-mit`)

Christian fragte vor dem Löschen: *„Werden die historischen Änderungen vorher
herausgeschrieben?"* Die Antwort war **nein**, und sie deckte drei Dinge auf.

**`build_source_change` stand in keinem Bauplan.** Nicht in `run_all`, in
keinem Skript, in keinem Zeitplan. Es lief nur, wenn jemand daran dachte —
und niemand dachte daran. Eine Historisierung, die von einem Merkzettel
abhängt, ist keine. Sie ist jetzt Stufe 36, **nach** `crime_offense` (beide
lesen dieselben Schnappschüsse) und **vor** Gold.

Ich hielt das zuerst für die Ursache des Staus auf `srv01`: Regel 4
hält jeden Vollschnappschuss fest, bis sein Unterschied gezogen ist, also
müsste der Stau daherkommen, dass nie jemand zieht. **Das war falsch, und der
erste Trockenlauf hat es widerlegt** — siehe den Eintrag darunter, „Gemessen:
die Delta-Kette hält, nicht Regel 4". Regel 4 hält zehn von 158 Läufen. Dass
die Historisierung in keinem Bauplan stand, bleibt ein Mangel; der Stau hat
einen anderen Grund.

**Zwei der fünf Regeln lasen noch lokal** — und im `s3`-Modus liegt lokal
nichts:

* **Regel 2** („was Silver nennt, bleibt") las über `manifeste.tabellen` das
  Dateisystem und fand nichts. Sie hätte Läufe freigegeben, auf denen das
  aktuelle Silver ruht. `Storage.tabellen` gab es längst; sie wird jetzt
  benutzt.
* **Regel 4** las die Parquet-Datei der Änderungstabelle lokal. Die Antwort
  war **immer** „noch nichts gezogen". Das war die ungefährliche Richtung des
  Fehlers — sie macht das Aufräumen wirkungslos statt gefährlich —, aber eine
  Auskunft, die immer dasselbe sagt, ist keine.

**Zwei Fehler, die sich zufällig aufhoben.** Regel 2 hätte zu viel
freigegeben, Regel 4 hielt alles zurück. Hätte jemand nur Regel 4 behoben,
wäre aus einem wirkungslosen Werkzeug ein gefährliches geworden — und
niemand hätte es bemerkt, bis Daten fehlten.

**Ein Wächter hatte sein Zahlwort getippt.** `test_die_stufenzahl_stimmt`
prüfte `"vierzehn Stufen" in teil_a` und `len(STUFEN) == 14` — zwei Literale,
die derselbe Handgriff hätte nachziehen müssen. Er fiel zu Recht, sagte aber
nur, dass „vierzehn" fehle. Jetzt leitet er das Wort aus `len(STUFEN)` ab und
nennt die erwartete Zahl.

Vier Mutationsproben, alle entdeckt. Eine blieb zuerst grün: Der Test zu
Regel 4 prüfte nur den leeren Fall, und der sieht in beiden Fassungen gleich
aus. Ein echter Fernlesetest bräuchte ein echtes S3; prüfbar ist dafür,
**wen** die Funktion fragt.

**Zahlen.** 2'077 → **2'080 Tests**, Standardlauf 1'968 → **1'971**,
Stufen 14 → **15**, Referenzwächter unverändert **109**.

---

## 16.10.2026 · Aufräumen wirkt auch auf SeaweedFS (Branch `aufraeumen-auch-fern`)

Der Silver-Bau erstickte an der Menge: **141 Parquet-Dateien**, Chicago 73
Läufe, Detroit 68 — zehn Vollschnappschüsse je Jahrgang, 2024 sogar 18. Die
Abfrage vereinigt alle und entdoppelt mit einer Fensterfunktion, die
materialisieren muss; Auslagern half nicht genug. Und es war eine
**Rückkopplung**: Jeder gescheiterte Versuch lud neu und legte zwei weitere
Läufe nach, von 56 auf 141.

**Das Werkzeug dagegen gab es längst.** `orchestration.aufraeumen` kennt fünf
Regeln — gepinnt bleibt, die zwei jüngsten bleiben, was Silver nennt bleibt,
die Basis eines Deltas bleibt, und ein Vollschnappschuss bleibt, bis
`build_source_change` seinen Unterschied gezogen hat. Wie viele Läufe diese
Regeln freigeben, war hier **geschätzt** („rund zwölf übrig") und ist am
16.10.2026 nachgemessen worden: **einer von 158**. Die Schätzung hatte die
Delta-Kette nicht gerechnet.

**Es sah sie nur nicht.** `bestaende()` las `data_root/bronze` über das
Dateisystem — und im `s3`-Modus gibt es dort nichts, weil die Arbeitskopie
nach dem Publizieren entfernt wird. Auf `srv01` meldete das Werkzeug also, es
sei nichts aufzuräumen, während auf SeaweedFS 141 Läufe lagen. Ein Werkzeug,
das genau dort blind ist, wo es gebraucht wird.

Jetzt liest es über `Storage.laeufe` — die Ablage weiss, ob lokal, oben oder
beides. `Bestand` trägt Ablagepfade statt lokaler Pfade, und `--auch-fern`
wirkt wie bei den Releases auch für Läufe: lokal immer, oben nur auf
ausdrückliche Ansage.

**Ein Test fiel beim Umbau, und das war richtig.**
`test_die_wurzel_ist_pflicht_und_eine_falsche_scheitert` sicherte, dass eine
falsche Wurzel als **Fehler** erscheint und nicht als zu kleine Zahl. Mit
relativen Pfaden kann nichts mehr „ausserhalb der Wurzel" liegen — die Zusage
wäre still verschwunden, wenn der Test nur auf das Wort gelauscht hätte. Er
fiel, die Zusage wurde neu begründet (kennt die Ablage den Pfad überhaupt?),
und er prüft sie weiter.

Vier Mutationsproben, alle entdeckt: Dateisystem statt Ablage, `--auch-fern`
ignoriert, `--auch-fern` ungefragt angewandt, gepinnte Läufe nicht mehr
geprüft.

**Zahlen.** 2'070 → **2'080 Tests**, Standardlauf 1'961 → **1'971**,
Referenzwächter unverändert **109**.

---

## 16.10.2026 · Jeder Shell-Block eines Workflows wird geprüft (Branch `workflow-shell-pruefen`)

Der Abbildbau scheiterte auf GitHub:

```
/home/runner/work/_temp/....sh: line 18: unexpected EOF while looking for
matching `''
Error: Process completed with exit code 2.
```

Ein fehlendes Anführungszeichen, von mir beim Einfügen der neuen
Zusammenfassungszeilen zerschnitten. **Die YAML-Syntax war in Ordnung**, und
`test_abbilder_workflow.py` war grün — es liest Text und fragt nicht, ob er
sich ausführen lässt. Gemerkt hat es erst der Runner, nach vier Minuten Bau
und verrechneten Minuten.

`bash -n` beantwortet genau diese Frage in Millisekunden.
`tests/test_workflow_shell.py` stellt sie für **jeden** `run:`-Block aller
Workflows, nicht nur des einen, der gerade kaputt war. Drei Mutationsproben,
alle entdeckt — darunter die echte Fehlerform.

**Zwei Dinge, die der Wächter berücksichtigt.** `${{ github.sha }}` ist
Workflow-Syntax und keine Shell; `bash` läse `${{` als Beginn einer
Ersetzung und meldete einen Fehler, den es nicht gibt — ersetzt wird deshalb
vor dem Prüfen. Und ein Schritt mit `shell: python` oder `pwsh` wird
übersprungen, denn dort wäre `bash -n` die falsche Frage.

**Was das über die Formprüfungen sagt.** Dieses Projekt hat mehrere Wächter,
die Workflows als *Text* lesen — ob eine Marke dasteht, ob ein Secret vorab
geprüft wird. Die sind richtig und bleiben. Sie beantworten nur eine andere
Frage als die, ob der Text läuft, und das war mir bis heute nicht
aufgefallen.

**Zahlen.** 2'047 → **2'080 Tests**, Standardlauf 1'938 → **1'961**,
Referenzwächter unverändert **109**.

---

## 16.10.2026 · Ein Befehl setzt die Abbilder ein (Branch `abbild-einsetzen`)

Für eine Codeänderung waren fünf Handgriffe nötig: Workflow anstossen, zwei
Digests aus der Job-Zusammenfassung abschreiben, die `.env` auf `srv01` von
Hand ändern, ziehen, den richtigen Dienst neu starten. Der dritte ist der, bei
dem ein Zeichen verlorengeht.

**Vier davon sind jetzt einer:**

```bash
cd /srv/docker/apps/urbancrime && git pull && docker/srv01-abbild-einsetzen.sh
```

Das Skript schlägt den Digest über die neue mitwandernde Marke `:aktuell`
nach, schreibt beide Zeilen in die `.env`, zieht, liest `GIT_COMMIT` aus dem
neuen Abbild und startet nur neu, was läuft. `--trocken` zeigt, was geschähe.

**Gepinnt bleibt der Digest.** Die Marke dient nur dem Nachschlagen; in die
`.env` schreibt das Skript den konkreten Digest. Ein Wächter hält fest, dass
`:aktuell` in `.env.example` **nicht** vorkommt — eine Marke lässt sich
umhängen, ein Digest nicht.

**Was das Skript nicht tut: bauen.** Den Workflow anzustossen bräuchte ein
GitHub-Token mit `workflow`-Recht auf einer von aussen erreichbaren Maschine
— ein zweites Geheimnis, das mehr kann als Pakete lesen. Das
`read:packages`-Token, das `srv01` ohnehin hat, genügt für alles andere.
Dieselbe Linie wie bei den Dashboards: kein zweiter Weg in den Server hinein.

**`pipeline` wird nie neu gestartet.** Er läuft als `run --rm` und nimmt das
neue Abbild beim nächsten Lauf von selbst; ein `up -d` darauf machte aus
einem Wochenlauf eine Dauerschleife (FR-9). Ein Wächter prüft, dass er nicht
in der Neustartliste steht.

**Der Test führt die `.env`-Bearbeitung wirklich aus**, gegen eine eigene
Datei im Temporärverzeichnis — mit den Fallen, die eine naive Ersetzung
zerstört: ein Geheimnis mit `=` und `/` darin, ein Kommentar mit `=`, eine
leere Variable. Fünf Mutationsproben, alle entdeckt, darunter `sed` statt
`awk` (zerschneidet am Schrägstrich) und nicht übernommene Dateirechte.

**Kein assoziatives Feld im Skript.** Die gibt es erst ab Bash 4; macOS
liefert 3.2, und dort laufen die Tests. Ein Skript, das sich nur auf dem
Server prüfen lässt, scheitert dort zum ersten Mal — diese Woche zweimal
passiert.

**Zahlen.** 2'036 → **2'080 Tests**, Standardlauf 1'927 → **1'961 **,
Referenzwächter unverändert **109**.

---

## 16.10.2026 · DuckDB lagert aus, statt abzubrechen (Branch `duckdb-lagert-aus`)

Der Serverlauf kam zum ersten Mal bis **Stufe 10 von 14** — die Behebung von
#153 trägt. Dort scheiterte er neu:

```
_duckdb.OutOfMemoryException: could not allocate block of size 256.0 KiB
                              (854.6 MiB/854.4 MiB used)
```

**854,4 MiB sind genau die 896 MB**, die `docker-compose.srv01.yml` als
`DUCKDB_MEMORY_LIMIT` setzt. Die Grenze ist also Absicht und richtig: Ohne
sie rechnet DuckDB mit dem Speicher der **Maschine**, nicht des Containers,
und der Kernel tötet den Prozess, statt ihn zu bremsen. Ihr fehlte nur der
Ausweg — ohne Auslagerungsverzeichnis ist sie eine **Wand** statt einer
Bremse.

**Warum ausgerechnet diese Stellschraube.** DuckDB nennt in seiner eigenen
Fehlermeldung drei. Zwei scheiden aus: `preserve_insertion_order=false`
änderte die Zeilenfolge, und `publish` schreibt mit
`COPY {relation} TO …` **ohne `ORDER BY`** — zwei Bauten müssen byteweise
gleich sein. Mehr Speicher gäbe es nur auf Kosten anderer Dienste; am 6.10.
belegten 31 Container 3'605 von 4'325 MiB. Auslagern ändert am Ergebnis
nichts, nur an der Dauer.

**Gemessen statt behauptet.** Dieselbe Abfrage bei 150 MB Grenze, einmal
ohne und einmal mit Auslagerungsverzeichnis:

```
ohne : Out of Memory Error: failed to allocate data of size 256.0 KiB
mit  : durchgelaufen, 2'500'000 Zeilen
```

Das steht als Test in der Suite, nicht nur in diesem Eintrag.

**Jupyter bekommt es auch** — mit einem eigenen Verzeichnis auf
`jupyter-arbeit`. **Nicht** nach `/app/data`: Dort hängt der
Arbeitsdatenträger schreibgeschützt, und DuckDB wäre beim Auslagern
gescheitert statt bei der Abfrage, also eine Verschlimmbesserung. Ein
Wächter prüft deshalb nicht nur, *dass* ein Verzeichnis gesetzt ist, sondern
dass es auf einem **beschreibbaren** Datenträger des Dienstes liegt —
gelesen aus seinen Einhängungen, nicht aus einer Liste im Test.

**Zahlen.** 2'031 → **2'080 Tests**, Standardlauf 1'922 → **1'961 **,
Referenzwächter unverändert **109**.

---

## 15.10.2026 · Kein Stufenmodul liest seinen Schlussbericht vom Dateisystem (Branch `schlussbericht-ueber-die-ablage`)

**Der Serverlauf starb zum dritten Mal an derselben Stelle.** Am 15.10.2026:

```
ERROR Silver-Aufbau fehlgeschlagen: Invalid manifest:
      data/silver/dataset=tract/vintage=2021/manifest.json
ERROR silver · tract_2021 ist mit 1 gescheitert. Abgebrochen.
```

Dieselbe Meldung wie am 12.10., damals ohne erkennbare Ursache — der Lauf
hatte Bronze vollständig publiziert, genau ein Silver-Objektpaar geschrieben
und dann aufgehört. Jetzt ist klar, warum: `publish_table` entfernt im
s3-Modus die lokale Arbeitskopie, und der Schlussbericht in `main` las
trotzdem den Pfad, den `build` zurückgegeben hatte. **Die Tabelle war sauber
publiziert; nur der Bericht darüber fiel.** Exitcode 1, und für
`orchestration.run_all` ein gescheiterter Lauf.

**Fünf Module hatten denselben Fehler** — `build_tract`, `build_place`,
`build_weather_day`, `build_source_change` und `build_gold`. Den fünften habe
ich nicht selbst gefunden: Der Wächter hat ihn gemeldet, während ich die
anderen vier umstellte.

Deshalb steht die Antwort jetzt an **einer** Stelle und nicht fünfmal:
`Storage.tabellen_manifest(ziel)` fragt die Ablage nach dem Manifest einer
publizierten Tabelle — lokal oder oben, je nach Modus. Wer eine Tabelle
publiziert, fragt die Ablage, nicht das Dateisystem.

**Der Wächter liest den Quelltext, nicht die Daten.**
`tests/test_schlussbericht.py` findet die Stufenmodule selbst (alles, was
`publish_table` oder `publish` ruft) und verbietet `read_manifest` innerhalb
von `main`. Statisch, weil ein Lauf im s3-Modus SeaweedFS bräuchte — und
genau deshalb ist der Fehler so lange durchgerutscht: **Lokal fällt er nie
auf.** Ein sechstes Modul taucht von selbst in der Liste auf, sobald es
publiziert.

**Zahlen.** 2'023 → **2'080 Tests**, Standardlauf 1'914 → **1'961 **,
Referenzwächter unverändert **109**.

---

## 14.10.2026 · Die Dashboards folgen Artans Entwürfen (#152)

Artan hat fünf Dashboard-Entwürfe nach `docs/bilder/` gelegt. Sie sind
Entwürfe und keine Kibana-Aufnahmen — jeder trägt „KONZEPT · FIKTIVE
DEMODATEN · NICHT LIVE". Nachgebaut werden die **Inhalte** mit unseren
gerechneten Zahlen, nicht die Optik: Kibana kennt keine Reiterleiste über
mehreren Dashboards und keine Kachel mit Symbol. Dieser Eintrag deckt die
Grundlage dafür; die Bretter selbst folgen.

**Der Generator kann drei Dinge mehr.** `esql_heatmap` zeichnet zwei Achsen
und eine Farbe dazwischen — Wochentag mal Tagesstunde. Nur als ES|QL-Art,
und zwar aus diesem Grund: Die beiden Achsen stehen in **zwei** Tabellen,
`hour_of_day` in `fact_offense`, `day_name` in `dim_date`. Lens' `formBased`
liest eine Datenansicht und kann nicht verbinden; ES|QL kann es mit
`LOOKUP JOIN dim_date ON date`. `Steuerung` legt Auswahlfelder über ein
Brett; den **Zeitraum gibt es bewusst nicht** als Steuerung, weil Kibana ihn
oben in der Leiste führt und ein zweites Zeitfeld daneben eine zweite
Wahrheit wäre. `navigation_objekt` legt ein `links`-Objekt an, das auf jedem
Brett oben liegt — Kibanas nächster Verwandter zur Reiterleiste.

**`dim_tract_geo`, die siebte Gold-Tabelle (Vertrag 8).** Eine
Choroplethenkarte färbt Flächen, braucht also Polygone. `dim_tract` führt
nur Zentroide, die Umrisse liegen in `silver/tract` als WKB, und
`tracts.geojson` ist eine Datei — Kibana zeichnet aber aus einem
Elasticsearch-Index. Der Lader liest je Index genau eine Datei
(`gold/dataset=<name>/part-0001.parquet`) und leitet daraus Feldliste,
Mapping, Dokumente und Zeilenabgleich ab; ihm einen zweiten Quellweg
beizubringen hiesse, fünf Funktionen zu gabeln.

Also eine Gold-Tabelle — aber **keine Spalte an `dim_tract`**, denn
`export_geojson` argumentiert ausdrücklich dagegen: Die Dimension deckt
beide Countys ab, 6'282 Zeilen, und wäre mit Umrissen in voller Genauigkeit
26 MB statt 194 KB. `dim_tract_geo` trägt nur die **1'055 Tracts mit Stadt**
(Chicago 782, Detroit 273) und nur den vereinfachten Umriss: **133 KB**.
Alle 1'055 Geometrien sind gültig, keine ist leer. Als **WKT**, weil
Elasticsearch eine WKT-Zeichenkette für `geo_shape` unmittelbar annimmt;
WKB müsste der Lader wandeln, GeoJSON als Objekt einbetten. Keine Kennzahl
darin — wer färben will, verbindet über `geoid`.

**`rate_tract`, damit die Karte eine Rate zeigen kann (Serving-Vertrag 2).**
Kibana färbt eine Fläche nach **einem** Feld und kann zwischen zwei
verbundenen Feldern nicht rechnen. Eine Karte nach Fallzahlen wäre hier
irreführend, und das ist gemessen: Die Einwohnerzahl je Tract reicht von
**35 bis 13'521** (2024, Median 2'861, Streuung 53,5 %) — Faktor 386 zwischen
dem kleinsten und dem grössten. Die Rate muss also fertig dastehen, bevor die
Karte sie einfärbt.

Sie entsteht in `serving.build_comparison` als fünfte Vergleichstabelle,
1'045 Zeilen — die Tracts mit Einwohnern, zehn weniger als `dim_tract_geo`,
weil für einen Tract ohne Einwohner keine Rate definiert ist. Gerechnet wird
sie mit **derselben** Abfrage, die `gold_pipeline.raten_je_tract` auch dem
Wächter der Ratenkachel stellt; eine zweite daneben könnte mit ihr gemeinsam
falsch sein, ohne dass etwas auffiele.

**Nicht in Gold**, obwohl der Lader bisher nur dort las: Eine Rate je Tract
ist eine Aggregation, und Gold aggregiert nicht (`AGENTS.md`). `Index` hat
deshalb jetzt `quelle_pfad` — gesetzt nur dort, wo ein Index keine
Gold-Tabelle ist. Der Wächter `test_jeder_index_hat_eine_quelle_im_release`
verlangte bis heute `gold/dataset={name}/`; das war dasselbe, solange jeder
Index eine Gold-Tabelle war. Jetzt prüft er, was die Zusage immer meinte:
dass ein Release die Quelle mitbringt.

Die Toleranz steht jetzt **einmal**: `gold_pipeline.build_gold.VEREINFACHUNG_GRAD`,
und `export_geojson` liest sie von dort. Zwei Toleranzen nebeneinander
hiessen, dass die Karte in Kibana und die Karte im Browser verschieden genaue
Umrisse zeigen, ohne dass es jemandem auffiele.

**Ein Fehler, der jeden Gold-Bau im S3-Modus scheitern liess.** `main` las
das Manifest über `ziele["fact_offense"]` — einen **lokalen** Pfad. Im
S3-Modus publiziert `build` jede Tabelle und entfernt danach die lokale
Arbeitskopie (*„Local working copy removed (STORAGE_BACKEND=s3)"*). Der
Aufruf traf also ins Leere, und der Lauf endete mit *„Invalid manifest"* und
**Exitcode 1 — obwohl alle Tabellen sauber publiziert waren**. Für
`orchestration.run_all` war das ein gescheiterter Lauf, und zwar jedes Mal.
Gefunden am 14.10.2026 beim ersten Gold-Bau gegen SeaweedFS. Jetzt über
`manifest_von`, das aus jeder Ablage liest. `test_der_schlussbericht_liest_ueber_die_ablage_nicht_ueber_den_pfad`
hält es fest; die Mutationsprobe mit dem alten Code fällt mit genau der
echten Meldung.

**Die drei fehlenden Bretter stehen.** `crime-zeitverlauf` (Verlauf je
Monat als Linie, Heatmap Wochentag × Tagesstunde, Fälle je Jahrgang),
`crime-geografie` (je Stadt eine Choroplethenkarte, dazu die zwanzig höchsten
Raten als Tabelle) und `crime-deliktstruktur` (Zahlen und Anteile
nebeneinander, dazu die häufigsten NIBRS-Codes). Die vier bestehenden Bretter
bleiben unangetastet — sie sind bewährt und bewacht, und Kacheln zu
verschieben hätte Risiko ohne Gewinn gebracht. Alle sieben tragen jetzt die
Links-Navigation, drei tragen Steuerelemente.

**Ein Befund aus dem Blick auf die Heatmap, der mehr wert ist als die Kachel.**
Stunde 0 und Stunde 12 sind an allen sieben Wochentagen gleichmässig stark —
kein Tagesrhythmus, sondern ein Platzhalter für eine unbekannte Tatzeit.
Nachgemessen: Stunde 0 trägt **128'595 Fälle (7,04 %)**, Stunde 12
**106'277 (5,82 %)**; gleichverteilt wären 4,17 %. Beide Städte zeigen es
(Chicago 79'586 um 12 Uhr gegen 60'962 um 11 und 62'537 um 13; Detroit 26'691
gegen 17'862 und 18'988). Ohne diesen Vermerk liest jemand aus der Kachel
„die meisten Taten passieren um Mitternacht". Der Vorbehalt steht jetzt an
der Kachel, und `test_die_heatmap_nennt_die_ueberbesetzten_stunden` misst ihn
nach.

**Vier Wächter mussten die neuen Arten erst lernen** — und einer war dabei
still wertlos geworden: `test_eine_esql_tafel_hat_keine_search_aggregation`
griff auf `BRETTER[-1].tafeln[0]`, und das ist seit den neuen Brettern ein
Balken statt einer ES|QL-Tafel. Der Test lief weiter und prüfte nichts mehr;
er **sucht** die Tafel jetzt, statt sie zu zählen.

**Was gegen das echte Elasticsearch belegt ist.** Die Tests fragen live
(`localhost:19200`), und sie meldeten zuerst genau das Erwartete: *„Lookup
Join requires a single lookup mode index; [dim_date] resolves to … in
[standard] mode"*. Nach `nachschlag=True` und einem Neuladen läuft der
Verbund. Die Karte zeichnete beim ersten Bau Chicagos Tracts in abgestuften
Blautönen — die Verbundschlüssel treffen sich also wirklich. **Danach blieb
sie leer**, samt Hintergrundkarte und auch einzeln geöffnet; die Ursache ist
offen und in der Rückstellliste festgehalten, der Verdacht liegt bei der
Kibana-Instanz und nicht bei der Konfiguration.

**Unter der Beschriftung „Chicago" stand Detroit.** Christian hat es im
Browser gesehen, und der Fehler sass an einer Stelle, an der alles andere
stimmte: Beide Karten des Bretts trugen dieselbe Verbundkennung
(`rate-je-tract`). Titel, Mittelpunkte, Schicht- und Quellkennungen waren
verschieden — nur diese eine nicht, und Kibana ordnet die Verbunddaten
darüber zu. Die zuletzt geladene Karte gewinnt, die andere zeigt fremde
Flächen. **Nichts wurde rot**: Die gespeicherten Objekte waren beide in sich
richtig.

Dieselbe Falle, die im Modul schon einmal beschrieben steht — bei den
Lens-Objekten, deren Kennung seit jeher den Brettnamen trägt: *„Ohne den
Brettnamen bekämen sie dieselbe Kennung, und das letzte Anlegen überschriebe
die anderen."* Die Verbundkennung heisst jetzt je Karte anders
(`verbund_kennung`), und weil der Name des Einfärbe-Feldes aus ihr gerechnet
wird, zieht er von selbst mit. `test_keine_zwei_karten_teilen_sich_eine_verbundkennung`
hält es fest, über alle Bretter und nicht nur über das eine; zwei Proben
dagegen, beide rot.

**Vier Fehler an der Karte, alle von Christian im Browser gefunden, keiner
von der Suite.** Sie sind die Begründung dafür, dass jeder davon jetzt einen
Wächter hat.

*Zweimal Detroit unter zwei Beschriftungen.* Nicht die Verbundkennung war die
Ursache, wie zuerst vermutet, sondern der **fehlende Stadtfilter**: Jede Karte
trug alle 1'055 Flächen, und ohne Hintergrundkarte unterscheidet sie nur der
Bildausschnitt. Der Filter war am 14.10. schon einmal da und wurde entfernt,
weil die Karte danach leer blieb — diese Beobachtung stammte aus einem 240
Pixel breiten Browserfenster, in dem der Kartenbehälter die Höhe null hat und
**keine** Karte zeichnet. Sie bewies nichts. Jetzt trägt Chicagos Karte 782
Flächen und Detroits 273, gegen Elasticsearch nachgemessen.

*Keine Hintergrundkarte.* Nie mitgegeben. Eine Karte, die in Kibanas
Oberfläche entsteht, bekommt sie dazugelegt; eine über die Schnittstelle
angelegte nimmt genau die Schichten, die dastehen — und das war eine einzige.
`EMS_TMS` liegt jetzt zuunterst.

*Beide Karten bewegten sich gemeinsam.* Kibanas Vorgabe für mehrere Karten
auf einem Brett — richtig für zwei Blickwinkel auf dieselbe Gegend, falsch
für zwei Städte. `isMovementSynchronized: false` am **Panel**, nicht am
Kartenobjekt; in allem, was vorher geprüft wurde, war die Einstellung deshalb
gar nicht sichtbar.

*Geteilte Verbundkennung.* Beide Karten trugen `rate-je-tract`. Das war nicht
die Ursache des Detroit-Problems, aber ein echter Mangel: Kibana ordnet die
Verbunddaten darüber zu. `verbund_kennung` hängt jetzt die Tafelkennung an,
und weil der Name des Einfärbe-Feldes aus ihr gerechnet wird, zieht er mit.

*Ein Auswahlfeld, das nichts bewirken konnte.* Über dem Geografie-Brett
stand *Deliktfamilie*. Weder `dim_tract_geo` noch `serving/rate_tract` trägt
`nibrs_family` — die Rate je Tract ist über alle Delikte des Bezugsjahrs
vorgerechnet. Christian probierte es und sah nichts geschehen; gemessen
ergibt derselbe Filter gegen die Kartenquelle **null** Flächen, die Karte
wäre also leer geworden, hätte Kibana ihn durchgereicht. Drei Dinge folgen
daraus: Das Auswahlfeld ist weg, die Karte hängt nicht mehr an der globalen
Abfrage (`applyGlobalQuery: false` an Schicht **und** Verbund), und ein
Vorbehalt sagt, dass die Rate alle Delikte umfasst und wo man nach Deliktart
fragt. Ein Feld, das dasteht und nichts tut, ist schlimmer als keines — es
sagt dem Lesenden, die Karte zeige eine Auswahl, die sie nicht zeigt.

**Und noch ein grüner, wertloser Wächter.** Der erste Test auf diesen
Vorbehalt suchte die Wendung *„alle Delikte"* — die steht aber auch in
`_FALLEBENE_VORN`. Nach dem Entfernen des Vorbehalts blieb er grün. Gefunden
hat es die Mutationsprobe, nicht das Nachdenken. Er prüft jetzt den
tragenden Inhalt: **welche Quelle** die Deliktfamilie nicht kennt.

**Eine Lehre über das Prüfen selbst.** Drei Diagnosen in Folge waren falsch —
die Verbundkennung, ein degradiertes Kibana, eine unerreichbare Kartenquelle.
Alle drei stützten sich auf Bilder aus einem Fenster, das zu schmal war, um
überhaupt eine Karte zu zeigen. Eine Messung, deren Messbedingungen niemand
prüft, ist schlimmer als keine: Sie trägt die Autorität einer Beobachtung und
den Inhalt einer Vermutung.

**Sechs Mutationsproben** gegen die vier neuen Kartenwächter, alle entdeckt:
Stadtfilter entfernt, beide Karten auf dieselbe Stadt gefiltert,
Verbundkennung wieder geteilt, Einfärbung nennt eine fremde Karte,
Hintergrundkarte fehlt, gemeinsame Bewegung wieder an. Eine verwaiste Karte
(`karte-crime-geografie-karte`, die einzelne von vor der Aufteilung) lag noch
in Kibana und ist entfernt — `build_kibana` legt mit `overwrite=true` an und
löscht nie; eine umbenannte Kachel bleibt als Leiche liegen. Das steht in der
Rückstellliste.

**Neun Mutationsproben gegen die neuen Wächter**, alle entdeckt: Karte gilt
nicht als Karte, Geografie nennt sein Bezugsjahr nicht, Karte verweist auf die
Faktenansicht, ES|QL-Tafel liefert eine leere Aggregation statt zu werfen,
Heatmap verliert ihren Vorbehalt, Einfärbung nach einem anderen Feldnamen,
Verbundschlüssel treffen sich nie, `rate_tract` liegt in keinem Release,
Geofeld getippt statt aus `Index.flaeche` gelesen. Beim Planen der Proben fiel
eine Lücke auf: Der Name des Einfärbe-Feldes wurde von keinem Wächter gegen
den Verbund gehalten — jetzt rechnet der Test ihn aus der Schicht selbst nach.

**Das README nennt die Bretter, und jetzt bewacht das jemand.** Dort stand
*„Vier gibt es"* mit einer vierzeiligen Tabelle; die Einstiegsseite war seit
dem 11.10. bewacht, das README nicht — genau der Fall aus den Known pitfalls,
dieselbe Aussage in zwei Dokumenten mit einem Wächter nur über einem.
`test_das_readme_nennt_so_viele_dashboards_wie_es_gibt` hält Zahlwort,
Zeilenzahl **und** jeden Bretttitel gegen `BRETTER`. Drei Proben dagegen, alle
rot.

**Zahlen.** 1'973 → **2'080 Tests**, Standardlauf 1'865 → **1'961 **,
Referenzwächter **108 → 109**, Frischklon **1'868 der 1'961 ** — gemessen in
einem lokalen Klon des Branches. Der grösste Teil des Zuwachses sind keine
neuen Testfunktionen, sondern dieselben Wächter über mehr Kacheln: Drei
Bretter mit zusammen neun Tafeln kommen dazu, und sieben Wächter laufen je
Tafel. Gold 85,6 → **85,7 MB**,
serving 1,2 → **1,3 MB**, `releases` 433,7 → **795,8 MB** — zwei neue
Releases (`2026-10-14T14-33-03Z` und `2026-10-14T16-40-30Z`) sind
dazugekommen, die gepinnten bleiben unberührt. Neu gebaut, weil erzeugt:
`docs/feldkatalog.md`, `docs/intern/platzbedarf.md`, `docs/einstieg.html`,
`docs/referenz/`, der Einseiter und die Grössentabellen in beiden
Architekturdokumenten.

---

## 14.10.2026 · Die Abbilder kommen aus der CI (#151)

**Der Abbildbau ist kein Handwerk mehr.** Bis heute lief er auf dem
Entwicklungsrechner: bauen, schieben, Digest ablesen, Digest in die `.env` auf
`srv01` tragen — vier Handgriffe, beschrieben in `docs/storage-architektur.md`.
Drei davon macht jetzt [`.github/workflows/abbilder.yml`](../../.github/workflows/abbilder.yml).

**Der Grund ist die Plattform, nicht die Bequemlichkeit.** Der
Entwicklungsrechner ist ein arm64-Mac, `srv01` läuft auf x86-64. Ein ohne
`--platform linux/amd64` gebautes Abbild lässt sich anstandslos schieben und
scheitert erst dort beim Start mit `exec format error` — nach Bau, Schieben
und Holen. Als Flag ist das etwas, das man vergisst; auf `ubuntu-latest` ist
es die Maschine. Dazu kommt: gebaut wird aus einem frischen Klon auf einem
bekannten Commit, und `GIT_COMMIT` ist `github.sha` statt des Zustands
irgendeines Arbeitsbaums.

Der Workflow holt die geschobenen Abbilder **zurück** und prüft sie, statt
dem Bau zu glauben. Ein Schritt belegt damit dreierlei auf einmal: dass der
Digest in der Registry liegt, dass er sich holen lässt, und dass
`linux/amd64` drinsteht. Ein zweiter liest `GIT_COMMIT` aus dem laufenden
Container und hält es gegen `github.sha` — die Herkunftsangabe ist das
einzige, was ein Container über seinen Quellstand sagt, und eine falsche wäre
schlimmer als keine. Das Analyse-Abbild setzt per **Digest** auf dem
Strecken-Abbild auf, nicht per Marke: Zwischen den beiden Schritten liesse
sich eine Marke umhängen.

**Was er nicht tut: auf `srv01` schreiben.** Die beiden fertigen
`.env`-Zeilen stehen in der Job-Zusammenfassung, getragen werden sie von
Hand. Wer den Bau startet, soll auch entscheiden, wann der Stapel umgestellt
wird; ein Workflow mit Schreibzugriff auf den Server wäre ein zweiter Weg
hinein. `test_er_schreibt_nicht_auf_srv01` hält diese Grenze fest — fällt er,
ist das eine Entscheidung und kein Versehen.

**Kein Zeitplan, kein Anstoss auf Push.** Das Repository ist privat, Minuten
werden verrechnet, und am 1.10.2026 war das Budget nach acht Läufen weg
(Begründung in `tests.yml`). Nötig ist ein Abbildbau nur, wenn wirklich
umgestellt wird — also *Actions → Abbilder → Run workflow*.

Dazu nötig, einmalig und von Hand: **`GHCR_TOKEN` als Repository-Secret.**
Das eingebaute `GITHUB_TOKEN` darf nur Pakete des Repository-Eigentümers
schreiben, also unter `ghcr.io/artanmusollaj-ops`; der Namensraum
`ghcr.io/datenwerft` hängt am persönlichen Konto. Fehlt das Secret, bricht der
Workflow im ersten Schritt ab und sagt, was fehlt — derselbe Gedanke wie die
Vorprüfung aus #149.

`tests/test_abbilder_workflow.py` prüft die Form mit zwölf Wächtern. Zwei
Aussagen werden dabei **abgelesen statt getippt**: die Namen der
Abbildvariablen aus `.env.example`, die Namen der Abbilder aus
`docs/storage-architektur.md`. Elf Mutationsproben in einer Baumkopie — unter
anderem Plattformangabe entfernt, `BASIS` per Marke statt Digest, Anmeldung
mit `GITHUB_TOKEN`, `ssh srv01` eingebaut — wurden alle entdeckt.

**Zahlen.** 1'961 → **1'973 Tests** (zwölf neue), Standardlauf 1'853 →
**1'865**, Referenzwächter unverändert **108**. Frischklon **1'830 der
1'865** — gemessen in einem lokalen Klon des Branches, in dem `data/` nur die
vier `.gitkeep` trägt; alle zwölf neuen Wächter lesen Repository-Dateien und
laufen dort mit. Mitgezogen in README,
`ln2_konzept.md`, `architektur-ist-und-ziel.md`, `leistungsnachweise.md` und
dem Einseiter — zehn Stellen. Nicht mitgezogen, weil historisch: die
Zahlenzeile des Eintrags zu #149. Die Kommentare in `tests.yml` und
`datenlauf.yml` nennen weiterhin 1'415 von 1'496 Tests und 81 Wächter; sie
waren schon vorher überholt, kein Wächter erfasst sie, und sie bleiben hier
bewusst unangetastet.

---

## 14.10.2026 · Die dritte Route steht, und E5 ist bestätigt (#150)

**Die Tunnel-Route für `urbancrime-start` ist angelegt** — und sie brauchte
keine Änderung an Cloudflare Access. Von aussen gemessen:
`urbancrime-start.datenwerft.ch` löst auf und antwortet mit **302** auf
`homeinegg.cloudflareaccess.com`, dasselbe Anmeldetor wie
`urbancrime-kibana`. Das Muster `urbancrime-*` hat den Hostnamen mitgedeckt,
genau wie FR-22 es verspricht: *„Eine vergessene Access-Regel ist ein offener
Dienst; ein Muster lässt sich nicht vergessen."* Damit ist der dritte der vier
Posten unter „Was daneben einzurichten ist" erledigt; offen bleibt allein der
Elasticsearch-Datenträger für Restic.

Was die Messung **nicht** belegt, bleibt dasselbe wie am 9.10.: dass dahinter
etwas antwortet. Access greift **vor dem Ursprung** — eine 302 beweist
Cloudflare, DNS und die Anwendung, keinen laufenden Dienst. Der Stapel auf
`srv01` kennt den Dienst `start` noch nicht.

**E5 ist von Artan bestätigt** — Fallebene vorn, Tatebene sichtbar daneben,
mit der am 11.10. geschärften Begründung (Chicago erfasst je Fall nur das
schwerste Delikt, Detroit jedes). Damit fällt die Blockade für **FR-56**: Die
Fundstelle je Pflichtbestandteil hing daran, dass die kanonische Rate
feststeht.

**Zwei meiner eigenen Einträge waren veraltet, und einer liess einen
erledigten Posten offen aussehen.** FR-16 — die Kollision eines
Monatsersten-Montags mit dem Restic-Vollrestore — war schon behoben, als ich
die Zurückstellung schrieb: Commit `8b8ddb0` hatte den Volllauf auf das
Fenster Tag 8–14 gelegt, also auf den zweiten Montag, und das ist genau die
Abhilfe, die mein eigener Eintrag vorschlug. In der Review zu #145 habe ich
es bestätigt und dann versäumt, die Liste nachzuziehen. Christian hat darauf
hingewiesen.

**Ein Befund nebenbei: Die S3-Schlüssel dieses Rechners sind ungültig.** Beim
Versuch, die Release-Kennung des Serverlaufs selbst zu lesen, antwortete
SeaweedFS mit `InvalidAccessKeyId`. Das ist mehr als eine Unbequemlichkeit:
Im Hybridmodus wird gefunden, was lokal liegt, und **nicht** gefunden, was
nur auf SeaweedFS liegt — ohne dass es auffällt, weil der lokale Fund zuerst
kommt. Der „ferne" Zeiger, den `release.aktuell` meldete, war in Wahrheit der
lokale. Zu beheben in der ignorierten `.env` dieses Rechners.

**Was dieser Eintrag noch nicht sagt:** ob der Lauf vom 12.10. durchgelaufen
ist. Christian hat es gemeldet; der Beleg — die Release-Kennung, die er
gebaut hat — fehlt hier noch, und ohne ihn bleiben die drei Stellen mit
„Einrichtung, kein Nachweis" stehen.

---

## 14.10.2026 · Der Lauf fragt zuerst, ob er durchlaufen kann (#149)

**Eine Zusage, die nur auf dem Papier stand.** `docker-compose.srv01.yml`
versprach in seinem Kopf: *„Eine Variable, die dort fehlt, wird nicht in den
Container gegeben — und `CENSUS_API_KEY` fällt dann **vor dem Lauf** auf,
nicht bei Stufe 5 von 14 (FR-19)."* Am 12.10.2026 feuerte der wöchentliche
Anstoss zum ersten Mal und widerlegte den Satz: Er brach nach rund einer
halben Stunde ab, und zwar genau an diesem Schlüssel. Chicago und Detroit
waren da vollständig geladen, nach SeaweedFS publiziert und die lokalen
Arbeitskopien entfernt.

**Warum die Prüfung nicht griff.** Der Volllauf in `srv01-datenlauf.sh` ruft
die Pipelines **einzeln** auf — Chicago, Detroit, TIGER, ACS, NOAA — und erst
danach `run_all --ohne-ingestion`. Die Schlüsselprüfung sitzt dort, wo der
Schlüssel gebraucht wird: in `census_pipeline.download_acs`. Eine Vorprüfung
über alle Stufen gab es nirgends; in `run_all` ebenso wenig.

**`orchestration.vorpruefung`** ist sie jetzt, als erste Zeile des Datenlaufs.
Sie lädt nichts und schreibt nichts — sie beantwortet eine Frage: *Kann
dieser Lauf durchlaufen?* Zwei Dinge prüft sie, und beide über vorhandenen
Code statt über eine eigene Liste: den Namen des Pflichtschlüssels liest sie
aus `download_acs.KEY_VARIABLE`, und die Ablage baut sie einmal über
`storage.load()` — das prüft von sich aus `S3_ACCESS_KEY`, `S3_SECRET_KEY`
und den Bucket, sobald der Modus sie braucht. Eine zweite Liste wäre die, die
veraltet, sobald eine Quelle dazukommt.

**Dieselbe Sicht wie die Pipeline.** `download_acs` ruft
`load_dotenv(find_dotenv(usecwd=True))` und liest danach `os.getenv`; die
Vorprüfung tut es ebenso. Fände sie den Schlüssel nur in der Umgebung,
meldete sie auf einem Entwicklungsrechner eine Lücke, die der Lauf gar nicht
hat — und man lernte, sie zu übergehen. Im Container gibt es keine `.env`;
dort füllt Compose die Umgebung aus der ignorierten `.env` des Stapels. Beide
Wege enden an derselben Stelle.

**`SOCRATA_APP_TOKEN` bleibt optional.** `download_chicago` nimmt ihn mit
`os.getenv(...) or None` — ohne ihn antwortet die Quelle weiter, nur mit
engeren Grenzen. Daran einen Lauf scheitern zu lassen wäre strenger als die
Wirklichkeit; ihn zu verschweigen auch, denn eine Drosselung sieht später aus
wie ein Netzproblem. Die Vorprüfung nennt ihn als Hinweis.

**Der wichtigste Test hält eine Reihenfolge, keinen Rückgabewert.** Der Wert
dieser Prüfung liegt nicht darin, *dass* sie fehlende Schlüssel findet — das
tat `census_pipeline` schon —, sondern *wann*.
`test_die_vorpruefung_steht_vor_jeder_ingestion` hält sie vor dem ersten
Ladeaufruf. Nachgemessen: Verschiebt man sie ans Ende, fällt er; entfernt man
sie, ebenso. Dazu drei weitere Proben — der Schlüsselname getippt statt
gelesen, und ein leerer Wert als gesetzt gezählt. Alle vier fallen.

**Ein Test übersprang sich zuerst selbst.** Die Probe auf die Fehlermeldung
lief im Projektverzeichnis, fand dort die `.env` mit dem Schlüssel und
übersprang sich. Das ist genau das, was der Wächter über die Messung vom
9.10. als wertlos benennt. Sie läuft jetzt in einem leeren Verzeichnis und
besteht auf dem Rückgabewert 1.

**Zahlen.** 1'953 → **1'961 Tests** (acht neue), Standardlauf 1'845 →
**1'853**, Referenzwächter unverändert **108**. Frischklon **1'818 der
1'853** — gemessen in einem Klon ohne `data/`. Die Architekturbilder und
`docs/referenz/` sind neu gebaut: Ein Modul mehr in `orchestration` ändert
den Importgraphen.

---

## 12.10.2026 · Die Einstiegsseite steht hinter Access — und wird ausgeliefert (#148)

**Was fehlte.** `docs/einstieg.html` gibt es seit dem 2.10.2026: Zeitraum,
Release-Kennung, Zeilen- und Spaltenzahlen, die Kennzahlen beider Städte samt
Rate je 1'000, die Güteziffern gegen die Schwellen des Publish-Gates — alles
beim Erzeugen gemessen, keine Zahl abgeschrieben. Erreichbar war sie für
niemanden, der das Repository nicht hat. FR-31 verlangt die Seite; ausgeliefert
hat sie nichts.

**Drei Entscheidungen, und keine davon ist kosmetisch.**

* **Nichts ist öffentlich.** Die Seite liegt hinter derselben
  Access-Anwendung wie Kibana und Jupyter, unter
  `urbancrime-start.datenwerft.ch`. `urbancrime.datenwerft.ch` bleibt
  unbesetzt: Es ist der **einzige** Hostname, den das Muster `urbancrime-*`
  nicht deckt, und damit der einzige, den die eine Access-Anwendung nicht
  schützt.
* **Der Dauerbetrieb wird von zwei auf drei Dienste erweitert.** Was
  erreichbar sein soll, muss laufen, wenn jemand die Adresse aufruft. Die
  Rechnung von FR-13 trägt das: 2'848 MiB dauernd plus 1'280 MiB für das
  grössere Zeitweilige sind **4'128** von 4'325 gemessen verfügbaren MiB (plus
  792 MiB aus dem gedeckelten cadvisor). Der Test, der bis heute „genau
  Elasticsearch und Kibana" sagte, sagt jetzt drei Dienste **und ihren Grund** —
  die Entscheidung steht an der Stelle, an der sie bricht, wenn jemand einen
  vierten dazulegt.
* **Die Admin-Konsole ist ein benannter Platzhalter.** Sie steht als fünfte
  Karte auf der Seite, mit dem vorgesehenen Namen `urbancrime-admin` und
  **ohne Verweis**. Ein Knopf auf einen Hostnamen ohne Route sieht aus wie
  eine Auskunft.

**Der Erzeuger ist umgezogen: `tools/build_einstieg.py` →
`src/crime/serving/build_einstieg.py`.** Nicht aus Ordnungsliebe, sondern
weil `.dockerignore` `tools/` aus dem Baukontext hält — im Abbild gab es das
Modul nicht, und die Seite muss **im Container** entstehen, aus dem Release,
das auf `srv01` wirklich liegt, und nicht aus dem des letzten Checkouts.
Aufgerufen wird es jetzt wie `build_kibana`, `load_elasticsearch` und
`pruefe_stand`: `python -m serving.build_einstieg`. Nachgezogen sind
`docs/README.md`, der Wächter über die Generatorenzahl (**zehn → neun** unter
`tools/`, das Architekturbild neu gebaut) und die Code-Referenz, die seither
eine Seite mehr trägt.

**Zwei Dinge sind beim Umzug aufgefallen, die unter `tools/` keiner sah.** Der
Erzeuger reichte `args.data_root` ungefiltert weiter statt durch `for_root` —
eine Regel, die nur für `src/` gilt und die ein Test dort sofort einforderte;
im `s3`-Modus wäre die Vorgabe falsch gewesen. Und seine beiden
Pfadkonstanten standen als absolute Pfade dieses Rechners in der erzeugten
Code-Referenz; sie werden jetzt beim Aufruf aufgelöst.

**Vier Zugänge statt zwei, und die Adressen sind umschaltbar.** Dazu kommen
Jupyter (lesend, auf dem Release) und die künftige Admin-Konsole; `--adressen
server` setzt `urbancrime-<dienst>.datenwerft.ch` anstelle von `localhost`.
**Elasticsearch bekommt in der Serverfassung keinen Knopf** — es ist nach
FR-11 bewusst nicht geroutet, und ein Verweis auf `localhost:19200` landete im
Rechner des Lesenden. Die Serverfassung trägt auch keine relativen Verweise
mehr: Ausgeliefert wird genau eine Datei, und `referenz/index.html` wäre dort
ein 404.

**Woher die Datei kommt, ist die zweite Weiche.** Ein Bind-Mount des
Repositorys zeigte das Release des letzten `git pull` und wäre im Serverstapel
der einzige Einhängepunkt seiner Art. Der Weg ist derselbe wie bei
`arbeitsdaten`: Der Stapellauf schreibt in einen benannten Datenträger, nginx
liest ihn mit `:ro`. Ein **eigener** Datenträger, weil nginx aus seiner Wurzel
alles ausliefert, was darin liegt, und `arbeitsdaten` den ganzen Arbeitsraum
samt Release trägt. Geschrieben wird die Seite im Datenlauf nach
`holen aktuell --einsetzen` und vor `pruefe_stand`.

**Ein `:ro`-Mount schützt den Datenträger nicht vor dem Abbild.** Am
laufenden Docker nachgestellt: Ein leerer benannter Datenträger wird beim
ersten Start **aus dem Abbild befüllt**, und das `:ro` auf der lesenden Seite
verhindert das nicht. Danach liegen nginx' eigene `index.html` (896 Bytes,
*Welcome to nginx!*) und `50x.html` darin, und `curl -fs` antwortet mit
**HTTP 200** — ein Healthcheck darauf hätte den Dienst gesund gemeldet,
während er hinter Access die Willkommensseite von nginx auslieferte. Zwei
Konsequenzen: Der Healthcheck greift nach einem **Kennzeichen unserer Seite**
(`serving.build_einstieg` aus ihrer Fusszeile), und der Datenlauf **leert den
Datenträger**, bevor er schreibt — sonst bliebe `50x.html` auch danach liegen.
Beides hält je ein Wächter.

**Was das nicht ist: ein Nachweis.** Der Dienst steht in der Beschreibung.
Seine Tunnel-Route ist am 12.10.2026 nicht angelegt, der Stapel auf `srv01`
kennt ihn nicht, und ohne Datenlauf trägt der Datenträger keine Seite von
uns — der Dienst ist dann `unhealthy` und behauptet nichts. Unter „Was daneben
einzurichten ist" steht damit ein Posten mehr offen als gestern.

**Zahlen.** 1'942 → **1'953 Tests** (elf neue: die vier Zugänge gegen die
Liste im Erzeuger *und* gegen die abgelegte Seite, die Kennzeichnung der
Admin-Konsole, kein Verweis ins Leere je Fassung, das Hostnamenmuster samt
Jupyters Portzahl, die benannte Fassung, der Satz auf der Jupyter-Karte, dazu
drei über Datenträger und Healthcheck und zwei über den Aufruf im
Datenlauf), Standardlauf 1'834 → **1'845**, frischer Klon 1'799 → **1'810**,
Referenzwächter unverändert **108**, alle grün. **Keine Zahl der Abgabe
bewegt sich** — die Seite zeigt dieselben Werte wie vorher, nur an einem Ort
mehr.

---

## 11.10.2026 · Warum die Fallebene vorn steht, und zwar schärfer (#147)

**Eine Begründung, die nicht trug.** E5 steht seit dem 5.10.2026 (Fallebene
vorn, Tatebene daneben), begründet mit dem gemeinsamen amtlichen Massstab.
Christian hat am 11.10. den schärferen Grund genannt: **Chicago erfasst je
Fall nur das schwerste Delikt, Detroit jedes.** Ein Vergleich auf der
Tatebene stellt damit Detroits vollständige Anklagen gegen eine Chicagoer
Zahl, die nie alle Delikte enthielt — er misst den **Erfassungsunterschied
mit**, nicht die Kriminalität.

**Nachgemessen, und das Projekt wusste es schon.** `docs/feldkatalog.md:50`
sagt es seit Vertrag 6 wörtlich: *„Chicago führt je Vorfall ein Delikt,
Detroit jedes; wer auf Chicagos Zählweise vergleicht, filtert hierauf."* Die
Zahlen dazu, über die sechs Jahrgänge: Die Hierarchieregel verwirft in
Chicago **178** Taten (0,013 %), in Detroit **24'854** (5,3 %) — Faktor 400.
Für 2024 allein sind es 1,0001 Taten je Vorfall in Chicago gegen 1,0678 in
Detroit, und `event_id` ist bei beiden Städten vollständig besetzt, die Zahl
ist also kein Artefakt eines fehlenden Schlüssels.

**Was sich daraus ändert.** Die Tatebene ist damit nicht die gleichwertige
zweite Lesart, sondern die schiefe — und drei Stellen sagten das Gegenteil
oder zu wenig:

* Der Vorbehalt auf den Ratenkacheln sagte nur, die Abgabedokumente führten
  die Tatebene. Jetzt nennt er den Erfassungsunterschied, und der Wächter
  verlangt die beiden tragenden Wörter (`schwerste`, `jedes`) statt nur die
  Begriffe Tat- und Fallebene. Drei Mutationsproben fallen: die Begründung
  auf die schwache zurückgedreht, und jedes der beiden Wörter einzeln
  entfernt.
* `zaehlperspektiven.md` 1 sagte, beide Spalten stünden nebeneinander,
  „statt dass eine gewinnt". Das gilt **innerhalb** einer Stadt; zwischen
  den Städten nicht, und das steht jetzt dort.
* E5 im PRD trägt die schärfere Begründung nach.

**Keine Zahl bewegt sich.** Die Entscheidung ist dieselbe wie am 5.10.; nur
ihr Grund ist ein anderer und ein besserer. Artans Bestätigung steht weiter
aus — FR-56 ist seins.

**Dreimal falsch herum im Raum gestanden.** Die Prämisse „Chicago kennt nur
die Fallebene" ist in dieser Sitzung dreimal aufgetaucht, und ich habe sie
zweimal als falsch bezeichnet. Für die *Zeilenkörnung* stimmte das — Chicago
liefert eine Zeile je Delikt —, für den *Inhalt* nicht: Die Zeile trägt
bereits nur das schwerste Delikt des Falls. Die Korrektur ging also an der
Sache vorbei.

---

## 11.10.2026 · Die Rate je 1'000 steht im Dashboard (#146)

**Was fehlte.** Kibana trug drei Bretter und vierzehn Kacheln — und **keine
Rate je 1'000 Einwohner**. Die Beschreibung des Überblicks sagte das selbst
(*„steht in der DuckDB-Auswertung, nicht hier"*), während
`test_die_rate_je_1000_einwohner_ist_aus_elasticsearch_allein_rechenbar` seit
dem 5.10. das Gegenteil zusicherte. Eine der beiden Aussagen musste fallen;
gefallen ist die Beschreibung. Es gibt jetzt ein **viertes Brett, „Raten je
1'000"**, mit drei Kacheln: Rate je Stadt, die zwanzig höchsten Raten je
Tract, und die Tracts ohne Einwohner.

**Gerechnet wird in der Kachel, nicht vorberechnet.** Über ES|QL und
`LOOKUP JOIN`: `fact_offense` liefert den Zähler, `dim_tract_acs` den Nenner,
beides in einer Abfrage. Am 11.10.2026 gegen Elasticsearch 8.19.22 gemessen —
Chicago 251'517 / 2'661'953 / **94,5**, Detroit 84'987 / 638'635 / **133,1**,
zeichengleich mit `ln2_konzept.md`. Auf Fallebene: Detroit **124,6**, Chicago
unverändert 94,5.

Damit fällt auch die Aussage *„Elasticsearch kennt keinen Join"* — sie stand
im Kopf von `load_elasticsearch` und in `architektur-ist-und-ziel.md` und
stimmt seit 8.19 nicht mehr. Nachgezogen; `storage-architektur.md` traf die
Aussage nie.

**Vier Bedingungen, jede einzeln nachgewiesen.**

1. Der Nennerindex braucht `index.mode: lookup`. Ohne ihn antwortet
   Elasticsearch mit *„Lookup Join requires a single lookup mode index"* —
   und zwar beim **Öffnen** der Kachel, nicht beim Laden. Der Modus ist
   deshalb am `Index` entschieden (`nachschlag=True`) und wird nicht aus dem
   Namen geraten; `Abfrage.__post_init__` liest ihn und bricht beim Bauen ab.
2. `LOOKUP JOIN` verbindet nur **gleichnamige** Felder — daher
   `RENAME tract_geoid AS geoid`.
3. Es verbindet über **ein** Feld. Vier ACS-Vintages liegen im Nennerindex,
   also kommen vier Zeilen je Tat zurück. Ohne
   `WHERE vintage == population_vintage` danach wird jede Tat vervierfacht:
   **356,1 statt 94,5**.
4. `MAX(population)` je `(Stadt, Tract)` **vor** dem Summieren. `SUM` an
   dieser Stelle ist der stille Fehler — der Nenner wächst um den Faktor
   „Delikte je Tract", und die Rate fällt auf **0,3**.

**Keiner der drei Fehlerwege wirft.** Alle liefern eine Zahl, die man
hinschreiben kann: ×4 beim Vintage, ×Delikte-je-Tract beim `SUM`, ×6 beim
fehlenden Jahresfilter (500,7 — die Zahl, die nichts bedeutet). Ein Wächter,
der nur den richtigen Fall prüft, hätte alle drei durchgelassen. Deshalb
stehen in `tests/serving/test_rate_im_dashboard.py` neben dem Abgleich **zwei
Gegenproben**: Sie stellen die Abfrage ohne Vintage-Filter und mit `SUM` und
bestehen darauf, dass dabei eine **falsche** Zahl herauskommt. Kommt dieselbe
heraus, trägt die Bedingung nichts mehr, und der Wächter daneben beweist
nichts.

**Die Brücke, die bisher unbewacht war.** `test_abgabedokumente.py` hielt die
Rate der Dokumente gegen `gold_pipeline.raten_je_stadt`,
`test_build_kibana.py` hielt jede Kachel dagegen, dass überhaupt etwas
zurückkommt — dazwischen lag nichts. Das Dashboard hätte eine andere Zahl
zeigen können als die Abgabe, und aufgefallen wäre es erst jemandem, der
beide nebeneinander liest. Der neue Referenzstand-Wächter stellt **die
Abfrage der Kachel** und hält ihr Ergebnis gegen dieselbe DuckDB-Abfrage,
aus der die Dokumente ihre Zahlen beziehen (Toleranz 0,05).

**Fallebene vorn, Tatebene daneben — und die Abweichung steht auf der
Kachel.** Das Dashboard folgt E5 (Entscheid 5.10.2026). Die Abgabedokumente
führen bis auf Weiteres die **Tatebene** als kanonische Rate: `eine-zahl.md`
trägt 94,5 im Titel, `test_eine_zahl.py` prüft genau das. Für Chicago ist das
dieselbe Zahl, für Detroit **133,1 gegen 124,6**. Dass die Dokumente
nachziehen müssen, bewegt die zentrale Zahl des Projekts in sechs Dokumenten
und mehreren Referenzwächtern — das gehört einzeln entschieden und steht als
eigenes Stück in `deferred-work.md`. Bis dahin **sagt die Kachel es selbst**,
statt es zu verschweigen.

**FR-27 ist halb erfüllt, und das steht so da.** Jede neue Kachel nennt
Frage, Nenner und Ausschlüsse, eine Rate zusätzlich ihr Jahr — erzwungen in
`Tafel.__post_init__`, nicht als gute Absicht. Für die vierzehn vorhandenen
Kacheln sind die Angaben zurückgestellt (reine Zählungen und Anteile, wo ein
fehlender Nenner weniger irreführt). Genannt werden Spalten und Gründe, keine
Zahlen: Eine Zahl im Kacheltext wäre eine, die beim nächsten Release niemand
nachmisst.

**Was die Rate nicht sagt.** Tracts ohne Einwohner bekommen keine Rate,
sondern eine eigene Kachel — Chicago 3 Tracts mit 1'447 Taten, Detroit 7 mit
361. Und die Spitze der Tract-Liste ist kein Wohnrisiko: Chicagos höchster
Tract kommt auf 541,4, und das sind Innenstadt-Tracts mit wenigen Bewohnern
und viel Tagesbevölkerung („Tatort ist nicht Wohnort"). Der Vorbehalt steht
als Ausschluss an der Kachel.

**Die Kachel je Tract war unbewacht, und das fiel erst bei der Matrixprüfung
auf.** Der Brückenwächter hielt die Stadtrate gegen `raten_je_stadt` — die
Rate **je Tract** aber gegen nichts. Zwei Mutationsproben belegen es: Wurde
nur in dieser einen Abfrage `MAX` zu `SUM`, blieb alles grün; verschwand
`population > 0` daraus, ebenso. Dabei wird genau diese Kachel fotografiert
und landet in `docs/bilder/` — sie ist eine veröffentlichte Zahl wie die
Stadtrate.

Geschlossen ist das mit `gold_pipeline.raten_je_tract`, dem Gegenstück zu
`raten_je_stadt` eine Ebene tiefer, und drei Wächtern darauf: dieselbe Zahl
je Tract wie aus Parquet, kein Tract ohne Einwohner in der Ratenkachel, und
die Gegenprobe, dass ohne `population > 0` wirklich ein unbewohnter Tract
hereinkommt. Verglichen wird **je Tract** statt der Reihe nach — bei gleichen
Raten dürfen DuckDB und Elasticsearch verschiedene Zwanzig wählen, ohne dass
einer falsch rechnet; dass es die höchsten sind, prüft der zweite Teil
(kein Tract aus Gold liegt über dem kleinsten gezeigten). Die Abfrage liegt
in `gold_pipeline` und nicht im Wächter, aus demselben Grund wie
`raten_je_stadt`: Eine Kopie im Test könnte mit der Kachel gemeinsam falsch
sein.

**Eine Mutationsprobe traf einen Kommentar.** Beim Absichern blieb „`MAX` →
`SUM`" grün, und es sah nach einer Lücke im Wächter aus. Das Suchmuster hatte
aber die erste Fundstelle erwischt — die Bedingung 4 im Kommentar über den
Abfragen —, nicht die Abfrage selbst. Vierte Probe dieser Sitzung, die nicht
der Wächter war, sondern ich. Eine grüne Probe ist erst dann ein Befund,
wenn die Probe geprüft ist.

**Zahlen.** 1'882 → **1'942 Tests** (60 neue: die Form der ES|QL-Tafel, die
FR-27-Pflichten samt dem Beleg jedes Ausschlusses in der eigenen Abfrage, der
Lookup-Modus, die Brücke und ihre Gegenproben, die Brettzahl der
Einstiegsseite),
Standardlauf 1'780 → **1'834**, Referenzwächter 102 → **108**. Frischklon
**1'799 der 1'834**, 35 übersprungen — in einer Kopie des Arbeitsbaums ohne
`data/` gemessen. Kein Vertragssprung, keine Daten angefasst, keine Tabelle
und keine Spalte neu. **Nachgebaut:** `docs/referenz/`, die
Architekturbilder (`serving` benutzt jetzt `gold_pipeline` — 27 → 28 Kanten),
`docs/einstieg.html` und die vier Dashboard-Bilder.

**Drei Nachbesserungen aus der Review, alle derselben Art.** Erstens teilten
sich die drei Ratenkacheln ein Ausschluss-Tupel, und die Stadtkachel führte
darin *„Tracts ohne Einwohner"*, obwohl `RATE_JE_STADT` sie mitzählt — 1'447
Chicagoer und 361 Detroiter Taten. Die **Zahl** war richtig (`raten_je_stadt`
zählt ebenso, nur deshalb ist die Brücke grün), der **Text** war falsch.
Jeder Ausschluss trägt jetzt den Beleg, an dem die Abfrage ihn vollzieht, und
`Tafel.__post_init__` sucht ihn dort; ein geteiltes Tupel oder ein
Positionsschnitt daraus gibt es nicht mehr. Zweitens las der Wächter über den
Lookup-Modus nur `LOOKUP JOIN` in Grossbuchstaben — `lookup join` kommt in
ES|QL durch und wurde stillschweigend nicht geprüft. Drittens sagte
`tools/build_einstieg.py` *„Drei Bretter"* und *„Was Elasticsearch nicht kann:
Tat und Nenner in einer Abfrage verbinden"*; beides steht erzeugt in
`docs/einstieg.html`, und der Test hielt die Datei gegen ihren Generator —
beide sagten dasselbe Falsche. Die Brettzahl kommt jetzt aus `BRETTER`, und
ein Wächter hält sie dagegen.

**Der E5-Hinweis steht an der Kachel, nicht nur am Brett.** Wer eine Kachel
einzeln öffnet, sieht die Brettbeschreibung nicht. Er liegt deshalb als
*Vorbehalt* an jeder Ratenkachel — getrennt von den Ausschlüssen, weil ein
Vorbehalt keinen Beleg in der Abfrage haben kann. Ohne Zahlen: 133,1 und
124,6 im Fliesstext hätte kein Wächter erreicht, und die Kachel stellt diese
Regel zwanzig Zeilen weiter oben selbst auf.

**Kibanas Warnung „Your data is not secure" verdeckte eine veröffentlichte
Zahl.** Im Bild der Ratenkacheln lag das Hinweisfeld über Detroits „Taten
darin" (361). Ein versioniertes Artefakt mit einer unlesbaren Zahl ist
schlimmer als keines. `docker-compose.yml` setzt deshalb
`XPACK_SECURITY_SHOWINSECURECLUSTERWARNING: "false"` — das „Don't show again"
der Warnung liegt nur im localStorage des jeweiligen Browsers und hätte den
nächsten Lauf nicht erreicht.

**Ein Index nimmt `index.mode` nicht nachträglich an.** Wer `dim_tract_acs`
vor dieser Änderung geladen hat, hat ihn im Modus `standard`, und die
Rate-Kacheln bleiben leer, ohne dass irgendetwas rot wird — der Ladelauf ist
ja längst durch. Abhilfe: Index löschen und
`python -m serving.load_elasticsearch` neu laufen lassen.
`test_der_nennerindex_laeuft_wirklich_im_lookup_modus` hält den laufenden
Dienst dagegen.

## 11.10.2026 · Der Betrieb ist aufgenommen, der Nachweis fehlt noch (#144, #145)

**Abgelesen auf `srv01`, nicht gemeldet bekommen.** `docker compose ps` am
11.10.2026: Elasticsearch, Kibana und Jupyter laufen, alle drei `healthy`,
seit zwei bis drei Tagen. Die `.env` des Stapels trägt für beide Abbilder
einen SHA-256-Digest, und beide sind **zeichengleich** mit denen, die am
8.10.2026 hier gebaut und gemessen wurden (`0fc9c6ab…6201a5` für die Strecke,
`25b05b82…1847de` für die Analyse). Damit ist die Kette geschlossen, die FR-3
verlangt: hier gebaut, Digest gemessen, genau dieser Digest läuft dort — nicht
„nach Möglichkeit gepinnt", sondern gepinnt und nachgeprüft.

`crontab -l` zeigt einen Zeitplan: montags 04:30, `flock --wait 21600` gegen
Überlappung. Die gelesene Serverfassung von `docker/srv01-datenlauf.sh` und
der Crontab sind nun versioniert. Der Verteiler fährt den ersten Montag als
Delta, den zweiten voll, den dritten und vierten wieder als Delta und lässt
einen fünften aus. Der Volllauf lag zuerst auf dem ersten Montag; fällt der
Monatserste auf einen Montag, kollidiert er dann mit dem Restic-Vollrestore um
05:00. Die Verschiebung auf den zweiten Montag trennt die beiden schweren
Läufe, ohne den Wochenrhythmus oder die Uhrzeit zu ändern.

**Was der Zeitplan nicht ist: ein Nachweis.** `logs/scheduled-pipeline.log`
existiert nicht. Der Crontab schreibt mit `>>` hinein — die Datei entstünde
also beim ersten Lauf auch dann, wenn er scheitert. Also hat er **noch nie
gefeuert**; der Stapel ist drei Tage alt, der letzte Montag war der 5.10. und
lag davor, und der erste Termin ist der **12.10.2026**. Bis zum ersten grünen
Lauf gilt deshalb dieselbe Elle wie für den Datenlauf in GitHub Actions seit
dem 13.9.: **eine Einrichtung, kein Nachweis.**

Ebenso unbekannt bleibt, ob die Strecke dort je durchgelaufen ist. Sie liegt
hinter einem `profiles:`-Schlüssel und läuft als `--rm`, hinterlässt also
auch in `docker compose ps --all` keinen Container. Das ist keine Schwäche der
Beschreibung, sondern die Folge davon, dass ein Stapellauf kein Dienst ist.

**Teil B hat seine Zusage gewechselt, nicht aufgeweicht.** Bis zum 6.10. stand
dort „Nichts in diesem Teil ist gebaut" — erst ohne, dann mit einer, dann mit
vier Ausnahmen. Mit dem fünften Baustein wäre der Satz eine Lüge mit fünf
Ausnahmen geworden. An seiner Stelle steht jetzt das Umgekehrte: **Jeder
Baustein sagt selbst, ob er gebaut ist, seit wann, und was ihn belegt; was
kein Datum trägt, ist Plan.** Der Wächter prüft entsprechend nicht mehr einen
Verneinungssatz, sondern dass jeder aufgezählte Baustein ein Datum nennt —
eine Aufzählung ohne Datum wäre das alte Problem in neuer Form. Dasselbe im
Einseiter: „nichts davon ist gebaut" heisst jetzt „teils gebaut, je Baustein
datiert".

Der Unterschied, auf dem dieses Projekt besteht, bleibt damit erhalten. Er ist
nur verschoben — nicht mehr *Beschreibung gegen Betrieb*, sondern
**Einrichtung gegen Nachweis**.

**Acht Aussagen in sechs Dokumenten gedreht**, keine davon über den Beleg
hinaus: „kein Server, kein Dienst, der ständig läuft" (Teil A), „kein
Zeitplan" (zweimal), „auf `srv01` läuft nichts davon", „der Stapel ist nicht
gestartet", „Gestartet ist sie nirgends" (README, am 9.10. selbst so
geschrieben), „Nichts startet den Lauf von selbst" (Konzept 5.3) und „was
fehlt, ist der Betrieb darum herum" (Ausblick). Stehen geblieben ist alles,
was den fehlenden Nachweis betrifft, und der vierte Posten unter „Was daneben
einzurichten ist" — der Elasticsearch-Datenträger für Restic. Der ist am
11.10. **nicht geprüft** worden: `config/srv01.yaml` liegt in der
srv01-Infrastruktur, nicht in diesem Repository, und meine Pfadangabe war
falsch. Ungeprüft ist nicht widerlegt.

**Elasticsearch stand auf dem Server drei Tage falsch.** `docker compose ps`
zeigte **8.15.0**, während der Entwicklungsstapel seit #137 (7.10.) auf
**8.19.22** läuft. Die Serverfassung trägt als Kommentar die Zusage *„Dieselbe
Fassung wie in der Entwicklungsfassung. Ein Index, der hier anders gebaut wird
als dort, wäre kein Beleg mehr für das, was auf dem Entwicklungsrechner
geprüft wurde."* — gehalten hat sie niemand, denn #137 hob nur die eine Datei.
Die Folge ist nicht kosmetisch: **`LOOKUP JOIN` gibt es erst ab 8.19**, und
ohne es braucht jede Verbundauswertung eine vorverbundene Tabelle in
`serving/` — es entscheidet also, wie Welle 4 überhaupt gebaut werden kann.
Beide Dienste stehen jetzt auf 8.19.22, und
`test_beide_fassungen_binden_dieselbe_elastic_version` hält die Zusage, die
drei Tage nur als Kommentar dastand. Der Sprung innerhalb der Hauptversion 8
verlangt keine Neuindizierung; im Zweifel lädt
`python -m serving.load_elasticsearch` jeden Index aus dem Release neu.

**Zwei Befunde ohne Abhilfe, beide festgehalten.** Erstens liegt
`docker/srv01-datenlauf.sh` — das Skript, das der Zeitplan aufruft — **nicht
im Repository** und wird in keinem Dokument erwähnt. FR-15 hängt damit an
einem Artefakt, das hier niemand prüfen und kein Wächter erfassen kann.
Zweitens hat **FR-16** einen Fall, der kollidieren kann: Fällt der
Monatserste auf einen Montag, ist es der erste Montag und damit ein
*Voll*lauf um 04:30 — während FR-16 für 05:00 den Vollrestore nennt und
`flock` sechs Stunden Sperrfrist erlaubt. Ein bis zwei Monate im Jahr, und
genau der schwerste Lauf.

**Eine dritte Falle beim Bewachen von Prosa.** Nach Fettschrift und
Zeilenumbruch kam der **Zitatblock**: Die Stelle im README steht in einem
`>`-Block, und aus `von aussen\n> gemessen` wurde beim Normalisieren
`von aussen > gemessen` — die Suche fand nichts, und der Wächter meldete eine
Lücke, die es nicht gab. `flach()` entfernt jetzt auch die Zitatzeichen. Alle
drei Fallen stehen im Docstring, weil jede einzeln zugeschnappt ist.

**Die Tests hielten den Text des Skripts, nicht seine Aufrufe.** Die
Verteilung über acht Monatstage, die Crontab-Zeile und die Reihenfolge der
Abschlussschritte sind bewacht — nicht aber, ob die zehn Module und die acht
Flaggen, die das Skript aufruft, überhaupt existieren. Eine Umbenennung in
einem `arguments()` hätte den Montagslauf getötet und keinen Testlauf: genau
die Falle, die `AGENTS.md` für die Notebooks nennt, *„brechen still und fallen
erst beim Ausführen auf — und ausgeführt werden sie nur im wöchentlichen
Datenlauf"*. Dazugekommen sind deshalb zwei Wächter, die die Aufrufe **aus dem
Skript lesen** statt sie in einer Liste zu führen, und jedes Modul mit
`--help` im Unterprozess prüfen. Das läuft ohne Netz und ohne Schlüssel, weil
argparse vor jeder Arbeit abbricht. Von Hand nachgeprüft war am 11.10. alles
vorhanden: `--full`, `--mode`, `--years`, `--auslieferung`, `--vintage`,
`--ohne-ingestion`, `--jahre`, `--einsetzen`; auch `release holen aktuell` ist
richtig, denn `kennung` hat `default="aktuell"`.

**Eine Mutationsprobe in einer Kopie prüft keinen Quellcode.** Beim Absichern
dieser beiden Wächter blieb die Probe „Flagge im Code entfernt" grün, und es
sah nach einem Loch aus. Die Ursache war die Probe: Das Paket ist editierbar
installiert, `python -m orchestration.run_all` löst also auf
`src/crime/` des **Originals** auf, nicht der Kopie — der veränderte
Quellcode wurde nie importiert. Mit `PYTHONPATH` auf die Kopie fällt die Probe
wie erwartet. Dokumentenproben sind davon nicht betroffen, weil die Tests ihre
Dateien über `Path(__file__).parents[1]` lesen und das in der Kopie auch die
Kopie ist. Das ist das Geschwister der bekannten Falle *„Reproduzierbarkeit
nie in einem Prozess prüfen"*: Die Umgebung, in der ein Wächter läuft,
entscheidet mit, was er überhaupt sehen kann.

**Ein Eintrag, zwei Pull Requests.** Diese Arbeit ging in zwei Teilen
hinaus — #144 brachte den Betriebsstand, #145 die Wächter über den Serverlauf
—, und sie steht hier in **einem** Eintrag: Zwei Einträge für einen Vorgang
desselben Tages wären schlechter zu lesen. Die Herkunftsprüfung in
`test_aenderungen.py` liess bisher nur **eine** Nummer zu und fiel darüber;
sie nimmt jetzt mehrere, und die drei Stellen, die Nummern lasen, gehen über
einen gemeinsamen Leser. Eine erfundene Nummer bleibt dabei verboten — die
Mutationsprobe mit einer zusätzlichen `#999` fällt.

Dabei kam eine vorbestehende Grenze zum Vorschein: Die Lückenprüfung rechnet
`range(min, max + 1)`, also ist eine fehlende **höchste** Nummer unsichtbar,
bis der nächste Pull Request einen Eintrag bekommt. Der Defekt ist „einen
Pull Request zu spät", nicht „nie"; in `deferred-work.md` festgehalten, weil
er sich ohne eine Angabe von aussen nicht schliessen lässt — und genau die
gibt es in CI nicht.

**Zahlen über den ganzen Tag.** 1'862 → **1'882 Tests**, Standardlauf
1'760 → **1'780**, Referenzwächter unverändert **102**. Die zwanzig neuen
verteilen sich so: acht aus der ersten Hälfte des Tages — sieben in
`test_betriebsstand.py`, einer der Versionswächter —, zehn aus
`test_srv01_datenlauf.py` (die Verteilung über acht Monatstage, der Crontab
und die Reihenfolge der Abschlussschritte) und zwei aus den beiden Wächtern
über Modulpfade und Flaggen. Frischklon **1'745 der 1'780**, 35
übersprungen — **gemessen** in einem `git clone` dieses Stands ohne `data/`,
nicht fortgeschrieben. Keine Datenzahl bewegt sich.

---

## 09.10.2026 · Zugang und Anmeldung stehen — gemessen, nicht gemeldet (#143)

**Die Messung, im Wortlaut.** Am 9.10.2026 von Christians
Entwicklungsrechner aus, gegen die öffentliche Seite von Cloudflare — kein
Zugriff auf `srv01`, keine Anmeldung durchlaufen:

```text
urbancrime.datenwerft.ch            DNS=KEINER
urbancrime-kibana.datenwerft.ch     302 -> homeinegg.cloudflareaccess.com
urbancrime-jupyter.datenwerft.ch    302 -> homeinegg.cloudflareaccess.com
urbancrime-2183525128.datenwerft.ch DNS=KEINER
```

Beide Umleitungen tragen dasselbe `aud` (`7b915eae6e3919a6…`, hier gekürzt)
und `auth_status: NONE`. Das ist der Beleg für **eine** Access-Anwendung über
beide Hostnamen, wie FR-22 sie verlangt: Zwei verschiedene Kennungen wären
zwei Anwendungen gewesen, und das Muster `urbancrime-*` wäre damit nur eine
Namenskonvention ohne Wirkung. Der Zufallstest aus FR-25 fällt stärker aus
als gefordert — der gewürfelte Name löst nicht einmal auf, es gibt also
keinen DNS-Platzhalter, und die beiden Routen sind einzeln angelegt. Dass
`urbancrime.datenwerft.ch` noch kein DNS hat, ist richtig so: Die öffentliche
Seite ist Welle 4.

**Was diese Messung ausdrücklich nicht belegt.** Cloudflare Access fängt die
Anfrage **vor** dem Ursprung ab. Eine 302 beweist damit Cloudflare, DNS und
die Anwendung — und sagt **nichts** darüber, ob Traefik, Kibana oder Jupyter
dahinter antworten, ob der Stapel auf `srv01` gestartet ist, ob die Abbilder
dort geholt wurden oder ob ein Zeitplan existiert. Wer aus dieser 302 „srv01
läuft" schreibt, hat geschlossen und nicht gemessen. Christian hat `srv01`
als eingerichtet gemeldet; eine Meldung ist aber kein Beleg, und ein
Dokument, das „es läuft" sagt, ohne es zu zeigen, ist genau der Fehler, vor
dem die Kernthese von `architektur-ist-und-ziel.md` warnt. Was dort wirklich
liegt, sagt `docker compose ps` und `docker compose images` auf der Maschine
— nachzuholen, wenn es jemand dort abliest.

**Sechs Aussagen in drei Dokumenten gedreht, keine davon ganz.**
`architektur-ist-und-ziel.md` sagte im Vorspann zu Teil B „kein Server, kein
Tunnel, keine Anmeldung, kein Zeitplan" (Tunnel und Anmeldung fallen, Server
und Zeitplan bleiben) und in B.2 „es gibt keine Access-Anwendung und keinen
Zeitplan" (nur der erste Teil fällt). `storage-architektur.md` führte unter
„Was daneben einzurichten ist" vier Posten als nötig, „bevor etwas
erreichbar ist" — drei davon sind eingerichtet, der vierte, der
Elasticsearch-Datenträger für Restic, steht weiter aus und wird auch nicht
anders dargestellt: Ein Datenträger, den das Dokument als gesichert ausgibt
und der es nicht ist, wäre ein stiller Datenverlust. **„Angewandt ist sie
nirgends"** über `docker-compose.srv01.yml` stand in vier Wortstellungen in
drei Dokumenten — README, `architektur-ist-und-ziel.md` (Vorspann und B.2),
`storage-architektur.md` 16 —, und das ist zu absolut geworden. Alle vier
sind gleich verengt: Die Dienste, Grenzen und Traefik-Regeln darin laufen auf
keiner Maschine. Nur eine davon zu drehen hätte eine Scheinregel ergeben, drei
unbewachte Kopien daneben. Was daneben einzurichten war, steht dagegen nicht
mehr ganz offen; `storage-architektur.md` nennt oben im Abschnitt denselben
Postenstand wie achtzig Zeilen weiter unten und nicht mehr „einen Schritt".

**Eine vierte Ausnahme, und sie ist keine Datei.** Teil B zählt seine
Ausnahmen vom Satz „Nichts in diesem Teil ist gebaut" einzeln auf — bisher
drei, alle Dateien im Repository. Die Tunnel-Routen und die Access-Anwendung
sind die vierte, seit dem 9.10.2026, und sie liegen bei Cloudflare statt im
Repository. Deshalb stehen sie jetzt dort mit Datum und Verweis auf B.3:
`test_jedes_gebaute_wird_als_ausnahme_benannt` prüft Dateinamen und hätte eine
Einrichtung ohne Datei nie bemerkt. Mitgezogen ist auch der Einseiter — er
führte „wie die Prüfenden Zugang bekommen" unter „Was offen ist" und nennt es
jetzt knapp als entschieden, mit FR-23 als zurückgestellt.

**Eine offene Frage ist entschieden, eine Anforderung zurückgestellt mit
Grund.** Der Abschnitt „Was dieser Text nicht behauptet" führte „wie die
Prüfenden Zugang bekommen" als eines von drei unentschiedenen Dingen; es sind
jetzt zwei. Der Zugang läuft über Cloudflare Access, dieselbe Anwendung über
`urbancrime-*` wie für jeden anderen Dienst. Die eigene, zeitlich befristete
Policy für die Prüfenden (FR-23) ist **zurückgestellt mit Grund** (Christian,
9.10.2026): Jetzt angelegt, wäre ihre Frist zum Prüfungstermin abgelaufen.
Zurückgestellt mit Grund ist nicht dasselbe wie offen — hier fehlt kein
Entschluss, sondern ein Termin. In der PRD tragen FR-21, FR-22 und FR-25
einen Erledigungsvermerk mit Datum, FR-15 (wöchentlicher Anstoss auf `srv01`)
bewusst keinen: Er läuft weiter als GitHub-Action und ist von aussen gar
nicht sichtbar.

**Die Flanke, durch die derselbe Fehler wieder entstanden wäre.**
`AUSNAHMEN` in `tests/test_architektur_dokument.py` ist die Liste der
gebauten Dateien, die Teil B ausdrücklich nennen **muss** — die Hälfte der
Zusage „kein Gebautes steht unbeschrieben im Plan". `docker-compose.srv01.yml`
fehlte darin vom 6. bis zum 9.10.2026, obwohl Teil B die Datei an zwei
Stellen benennt: Die Nennung war also unbewacht, und derselbe Fehler wie beim
`docker-compose.yml` (damals über eine Woche) hatte sich wiederholt. Die
Aufnahme war sofort grün; der Wächter läuft jetzt über vier Dateien statt
drei.

**Zahlen.** 1'850 → **1'862 Tests**, Standardlauf 1'748 → **1'760**,
Referenzwächter unverändert **102**. Elf davon kommen aus
`tests/test_betriebsstand.py`, der zwölfte aus dem vierten Eintrag in
`AUSNAHMEN` (ein parametrisierter Fall). Die Frischklon-Zahl ist **gemessen**, nicht
fortgeschrieben: in einem Klon dieses Arbeitsstands ohne `data/` laufen
**1'725 der 1'760**, die übrigen **35** überspringen sich selbst. Keine
Datenzahl bewegt sich; Silver und Gold sind nicht angefasst.

**Kein Wächter gegen den Server — aber einer über die Dokumente.** Ein Test,
der `urbancrime-kibana.datenwerft.ch` abfragte, bräuchte Netz; einer, der
`srv01` oder die private Registry befragte, zusätzlich ein Token. In CI gibt
es beides nicht, und ein Wächter, der sich selbst überspringt, ist keiner.
Belegträger für die Messung ist deshalb dieser Eintrag — datiert, mit Methode
und mit dem Satz, was sie nicht belegt.

Bewacht ist dagegen, was die Dokumente daraus machen:
`tests/test_betriebsstand.py` hält drei Pflichten. Die gedrehten Aussagen
dürfen nicht zurückkommen; die unbelegten müssen stehen bleiben; und wer die
Messung **vorzeigt** — die 302, das Anmeldetor, die gemeinsame
Anwendungskennung —, muss ihre Grenze in Reichweite nennen: dass Access
**vor** dem Ursprung greift und die 302 deshalb keinen laufenden Dienst
belegt. Das README zeigt sie nicht vor, sondern beruft sich auf sie, und
muss dafür den Abschnitt
nennen, der sie ausführt; dort greift dieselbe Pflicht, die Kette endet also
immer an der Grenze und nicht an einem Verweis ins Leere.

**Der erste Entwurf dieses Wächters war grün und wertlos.** Er liess als
Beleg auch einen Verweis auf `AENDERUNGEN.md` gelten — und darauf verlinkt
fast jedes Dokument irgendwo, also genügte ein Vorkommen beliebig weit vom
Absatz entfernt. Aufgefallen ist das erst bei der Mutationsprobe: Die Grenze
aus dem Messabsatz entfernt, der Test blieb grün. Jetzt zählt nur ein Beleg
in **1'200 Zeichen** Reichweite; gemessen liegt der weiteste ehrliche Abstand
bei 842 Zeichen, der nächste unehrliche bei 1'833. Dasselbe Loch steckte ein
zweites Mal darin: Für `architektur-ist-und-ziel.md` galt auch ein Verweis auf
`B.3` als Beleg — und die Überschrift „B.3" steht rund 505 Zeichen vor dem
Messabsatz, der Absatz belegte also sich selbst. Dieselbe Mutation blieb damit
grün; ohne die Zulassung fällt sie. Für dieses Dokument zählt jetzt nur noch
die Grenze im Wortlaut. Und die Vollständigkeitsprobe suchte in der
Handliste der bewachten Dokumente, konnte also nur bemerken, was schon darin
stand — der Einseiter lag in ihrem blinden Fleck; sie sucht jetzt über
`docs/**/*.md`, das README und den Einseiter. Nachgeprüft sind **neun**
Mutationen, jede in einer Kopie des Baumes: acht fängt dieser Wächter, die
neunte — der gedrehte Satz „nichts davon ist gebaut" im Einseiter — fängt
`test_der_einseiter_haelt_ist_und_ziel_auseinander`, das es schon gab. Daneben normalisiert der
Wächter Fettschrift und Zeilenumbrüche weg, weil `**vor** dem Ursprung` sonst
keiner Suche nach `vor dem Ursprung` begegnet.

Das Ablesen auf der Maschine steht in
`_bmad-output/initiative-ln2/deferred-work.md`.

---

## 08.10.2026 · Die Abbilder liegen in einer Registry (#142)

**Geschoben, und zwar nachgeprüft.** Beide Abbilder liegen unter
`ghcr.io/datenwerft`, privat, als OCI-Index mit `linux/amd64`:

| Abbild | Digest des ersten Schiebens |
| --- | --- |
| `urban-crime:2026-10-06` | `sha256:0fc9c6ab66d5e9cc154b90b2c21633466b0176b3baca96905ebc8808826201a5` |
| `urban-crime-jupyter:2026-10-06` | `sha256:25b05b8243524d21489fe1345510ad5ba0cb47eae3241bd353deb2bbeb1847de` |

Beide Digests sind über `docker manifest inspect` auflösbar, und der Index
nennt für beide `linux/amd64` — die Architekturauflage aus #141 hat gehalten.
Der zweite Eintrag je Index (`unknown/unknown`) ist die Herkunftsbescheinigung,
die buildx mitschiebt, kein zweites Abbild.

**Fünf Aussagen in zwei Dokumenten gedreht.** `storage-architektur.md` (zwei
Stellen) und `architektur-ist-und-ziel.md` (drei) sagten „liegt in keiner
Registry". Gedreht wurde nur dieser Posten, nicht das Urteil darüber: Die
Beschreibung ist weiter kein Betrieb, denn auf `srv01` ist der Stapel nicht
gestartet, es gibt keine Access-Anwendung und keinen Zeitplan. Die Registry
ist der einzige Posten dieser Liste, der erledigt ist, und so steht es jetzt
auch da.

**Nachprüfbar ist es von aussen nicht**, und das steht dabei: Die Pakete sind
privat, ein Test ohne Token käme nicht an die Registry. Deshalb trägt dieser
Eintrag die Digests — er ist datiert, und ein Dokument, das den jeweils
gültigen Digest behaupten würde, veraltete mit dem nächsten Bau. Was auf
`srv01` wirklich läuft, sagt dort `docker compose images`.

**Dabei aufgefallen: README 2.7 war an drei von vier Posten überholt.** Die
Schlussnotiz zählte „Speichergrenze, Logrotation, Zeitplan — und die Messung"
als fehlend; `docker-compose.srv01.yml` trägt seit dem 6.10.2026 für jeden
Dienst ein `mem_limit` aus einer Messung auf der Maschine und `max-size: 10m`
mit `max-file: 3`. Übrig bleibt der Zeitplan. Dazu der Hinweis, dass der Bau
in 2.7 der für den Entwicklungsrechner ist und für `srv01`
`--platform linux/amd64` dazugehört.

---

## 06.10.2026 · Die Bauanleitung nennt die Adresse und die Architektur (#141)

**Zwei Lücken, beide beim Anlauf zum Schieben aufgefallen.** Erstens kannte
`.env.example` weder `PIPELINE_IMAGE` noch `JUPYTER_IMAGE` — die beiden
einzigen Variablen, ohne die der Stapel auf `srv01` auf den lokal gebauten
Vorgabenamen zurückfällt und nichts findet. Zweitens führte die Anleitung in
`storage-architektur.md` den Ablauf mit `<registry>` als Platzhalter und
ohne Plattformangabe.

**Die Architektur ist die eigentliche Falle.** Der Entwicklungsrechner ist
ein arm64-Mac, `srv01` läuft auf x86-64 (AMD EPYC Genoa,
`_bmad-output/referenz/server-srv01.md`). Ein ohne `--platform linux/amd64`
gebautes Abbild lässt sich anstandslos schieben und scheitert erst dort beim
Start mit `exec format error` — also nach Bau, Schieben und Holen, an der
Stelle mit der längsten Rückkopplungsschleife. Die Anleitung trägt das jetzt
als Pflicht samt Gegenprobe vor dem Schieben, nicht als Hinweis.

**Dazu drei Angaben, die vorher nirgends standen:** die Adresse
`ghcr.io/datenwerft`, dass das Analyse-Abbild gleich auf dieser Adresse
aufsetzt statt auf einem nur lokal gültigen Namen, und dass der Namensraum am
persönlichen Konto hängt und nicht an der Organisation — die Pakete sind
damit privat, und `srv01` braucht ein eigenes Token mit `read:packages`.

**Was weiterhin gilt:** In einer Registry liegt noch kein Abbild. Die fünf
Stellen in `storage-architektur.md` und `architektur-ist-und-ziel.md`, die
das sagen, bleiben richtig und sind nach dem ersten Schieben zu drehen.

---

## 06.10.2026 · Das Analyse-Abbild gibt es, und zwei Messungen am laufenden Abbild (#140)

**Was es gibt.** `Dockerfile.jupyter` — das zweite Abbild, auf das
`docker-compose.srv01.yml` seit gestern zeigt und das es nicht gab. Es setzt
auf dem Strecken-Abbild auf (`ARG BASIS`, in der Vorgabe derselbe Name, den
der Verbund als Strecke laufen lässt), legt `jupyterlab==4.6.4` dazu und
bringt die drei **lesenden** Notebooks als Vorlagen mit. Dazu
`docker/jupyter-einstieg.sh`, das die Vorlagen **einmal** in den
Arbeitsbereich legt, `docker/jupyter_server_config.py`, die JupyterLabs
Wurzel setzt, und `tests/test_jupyter_abbild.py` mit 34 Wächtern.

**Keine zweite Abhängigkeitsliste.** `jupyterlab` wird mit
`-c requirements.lock` installiert: Der Server darf seine Abhängigkeiten
auflösen, aber keinen Pin verschieben. Ohne diese Nebenbedingung zieht pip
`jinja2`, `tornado`, `traitlets` oder `nbformat` mit — und das Analyse-Abbild
rechnete mit anderen Paketen als die Strecke, deren Zahlen es zeigt. Ein
Test hält auch die Gegenrichtung: Stünde `jupyterlab` eines Tages im
Lockfile, wäre dieses Abbild unnötig, und er sagt es.

**Vorlagen, keine Arbeitskopien.** Die drei Notebooks liegen im Abbild unter
`/vorlagen`, nur lesbar; der Einstieg legt sie in den Arbeitsbereich, solange
dort nichts liegt, und fasst danach nichts mehr an. Wer eine Vorlage
bearbeitet, bearbeitet seine Kopie — die Notebooks im Repository sind
versionierte Artefakte, die zwei Testdateien halten, und eine im Browser
geänderte Fassung hielte niemand mehr; beim nächsten Abbildwechsel wäre sie
weg. Das `cp` allein genügte dabei nicht: Es übernimmt die Rechte der
Vorlage, und die ist absichtlich nur lesbar — ohne das `chmod u+w` danach
liegt die Kopie da und liesse sich nicht speichern, was erst mitten in einer
Analyse auffiele.

**`36_hypothesen` kommt nicht mit** (E9). Es misst Hardware und startet
Silber-, Gold- und Serving-Neubauten als Unterprozesse; auf einer geteilten,
auslagernden Maschine misst es das Rauschen der Nachbarn und sprengte die
768 MiB des Dienstes. Die `.dockerignore` stellt die drei lesenden Notebooks
**einzeln** frei statt den Ordner — damit liegt es nicht einmal im
Baukontext, und zwischen „liegt im Kontext" und „liegt im Abbild" steht
nicht nur eine Zeile, die jemand ändert.

**Zwei Dinge fielen erst am laufenden Abbild auf**, und beide hätten auf dem
Server gestanden.

*Der Arbeitsbereich lag falsch.* Die Compose-Beschreibung hängte ihn auf
`/arbeit`. Die Notebooks suchen ihre Projektwurzel aber beim
Arbeitsverzeichnis und **eine Ebene darüber**, erkannt an `config/` — von
`/arbeit` aus findet keines etwas, und alle drei brächen in ihrer ersten
Zelle mit „Projektwurzel nicht gefunden" ab. Der Arbeitsbereich heisst
deshalb `/app/arbeit`: Dieselbe Probe findet damit `/app`, mit `config/`, mit
dem schreibgeschützten `data/` und mit dem installierten Code. Der Wächter
dazu liest die Probe aus den Notebooks selbst, statt die Tiefe hinzuschreiben.

*Die Gesundheitsprüfung fragte den falschen Endpunkt.* `/api/status` ist die
naheliegende Probe und antwortet in `jupyter-server` 2.21.1 **ohne Token mit
403** — am 6.10.2026 im gebauten Abbild gemessen. Der Dienst wäre dauerhaft
„unhealthy" gewesen, obwohl er läuft. Geprüft wird jetzt `/login`, das
unangemeldet 200 gibt; das Token mitzugeben hiesse, die Gesundheit des
Dienstes an einen Eintrag in der `.env` des Stapels zu hängen.

**Was am Abbild gemessen ist, nicht behauptet.** Gebaut und ausgeführt am
6.10.2026: `jupyter lab --version` antwortet mit `4.6.4`; `/vorlagen` trägt
die drei Notebooks und kein viertes; ein leerer Datenträger bekommt die drei
Vorlagen, ein belegter bleibt unberührt, und eine bearbeitete Kopie
übersteht den Neustart; mit `--user 4242:4242` sind Arbeitsbereich und
`$HOME` beschreibbar; `data/` als `:ro` eingehängt lässt sich lesen, und der
Schreibversuch scheitert am Dateisystem; der Server bedient `/app/arbeit`
und nimmt sein Token aus der Umgebung.

**Was ausdrücklich nicht dazugehört.** Das Abbild liegt in keiner Registry,
der Dienst läuft auf keinem Server, und Abschnitt 16 bleibt damit eine
Beschreibung. Was sich geändert hat, ist nur, dass das zweite Abbild
jetzt **baubar** ist statt angekündigt.

**Dokumente nachgezogen.** `storage-architektur.md` Abschnitt 16 (der neue
Unterabschnitt „Das zweite Abbild: JupyterLab und drei Vorlagen", mit Bau-
und Schiebebefehl; „Das zweite ist noch nicht gebaut" ist weg),
`architektur-ist-und-ziel.md` Teil B (die zweite Ausnahme nennt jetzt auch
`Dockerfile.jupyter`, und der Wächter dort hält es nach).

**Zahlen.** 1'816 → **1'850 Tests** (34 neue Wächter: jede Zeile der
I/O-Matrix des Plans, davon sieben als **ausgeführtes** Skript statt als
Textsuche, dazu die Pfade des Abbilds gegen die Compose-Beschreibung und die
Wurzelprobe gegen die Notebooks), Standardlauf 1'714 → **1'748**,
Referenzwächter unverändert **102**, alle grün. Kein Vertragssprung, keine
Daten angefasst, keine Tabelle und keine Spalte neu.

## 06.10.2026 · Der Serverbetrieb ist beschrieben, mit gemessenen Grenzen (#139)

**Was es gibt.** `docker-compose.srv01.yml` — eine zweite Compose-Beschreibung
neben der Entwicklungsfassung, für den Betrieb auf einem geteilten Server:
Elasticsearch und Kibana im Dauerbetrieb, die Strecke als **Stapellauf** und
ein **lesendes** Jupyter als zeitweilige Dienste. Dazu Abschnitt 16 in
`storage-architektur.md`, der sagt, wie das liegt und was daneben eingerichtet
werden muss, und `tests/test_srv01_compose.py` mit 32 Wächtern.

**Was sich an einer Zusage ändert: nichts — und das ist der Eintrag.** Die
Beschreibung ist **nirgends angewandt**. Die Abbilder, auf die sie zeigt, gibt
es nicht, der wöchentliche Anstoss ist nicht eingerichtet, und auf dem Server
läuft nichts davon. Der Architekturtext sagt das jetzt in Teil B ausdrücklich
als *zweite Ausnahme*: gebaut ist eine Beschreibung, kein Betrieb. Ohne diesen
Satz hätte dort weiter „nichts in diesem Teil ist gebaut" gestanden, während
eine Datei im Repository das Gegenteil nahelegt.

**Die Grenzen sind gemessen, und die Schätzung war falsch.** Am 6.10.2026 auf
der laufenden Maschine: 31 Container belegen 3'605 MiB, verfügbar sind
**4'325 MiB**, 2'418 von 4'095 MB Swap sind schon belegt. Die vorher
veranschlagten 5'632 MiB lagen **1'307 MiB über** dem Verfügbaren — nicht
knapp daneben, sondern unmöglich. Gemessen wurde ausserdem, dass
Elasticsearchs Heap **195 von 1'024 MiB** nutzt und Kibana **771 MiB** belegt.
Es gilt deshalb: Elasticsearch 1'792 MiB (Heap 768 MiB), Kibana 1'024 MiB,
Pipeline 1'280 MiB, Jupyter 768 MiB. Dauerbetrieb sind nur die ersten beiden
mit zusammen 2'816 MiB; Pipeline und Jupyter streiten um denselben Platz, es
zählt das grössere. Summe **4'096 MiB** gegen 4'325 MiB plus die rund
792 MiB, die das Deckeln von cadvisor auf 256 MiB freigibt — es belegt heute
1'047 MiB, 29 % des gesamten Containerspeichers. **Ohne diese Deckelung passt
Jupyter nicht**, und sie gehört nicht in diese Datei, sondern in den
Überwachungsstapel.

**Jede Grenze trägt ihre Herkunft an ihrer Zeile**, und ein Test verlangt das:
In den Zeilen über jedem `mem_limit` müssen die Anforderungsnummer und das
Messdatum stehen. Eine Zahl ohne Herkunft ist in drei Wochen eine geratene.

**Was die Wächter festhalten, weil man es im Betrieb erst merkt.** Jeder
Dienst hat eine Grenze — *ein Dienst ohne Grenze startet nicht*. Der
Stapellauf trägt **kein** `ports:`, **kein** Traefik-Label und **nie**
`restart: unless-stopped`; aus einem Wochenlauf würde sonst eine Dauerschleife,
die jede Runde neue Bronze-Läufe anhäuft. Elasticsearch trägt **kein**
Traefik-Label und liegt **nicht** im Routing-Netz — ein versehentliches Label
daran wäre ein offener Datenspeicher. Kibana trägt die vollständigen Labels
samt der `X-Forwarded-Proto: https`-Middleware, und geprüft wird beides: dass
sie definiert ist **und** dass der Router sie benutzt; eine definierte, nicht
verwendete Middleware ist der Fehler, den man nicht sieht. Die Hostnamen
folgen `urbancrime-<dienst>.datenwerft.ch`, damit **eine** Access-Anwendung
jeden künftigen Dienst mitdeckt. Und die Summe wird nachgerechnet, mit der
Einteilung in dauernd und zeitweilig **aus der Datei selbst**: Wer ein Profil
entfernt, macht aus einem zeitweiligen Dienst einen dauernden, und der Test
fällt.

**Jupyter liest, und zwar aus dem Release.** `data/` ist
**schreibgeschützt** eingehängt — damit kann das Notebook, das Detroit nach
Bronze lädt, strukturell nicht in den echten Bestand schreiben; der Versuch
scheitert am Dateisystem und nicht an einer Absprache. Gelesen wird die
**selbständige** `analyse.duckdb` aus einem Release (93 MB, Tabellen darin),
nicht `data/serving/analyse.duckdb`: Die trägt 17 Sichten mit absoluten Pfaden
auf den Entwicklungsrechner und ist im Container wertlos. Daneben liegt ein
eigener beschreibbarer Arbeitsbereich, sonst liesse sich kein Notebook
speichern.

**Keine Geheimnisse in der Datei.** Jede Variable steht dort **ohne Wert** —
in Compose heisst das *hole ihn aus der Umgebung* —, und geholt wird er aus
der ignorierten `.env` des Stapels. Zwei Tests prüfen beide Richtungen: dass
keine Variable mit einem Namen wie `…KEY` oder `…TOKEN` einen Wert trägt, und
dass die drei, die der Lauf braucht, überhaupt genannt sind. Eine Ausnahme
trägt bewusst einen Wert: der Ablagemodus `s3`. Er ist kein Geheimnis, und ein
Serverlauf, der versehentlich lokal liefe, publizierte nichts und sähe dabei
grün aus.

**Was in dieser Datei ausdrücklich nicht geht.** DuckDB wird von innen
begrenzt, nicht nur von aussen: Ein Container-Limit tötet den Prozess, es
bremst ihn nicht, und ohne Angabe rechnet DuckDB mit 80 % des Arbeitsspeichers
der **Maschine** — hier 6,3 GiB neben fünfzehn fremden Diensten. Nur
Elasticsearch verbietet sich das Auslagern; Pipeline und Jupyter bekommen die
Zeile bewusst nicht, denn ein langsamer Wochenlauf ist besser als ein
getöteter.

**Die Entwicklungsfassung bleibt unangetastet.** Sie bindet Ports an
`127.0.0.1` und kennt kein Traefik — richtig auf dem Entwicklungsrechner und
falsch auf dem Server. Eine Datei, die beides sein will, ist in einem der
beiden Fälle falsch; ein Test hält fest, dass sie weiter so aussieht, wie sie
aussehen soll.

**Zahlen.** 1'732 → **1'764 Tests** (32 neue Wächter: jede Zeile der Matrix,
dazu einer über den YAML-Leser selbst), Standardlauf 1'630 → **1'662**,
Referenzwächter unverändert **102**, alle grün. Kein Vertragssprung, keine
Daten angefasst, keine Tabelle und keine Spalte neu. Nachgezogen: die Testzahl
an acht Stellen, der Wegweiser und Teil B des Architekturtexts.
## 06.10.2026 · Die Strecke wird ein Abbild — und zwei geratene Stellen fallen (#138)

**Was es gibt.** Ein `Dockerfile` auf `python:3.13`, das `python -m
orchestration.run_all` ausführt: Abhängigkeiten gepinnt aus
`requirements.lock`, danach `pip install -e . --no-deps`; die drei
DuckDB-Erweiterungen `spatial`, `icu` und `httpfs` **zur Bauzeit** im Abbild;
`config/` und `docs/intern/AENDERUNGEN.md` als Laufzeit-Assets; ein für jeden
Benutzer beschreibbares `$HOME`. Dazu eine `.dockerignore`, die `.env`,
`.venv/`, `data/`, `logs/` und `.git/` draussen hält. Bedienung in README 2.7.

**Zwei Dinge mussten dafür erst im Code geradegezogen werden**, und beide
hätten im Container stillschweigend das Falsche getan.

*Die Projektwurzel wurde geraten.* `Path(__file__).resolve().parents[3]` stand
an **zwei** Stellen — in `run_all.main` als Arbeitsverzeichnis aller
Unterprozesse und in `manifeste.code_stand` als Ziel von `git -C`. Die Formel
stimmt genau bei der editierbaren Installation im Projekt; sonst zeigt sie auf
ein Verzeichnis, das zufällig vier Ebenen höher liegt. Jetzt gibt es
`manifeste.projektwurzel`: Sie nimmt `PROJECT_ROOT` aus der Umgebung oder
erkennt die Wurzel an ihren Kennzeichen (`pyproject.toml` **und** `config/`),
und sie prüft auch eine genannte Angabe — eine verschriebene Variable wird
nicht stillschweigend durch die geratene Wurzel ersetzt. Ist keine Wurzel
ableitbar, bricht `run_all` mit einem Satz ab, der sagt, was zu setzen ist.
Das ist der Punkt: Ein Lauf im falschen Arbeitsverzeichnis **scheitert nicht**
— er findet `config/` nicht und baut ein Gold ohne Crosswalks.

*Die Herkunftsangabe hing an `.git/`.* Das gehört nicht ins Abbild, und ohne
es sagte jedes Manifest aus dem Container „welcher Code das erzeugt hat:
unbekannt" — bei einem Projekt, dessen Kern die Belegbarkeit ist, ein stiller
Verlust. Der Commit kommt deshalb beim Bau als `--build-arg GIT_COMMIT`
herein; `code_stand` nimmt ihn, wenn Git nichts hergibt, und `git_dirty` ist
dann `False` — keine Annahme, sondern die Lage: Ein Abbild hat keinen
Arbeitsbaum, der abweichen könnte. Verlangt wird eine **volle** SHA-1 aus
vierzig Hexstellen; eine Kurzform oder ein `v1.2` sieht nachschlagbar aus und
führt ins Leere. Ohne Git und ohne Argument bleibt es bei `None`, und der Lauf
läuft weiter — daran darf er nie scheitern, und `code_stand` enthält
unverändert keine Zeile, die werfen kann.

**Die Dienst-URLs kommen aus der Umgebung** (`CLICKHOUSE_URL`,
`ELASTICSEARCH_URL`, `KIBANA_URL`). `localhost:18123`, `:19200` und `:15601`
waren Konstanten, nur per `--url` übersteuerbar — im Verbund heisst
Elasticsearch `http://elasticsearch:9200`, und ein Container tippt nichts. Die
Vorgabe wird **beim Aufruf** gelesen und nicht beim Import, sonst sähe sie die
Umgebung des Interpreterstarts; ein getipptes `--url` sticht sie weiterhin.
`serving.pruefe_stand` nimmt dieselben drei Funktionen — hätte es eigene
Vorgaben, wäre sein Befund im Verbund „nicht erreichbar", und das sieht wie
ein Ausfall aus statt wie ein falsch verdrahteter Bericht.

**FR-8, gemessen.** Derselbe Bronze-Stand, einmal auf dem Host unter
`data/` und einmal im Container unter `/data` eingehängt, ergibt denselben
Eingabe-Fingerabdruck: `8d30ca50…`. Der Abdruck geht über die Lauf-Kennungen
je Quelle und nicht über Pfade, und ein Wächter hält das jetzt auch ohne
Container fest — derselbe Bestand unter zwei verschiedenen Wurzeln, derselbe
Abdruck, und ein Lauf mehr ergibt einen anderen.

> **Der erste Vergleich wich ab, und zwar richtigerweise.** Host `31bf5a2a…`,
> Container `8d30ca50…` — bei NOAA vier Läufe gegen drei. Nicht der Pfad, nicht
> die Plattform: Die `.env` des Rechners sagt `STORAGE_BACKEND=hybrid`, und
> dann **vereinigt** die Ablage lokale und veröffentlichte Läufe
> (`storage-architektur.md` 5). Der Container hat keine `.env` — sie ist
> ausgeschlossen — und sah nur den lokalen Bestand. Mit
> `STORAGE_BACKEND=local` auf beiden Seiten stimmen die Abdrücke. Das ist
> genau die Falle, vor der dieselbe Zusage warnt: „Den Bestand" zu lesen
> heisst, zu wissen, **welchen**.

**Was ausdrücklich nicht dazugehört.** Kein Pipeline-Dienst im
`docker-compose.yml`, keine Traefik-Labels, keine Netzwerke, keine
Speichergrenzen: Das ist der zweite Teil und hängt an einer Messung auf dem
Server, nicht an einer Schätzung. Das Abbild ist eine Zusicherung über die
**Abhängigkeiten**, noch keine über den Betrieb — so steht es auch in
`architektur-ist-und-ziel.md` B.2, das damit von „ganz offen" auf „halb
gebaut" wechselt.

**Dokumente nachgezogen.** README 2.7 (neu), `architektur-ist-und-ziel.md`
(Teil B nennt jetzt **zwei** benannte Ausnahmen statt einer; der Wächter
dagegen ist umgedreht — er verlangt nicht mehr die Abwesenheit des
`Dockerfile`, sondern dass jedes Gebaute im Text als Ausnahme dasteht),
`ausblick.md` („Container-Image … gibt es seit dem 6.10.2026").

**Zahlen.** 1'732 → **1'816 Tests** (52 neue Wächter: jede Zeile der
I/O-Matrix des Plans, die fünf Ausschlüsse aus FR-2 einzeln, die
DuckDB-Erweiterungen gegen die `INSTALL`-Aufrufe im Code **gemessen** statt
gepflegt, dazu je Lader die drei Zusagen über die Adresse), Standardlauf
1'630 → **1'714**, Referenzwächter unverändert **102**, alle grün. Kein
Vertragssprung, keine Daten angefasst, keine Tabelle und keine Spalte neu.
**Nachgebaut:** `docs/referenz/`.

## 06.10.2026 · Elasticsearch und Kibana stehen auf 8.19.22 (#137)

**Warum.** `LOOKUP JOIN` in ES|QL — die Möglichkeit, Indizes in einer Abfrage zu
verbinden — ist in **8.18/9.0** als technische Vorschau erschienen und in
**8.19/9.1** allgemein verfügbar geworden. Der Stand war 8.15.0 vom Jahr 2024,
also weder das eine noch das andere, und dazwischen liegen zwei Jahre
Fehlerbehebungen.

**Warum 8.19.22 und nicht 9.5.4.** Beide tragen die Fähigkeit. 9.x ist aber ein
Hauptsprung, und `build_kibana` spricht die Saved-Objects-API an, die sich
zwischen 8 und 9 geändert hat; die Elasticsearch-Seite (Mappings, `_bulk`,
Aliase) wäre unkritisch gewesen. Bis zur Abgabe im Dezember spielt das frühere
Lebensende von 8.x keine Rolle.

**Wie.** An Ort und Stelle, mit stehenden Volumes — 8.19 liest 8.15-Indizes,
es ist dieselbe Hauptversion. Danach gemessen: Cluster `green`, alle sechs
Indizes mit vollen Dokumentzahlen (`fact_offense` 1'851'950), sechs Aliase, die
drei Dashboards geladen, `pruefe_stand` mit Rückgabewert 0. Ein Neuladen wäre
der billige Rückfall gewesen, nötig war es nicht.

**`FASSUNG` in `build_kibana` zieht mit.** Die Konstante wird als `"version"` in
jedes Tafelobjekt geschrieben, und Kibana wandert gespeicherte Objekte anhand
dieser Angabe. Stünde dort weiter 8.15.0, liefe bei jedem Laden eine Wanderung,
die nichts zu tun hat.

**Was `LOOKUP JOIN` noch braucht.** Die Fähigkeit ist da, greift aber nicht:
*„Lookup Join requires a single lookup mode index; [dim_tract_acs] resolves to …
in [standard] mode."* Die Dimensionsindizes müssten mit `index.mode: lookup`
angelegt werden. Bewusst **nicht** gebaut — eine Abfragezeit-Verbindung im
Dashboard entsteht ausserhalb des Testnetzes, und die 102 Referenzwächter halten
die Abgabezahlen gegen die Parquet-Dateien. Wo Wetter und Sozialdaten mit den
Taten zusammenkommen sollen, gehört das in eine vorverbundene Tabelle unter
`serving/`, wie `comparison_day` es vormacht.

**Nebenher ein Testrückstand behoben.** Im laufenden Kibana stand neben den drei
echten ein viertes Brett namens „Probe".
`test_ein_verweis_ins_leere_wird_abgefangen` schrieb `klient, _ = kibana` und
verwarf damit die Aufräumliste — gerade dieser Test prüft, dass Kibana das
Dashboard **trotz** kaputtem Verweis anlegt, und liess es dann stehen. Dieselbe
Familie wie die 681 `pruefung-`-Indizes vom 5.10., nur unauffälliger. Nach einem
vollen Lauf bleiben jetzt genau die drei echten.

## 05.10.2026 · Publizieren fragt einmal je Lauf statt einmal je Datei (#136)

**Was passiert war.** `Storage.publish_files` fragte **je Datei** mit einem
`HEAD`, ob oben schon etwas liegt. Beim Publizieren der sechs Jahrgänge waren
das 446 Anfragen in Folge, und der Endpunkt hat **350 davon gedrosselt**:
Unter dichter Anfragefolge antwortet er auf einen **fehlenden** Schlüssel mit
`403` statt `404`. Nachgewiesen mit zwei Messungen — 120 Anfragen in 8,5 s
ergaben 120 × `403`, und derselbe fehlende Schlüssel einzeln abgefragt `403`
einmal und `404` viermal. `403` steht in `VORUEBERGEHEND`, also hat
`_mit_wiederholung` jedes Mal nach einer Sekunde das ehrliche `404` geholt.
**Das Ergebnis war richtig** — publiziert wurde, was publiziert werden
musste, und nichts wurde überschrieben. Der Upload dauerte dadurch rund
doppelt so lang.

**Was sich ändert.** Statt je Datei ein `HEAD` wird **einmal je Präfix** ein
`list` gestellt (`_bestand_oben`). Die Auskunft ist dieselbe: `Objekt` trägt
`key`, `size` und `etag`, und genau das — und nichts darüber hinaus — braucht
`_ist_identisch`. Für einen Lauf mit zwölf Dateien fällt die Vorabprüfung
damit von zwölf Anfragen auf **eine**; liegt der Lauf schon identisch oben,
ist es die einzige Anfrage überhaupt.

Je **Präfix**, nicht einmal für alles: Ein Release trägt Dateien unter
`gold/dataset=…` und `serving/dataset=…`, und ein `list` auf den gemeinsamen
Stamm brächte jedes andere Release mit. Ein Test hält das fest.

**Was ausdrücklich gleich bleibt.** Jede Entscheidung: identisch oben wird
übersprungen, abweichend oben ist ohne `ueberschreiben` ein Fehler,
`manifest.json` geht zuletzt hoch, und `_ist_identisch` bleibt die einzige
Stelle, die „gleich" entscheidet — samt ihrem Vergleichsdownload für
mehrteilige ETags. Auch das `HEAD` **nach** dem Upload bleibt: Es ist keine
Vorabfrage, sondern die Bestätigung, dass das Objekt angekommen ist, und sie
muss je Datei geschehen, **bevor** das Manifest hochgeht. Erst eine
Bestätigung nach allen Uploads liesse ein unbestätigtes Objekt unter einem
`complete`-Manifest zurück — genau den gemischten Stand, den die Reihenfolge
verhindert. `VORUEBERGEHEND` und `PAUSEN` sind unangetastet: Die Drosselung
**ist** vorübergehend, und wer `403` herausnähme, liesse den Upload am ersten
gedrosselten `list` scheitern.

**Die Warnung sagt jetzt, was los ist.** Sie schrieb
`type(fehler).__name__`, also „ClientError" — und so heisst jeder abgelehnte
boto-Aufruf. Die Drosselung war daran nicht von einem fehlenden Schlüssel zu
unterscheiden, und die Fehlersuche lief **zweimal in die falsche Richtung**,
bevor eine Messung sie zeigte. `fehlerkennung()` nennt seither den Code und,
wo boto3 einen mitgibt, den HTTP-Status: `403 (HTTP 403)`.

**Nebenbefund in der Testvorrichtung.** `FakeS3Client.list` baute seine
Antwort über `self.head()` — je Eintrag ein `HEAD`, was `Boto3Client.list`
nie tut (eine Anfrage, paginiert). Die Fassung zeigte damit nicht dieselbe
Semantik wie die echte, und jede Zählung von Anfragen hätte sie verfälscht.
Beide Wege gehen jetzt über `_objekt()`, und `FakeS3Client` führt in
`anfragen` jede gestellte Anfrage mit — damit lässt sich **zählen**, nicht
nur prüfen.

**Nebenbefund in den Zahlen.** Beim Nachziehen der Testzahl fielen drei
überholte Angaben auf, die niemand bewacht: Der Reproduktionsabschnitt in
`ln2_konzept.md` nannte „8 davon übersprungen" (es sind 12), und das README
sprach von „übrigen 31" bei einer Lücke von 33 und von „100
Referenzstand-Wächtern", wo seit dem 5.10. 102 stehen. Alle drei
richtiggestellt.

**Zahlen.** 1'722 → **1'732 Tests** (zehn neue Wächter: jede Zeile der
Fall-Matrix, dazu zwei, die die Anfragen zählen, und zwei zum Fehlercode),
Standardlauf 1'620 → **1'630**, Referenzwächter unverändert **102**, alle
grün. Kein Vertragssprung, keine Daten angefasst, keine Tabelle und keine
Spalte neu. **Nachgebaut:** `docs/referenz/`.


## 05.10.2026 · Elasticsearch trägt das ganze Sternschema, nicht die Hälfte davon (#135)

**Und eine Lücke derselben Klasse, eine Stelle weiter.** `pruefe_stand.pruefe_gold`
zählte die Gold-Dateien über `load_clickhouse.ZIELE` — fünf Tabellen, `dim_tract_acs`
fehlt ihnen so, wie sie den Ladern fehlte. Der Bericht meldete deshalb „5 Dateien
gleich", wo sechs liegen: eine plausibel aussehende falsche Zahl, und niemand hätte
sie bemerkt. Geprüft wird jetzt über `INDIZES`, das ein Test gegen
`gold_pipeline.TABELLEN` hält — eine siebte Tabelle ist damit mitgeprüft, ohne dass
jemand daran denken muss. Der zugehörige Test nagelte „5 Dateien" als Literal fest
und hätte den Fehler mitgetragen statt ihn zu zeigen; er leitet die Zahl jetzt ab.

**Der Entscheid.** Christian hat festgelegt: **ClickHouse wird im Moment nicht
mehr verwendet.** Der Lader, seine Tests und seine Dokumentation bleiben — er
wird nur nicht mehr aufgerufen.

**Was daran kaputt war, und es war nicht der Dienst.** `load_elasticsearch`
trug nur **drei** der sechs Gold-Tabellen. Die Regel dafür stand im Lader: *„Nur
was Text oder Ort trägt. `dim_date` (Kalender) und `dim_city_day` (Wetterzahlen)
haben beides nicht — sie liegen in ClickHouse."* Mit dem Entscheid war die
Begründung weg, und Kalender und Wetter lagen nirgends mehr abfragbar.

`dim_tract_acs` lag sogar in **keinem** der beiden Speicher: Sie kam mit
Vertrag 6 und wurde in keinen Lader eingetragen. Das hatte eine Folge, die
niemand bemerkt hatte, weil nichts davon ein Fehler war — jeder Lauf war grün:

> Vor Vertrag 6 trug `dim_tract` die Einwohnerzahl, seither nicht mehr.
> `fact_offense` trägt mit `population_vintage` den **Zeiger** auf den richtigen
> Nenner — der Nenner selbst fehlte. **Kibana konnte aus Elasticsearch allein
> keine Rate je 1'000 Einwohner rechnen**, und genau das verlangen FR-27 und
> FR-31.

**Jetzt gehen alle sechs hinein**, Zeit und Zahlen eingeschlossen. Die Regel
*„nur Text oder Ort"* ist zurückgenommen und durch eine Zusage ersetzt:
`INDIZES` **erschöpft** `gold_pipeline.TABELLEN`, und ein Test hält das fest
samt Nennung der fehlenden Tabelle. Eine siebte Gold-Tabelle fällt damit nicht
mehr still daneben — genau das war der Weg, auf dem `dim_tract_acs` verloren
ging.

| Index | Schlüssel | Dokumente | warum dieser Schlüssel |
| --- | --- | ---: | --- |
| `fact_offense` | `offense_id` | 1'851'950 | unverändert |
| `dim_offense` | `nibrs_code` | 85 | unverändert |
| `dim_tract` | `geoid` | 6'282 | unverändert |
| `dim_tract_acs` | `geoid` + `vintage` | 25'128 | ein Tract kommt je Vintage einmal vor; `geoid` allein wäre viermal belegt, und weil der Schlüssel die Dokument-ID ist, blieben 6'282 Dokumente übrig |
| `dim_date` | `date` | 2'103 | ein Tag, eine Zeile |
| `dim_city_day` | `city` + `date` | 4'196 | eine Stadt hat je Tag eine Wetterzeile |

Die Verteilung, über die sich jeder Index gegen das Release prüft, nimmt nur
Text und Ganzzahlen: Ein Wahrheitswert kommt aus DuckDB als `True` und aus JSON
als `true`, ein Datum von `composite` als Millisekunden seit 1970 — in beiden
Fällen schlüge der Abgleich an, ohne dass etwas fehlt. `dim_date` gruppiert
deshalb über `day_name` und `month_name` (7 × 12 Eimer), `dim_tract_acs` über
`vintage`.

**Ein verifizierter Defekt in der Testvorrichtung.** `tests/serving/
test_load_elasticsearch.py` versprach im Docstring *„und er raeumt hinter sich
auf"*, räumte aber mit `DELETE /{praefix}*` auf — einem **Wildcard**, den der
Server wegen `action.destructive_requires_name` mit HTTP 400 ablehnt. Der
`LadeFehler` wurde mit `pass` verschluckt. Ergebnis: **681 Testindizes** hatten
sich angesammelt, 710 Shards auf einem 1-GiB-Heap. Gelöscht wird jetzt
**namentlich** (gefragt wird weiter mit dem Platzhalter — lesend ist er
erlaubt), ein Fehler dabei fällt auf, und zwei neue Prüfungen halten beides
fest: dass der Dienst die Platzhalter-Löschung ablehnt, und dass nach dem
Aufräumen **kein** `pruefung-`-Index übrig ist.

**`pruefe_stand` fragt drei Orte statt vier.** ClickHouse steht weiter im
Bericht, aber als vierter Zustand `nicht geladen` — mit Begründung, ohne
Abhilfe, und ohne den Rückgabewert auf 1 zu setzen. Weggelassen wäre es
schlechter: Eine Liste, in der ein Dienst aus dem `docker-compose.yml` fehlt,
lässt offen, ob er vergessen oder entschieden wurde. Der knappe Bericht zeigt
diesen Befund trotzdem — er fragt nach dem Urteil, nicht nach „nichts zu tun",
sonst stünde dort „alles stimmt" über einem leeren Dienst. `pruefe_clickhouse`
bleibt aufrufbar und geprüft, für den Fall, dass jemand von Hand lädt.

**Nebenbefund:** Der Wächter `test_jeder_geladene_ort_zeigt_den_aktuellen_stand`
(vorher `…alle_vier_orte…`) übersprang sich bisher, sobald **irgendein** Dienst
nicht erreichbar war — ClickHouse lief auf keinem Rechner, und damit prüfte er
auch Elasticsearch und Kibana nie. Jetzt prüft er, was läuft.

**Was nicht geändert wurde.** `orchestration.run_all` und
`.github/workflows/datenlauf.yml` laden ClickHouse nicht — und haben es nie
getan: Beide hören nach `serving.export_geojson` auf, die Analysedienste werden
von Hand beschickt. Der Plan nannte den Punkt, es war nichts zu tun.

**Noch offen:** `pruefe_stand.pruefe_gold` zählt die Gold-Dateien über
`load_clickhouse.ZIELE` und damit über **fünf** Tabellen — `dim_tract_acs`
fehlt dort genauso, wie sie den Ladern fehlte. Der Bericht sagt deshalb „5
Dateien gleich", wo sechs liegen. Dieselbe Klasse Lücke, eine Stelle weiter.

**Zahlen.** 1'713 → **1'722 Tests** (neun neue Wächter), Standardlauf 1'613 →
**1'620**, Referenzwächter 100 → **102**, alle grün. Kein Vertragssprung, keine
Daten angefasst; Elasticsearch neu geladen (sechs Indizes, sechs Aliase auf
Release `2026-10-04T16-50-47Z`). **Nachgebaut:** `docs/einstieg.html` (die
ClickHouse-Karte ist weg, dafür steht DuckDB als dritter Zugang da — dort
liegen die Joins, die Elasticsearch nicht kann) und `docs/referenz/`.


## 05.10.2026 · Die abgegebenen Forschungsfragen sind im Repository und werden geprüft (#134)

Drei Fassungen der Forschungsfragen waren im Umlauf, und keine Prüfung hielt sie
zusammen. Das **abgegebene** LN1 (`docs/Leistungsnachweis_1_Konzept_Gruppe_3.pdf`,
Kapitel 3) führt sechs Fragen F1–F6 mit je einer Hypothese H1–H6.
`notebooks/36_hypothesen.ipynb` zitierte dieselben sechs — aber eine Revision
älter. Und Kapitel 3 von `ln1_konzept.md` trug einen dritten, als **Entwurf**
markierten Satz: FF1–FF3 mit H1–H8, anderer Nummernkreis, andere Hypothesen.

**Die Abweichung war keine Tippdifferenz.** Das Notebook-H1 sagte *„die Menge
der gelieferten technischen IDs"*, das abgegebene *„die gelieferte Menge … bei
Quellen ohne Identifikator-Menge tritt ein gleichwertiger Nachweis an ihre
Stelle"*. Genau diese Einschränkung hat das Notebook **selbst gemessen** und in
Prosa erklärt („hält, aber nur für zwei der fünf Quellen wörtlich"); in der
Abgabe wanderte sie in die Hypothese, und das Zitat blieb zurück.
`tests/test_notebook_hypothesen.py` prüfte zwar, dass das Notebook seine sechs
wörtlich festhält — aber **gegen nichts**, weil die massgebliche Fassung nicht
im Repository lag.

**Das Artefakt wird erzeugt, nicht abgeschrieben.** `docs/forschungsfragen.md`
kommt aus `tools/build_forschungsfragen.py`: Es liest Kapitel 3 (sechs Paare,
übergeordnete Frage, die Grenze des Nachweises) und Kapitel 11 (die
Beantwortung je Hypothese) über `pdftotext -layout`, wie die beiden
Crosswalk-Werkzeuge auch. Abschreiben hätte eine **vierte** Fassung erzeugt.

**Das PDF bleibt ungetrackt** (`.gitignore`, Christians Entscheid vom
5.10.2026). Damit ist die Lage dieselbe wie bei `docs/intern/platzbedarf.md`:
Der Generator läuft dort, wo die Quelle liegt, das erzeugte Dokument ist die
versionierte Fassung, und der Reproduktionswächter überspringt sauber, wenn die
Quelle fehlt. **Was immer läuft, ist der Vergleich der drei Fassungen
gegeneinander** — und genau der hätte die H1-Abweichung gefangen. Der Wert
liegt weniger im Beweis gegen das PDF als in diesem Vergleich.

**Fünf Zitate wichen ab, nicht drei.** Erwartet waren H1, F4 und H6; der
Vergleich fand zusätzlich F2 (*„Wie wirken sich … auf Silber und Gold aus?"*
gegen *„Wie wirken … auf Silver und Gold?"*) und H3, dessen Notebook-Fassung
einen Satz mehr trug (*„Getestet werden Mitternacht, Jahresgrenzen und
Sommerzeitwechsel."*). Alle fünf sind auf die abgegebene Fassung gezogen. Die
**Messungen** darunter sind unberührt — geändert ist nur, was zitiert wird.

**Kapitel 3 des Konzepts trägt jetzt F1–F6/H1–H6** samt der Ergebnisspalte aus
Kapitel 11 der Abgabe, dazu die übergeordnete Frage und die Grenze des
Nachweises. Der Entwurfskasten *„Der Entscheid … ist offen"* ist weg; der
Entscheid ist mit der Abgabe gefallen.

**Die gemessenen Befunde des Entwurfs sind nicht verloren**, sie sind
umgezogen — als **Befunde** in den Analyseteil, nicht als Hypothesen:

| Befund | vorher | jetzt |
| --- | --- | --- |
| Der räumliche Join reproduziert Detroits Tract-Angabe nicht | H7, Kapitel 8.4 | Befund, 8.4 |
| Vollständig abgedeckt, nicht durchgehend abgebildet | H3, Kapitel 8.5 | Befund, 8.5 (hängt an F4) |
| Fehlende Koordinaten hängen am Delikttyp | H1, nur in der Tabelle 3.3 | **neu 8.7**, mit allen Zahlen aus Notebook 34 |

Der dritte stand bis heute **nur** in der Hypothesentabelle und in 3.4 — er
wäre mit dem Entwurf verschwunden. Neues Kapitel 3.5 sagt in drei Zeilen, wo
jeder von ihnen liegt.

**Nachgezogen, weil die alten Nummern sonst ins Leere zeigen:** Notebook 32
(Abschnitt 7 hiess *„Was das für H3 bedeutet"* — H3 heisst in der Abgabe etwas
anderes), Notebook 34 (zwei Verweise auf H7 und H1),
`docs/intern/leistungsnachweise.md` (die Entscheide 1 und 2 sind beantwortet),
und die Liste *Offen für LN1* im Konzept.

**Neue Wächter.** `tests/test_forschungsfragen.py`, sechzehn Stück: sechs Paare
im Dokument, jede Frage mit Fragezeichen, Herkunft und Prüfsumme genannt, kein
Erzeugungsdatum, Kapitel 3 wörtlich gegen das Dokument, die Befunde noch im
Analyseteil, die Abbruchfälle (fehlende Marken mit Namen, Frage ohne
Fragezeichen, fehlende Kopfzeile, fehlendes PDF ohne Traceback), der
Seitenwechsel mitten in der Tabelle und die Reproduktion in einem **zweiten
Prozess**. Dazu in `tests/test_notebook_hypothesen.py` der Vergleich, der bei
einer Abweichung Hypothese **und beide Fassungen** nennt.

**Zwei Nebenbefunde.**

* `tests/test_dokumentwegweiser.py::test_die_quellen_liegen_im_eigenen_ordner`
  war auf Christians Rechner **rot**, seit das PDF in `docs/` liegt: Es verbietet
  flache PDFs dort. Die abgegebene Fassung ist aber keine amtliche Unterlage für
  `docs/quellen/`, sondern die Quelle eines erzeugten Dokuments. Sie steht jetzt
  als benannte Ausnahme mit Begründung im Test.
* `aufraeumen` nannte zwei gepinnte Releases beide *„Referenzstand"*. Der Grund
  aus `config/referenzstand.csv` steht jetzt dabei: `Referenzstand (LN1)` gegen
  `Referenzstand (referenzstand)`. Dafür trägt `ReleaseEntscheid` ein drittes,
  vorbelegtes Feld `pin`; `grund` bleibt die **Regel** und damit vergleichbar.

**Gepinnt.** Das LN1-Release `2026-09-21T12-55-05Z` (21 Dateien, 42,5 MB) steht
mit `grund=LN1` in `config/referenzstand.csv`. Es war nur noch *„unter den
letzten 8"* und wäre beim neunten Release weggeräumt worden — der Stand, auf
dem die Abgabe beruht. Nichts entfernt.

**Zahlen.** 1'695 → **1'713 Tests** (siebzehn neue Wächter plus der umgebaute),
Standardlauf 1'595 → **1'613**, Referenzwächter unverändert **100**, alle grün.
Kein Vertragssprung, keine Daten angefasst. **Nachgebaut:**
`docs/forschungsfragen.md`, `docs/bilder/architektur-*.svg` und
`docs/referenz/` — das neue Werkzeug ist der zehnte Generator unter `tools/`
und steht damit im Architekturbild.

## 05.10.2026 · Das Konzeptdokument heisst jetzt nach dem Leistungsnachweis, den es beschreibt (#133)

**Der Entscheid.** Christian hat festgelegt: **LN1 steht auf dem Jahrgang 2024,
LN2 steht auf 2021–2026** — erweitert, um die Skalierung aufzuzeigen. Damit war
der Name der Datei falsch: `ln1_konzept.md` beschrieb seit #132 die sechs
Jahrgänge, also LN2. Das LN1-Word-Dokument ist abgegeben und wird nicht mehr
angefasst; die Datei dagegen lief weiter.

**Was daraus folgt**, und es sind zwei Dinge, nicht eines:

* `docs/ln1_konzept.md` → **`docs/ln2_konzept.md`** (`git mv`). Der Name stand
  **67-mal in 15 Dateien**; nachgezogen sind die **42**, die den Ist-Zustand
  nennen — Dokumente, vier Wächter, der Wochenlauf, drei Notebooks, der
  Docstring von `gold_pipeline.raten_je_stadt` — dazu die Zeile in `AGENTS.md`,
  die nur lokal liegt (gitignored) und deshalb in keinem Diff auftaucht. Die
  übrigen **25 stehen weiter so da**: Es sind Einträge weiter unten, die
  beschreiben, was damals an `ln1_konzept.md` geändert wurde. Das war damals
  richtig, und diese Datei schreibt ihre Geschichte nicht um. **Am Inhalt des
  Dokuments selbst ändert sich nichts**; die Zahlen darin sind in #132 gemessen
  und grün.
* Der letzte Stand, der den **Jahrgang 2024** beschrieb, liegt vollständig
  unter `docs/archiv/2026-10-04-ln1-konzept-jahrgang-2024.md` — wortgleich der
  Stand von `9160ff1` (4.10.2026, 18:23), der letzte vor der Erweiterung. Sonst
  stünde der Studienzeitraum von LN1 nirgends mehr als eigener Stand, und das
  Repository hätte nur noch die Git-Historie darüber.

**Warum vollständig und nicht als Notiz.** Das Archiv führt bisher eine knappe
Notiz (`2026-09-09-detroit-zeitzonenvertrag.md`), weil deren Inhalt im Code
aufgegangen ist. Hier ist nichts aufgegangen: Das Dokument ist die Quelle einer
**abgegebenen** Arbeit und wurde nicht ersetzt, sondern abgelöst. Sein Kopf sagt
ausdrücklich, dass es mit dem abgegebenen Word-Dokument **nicht identisch sein
muss** — jenes wurde früher geschrieben, die Datei lief danach weiter, und ein
Abgabedatum steht im Repository nirgends. Eines zu erfinden wäre schlimmer als
keines.

**Verweise im Archiv sind nicht nachgezogen.** Sie beschreiben den Stand vom
4.10.2026. Dafür nimmt `tests/test_verweise.py` den Ordner jetzt aus, so wie
`tests/test_dokumentzahlen.py` es schon tat; die Begründung steht dort als
`AUSGENOMMEN`. Was das kostet, steht daneben: Ein toter Verweis, der beim
Archivieren entsteht, fällt nicht mehr auf — und trifft nur Dokumente, die
niemand mehr nachführt. Dass jede Datei im Archiv im Wegweiser steht, hält
`tests/test_dokumentwegweiser.py` weiterhin fest.

**Zwei offene Punkte sind damit entschieden** und als datierter Nachtrag
nachgetragen, nicht umgeschrieben — beide Papiere bezeichnen sich selbst als
Schnappschuss: `projektabsprache.md` 2.2 (`Entscheid: Auf 2024 beschränken …`)
und Abschnitt 9 Punkt 2 („Zeitraum — nur 2024?"), dazu die Stichtagszeile im
Kopf, die jetzt den 5. Oktober nennt; `leistungsnachweise.md` („**Der Zeitraum
ist auf 2024 festgelegt**"). Der alte Satz bleibt stehen — er war für LN1
richtig.

**Was bewusst nicht geändert wurde.** Die Überschrift des Dokuments heisst
weiter *„Leistungsnachweis 1: Konzept und Umsetzung"*, und drei Stellen darin
nennen LN1 (*„LN1 verlangt für den Lebenszyklus …"*, *„Was nach LN1 kommt"*,
*„Offen für LN1"*). Das sind Aussagen über die **Anforderungen** von LN1, keine
Verweise auf den Dateinamen; sie auf LN2 umzuschreiben, hiesse zu behaupten, was
LN2 verlangt, und das steht nicht fest. Es gehört in den ersten inhaltlichen
Durchgang für LN2.

**Nachgebaut:** `docs/referenz/` (`gold_pipeline.html`, `search.js` — der
Docstring von `raten_je_stadt` nennt die Wächter).

**Zahlen.** Unverändert **1'695 Tests**, Standardlauf 1'595, Referenzwächter
100, alle grün; `ruff check src tests tools` sauber. Kein Vertragssprung, keine
Zahl bewegt, keine neue Tabelle. Die neun LN1-Pins in
`config/referenzstand.csv` sind unberührt.

## 04.10.2026 · Die Dokumente beschreiben sechs Jahrgänge, und jede Rate nennt ihr Jahr (#132)

`data/` ist über **2021–2026** neu gebaut (Release `2026-10-04T16-50-47Z`).
Danach standen **60 von 99 Referenzstand-Wächtern** rot und drei Tests des
Standardlaufs. Dieser Eintrag zieht die beschriebene Wirklichkeit nach — und an
drei Stellen war nicht die Zahl veraltet, sondern die Frage falsch gestellt.

**Eine Rate braucht einen Zeitraum, sonst ist sie keine.** `fact_offense` trägt
sechs Jahrgänge; derselbe Quotient wie vorher ergab **500,7 je 1'000** für
Chicago — sechs Jahre Zähler auf einem Jahr Nenner. Diese Zahl ist nicht zu
hoch, sie bedeutet nichts. Entschieden ist: Die Dokumentzahl ist die Rate **für
2024** und sagt das Jahr ausdrücklich; der Nenner ist das ACS-Vintage, das
`fact_offense.population_vintage` für diese Zeilen nennt. Eine Tabelle mit einer
Rate je Jahr wäre das Bessere und ist nicht dasselbe — sie steht aus.

Dafür gibt es jetzt **eine** Abfrage, `gold_pipeline.raten_je_stadt`, mit dem
Jahresfilter darin, neben `einwohner_je_stadt` und aus demselben Grund: Sie wird
im Driftbericht, auf der Einstiegsseite und in den Wächtern über
`ln1_konzept.md`, `README.md`, `AENDERUNGEN.md` und `eine-zahl.md` gebraucht.
Sechs Kopien wären fünf zu viel, und eine davon hätte den Filter vergessen.
`gold_pipeline.RATENJAHR` sagt, welches Jahr gilt.

| | vorher | jetzt |
| --- | ---: | ---: |
| `silver/crime_offense` | 348'329 | **1'875'378** |
| `silver/weather_day` | 55'465 | **55'497** |
| `gold/fact_offense` | 345'091 | **1'851'950** |
| `gold/dim_date` | 366 | **2'103** |
| `gold/dim_city_day` | 732 | **4'196** |
| `gold/dim_tract_acs` | 6'282 | **25'128** (vier Vintages) |
| Chicago, Rate 2024 | 94,5 | 94,5 |
| Detroit, Rate 2024 | 132,7 | **133,1** |

**Vier Wächter prüften eine Annahme, die nicht mehr gilt** — sie sind
verallgemeinert, nicht abgeschwächt:

* **`test_kein_fall_liegt_ausserhalb_seines_jahrgangs`** hatte `<> 2024` fest
  eingebaut. Er hat Detroits in UTC statt in Ortszeit gezogenes Abfragefenster
  gefunden (66 Fälle im falschen Jahr) und prüft deshalb `occurred_date_local`.
  Die Erwartung kommt jetzt aus `data/pipeline_run.json`. Was er dabei verliert,
  steht im Docstring: Mit sechs zusammenhängenden Jahrgängen fällt ein
  UTC-Fenster nur noch an den **Aussenrändern** auf, weil innen das Nachbarjahr
  selbst in der Erwartungsmenge liegt. Dazu eine Gegenprobe je Stadt **und
  Jahr** statt je Stadt — fällt ein Jahrgang beim Bauen aus, bleibt die Menge
  sonst gültig.
* **`zaehlperspektiven`: Monate summieren sich nicht mehr zum Bestand.** Mit
  einem Jahrgang lag kein Jahreswechsel in den Daten; mit sechs liegen fünf
  darin, und Chicagos Monatssumme liegt neun Vorfälle über der Gesamtzahl. Der
  Wächter verlangt jetzt die **Ordnung** (Tage ≥ Monate ≥ Bestand) und beide
  Überschüsse im Dokument, statt Gleichheit. Das Dokument hat damit mehr zu
  sagen, nicht weniger.
* **`zaehlperspektiven`: beide Ränder des Zeitfensters.** „2024 beginnt an einem
  Montag" trägt nicht mehr. Das Fenster beginnt am 1.1.2021, einem Freitag (3
  Tage in der ersten Woche, 2'460 Taten), und endet am Ladetag: Die letzte Woche
  hat alle sieben Tage und trägt doch nur 1'148 statt 6'248 — kein Teilzeitraum,
  sondern **Meldeverzug**. Zwei verschiedene Ursachen an zwei Rändern, und nur
  die zweite füllt sich nach.
* **`datenhistorie`** verglich „die ersten zwei" Detroit-Schnappschüsse. Nach
  dem Mehrjahresbau sind das `year=2021` und `year=2022` — zwei verschiedene
  Bestände; der Vergleich lief durch und meldete „unterschiedlich gross: 78960
  und 83837". Genommen werden jetzt die beiden mit `grund = LN1` in
  `config/referenzstand.csv` gepinnten Vollschnappschüsse, dazu ein Wächter,
  dass es genau zwei sind. **Keine Zahl des Dokuments war falsch**, nur die
  Auswahl.

Ebenso gelesen statt verdrahtet: die Zahl der Bronze-Läufe je Stadt in
`zaehlperspektiven.md` (`(8, 8)` als Literal im Test, jetzt aus dem Dokument
gegen das Manifest — vierzehn und vierzehn) und die blinde Stunde in
`test_dokumentzahlen.py` (`- 30` als Literal, jetzt gemessen: 118).

**Zwei Fehler im Erzeugten, die der Mehrjahresbau sichtbar gemacht hat:**

* **`tools/build_feldkatalog.py`** führte `place` und `tract` **je Vintage
  einmal** auf — vier gleiche Abschnitte mit verschiedenen Zeilenzahlen, „285
  Spalten in 21 Tabellen" statt 192 in 15. Ein Katalog beschreibt eine Tabelle,
  nicht einen Stand; die Vintages sind jetzt zusammengelegt, die Zeilenzahl
  summiert und als Summe gekennzeichnet. Weichen die Spalten zweier Vintages
  ab, bricht der Lauf ab, statt zu glätten.
* **`tools/build_platzbedarf.py`** hätte beim nächsten Lauf „Basis ist der
  Jahrgang 2024, den die gebauten Läufe tragen" ins Dokument geschrieben. Für
  `raw` und `bronze` stimmt das (je Jahr ein Lauf), für die Tabellenschichten
  nicht. Der Satz wird jetzt aus `Basis.jahre` gebildet und nennt beide Fälle.

**Prosa, die durch sechs Jahrgänge falsch wurde** — nicht nur Werte:
`ln1_konzept.md` sagte „fünf Gold-Tabellen" und „vier Dimensionen", seit Vertrag
6 sind es sechs und fünf; `dim_tract_acs` stand in keinem Abgabedokument.
„Der Nenner hat keine Zeitachse" ist falsch (er hat eine gröbere als der
Zähler, und nur bis 2024 — 2025 und 2026 borgen das Vintage von 2024).
`eine-zahl.md` verfolgt jetzt ausdrücklich die Rate **eines** Jahrgangs; seine
Herkunftskette nennt Vertrag 7, die neuen Abdrücke und, dass vierzehn Läufe je
Stadt dahinterstehen, von denen das Diagramm die gepinnten nennt.
`sternschema-und-wuerfel.md` und sein HTML-Zwilling trugen zwei verschiedene
Stände (345'091 gegen 344'617) — der Zwilling steht unter keinem Wächter, das
ist notiert.

**Nachgebaut:** `docs/einstieg.html` (nennt jetzt den Jahrgang ihrer
Ratentabelle), `docs/feldkatalog.md`, `docs/intern/platzbedarf.md`,
`docs/referenz/`. Die drei Analysedienste sind auf den neuen Stand geladen
(`serving.load_clickhouse`, `load_elasticsearch`, `build_kibana`) — ohne das
bleibt `serving.pruefe_stand` rot, und das ist richtig so.

**Zahlen.** 1'693 → **1'695 Tests** (zwei neue Wächter), Standardlauf 1'594 →
**1'595**, Referenzwächter 99 → **100**, alle grün. Kein Vertragssprung; die
neun LN1-Pins in `config/referenzstand.csv` sind unberührt.

## 04.10.2026 · Die Hochrechnung teilt auch die Jahrgänge heraus, nicht nur die Vintages (#132)

Die Hochrechnung aus #130 rechnete nach dem Mehrjahreslauf **9'345 MB** für
2021–2026, gemessen sind die abgeleiteten Schichten zusammen rund ein Zehntel
davon. Der Fehler ist derselbe, der bei den **Vintages** schon behoben war,
eine Dimension daneben: Eine Basis je Jahrgang entsteht nur, wenn aus den
gemessenen Bytes herausgeteilt wird, was darin schon an Mehrjährigkeit steckt.
`_regel` teilte für die Taten fest durch die Zeilen von 2024 — und dieselbe
Silver-Datei trug inzwischen alle sechs Jahrgänge. Sie wurde also ein zweites
Mal mit 5,38 genommen.

**Wo es richtig war und wo nicht.** Für `raw` und `bronze` stimmt das feste
Basisjahr: `run_all` entfaltet die Ingestion je Jahr (`chicago_2021` …
`chicago_2026`, Detroit ebenso, dessen Pfad den Jahrgang als `year=` trägt), ein
Lauf trägt genau einen Jahrgang, und der grösste ist damit die Basis. Für
`silver`, `gold`, `serving` und ein Release sind es einzelne Artefakte, die alle
sechs Jahrgänge tragen — dort war es falsch.

**`Basis.jahre` ist die Korrektur**, das Gegenstück zu `Basis.vintages`: die
Jahrgänge, die das gemessene Artefakt abdeckt. Leer heisst „ein Jahrgang,
nämlich das Basisjahr" und hält das Verhalten von vor dem Mehrjahreslauf.
Woher die Jahre kommen:

* **Tabellenschichten** — aus `data/pipeline_run.json`, Schlüssel `years`.
  Gelesen über `storage`, nicht über einen offenen Pfad. Fehlt die Datei oder
  der Schlüssel, bleibt es beim alten Verhalten; ein Abbruch wäre falsch, denn
  in einem frischen Klon lief noch kein Gesamtlauf.
* **Releases** — aus dem Release selbst, sobald es die Angabe trägt (siehe
  unten). Ein Stand von vorher nennt sie nicht; dann gelten die Jahre des
  Laufprotokolls **nur**, wenn dieses genau diesen Stand als sein Release
  benennt. Sonst leer: Der grösste liegende Stand kann aus einem Einjahresbau
  stammen, während der letzte Lauf sechs Jahrgänge baute.

**Neue Release-Manifeste nennen ihre Jahrgänge.** `storage.release` schreibt
`years` mit, gereicht von `run_all` über `orchestration.release` — das Release
sagt es von sich aus nicht, denn Gold und Serving liegen an Pfaden ohne
`year=`, und `storage` liest keine Zeilen. Abgelegte Manifeste bleiben
unverändert; ein fehlendes `years` in einem alten ist kein Fehler, und leer
heisst „nicht gesagt", nicht „keine Jahrgänge" — darum fehlt der Schlüssel
dann, statt `[]` dazustehen.

**Was sich an den Zahlen ändert** (gemessener Stand, sechs Jahrgänge gebaut,
Hochrechnung auf 2021–2026):

| Schicht | gemessen | war hochgerechnet | ist hochgerechnet |
| --- | ---: | ---: | ---: |
| raw | 379,5 MB | 269,2 MB | 269,2 MB |
| bronze | 426,3 MB | 334,3 MB | 334,3 MB |
| silver | 213,8 MB | 560,9 MB | **213,8 MB** |
| gold | 85,6 MB | 459,4 MB | **87,7 MB** |
| serving | 1,2 MB | 5,7 MB | **2,8 MB** |
| ein Release | 179,6 MB | 7'715,7 MB | **1'466,9 MB** |
| zusammen | | 9'345,2 MB | **2'374,8 MB** |

`raw` und `bronze` bleiben eine echte Hochrechnung — die Basis dort ist der
grösste Lauf, und das ist ein Jahrgang. Dass `gold` und `serving` leicht
wachsen, kommt allein von der Census-Dimension: Vier Vintages kosten mehr als
die geladenen. Die Releases wachsen um die acht Stände.

**Was fehlt, wird weiter genannt.** Deckt ein Artefakt einen Jahrgang ab, für
den `config/zeilen_je_jahrgang.csv` keine gemessene Zeilenzahl trägt, bricht die
Hochrechnung ab und nennt ihn. Ihn weglassen hiesse, die Bytes auf zu wenige
Zeilen zu verteilen — also zu viele Bytes je Zeile und eine zu grosse Zahl.

**Noch nicht nachgezogen:** `docs/intern/platzbedarf.md` und die Grössentabellen
in `architektur-ist-und-ziel.md` und im Einseiter. Sie beschreiben einen
Einjahresbau, und das tun seit dem Mehrjahreslauf 60 der 99
Referenzstand-Wächter auch — das wird zusammen mit den übrigen Dokumentzahlen
nachgezogen. Durch diese Änderung kommt kein Wächter dazu und keiner weg: vorher
und nachher dieselben 60.

**Zahlen.** 1'678 → **1'693 Tests**, Standardlauf 1'579 → **1'594**,
Referenzwächter unverändert 99. Kein Vertragssprung. `docs/referenz/` ist
nachgebaut (fünf Seiten).

## 04.10.2026 · Der Platzbedarf wird gemessen und je Quelle hochgerechnet, nicht mit einem Faktor geschätzt (#130)

Der Speicherbedarf des Mehrjahreslaufs stand als **ein Faktor** in den
Planungsdokumenten: 1'874'417 Zeilen gegen 348'341 sind das 5,38-Fache,
aufgerundet 5,5 — und dieser Faktor wurde auf ganz `data/` angewandt. Daran war
dreierlei falsch, und jedes einzeln:

1. **Ein Zeilenverhältnis ist kein Byteverhältnis.** Gemessen kostet Detroits
   Zeile in Bronze **189,0 Bytes**, Chicagos **64,4** — fast das Dreifache, weil
   Detroit mehr und längere Textfelder trägt.
2. **Nicht alles wächst mit den Jahren.** NOAA liefert mit GHCN-Daily immer die
   ganze Reihe einer Station; sechs Jahrgänge kosten dort **nichts** zusätzlich.
   Census wächst nicht mit den Jahren, sondern mit den **Vintages**, und
   2021–2026 braucht **vier**, nicht sechs: Für 2025 und 2026 gibt es kein
   ACS-5-Jahres-Vintage, sie borgen das von 2024.
3. **Die Basis war der Bestand, nicht ein Jahrgang.** `data/` hielt am
   4.10.2026 acht Chicago-Läufe und sechs Release-Stände. Den Faktor darauf
   anzuwenden rechnet das Anhäufen mit hoch — dieselbe Falle wie „den Bestand
   aus Bronze lesen", diesmal in der Basis einer Hochrechnung. Basis je
   Jahrgang ist deshalb der **grösste Lauf je Quelle und Vintage**: Der
   grösste über alle Vintages hinweg hätte für Census die Kosten *eines*
   Vintages mit der Zahl *aller* geteilt.

**Aus dem einen Faktor sind vier Regeln geworden** (`orchestration.platzbedarf`):

| Regel | wie sie rechnet | 2021–2026 |
| --- | --- | ---: |
| Taten | Zeilen je Jahr × Bytes je Zeile, **je Stadt** | 498,8 MB |
| Census | distinkte ACS-Vintages × Kosten je Vintage | 375,9 MB |
| konstant | wächst nicht mit den Jahren (NOAA, Marken, Zeiger) | 24,9 MB |
| Releases | 8 Stände × Grösse eines **hochgerechneten** Standes | 1'831,1 MB |

**Das Ergebnis: 2,73 GB statt 3,2 oder 3,5 GB.** Die beiden alten Zahlen standen
nebeneinander in `addendum.md` und FR-52 und widersprachen sich; beide sind
ersetzt und verweisen jetzt auf das erzeugte Dokument. Für FR-52 ändert sich die
Richtung nicht — ohne `releases/` sind es 0,90 GB, und Moodles Grenze von 1 GB
bleibt die Hürde.

**Die Ausgangsbasis war ebenfalls falsch.** `architektur-ist-und-ziel.md` nannte
für `releases/` **121 MB**, gemessen sind **254,1 MB** — mehr als das Doppelte.
Dieselbe Tabelle stand ein zweites Mal als SVG-Text in
`architektur-einseiter.html`, und **dort stand sie unbewacht**: Der Sammler in
`tests/test_dokumentzahlen.py` sieht nur tausendergetrennte Ganzzahlen und damit
keine einzige MB-Angabe. Beide Tabellen sind richtiggestellt:

| Schicht | war | ist |
| --- | ---: | ---: |
| raw | 130 MB | **143,5 MB** |
| bronze | 124 MB | **162,2 MB** |
| silver | 47 MB | **49,5 MB** |
| gold | 15 MB | **15,3 MB** |
| serving | 0,9 MB | 0,9 MB |
| releases | 121 MB | **254,1 MB** |

**Bewacht wird das jetzt in beiden Dokumenten.**
`tests/test_platzbedarf_dokumente.py` hält die Schichtentabelle und die Grösse
je Release gegen eine frische Messung — mit einem MB/GB-Muster statt des
Ganzzahl-Sammlers, und mit Datei, Zeile und gemessener Zahl in der Meldung. Eine
Stelle allein nachzuziehen genügt nicht; das ist die Lehre aus den acht
überholten Aussagen vom 20.9.

**Die Byte-Summe steht jetzt einmal im Projekt.** `Storage.bytes_unter(prefix)`
ersetzt drei ausgeschriebene Fassungen (`storage/__main__.py`,
`orchestration.aufraeumen`, `tools/build_referenz.py`). Jede war nur im
`local`-Modus richtig, jede zählte `.part`-Verzeichnisse mit, und
`build_referenz.py` teilte durch 1'048'576, wo alle anderen durch 1e6 teilten —
dieselbe Referenz war dort um 4,8 % kleiner als an jeder anderen Stelle. Die neue
Summe nimmt lokal `st_size`, auf S3 `Objekt.size` und zählt im Hybridmodus eine
Datei, die lokal **und** oben liegt, genau einmal. `storage.release` bleibt
unberührt: Seine Summe steht in unveränderlichen Release-Manifesten.

**Dazu die kanonische Schichtenliste.** `storage.SCHICHTEN` nennt die sechs
Schichten in der Reihenfolge der Strecke; `LAUFSCHICHTEN` und
`TABELLENSCHICHTEN` sind Auswahlen daraus. Vorher standen drei einander
widersprechende `SCHICHTEN` im Projekt — `storage/__main__.py` kannte raw und
bronze, `serving/build_analysis_db.py` und `tools/build_feldkatalog.py` silver,
gold und serving. Keine war falsch, aber keine liess sich fragen, *welche*
Schichten es gibt.

**Ändern sich dadurch Löschentscheidungen? Nein — nachgemessen.**
`python -m orchestration.aufraeumen` liefert vor und nach dem Umbau **byteweise
dieselbe Ausgabe**, und ein Test hält fest, dass `entscheide` an keiner
Byte-Summe hängt: Ein Lauf mit 0 Bytes bekommt denselben Grund wie einer mit
vielen.

**Die gemessenen Zeilen je Jahrgang liegen unter `config/`.**
`config/zeilen_je_jahrgang.csv` trägt Stadt, Jahr, Zeilen, Messdatum und
Adresse — am 3.10.2026 an beiden APIs gemessen. Sie sind Fremddaten und keine
Konstante im Code; fehlt ein Jahr, bricht die Hochrechnung ab und nennt es,
statt es stillschweigend zu überspringen. Die Datei liegt mit LF, und `config/`
bekommt dafür **keine** `eol`-Regel: Die Crosswalks daneben liegen absichtlich
mit CRLF, und drei Tests vergleichen diese Bytes.

**Was bewusst nicht in dieser Story steckt:** der Mehrjahreslauf selbst. Dies
baut das Messgerät, die Hochrechnung und die Wächter — ohne Netz und ohne
`CENSUS_API_KEY`. Gemessen wird danach, und dieser Schritt erledigt den
ausstehenden Gold-Neubau mit.

**Neu:** `src/crime/orchestration/platzbedarf.py`,
`tools/build_platzbedarf.py`, `docs/intern/platzbedarf.md` (erzeugt),
`config/zeilen_je_jahrgang.csv`, `tests/orchestration/test_platzbedarf.py`,
`tests/test_platzbedarf_dokumente.py`.

**Zahlen.** 1'606 → **1'678 Tests**, Standardlauf **1'579**, Referenzwächter
82 → **99**. Der Importgraph hat mit `orchestration.platzbedarf` eine Kante
mehr: 26 → **27**, davon zehn gezeichnet; `docs/architektur.md` und die
erzeugten Bilder sind nachgezogen.

## 04.10.2026 · Detroits Fallanteil fällt — Gold sagt dasselbe, nur entdoppelt (#131)

Die Zurückstellung aus der FR-38-Review.
`test_abdeckung_der_faelle_ist_ausgewiesen` bildete `gedeckt / gesamt` aus den
Zahlen von `detroit_codes()` und nannte das Ergebnis „Abdeckung der Fälle", mit
der Schwelle 0,999. `detroit_codes()` liest aber **alle** Läufe unter
`bronze/city=detroit`.

**Gemessen am 4.10.2026: 8 Läufe, 452'980 Zeilen für 253'838 verschiedene
`ESRI_OID` — Faktor 1,78.** Der Anteil war damit nach Ingestionshäufigkeit
gewichtet und nicht nach Fällen. Und 452'980 ist genau die Zahl, die
`AGENTS.md` unter *Known pitfalls* als Beispiel führt: *„Den Bestand aus Bronze
zu lesen heisst, alle Läufe zu lesen: 452'980 Zeilen für einen Jahrgang von
88'686, und das Ergebnis sah plausibel aus."* Der Test ist in die dokumentierte
Falle getreten, und zwar mit derselben Zahl.

**Die Aussage ist nicht verloren.** Gold liefert sie entdoppelt: je Stadt in
`coverage_percent_by_city` (Detroit `unmapped` 0,0, `exact` 95,1748) und seit
FR-38 je Jahrgang in `mapping_by_year`. Die Schwelle, die der Test behauptete,
erzwingt `pruefe_gate` über `GATE_HOECHSTENS = {"unmapped": 1.0}` sogar **je
Stadt im Bau** — nicht bloss in einem Test. Der Ersatz ist also strenger als
das Entfallene.

**Dasselbe war Chicago bei FR-38 schon erspart worden**: Dort wurde der Anteil
nie gebaut, und an seiner Stelle steht ein Kommentar mit demselben Argument.
Detroits Fassung war die ältere. Jetzt sagen beide Seiten dasselbe — und
Chicagos Kommentar ist nachgezogen, weil er auf Detroits Rechnung als
bestehenden Defekt verwies.

**Ein Docstring hat sich selbst widersprochen.** `detroit_codes()` sagte „Die
MICR-Codes des **juengsten** Detroit-Bronze-Laufs", während die Funktion immer
schon alle las. Für ihren Zweck ist das richtig — gefragt ist die *Menge* der
vorkommenden Codes, und ein Code, der nur in einem älteren Delta steht, muss
genauso zugeordnet sein. Der Docstring sagt das jetzt, samt dem Hinweis, dass
die Zahlen daneben Grössenordnungen für die Fehlermeldung sind und keine
Statistik. `test_jeder_code_der_daten_steht_in_der_tabelle` bleibt unverändert;
er fragt nach der Menge und ist über alle Läufe richtig.

**Und eine Zahl, die seit dem 3.10. offen war, ist jetzt gemessen.** `README.md`
und `docs/architektur-ist-und-ziel.md` sagten „1'176 der 1'203 Tests" für einen
frischen Klon — zweimal zurückgestellt, weil die einzige Messmethode schien,
`data/` beiseitezuschieben. Die Review hat den besseren Weg gezeigt: eine
**Kopie** des Baums ohne `data/`, nur mit den vier versionierten `.gitkeep`.
Gemessen am 4.10.2026 nach dem Rebase auf #130: **1'550 bestanden, 29
übersprungen** von 1'579. Beide Stellen stehen jetzt richtig, und `README.md`
sagt statt „75 abgewählte" die gemessenen 99 — die Zahl stand vier Zeilen neben
der Gesamtzahl und widersprach ihr.

**Zahlen.** 1'679 → **1'678 Tests** — einer weniger, nicht mehr. Standardlauf
1'579, Referenzwächter unverändert 99. Kein Vertragssprung, keine Datei in
`config/` angefasst. Die Zahlen sind die nach dem Rebase auf #130; vor dem
Rebase stand hier 1'605 von 1'523, weil der Branch noch von `147aae1` abzweigte.

## 04.10.2026 · Releases werden aufgeräumt: gepinnt plus die letzten acht, lokal und auf SeaweedFS (#129)

Releases wurden bis hierher nur angehäuft. `orchestration.aufraeumen` kannte das
Wort nicht — es räumte Raw- und Bronze-Läufe —, und `storage/release.py` sagte im
Docstring ausdrücklich: *„Was bewusst nicht hier steht: Loeschen. Releases werden
aufgehoben, bis eine Regel dafuer entschieden ist."*

**Gemessen am 4.10.2026: 8 Releases lokal (323 MB) und 49 auf SeaweedFS (1'085
Dateien, rund 2,1 GB).** Releases waren damit 1'085 von 1'464 Objekten im
Bucket — **74 Prozent**, und nichts verwaltete sie.

**Die Regel ist die, die `docs/intern/datenhistorie.md` 5.5 empfiehlt: gepinnt
plus die letzten n.** Vier Gründe, jüngstes Release zuerst:

| Grund | was ihn auslöst |
| --- | --- |
| `Referenzstand` | das Release steht in `config/referenzstand.csv` — **dasselbe** Register und dieselbe Lesefunktion wie bei Läufen |
| `aktueller Zeiger` | `releases/AKTUELL.json` nennt es; es bleibt immer, auch ausserhalb der Reihe |
| `unter den letzten 8` | es liegt unter den acht jüngsten |
| `ENTBEHRLICH` | alles andere |

**n = 8, und das überholt E6 im PRD zum LN2.** Dort stand *fünf*, als
*entschieden* geführt und ohne Begründung. §5.5 begründet acht — zwei Monate
wöchentlicher Releases. Zwei Zahlen für dieselbe Regel sind eine, die veraltet,
also gilt die begründete. E6 und die Rechnung in NFR-7 (1,1 → 1,8 GB bei sechs
Jahrgängen) sind nachgezogen, mit einem Vermerk im Dokument, weil es
`status: final` trägt. §5.5s offene Frage 5 ist damit beantwortet.

**Warum das aktuelle Release eine eigene Regel ist.** Nichts im Projekt sortiert
Releases, um das neueste zu finden — alles geht über `AKTUELL.json`: ClickHouse,
Elasticsearch, Kibana, `serving.pruefe_stand` und `tools.build_einstieg`. Ein
altes Release zu entfernen ist deshalb folgenlos; das aktuelle zu entfernen
bricht fünf Verbraucher auf einmal. Fehlt der Zeiger, sagt der Bericht das und
läuft weiter.

**Zwei Schalter, nicht einer.** `--loeschen` wirkt wie bisher **nur lokal**; erst
`--auch-fern` dazu räumt SeaweedFS. Läufe liegen lokal, Releases liegen oben als
der gemeinsame Stand — ein Löschen dort betrifft jede Maschine, die vom Bucket
liest. Rund 900 Objekte aus dem geteilten Speicher zu entfernen soll zwei
bewusste Entscheidungen kosten, nicht eine; dieselbe Haltung wie `publish_table`
mit `erzwingen=True`. Der Trockenlauf bleibt die Vorgabe, und `--auch-fern`
allein bleibt einer und sagt das.

**Das Protokoll `S3Client` hat jetzt `delete`.** Es kannte `head`, `get`, `put`
und `list`. Dazu auf `Storage` die Methode `entferne_oben(prefix)`: Sie zählt
über `list` auf, statt Schlüssel zu raten, schliesst den Präfix mit `/` ab —
sonst träfe `release=2026-10-03` auch `release=2026-10-03T19-53-12Z` — und lehnt
einen leeren Präfix ab, weil das der ganze Bucket wäre. Ein fehlgeschlagenes
`delete` bricht ab und lässt den Rest stehen; S3 behandelt das Löschen eines
fehlenden Schlüssels nicht als Fehler, also ist ein zweiter Lauf wiederholbar.
**Damit das stimmt, geht `release.json` zuletzt weg** — das Spiegelbild von
„`release.json` geht zuletzt hoch" in `release.py`. Sortiert liegt es mitten im
Präfix (`gold/` < `release.json` < `serving/`), und `release.liste` erkennt ein
Release *nur* an einem Schlüssel, der darauf endet: Wäre es zuerst weg, machte
ein Abbruch das Release unsichtbar und die 26,5 MB grosse `analyse.duckdb`
unauffindbar. `releases/AKTUELL.json` liegt ausserhalb jedes Release-Präfixes
und wird nie angefasst. **Für Läufe und Tabellen gilt das nicht** — die bleiben
unveränderlich, `erstelle` lehnt eine bestehende Kennung weiterhin ab.

**Der Referenzstand ist gepinnt, vor dem ersten Löschlauf.**
`release=2026-09-17T19-42-24Z` steht mit `grund=referenzstand` im Register;
`architektur-ist-und-ziel.md` sagt, 82 Wächter halten die Abgabedokumente gegen
genau diesen Bau. Er ist das älteste der 49 Releases und wäre ohne den Eintrag
entbehrlich gewesen. Die neun `grund=LN1`-Einträge sind unberührt. Die
Release-Kennung steht in der Spalte `run_id` — der Spaltenname wird dadurch
unscharf, und das ist der Preis dafür, dass es **ein** Register gibt und nicht
zwei. Wer später eine Typspalte will, findet alle Einträge an einem Ort.

**Gemeldet wird, was wirklich wegging** — getrennt nach Ort, nicht aus der
Entscheidungsliste. Ein Release, das nur oben liegt, hat kein lokales
Verzeichnis; `--loeschen` ohne `--auch-fern` entfernt dafür nichts, und die
Ausgabe sagt beides: „0 Release(s) lokal gelöscht, 0.0 MB frei" und „Auf
SeaweedFS unverändert: 2 entbehrliche Release(s), …". Und `--auch-fern` wird
**vor** dem ersten Löschen abgelehnt, wenn die Ablage kein S3 kennt —
`STORAGE_BACKEND=local` ist die Vorgabe, und `loesche_releases` nimmt das lokale
Verzeichnis weg, bevor es nach oben greift.

**`storage/release.py` sagt nicht mehr, dass es die Regel nicht gibt.** Der
Docstring verneinte sie ausdrücklich und rechnete dazu „ein Jahr wöchentlicher
Releases ist unter einem Gigabyte" — bei 42,3 MB je Release sind es 2,2 GB.
Beide Sätze sind nachgezogen, mit Verweis auf `orchestration.aufraeumen`.
Dasselbe in `ausblick.md` 6a („Releases werden aufgehoben, bis diese Regel
entschieden ist") und in `storage-architektur.md`, wo `entferne_oben` in der
Methodenliste fehlte.

**Nicht ausgeführt: der scharfe Lauf.** Diese Änderung baut die Regel und weist
sie im Trockenlauf und mit Tests nach. Der Trockenlauf meldet heute *„49
Releases, 40 entbehrlich, 1'676,8 MB frei"*. Dass die rund 900 Objekte
tatsächlich aus dem geteilten Speicher verschwinden, ist eine eigene
Entscheidung und gehört Christian — wie das Nachladen der Stores. Serverseitige
Lifecycle-Regeln am Bucket bleiben ausdrücklich aussen vor: Eine Ablaufregel am
Bucket kann die gepinnten Stände nicht kennen.

**Vier Dokumente sagten etwas, das nicht mehr stimmt** — und sagen es jetzt
richtig: `storage-architektur.md` 9 (*„räumt ausschliesslich lokal auf"*),
README 2.5 (*„räumt weiterhin nur lokal auf"*), `ausblick.md` (*„`aufraeumen`
räumt bisher nur lokal"*) und README 2.4, das die Release-Regel samt beiden
Schaltern jetzt beschreibt. Dazu ein Wächter über README,
`storage-architektur.md` und `datenhistorie.md`: Er hält `die letzten acht`
gegen `aufraeumen.RELEASES_N` und fällt, wenn ein Dokument eine andere Zahl
nennt oder `--auch-fern` nicht erwähnt. Ohne ihn veraltet das unbewachte
Dokument genauso. **Das PRD ist bewusst nicht dabei:** Es liegt unter
`_bmad-output/` und ist ungetrackt — ein Wächter darüber wäre in jedem frischen
Klon ein `FileNotFoundError`. Es ist von Hand nachgezogen.

**Kein Vertragssprung.** Es ändert sich nichts an Bedeutung, Granularität,
Regeln oder Spalten einer Tabelle. Was sich ändert, ist, wie lange ein Release
liegt.

**Zahlen.** 1'566 → **1'606 Tests**, Standardlauf **1'524**, Referenzwächter
unverändert 82. 40 neue: 28 für die Release-Regel (jede Zeile der
Entscheidungsmatrix, die beiden Zusagen *ohne `--loeschen` nichts* und *ohne
`--auch-fern` oben nichts*, der Abbruch mitten im Präfix, die Ablehnung von
`--auch-fern` ohne S3, und dass ein nur oben liegendes Release keine freien MB
meldet), 12 für `delete` und `entferne_oben`. `docs/referenz/` neu erzeugt.

## 04.10.2026 · Gold ist byteweise reproduzierbar, weil fact_offense jetzt eine Reihenfolge hat (#128)

Der Befund vom 3.10. war richtig, aber die Ursache falsch benannt. Ich hatte
geschrieben, der Inhalt sei identisch und nur die Parquet-Kodierung weiche ab.
Der Inhalt ist als **Multimenge** identisch — mein Hash hatte ein `ORDER BY` in
der Aggregation und hat damit genau das verdeckt, worum es geht.

**Gemessen am 4.10.2026: 245'760 von 345'091 Zeilen lagen zwischen zwei Läufen
an anderer Position.** 71 Prozent der Tabelle. Die Zeilengruppengrenzen waren
identisch, und fast jede Spalte jeder Gruppe hatte eine andere komprimierte
Grösse — die Signatur vertauschter Zeilen, nicht die einer anderen Kodierung.
Die Dateigrösse schwankte dabei zwischen Aufrufen (14'947'218 bis 15'001'199
Bytes) und war in einem Paar sogar gleich, während die Bytes abwichen: Eine
gleiche Grösse beweist hier nichts.

**Die Ursache ist eine fehlende Klausel.** `fact_offense_query` war die
**einzige** Abfrage der ganzen Strecke ohne `ORDER BY`. Vier Dimensionsabfragen
haben eine — `dim_tract`, `dim_tract_acs`, `dim_date`, `dim_city_day`;
`dim_offense` entsteht gar nicht aus einer Abfrage, sondern aus `CREATE TABLE`
plus `executemany`, und folgt der Codeliste. Alle fünf Dimensionen waren
byteweise stabil, nachgeprüft.
`build_crime_offense.build_query` endet mit `ORDER BY b.city,
b.occurred_at_utc, b.offense_id`, `serving.build_comparison` ebenso. Ohne die
Klausel entscheidet der Hash-Join mit vierzehn Threads, in welcher Reihenfolge
die Zeilen fallen.

Sortiert wird jetzt nach `date`, dann `offense_id`. Der Tag ist die Achse, auf
der am meisten gefiltert wird, also kann die Zeilengruppenstatistik greifen;
die Kennung macht die Ordnung eindeutig. Der sortierte Stand reproduziert sich
exakt bei **15'808'123 Bytes**; gegen die schwankende unsortierte Spanne sind
das **5,4 bis 5,8 Prozent** mehr Platz, bei keiner messbaren Zeit (0,09 gegen
0,08 Sekunden). `ORDER BY offense_id` allein wären rund 7,7 Prozent gewesen.

**Nicht gewählt: `DUCKDB_THREADS=1`.** Das macht die Bytes ebenfalls stabil,
aber nur weil es die Scanreihenfolge erzwingt — es hätte die fehlende
Sortierung maskiert und die Parallelität des ganzen Laufs gekostet. Die
Schraube aus FR-61 bleibt, wofür sie gedacht war: Speicher und Fäden auf einer
geteilten Maschine zu begrenzen.

**Zwei Wächter, und der Byte-Vergleich allein hätte nicht gereicht.** Die
Review hat vorgerechnet, dass ein Vergleich von genau zwei Läufen eine fehlende
Klausel nur sporadisch fängt — nachgemessen **drei von sechs Durchgängen**. Das
ist der Fall aus `AGENTS.md`: „der Wächter war grün und wertlos". Die erste
Fassung dieses Eintrags behauptete „in beide Richtungen geprüft" und ruhte auf
einem einzigen glücklichen Lauf.

Deshalb stehen jetzt zwei Wächter da.
`test_die_faktentabelle_ist_nach_tag_und_kennung_sortiert` prüft nicht Bytes,
sondern die **Eigenschaft**: Die Vorrichtung liefert die Zeilen in verkehrter
Tagesreihenfolge, ohne Klausel kommen sie so wieder heraus. Deterministisch,
**sechs von sechs** gefangen, und ohne `referenzstand`-Marke — er läuft bei
jedem Push mit. `test_ein_zweiter_lauf_liefert_dieselben_bytes` baut Gold
zweimal als eigenen Unterprozess und vergleicht die Prüfsummen aller sechs
Tabellen; er bleibt für das, was eine Eigenschaftsprüfung nicht sieht —
Nichtbestimmtheit im Schreiber selbst, bei gleicher Zeilenfolge. Sein Docstring
sagt jetzt, was er wert ist. Er trägt die `referenzstand`-Marke, weil er
gebautes Silber braucht, läuft nicht unter Windows (Symlink), und prüft
`dim_tract_acs` nur in der Einzel-Vintage-Gestalt, weil das Silber nur
`vintage=2024` hat.

**Was das für §3 heisst.** Das Erfolgskriterium „Reproduzierbarkeit — zweiter
Lauf, gleiche Prüfsummen" war für Gold **nicht erfüllt**, obwohl NFR-1 sie als
„gehalten, nicht neu zu bauen" führt. Jetzt ist sie es, und ein Wächter hält
sie. Nebeneffekt: `serving.pruefe_stand` meldete Gold nach jedem Neubau als
„anders", obwohl kein Wert sich geändert hatte — das hört auf.

**Kein Vertragssprung.** `CONTRACT_VERSION` beschreibt Bedeutung,
Granularität, Regeln und Spalten. Die Zeilenreihenfolge ist keines davon, und
kein Verbraucher darf sich auf sie stützen.

**Noch zu tun, nicht Teil dieser Änderung:** Das gebaute `data/gold` trägt
weiterhin die alte Reihenfolge. Der erste Neubau verschiebt seine Bytes
**einmal**; danach stehen sie. Nachzuziehen sind dann: Serving, ein neues
Release, die geladenen Elasticsearch- und ClickHouse-Stände — und
`docs/einstieg.html`, das je Datensatz die Dateigrösse nennt und für
`fact_offense` heute 14,3 MB zeigt, nach der Sortierung rund 15,1. Der Wächter
`test_die_abgelegte_seite_ist_nicht_aelter_als_das_release` fällt, bis
`python tools/build_einstieg.py` neu gelaufen ist. Das Nachladen der Stores
rührt an laufende Container.

**Zahlen.** 1'564 → **1'566 Tests**, Standardlauf **1'484**, Referenzwächter
82 statt 81. Zwei neue: der Sortierungstest laeuft im Standardlauf mit, der
Byte-Vergleich ist abgewählt.
`docs/referenz/` neu erzeugt.

## 03.10.2026 · Die NIBRS-Zuordnung über sechs Jahrgänge (#128)

FR-38, und es ist dieselbe Rechnung wie bei `coverage_percent_by_city` — nur
auf der Zeitachse. Die Zuordnung war nirgends jahresbezogen: `abdeckung()`
misst über die **ganze** Faktentabelle, Silbers `reconcile()` je Stadt. Über
2021–2026 verschwindet damit ein schlechter Jahrgang im Mittel von sechs. Ein
Crosswalk, der ab 2026 ins Leere läuft, bliebe bei einer Schwelle von 85 %
unsichtbar, solange die fünf Jahrgänge davor tragen.

**`mapping_by_year` steht jetzt im Manifest von `fact_offense`** — neben
`year_coverage` und nicht darin: jenes ist zeitliche Abdeckung, dies ist
Zuordnungsabdeckung. Je Jahrgang die Zahl der Taten, die Anteile der vier
`mapping_status`-Werte, und drei Dinge **beim Namen**:

| | |
| --- | --- |
| `unmapped_codes` | welcher Quellcode unzugeordnet blieb, mit Stadt und Zahl, absteigend |
| `new_source_codes` | welcher Code im Vorjahrgang nicht vorkam |
| `retired_source_codes` | welcher im Vorjahrgang vorkam und jetzt fehlt |

Bis hierher war eine Lücke **nur ein Prozentsatz**. Welcher Code sie
verursacht, stand nirgends — und ohne den Code ist nicht zu entscheiden, ob
eine Zeile im Crosswalk fehlt oder die Stadt etwas Neues codiert. Die Stadt
steht überall dabei, weil derselbe vierstellige Code in beiden Städten etwas
völlig anderes bedeuten kann: `1101` ist in Chicagos IUCR *Public Aid
Wire/Mail Fraud* und führt auf 26D Welfare Fraud, in Detroits MICR *Sexual
Penetration Penis/Vagina CSC1* und führt auf 11A Rape. Sieben Codes stehen in
beiden Tabellen (`1101`, `1102`, `1200`, `2900`, `4800`, `5000`, `5001`).

**Die Differenz und kein Inventar.** Ein volles Codeinventar je Jahrgang wären
für Chicago rund 400 Codes mal sechs — kein Manifest, das jemand liest.
Gefragt ist die Änderung: neu und weggefallen, je Jahrgang eine Handvoll
Zeilen. Der älteste Jahrgang hat keinen Vorgänger und damit keine neuen Codes;
„alle Codes neu" wäre dort keine Aussage.

Für den heutigen Einjahresbau liest sich der Nachweis so — und er nennt den
Code, den `unmapped: 0.0009` bisher verschwieg:

```json
"2024": { "offenses": 345091,
          "exact": 95.4902, "ambiguous": 1.4732,
          "fallback_90Z": 3.0357, "unmapped": 0.0009,
          "unmapped_codes": [{"city": "chicago", "code": "1481", "offenses": 3}],
          "new_source_codes": [], "retired_source_codes": [] }
```

**Ein Teiljahrgang wird gemeldet, aber nicht verglichen.** FR-37 sagt einen
Commit zuvor: Ein Teiljahr darf nicht in einen Jahresvergleich geraten — und
`retired_source_codes` ist einer. Für einen Jahrgang mit
`year_is_complete = false` bleiben beide Codelisten deshalb leer, und der
Vergleich überspringt ihn: Der nächste **volle** Jahrgang vergleicht gegen den
letzten vollen. Ohne diese Regel erschiene an 2026 jeder Code, der dort nur
**noch nicht** vorkam, als weggefallen — bei neun von zwölf Monaten wären das
die meisten. Der Preis ist bewusst getragen: Ein echter neuer Code von 2026
wird erst sichtbar, wenn 2026 voll ist. Dieselbe Zurückhaltung gilt für einen
Jahrgang **ohne Taten**: gemeldet mit `offenses` 0, aber nicht verglichen, denn
ein leerer Codesatz liesse jeden Code erst wegfallen und im nächsten Jahrgang
wieder neu erscheinen.

**Das Tor bleibt global.** `pruefe_gate` prüft weiter den Gesamtanteil und jede
Stadt, nicht jeden Jahrgang: Ein Bau soll nicht an einem Jahrgang scheitern,
dessen Daten erst halb geladen sind — ein halber Jahrgang ist kein Einsturz.
Die Jahreszahlen stehen aber im Manifest, und ein **Test** hält sie gegen
`GATE_MINDESTENS`/`GATE_HOECHSTENS`. Fällt also etwas, scheitert die Suite und
nicht die Strecke — und erst, wenn die Daten da sind. Ein Jahrgang **ohne
Taten** wird dabei übersprungen: Dort steht `exact` auf 0,0, und das ist keine
schlechte Zuordnung, sondern keine Daten. `run_all --jahre 2021,2026` hätte
sonst vier Scheinverletzungen gemeldet.

**`seen_in_detroit_2024` entfällt.** Die Spalte stand als elfte in
`config/micr_nibrs_mapping.csv`, 128-mal `true`, von Hand gepflegt — und ihr
Wächter `test_seen_in_detroit_stimmt_mit_den_daten` wäre gebrochen, sobald mehr
als 2024 geladen ist: Er vergleicht sie mit `detroit_codes()`, und das liest
**alle** Bronze-Läufe. Ob ein Code **vorkommt**, ist eine Eigenschaft der Daten
und keine der Zuordnungstabelle. Zwei Ersatzspalten (`erstmals_gesehen`,
`zuletzt_gesehen`) hätten dasselbe Problem eine Ebene später — sie müssten bei
jedem Jahrgang nachgezogen werden, und `tools/extend_micr_arrest_charges.py`
berechnet sie nicht. An ihre Stelle tritt `mapping_by_year`. Die Datei hat
jetzt **11 Spalten** und behält ihre 129 CRLF-Zeilen; erzeugt wurde sie vom
Werkzeug, nicht von Hand.

**Chicagos Crosswalk bekommt den Wächter, den Detroits längst hatte.**
`tests/config/test_iucr_nibrs_mapping.py` prüfte die Tabelle nur gegen
**Kataloge** — Chicagos IUCR-Katalog, die NIBRS-Codeliste, die ILCS-Tabelle der
Landespolizei. Keiner davon sagt, was in den Falldaten steht. Jetzt steht dort
der Wächter, der eine Lücke beim Namen nennt: jeder `iucr` der Bronze-Läufe
muss im Crosswalk stehen. Gemessen: 341 verschiedene Codes in den Läufen, alle
in der Tabelle. Einen **Fallanteil** wie bei Detroit gibt es hier bewusst
nicht — Bronze hält jeden Lauf, und Chicago lädt Deltas mit 14 Tagen
Überlappung: 8 Läufe, 520'490 Zeilen für 259'643 verschiedene ids, Faktor 2,00.
Ein solcher Anteil wäre nach Ingestionshäufigkeit gewichtet und nicht nach
Fällen. Auf entdoppelter Basis und je Jahrgang steht er in `mapping_by_year`.

**Kein Vertragssprung.** Keine Tabelle und keine Spalte in Gold ändert sich;
`mapping_by_year` ist ein Nachweis im Manifest, kein Schema. Die
Zuordnungslogik selbst ist unangetastet — dies ist eine Mess- und
Nachweisänderung, nicht eine Änderung daran, *wie* zugeordnet wird.

**Zahlen.** 1'550 → **1'564 Tests**, Standardlauf **1'483**. Fünfzehn neue,
einer entfallen: je Zeile der I/O-Matrix einer (ein ganz zugeordneter Jahrgang,
der schlechte Jahrgang im Mittel von sechs, der neue Code, der weggefallene,
der älteste ohne Vorgänger, der Jahrgang ohne Taten, der Teiljahrgang), dazu
der Massstab nach einem Teiljahrgang, die Reihenfolge der unzugeordneten Codes,
die Stadt an jeder Zeile, die Summe der vier Anteile auf 100 — und auf 0 beim
leeren Jahrgang —, der Nachweis im Manifest, der Schwellenwächter je Jahrgang,
der leere Jahrgang als Nicht-Verletzung, und der Chicagoer Datenwächter. Gold und Serving neu gebaut, lokales Release
`2026-10-03T19-53-12Z`, ClickHouse und Elasticsearch darauf geladen;
Feldkatalog, Referenz, Einstiegsseite und Notebook 32 nachgezogen. Die Raten
bleiben bei 94,5 und 132,7.

---

## 03.10.2026 · Ein Teiljahr sagt, dass es eines ist (#128)

FR-37 und FR-39, und sie gehören zusammen: Das eine kennzeichnet, das andere
misst.

**`dim_date` trägt `year_is_complete`** — ob der Jahrgang dieses Tages ganz in
den Daten liegt. Der Grund ist eine Zahl, die sonst entsteht: **2026 hat am
3.10. neun Monate.** Neun Monate gegen zwölf gestellt ergeben einen Rückgang
der Kriminalität von einem Viertel, und den gibt es nicht. Die Spalte sitzt am
Datum und nicht in einer eigenen Tabelle, weil sie ein Jahresattribut eines
Tages ist — jede Abfrage, die nach Jahr gruppiert, hat sie damit zur Hand.

Geprüft wird, ob die Datenspanne den 1. Januar **und** den 31. Dezember des
Jahres einschliesst. Unvollständig ist deshalb nicht nur „noch nicht zu Ende":
Ein Jahrgang, der erst im März beginnt, ist es auch — ein eigener Test hält
das.

**Das Projekt hatte diese Disziplin schon, eine Ebene tiefer.**
`comparison_week` und `comparison_month` führen `days_in_period` gegen
`days_in_window`: Eine Woche, die am 30. Dezember beginnt, hat sieben Tage,
aber nur zwei im Datenfenster, und das steht daneben. FR-37 zieht dieselbe
Ehrlichkeit auf die Jahresebene hoch. Eine Jahresvergleichstabelle, in die ein
Teiljahr geraten könnte, gibt es noch nicht; wenn sie kommt, filtert sie auf
die Spalte.

**Die Grenze der Spalte ist benannt, und dafür gibt es FR-39.**
`year_is_complete` sieht nur die Enden. Einem Jahrgang könnte der halbe Juli
fehlen, und die Spalte sagte weiter „ganz". Das Manifest von `fact_offense`
trägt deshalb `year_coverage` je Jahrgang: Zahl der Taten, erster und letzter
abgedeckter Tag, **`days_with_offenses` gegen `days_in_year`**. Bei zwei
Grossstädten ist jeder Tag besetzt — fällt die erste Zahl unter die zweite,
fehlt wirklich etwas. Ein Test führt genau diesen Fall vor: zwei Tage am 1.1.
und 31.12., `complete` sagt wahr, und 363 fehlende Tage stehen direkt daneben.

Für den heutigen Einjahresbau liest sich der Nachweis so:

```json
"2024": { "offenses": 345091, "first_date": "2024-01-01",
          "last_date": "2024-12-31", "days_with_offenses": 366,
          "days_in_year": 366, "complete": true }
```

**Vertrag `gold/*` 6 → 7**, weil `dim_date` eine Spalte bekommt.

**Zahlen.** 1'542 → **1'550 Tests**, Standardlauf **1'469**. Acht neue Tests:
der ganze Jahrgang, der im Oktober endende, der im März beginnende, drei
Jahrgänge gemischt, die Abdeckung mit Spanne und Tagen, das Schaltjahr mit 366,
die benannte Lücke mitten im Jahr, und der Nachweis im Manifest. Gold und
Serving neu gebaut, lokales Release `2026-10-03T17-49-45Z`, Feldkatalog,
Referenz und Einstiegsseite neu erzeugt. Die Raten bleiben bei 94,5 und 132,7.

## 03.10.2026 · Notebook 34 kennt die sechste Sterntabelle — und drei Zahlen stimmten schon vorher nicht (#128)

Der offene Punkt aus dem Eintrag zu FR-35. `notebooks/34_gold_sternschema.ipynb`
las in vier Zellen `sum(population) FROM dim_tract`, und sein Sternschema-Bild
zeigte vier Dimensionen. **Kein Test hat das gemeldet**: Notebooks laufen nur im
wöchentlichen Datenlauf, und dort wäre es als Fehler aufgeschlagen — genau die
Falle, die in `AGENTS.md` unter den Fallstricken steht.

Das Notebook benutzt jetzt `gold_pipeline.einwohner_je_stadt` statt einer
eigenen Fassung — und **zeigt den Nenner im Klartext**, bevor es ihn verwendet:

```
SELECT d.city AS city, sum(a.population) AS n FROM dim_tract d
JOIN dim_tract_acs a ON a.geoid = d.geoid AND a.vintage = d.reference_vintage
WHERE d.city IS NOT NULL GROUP BY d.city
```

Das ist der Punkt, an dem ein Notebook mehr kann als eine Funktion: Es erklärt
den Verbund über **zwei** Spalten an der Stelle, an der er zum ersten Mal
gebraucht wird, ohne eine zweite Fassung davon anzulegen. Die Tabellenliste
kommt aus `gold_pipeline.TABELLEN`, nicht mehr aus einem Tupel von Hand — eine
siebte Sterntabelle erscheint dort künftig von selbst. Das Sternschema-Bild hat
einen fünften Strahl bekommen, an zwei Spalten statt an einer, und `dim_tract`
führt dort jetzt `reference_vintage` statt `population`.

**Drei Zahlen stimmten schon vor dieser Änderung nicht.** Sie sind beim Lesen
der Zelle aufgefallen, nicht durch einen Test:

| | stand im Notebook | gemessen am 3.10.2026 |
| --- | ---: | ---: |
| `fact_offense` (zweimal genannt) | 345'073 | **345'091** |
| `silver/crime_offense` im Bild | 348'311 | **348'329** |
| Schritt Silver → Gold (dreimal) | 3'340 | **3'238** |

Die ersten beiden sind die achtzehn Zeilen, die mit der Quellbewegung
dazugekommen sind. Die 3'340 war nie richtig: Der Schritt ist die Zahl der
nicht zählenden Anklagen, und die waren auch mit den alten Zahlen 3'238
(348'311 − 345'073). Eine Zahl, die aus zwei anderen folgt, war von Hand
daneben geschrieben.

**Geprüft und unverändert:** Notebook 33 liest die Serving-Sicht auf Silber,
nicht Gold; Notebook 36 nennt `gold/dim_tract` nur als Pfad. Beide brauchten
nichts. Das Notebook ist mit `nbconvert --execute` durchgelaufen, die Raten
bestätigen die Abgabezahlen: Chicago 94,5, Detroit 132,7, mit den
Grenzfällen 95,6.

## 03.10.2026 · Die Einwohnerzahl bekommt eine Zeitachse (#128)

FR-35, und damit ist Welle 1 auf dem Weg: `run_all --jahre 2021-2026` läuft
jetzt durch bis Serving. Der Riegel vor Gold von heute Morgen ist weg, weil der
Grund dafür behoben ist.

**Der Grund.** `dim_tract` trug `population`, `median_household_income_usd` und
`poverty_rate`, und das ging, solange es einen einzigen Jahrgang gab: Eine
Tabelle mit einer Zeile je Tract kann nur **eine** Einwohnerzahl tragen. Über
sechs Jahrgänge hätte jede Tat denselben Nenner bekommen, auch die von 2021 —
und das Ergebnis hätte vollständig ausgesehen.

**Vertrag `gold/*` 5 → 6.** Die drei ACS-Masse liegen in der neuen Tabelle
`dim_tract_acs`, je Tract **und Vintage**. `dim_tract` behält die
Stadtzuordnung und nennt mit `reference_vintage`, aus welchem Jahrgang sie
kommt. `fact_offense` trägt `population_vintage` und sagt damit je Zeile,
welcher Nenner für sie gilt: bis 2024 das eigene Jahr, darüber der jüngste
vorhandene. **Damit steht FR-36 in den Daten und nicht in einer Fussnote** —
eine Rate für 2025 ruht auf der Bevölkerung von 2024, und die Zeile sagt es
selbst. Geklammert wird auf die geladene Spanne, damit keine Tat auf eine
fehlende Zeile zeigt; ein Wächter prüft das für alle sechs Jahrgänge.

**Die Stadtzuordnung wird nicht je Vintage neu gerechnet.** Das war eine
Entscheidung und keine Auslassung: Ein Tract soll dauerhaft zu einer Stadt
gehören. Würde die Mehrheitsregel gegen die Ortsgrenzen jedes Vintages laufen,
könnte ein Tract 2021 zu Chicago gehören und 2024 nicht — dann sprünge die Rate
aus einem Grund, der nichts mit Kriminalität zu tun hat. `reference_vintage`
macht sichtbar, aus welchem Stand sie stammt.

**Der Nebenbefund war die eigentliche Arbeit.** Die Abfrage „Einwohner je
Stadt" stand an **neun** Stellen im Projekt: im Driftbericht, auf der
Einstiegsseite und in sieben Wächtern, die die Raten in den Abgabedokumenten
halten. In `tools/build_einstieg.py` stand sogar der Kommentar *„Dieselbe
Abfrage wie in tests/test_aenderungen.py — eine Definition"* — zwei Fassungen
sind keine Definition, und mit dem Verbund über zwei Spalten wären es neun
Gelegenheiten geworden, das zweite Prädikat zu vergessen. Wer nur `geoid`
verbindet, bekommt je Tract so viele Zeilen, wie Vintages geladen sind, und das
Ergebnis sieht aus wie eine Zahl. Die Regel steht jetzt einmal in
`gold_pipeline.einwohner_je_stadt`, und ein Test führt die Vervielfachung vor.

**Zwei Tests haben ihre eigene Falle verloren.** `test_architektur_dokument`
verdrahtete die Fünf doppelt — als Zahl und als Zahlwort —, und die Release-Tests
nannten 9, 10 und 11 Tabellen als Konstanten. Beide lesen die Zahl jetzt aus
`gold_pipeline.TABELLEN` und `serving.build_comparison.TABELLEN`.

**Zahlen.** 1'532 → **1'542 Tests**, Standardlauf **1'461**. Die Raten sind
**unverändert**: Chicago 94,5, Detroit 132,7 — dieselben 2'661'953 und 638'635
Einwohner, nur aus einer anderen Tabelle. Gold und Serving neu gebaut, ein
lokales Release `2026-10-03T17-26-24Z`, `docs/feldkatalog.md`,
`docs/referenz/`, die drei Architekturbilder und `docs/einstieg.html` neu
erzeugt. `docs/architektur.md`: 24 → 26 Importkanten, sieben → neun gezeichnete
Pfeile — `gold_pipeline` und `orchestration` greifen jetzt nach
`census_pipeline`, wo die Vintage-Regel wohnt.

**Offen.** Elasticsearch und ClickHouse halten weiterhin das vorige Release;
`pruefe_stand` meldet das zu Recht. Sie werden mit
`python -m serving.load_elasticsearch` beziehungsweise `load_clickhouse`
nachgezogen — das rührt an laufende Container und ist deshalb nicht Teil dieser
Änderung.

## 03.10.2026 · Der Gesamtlauf nimmt einen Jahresbereich, und Gold sagt Nein (#128)

FR-34 aus dem LN2-PRD. `run_all` nahm bisher keinen Jahrgang an: Chicago lief
auf dem Standardwert seines Moduls, und für Detroit stand `--years 2024` als
Konstante in der Stufenliste. `--jahre` nimmt jetzt `2024`, `2021-2026` oder
`2021,2023`. **Vorgabe bleibt 2024** — ein Aufruf ohne die Option tut
byteweise dasselbe wie vorher, ein Mehrjahreslauf ist eine Ansage und kein
Nebeneffekt eines Updates.

**Die Entfaltung gehört nicht in `STUFEN`.** Das war der entscheidende Punkt
am Entwurf: `STUFEN` beschreibt die **Form** der Strecke, und daraus entstehen
das Datenflussbild (`tools/build_architekturbilder.py`) und die Stufenzahlen
auf der Referenz-Startseite — drei Wächter zählen dort vierzehn. Hätte die
Jahresentfaltung `STUFEN` selbst verlängert, wären aus vierzehn Stufen
plötzlich neununddreissig geworden, samt zwei erzeugten Artefakten und ihren
Wächtern. Wie oft eine Stufe läuft, ist deshalb eine Eigenschaft des **Laufs**
und steht in `auswahl`. Jede Stufe sagt über zwei neue Felder, worüber sie sich
wiederholt: `je="jahr"` für die Kriminalquellen, `je="vintage"` für Census und
seine Silver-Tabellen, nichts für NOAA und alles Abgeleitete. Aus 2021–2026
werden so 39 Stufen — nicht 84, weil NOAA je Station einen Vollschnappschuss
lädt und sechs Aufrufe sechsmal dasselbe geholt hätten.

**Ab 2025 bleibt es beim 2024er Vintage.** `vintage_fuer(jahr)` ist
`min(jahr, 2024)`, mit der Messung vom 3.10.2026 als Begründung: Das jüngste
verfügbare ACS-5-Jahres-Vintage **ist** 2024. Sechs Jahrgänge brauchen deshalb
vier Vintages, nicht sechs. Eine Rate für 2025 ruht damit auf der Bevölkerung
von 2024 — das ist keine Hochrechnung, sondern eine geliehene Bevölkerung, und
FR-36 verlangt, dass es überall dabeisteht. Hier steht erst die Mechanik; die
Kennzeichnung in Gold, auf den Dashboards und auf der Seite fehlt noch.

**Mehrere Vintages und Gold im selben Lauf werden abgelehnt, vor der ersten
Stufe.** `build_gold` nimmt ein einzelnes `--vintage` und verbindet alles
damit. Bei vier Vintages bekäme jede Tat von 2021 den Nenner von 2024 — und
das Ergebnis sähe vollständig aus. Sechs Jahrgänge zu laden und das erst in
Gold zu merken, kostet eine Stunde und hinterlässt einen halben Stand; der
Riegel greift deshalb, bevor ein Byte fliesst. Ein Mehrjahreslauf geht
vorerst mit `--bis silver`. Das schliesst **FR-35**, und das ist der nächste
Schritt: `silver/tract` und `silver/place` liegen schon je Vintage, Gold muss
je Jahrgang das passende wählen — und das ändert das Sternschema, also einen
Datenvertrag.

**Nebenbefund.** Argparse fängt `ValueError` aus einem `type=`-Aufruf und
ersetzt die Meldung durch *„invalid jahre_aus_text value: '1999'"*. Der
Benutzer hätte erfahren, dass seine Angabe falsch ist, aber nicht warum — und
das Warum ist der ganze Sinn der Prüfung. `jahre_argument` reicht die
Begründung als `ArgumentTypeError` durch: *„1999 liegt ausserhalb von 2001 bis
2027"*, *„'2021-2019' läuft rückwärts"*.

**Offen geblieben, bewusst:** `leistungsnachweise.md` 7.3 sagt *„Der Zeitraum
ist auf 2024 festgelegt"* und verweist auf die Projektabsprache. Das stimmt
weiterhin — der Controller **kann** jetzt mehr, gebaut wird aber nichts
anderes, solange Gold nur ein Vintage verbindet. Die Absprache zu ändern ist
Artans Teil und gehört zu FR-53 bis FR-55.

**Zahlen.** 1'507 -> **1'532 Tests**, Standardlauf **1'451**. 25 neue Tests:
die Jahresarithmetik, die sechs Leseformen und fünf Fehlerfälle von `--jahre`,
die Entfaltung je Achse, und vier Tests um den Gold-Riegel — darunter einer,
der prüft, dass bei mehreren Vintages **keine** Stufe startet. `docs/referenz/`
neu gebaut. Kein Datenvertrag ändert sich: Bei der Vorgabe 2024 sind die
Befehlszeilen identisch.

## 03.10.2026 · DuckDB bekommt Grenzen, und keine Verbindung kommt daran vorbei (#128)

Erste Anforderung aus dem LN2-PRD (FR-61), und sie stand vor dem
Mehrjahreslauf, nicht danach: **Ohne `memory_limit` nimmt DuckDB rund 80 % des
Arbeitsspeichers der Maschine.** Auf einem Laptop, der nur die Strecke fährt,
ist das richtig. Auf `srv01` mit 7,7 GiB und fünfzehn Diensten ist es die
Stelle, an der ein Lauf über sechs Jahrgänge stirbt — und er stirbt nicht
allein, er nimmt die Nachbardienste mit.

`DUCKDB_MEMORY_LIMIT` und `DUCKDB_THREADS` kommen jetzt aus der Umgebung und
werden auf **jeder** Verbindung gesetzt, die `storage.duckdb` herstellt. Ohne
Angabe bleibt DuckDBs eigene Vorgabe: Wer nichts setzt, merkt nichts.

**Der eigentliche Befund lag daneben.** Der Docstring von `storage/duckdb.py`
las sich schon immer so, als ginge jede Verbindung durch dieses Modul.
Tatsächlich riefen **neun Stellen** `duckdb.connect()` selbst auf — darunter
`build_source_change`, das über alle Bronze-Läufe liest, und
`build_analysis_db`, das die Serving-Datenbank schreibt. Eine Grenze nur im
Modul wäre also eine Zusage gewesen, die an den beiden grössten Abfragen
vorbeigeht. Alle neun laufen jetzt über `storage.duckdb.verbinde`, und ein
Wächter hält das: `test_keine_verbindung_umgeht_die_grenzen` liest `src/` und
`tools/` und nennt jede Stelle, die wieder selbst verbindet.

Ein Wert, den DuckDB ablehnt, lässt die Verbindung **scheitern** statt still zu
verfallen. Eine stillschweigend verworfene Grenze wäre schlimmer als keine: Der
Lauf liefe weiter, mit der Zusage im Protokoll und ohne sie im Prozess. Ein
leerer Wert ist dabei keine Angabe und keine Null — sonst schaltete
`DUCKDB_THREADS=` in einer `.env` die Parallelität ab, ohne dass jemand das
gemeint hätte.

**Zahlen.** 1'496 -> **1'507 Tests**, Standardlauf **1'426** (8 übersprungen,
81 Referenzwächter abgewählt). Elf neue Tests, davon einer der Strukturwächter
oben. `docs/referenz/` neu gebaut — neun Seiten haben sich geändert. Die
Testzahl wurde in `README.md`, `docs/architektur-ist-und-ziel.md`,
`docs/architektur-einseiter.html`, `docs/ln1_konzept.md` (drei Stellen),
`docs/intern/leistungsnachweise.md` (zwei Stellen) und im Kopf dieser Datei
nachgezogen. Kein Datenvertrag ändert sich: Es wird nichts anders geladen oder
gedeutet, nur anders begrenzt.

Die Zeile in Kapitel 10 des Konzepts sagte *„erwartet 1'415 bestandene Tests"*.
Das war schon vorher unscharf — der Standardlauf **sammelt** 1'426 und
überspringt davon 8, bestanden werden also 1'418. Jetzt steht die gesammelte
Zahl dort, und dass acht übersprungen werden.

## 03.10.2026 · Das Notebook erklaert jetzt auch, wie die Historisierung haelt (direkt auf main)

Gefragt war, ob `notebooks/37_quellbewegung.ipynb` exakt erklaert, wie die
Historisierung funktioniert. Antwort: Es erklaerte, **wie Aenderungen gefunden
werden** - nicht, **wodurch sie ein Aufraeumen ueberleben.** Das ist aber der
Unterschied zwischen einem Differenzbericht und einer Historisierung.

Der neue Abschnitt nennt die Mechanik: Die Tabelle ist append-only und
`aufraeumen` fasst nur Raw und Bronze an, Silber nie. Die Datierung klebt, ein
aufgeraeumtes Delta loescht sie nicht. Sie liegt unter
`data/silver/dataset=source_change/` und im hybrid-Modus auf SeaweedFS, nicht
in Git. Dazu Regel 4 - ein Vollabzug bleibt, bis sein Unterschied gezogen ist,
und faellt die Auskunft aus, gibt es keine Freigabe - und Regel 0, der
Referenzstand.

**Vorgefuehrt statt behauptet**, und die Vorfuehrung hat etwas aufgedeckt. Der
Aufraeumbericht laeuft im Notebook **zweimal**, einmal mit den Pins und einmal
ohne, weil sonst ueberall nur "Referenzstand" steht und keine Regel sichtbar
wird. Das Ergebnis ist unbequem:

* **Regel 4 kommt nicht vor.** Kein Lauf wird gehalten, weil sein Unterschied
  noch nicht gezogen waere - er ist ueberall gezogen.
* **Die Pins halten heute nichts, was nicht ohnehin gehalten wuerde.** Ohne sie
  waere genau derselbe eine Lauf entbehrlich. Fast alles traegt *"von Silver
  genannt"*: Silber entdoppelt ueber **alle** Laeufe und nennt sie deshalb alle
  in `derived_from`, und Regel 2 haelt, was Silber nennt.

Daraus folgt: **Fuer die beiden Kriminalitaetsquellen laesst sich derzeit
praktisch nichts aufraeumen.** Von 22 Laeufen ist einer entbehrlich, 24,5 MB,
und der gehoert NOAA. Die Rechnung *"31,9 MB Schnappschuesse fuer 102
geaenderte Zeilen"* beschreibt, was zu gewinnen waere - eingeloest ist sie
nicht. Wer das aendern will, muss an Regel 2 oder an Silber: Ein Silber, das
vom letzten Vollabzug plus den Deltas danach baut, braeuchte die aelteren
nicht mehr, und erst dann traegt der Referenzstand wirklich etwas.

Die Lage ist also: Die Aenderungsgeschichte **ist** gesichert und wuerde ein
Aufraeumen ueberleben. Nur findet das Aufraeumen noch nicht statt. Das steht
jetzt so im Notebook, statt dass die Rechnung aus der `datenhistorie.md` als
erreicht gelesen werden kann.

**Nicht geaendert:** Die LN1-Pins bleiben, bis die Rueckmeldung der Pruefenden
vorliegt. Sie sind die Belege fuer die Zahlen vom 25.9.

---

## 03.10.2026 · Silber neu gebaut, Referenzstand nachgezogen (direkt auf main)

Der zweite Chicago-Vollabzug lag seit dem Morgen in Bronze, ohne dass Silber
ihn kannte. Acht Stufen neu gebaut - Silber, Gold, Serving - in 26 Sekunden,
dazu ein Release und ein nachgezogener Referenzstand.

**Die Verschiebung ist klein und sie erklaert sich selbst.**

| | vorher | nachher | |
| --- | ---: | ---: | ---: |
| `silver/crime_offense` | 348'311 | **348'329** | +18 |
| `gold/fact_offense` | 345'073 | **345'091** | +18 |
| Chicago, Anklagen | 259'625 | **259'643** | +18 |
| Chicago, Vorfaelle | 259'596 | **259'614** | +18 |
| Chicago, verortete Delikte | 251'516 | **251'517** | +1 |
| Raten je 1'000 | 94,5 / 132,7 | **94,5 / 132,7** | unveraendert |

**Warum nur 18 und nicht 366.** Der neue Vollabzug hat 259'638 Zeilen gegen
259'272 am 5.9., also 366 mehr. In Silber kommen davon nur **18** an - und das
ist genau die Zahl, die `source_change` vorhergesagt hat: Von den 371 neuen
Delikten trugen **353 schon die Deltas** vom 17. und 18.9. ein, lange bevor
der Vollabzug lief. Nur 18 trug kein Delta. Die Datierung hat sich damit
selbst bestaetigt, an einer Zahl, die nicht aus ihr stammt.

Und die fuenf **verschwundenen** Delikte? Silber entdoppelt, es loescht nicht -
sie stehen weiter drin, und Gold zaehlt sie mit. Deshalb +18 und nicht +13.
Dass die Quelle sie zurueckgezogen hat, steht in `source_change`; dass sie
trotzdem in der Auswertung sind, ist eine Entscheidung und kein Versehen.

**Der Referenzstand.** `aufraeumen --pinnen stand-2026-10-03` haelt die zwoelf
Laeufe fest, auf denen das neue Gold ruht. Die neun **LN1-Pins bleiben
unangetastet**: Bereits gepinnte Laeufe behalten ihren ersten Grund, und damit
bleiben die abgegebenen Zahlen vom 25.9. reproduzierbar. Beides steht jetzt
nebeneinander in `config/referenzstand.csv`, unterscheidbar an der Spalte
`grund`.

**Release 2026-10-03T10-56-39Z** gebildet und publiziert, 21 Dateien, 42,2 MB;
`AKTUELL.json` zeigt darauf. Danach ClickHouse und Elasticsearch nachgeladen -
`serving.pruefe_stand` hatte gemeldet, dass fuenf Sichten und drei Aliasse noch
das Release vom 21.9. bedienten. Vier Orte, ein Stand.

**78 Zahlen in zwoelf Dokumenten nachgezogen**, von den Waechtern benannt und
nicht gesucht. Unberuehrt geblieben sind die datierten Eintraege dieses
Protokolls und `datenhistorie.md` - was dort steht, war zu seinem Zeitpunkt
richtig und bleibt es. Im Kopfabschnitt oben stehen die neuen Zahlen.

**Zwei Waechter trugen Zahlen von Hand**, und das ist ihre schwache Stelle:
`test_der_einseiter_traegt_dieselben_zahlen` fuehrt eine Liste der Werte, die
an zwei Stellen stehen muessen, und `test_der_manifesteintrag_nennt_die_zahl_der_laeufe`
vergleicht gegen ein festes Paar statt gegen den Text. Beide sind nachgezogen,
beide mit einem Kommentar, der sagt, dass die Zahl dort von Hand gefuehrt wird.

**Der Nebeneffekt, um den es eigentlich ging:** Jetzt laesst sich aufraeumen.
Der Bericht nennt einen entbehrlichen NOAA-Lauf (24,5 MB). Dass die
Aenderungsgeschichte davon unberuehrt bleibt, haelt der Waechter von heute
Nachmittag fest - die Datierung klebt.

---

## 03.10.2026 · Die Datierung klebt, damit das Aufraeumen gehen kann (direkt auf main)

Gefragt war, ob die historischen Aenderungen erhalten bleiben, wenn Raw- und
Bronze-Laeufe geloescht werden. Die Antwort war: ja - **ausser der
Datierung**. Und das war ein Mangel in dem, was drei Stunden vorher gebaut
wurde.

**Was bleibt, und wo.** `silver/source_change` ist append-only. Die Tabelle
liegt unter `data/silver/dataset=source_change/` und im hybrid-Modus zusaetzlich
auf SeaweedFS. `orchestration.aufraeumen` fasst nur Raw und Bronze an, Silver
nie. Regel 4 fragt `build_source_change` direkt: Ein Vollabzug, dessen
Unterschied noch nicht gezogen ist, bleibt - und faellt die Auskunft aus, gibt
es keine Freigabe, sondern eine leere Menge. Je Zeile erhalten: Stadt,
Schluessel, Vergleichspaar, beide Zeitpunkte, Art, Feld, alter und neuer Wert.
**4'718 Zeilen gegen 113,6 MB Bronze - Verhaeltnis 1'581 zu 1.**

**Was nicht blieb.** Die Datierung war als Annotation ausgelegt, bei jedem Bau
frisch gerechnet. Nachgestellt im Wegwerfverzeichnis: Loescht man das Delta,
wird aus `('delta', 'd1')` wieder `('nicht_datierbar', None)` - die
Aenderungszeile bleibt, ihre Datierung ist weg. Dazu kam: **Keine
Aufraeumregel haelt ein Delta, weil die Datierung es braucht.** Heute sind
Chicagos Deltas zufaellig geschuetzt, als "Referenzstand" oder "von Silver
genannt". Nach einem Silver-Neubau und einem verschobenen Referenzstand werden
sie entbehrlich, und der 17.9. waere an 369 Zeilen nicht mehr nachzulesen.

Das widerspricht dem Zweck der Tabelle: den Unterschied herausziehen,
**bevor** der Rohstoff entbehrlich wird. Fuer die zehn Tatsachenspalten galt
das. Fuer die drei Datierungsspalten war es gebrochen.

**Vertrag 3: die Datierung klebt.** Sie nennt den besten Befund, der je
bestimmt wurde, nicht den heutigen. Nachgerechnet wird, was besser wird -
Rangfolge `delta` > `kein_delta` > `nicht_datierbar` -, und nie abwaerts. Die
Spalten sind dieselben, ihre Bedeutung ist es nicht, und deshalb steigt die
Zahl.

Damit braucht es **keine** neue Aufraeumregel: Die Deltas duerfen weg, sobald
ihre Auskunft in der Tabelle steht. Das ist der Punkt - Aufraeumen ist ein
Ziel des Lebenszyklus, nicht ein Unfall, und eine Spalte, die daran zerbricht,
verhindert es.

Der Preis, ausdrücklich: Eine einmal falsch bestimmte Datierung waere
eingefroren. Sie entsteht deterministisch aus den Laeufen, ein Fehler kaeme
also nur aus einem Programmfehler - und dagegen ist Datenverlust der
schlechtere Tausch.

**Zwei Waechter halten das fest.**
`test_die_datierung_verblasst_nicht_wenn_die_deltas_weg_sind` baut, loescht das
Delta, baut erneut und verlangt dieselbe Datierung bei gleicher Zeilenzahl.
`test_eine_bessere_datierung_verdraengt_eine_schlechtere` zeigt die Rangfolge
an einem Fall: `kein_delta` wird zu `delta`, sobald ein Delta den Schluessel
traegt - und das zuerst getroffene Delta bleibt dabei stehen, es wird nicht
durch ein spaeteres ersetzt.

**Zahlen.** 1'494 -> **1'496 Tests**, Standardlauf 1'415. `docs/referenz/` und
`docs/feldkatalog.md` neu gebaut; die Beschreibung von `datierung` nennt jetzt
das Kleben.

---

## 03.10.2026 · Die Deltas datieren, was die Vollabzuege finden (direkt auf main)

Gefragt war, ob sich auch die Deltas vergleichen lassen, statt nur die
Vollabzuege. Die Antwort war dreiteilig, und die mittlere Fassung hat gewonnen.

**Warum ein Delta nicht vergleichen kann.** Es enthaelt nur die bewegten
Zeilen. Eine Zeile, die nicht darin steht, ist entweder unveraendert oder
gelöscht - `verschwunden` ist daraus nicht entscheidbar. Ein naiver Vergleich
haette 88'000 ruhige Zeilen als verschwunden gemeldet. Dazu kommt: Ein Delta
wird ueber das Stempelfeld ausgewaehlt und findet nur, was die Quelle selbst
gemeldet hat.

**Diese blinde Stelle ist jetzt beziffert**, an den Vollabzuegen, die beides
sehen: Ein Delta haette **99 %** von Detroits und **100 %** von Chicagos
Inhaltsaenderungen gefunden. Die acht Ausnahmen sind alle dasselbe Feld,
`nearest_intersection`, und dieselbe Korrektur bei mehreren Delikten -
`Ashley Ave & Ashley Dr` -> `Ashley Ave & Mack Ave` viermal, `Brush St &
Gratiot Ave` -> `Brush St & Clinton St` dreimal -, ohne dass ein Stempel sich
bewegte. Das sieht nach einer Neuberechnung auf Quellseite aus und nicht nach
Einzelbearbeitungen. Fuer die Abgabezahlen harmlos: Das Feld kommt nie nach
Silver.

**Gewaehlt ist die Fassung, die nichts riskiert.** Gefunden wird weiter nur
zwischen Vollabzuegen. Die Deltas erzeugen keine Zeile - sie **datieren**, was
die Vollabzuege finden. Vertrag 2 ergaenzt dafuer drei Spalten:

| `datierung` | heisst |
| --- | --- |
| `delta` | ein Delta im Fenster trug den Schluessel; `zuerst_gesehen_in` nennt das **erste** |
| `kein_delta` | Deltas lagen vor, keines trug den Schluessel |
| `nicht_datierbar` | kein lesbares Delta liegt im Fenster |

Drei Zustaende statt einer Leerstelle, aus demselben Grund, aus dem es die
Markierungszeile `art = 'unveraendert'` gibt: *nichts gefunden* ist nicht
dasselbe wie *nicht nachgesehen*. Und `kein_delta` heisst ausdruecklich nicht
*"nicht angemeldet"* - es hat drei Ursachen, die von dort aus nicht zu trennen
sind: die Quelle hat nichts gemeldet, oder die Aenderung kam nach dem letzten
Delta, oder die Zeile war schon weg.

**Was es bringt, in Zahlen.** Chicagos Fenster ist 28 Tage breit. 369 der
dort gefundenen Zeilen sind jetzt auf den **17.9.** datiert, also 16 Tage vor
dem Vollabzug; sechs weitere auf den 18.9., zwei auf den 5.9. Aus
*irgendwann in dreissig Tagen* wird damit ein Tag.

**Detroit datiert nichts, und das ist richtig.** Seine drei Deltas liefen am
18.9. um 11:08, 11:57 und 14:33 - das letzte Vergleichsfenster endet um
**11:02**. Sechs Minuten zu spaet. Kein Delta liegt in einem Fenster, also
`nicht_datierbar`. Mit dem Monatstakt loest sich das von selbst.

**Die Datierung ist eine Annotation, keine Tatsache des Paares.** Sie wird bei
jedem Bau neu gerechnet, auch fuer die 4'718 schon gezogenen Zeilen - sonst
haette Vertrag 2 nur fuer kuenftige Paare einen Wert gehabt. Sie wird besser,
sobald ein Delta dazukommt, und verblasst, wenn die Deltas aufgeraeumt sind
(**so war es am Nachmittag noch; der Eintrag darueber macht die Datierung
klebrig, weil das Verblassen Datenverlust war**);
die zehn Tatsachenspalten bleiben unberuehrt. Ein Test haelt genau das fest:
bauen, ein Delta nachlegen, nochmals bauen - die Zeilenzahl bleibt, die
Datierung springt von `nicht_datierbar` auf `delta`.

**Ein Fehler, den die Tests gefangen haben.** Der erste Entwurf legte die
Schluesseltabelle in `datiere` mit `CREATE OR REPLACE` an - je Quelle. Damit
loeschte der Durchgang fuer Chicago die Deltas von Detroit wieder, und nur die
letzte Quelle ueberlebte. Aufgefallen ist es, weil die Tests die Datierung je
Quelle pruefen und nicht die Gesamtzahl. Die Tabelle wird jetzt einmal
angelegt, und `datiere` fuellt nur.

**Nachgetragen: `silver/source_change` stand nicht im Vertragsregister.** Das
Modul fuehrte `CONTRACT_VERSION` seit dem 1.10., aber kein Test hielt die Zahl
gegen den Abschnitt "Vertragsversionen"; der Datensatz fehlte in der Abbildung
von `test_vertragsversionen.py`. Beides ist ergaenzt - die Version steigt also
nicht nur, sie wird jetzt auch bewacht.

**`notebooks/37_quellbewegung.ipynb`** zeigt die Datierung mit: auf welches
Delta wie viele Zeilen datiert sind und wie weit vor dem Vollabzug, dazu die
Gegenprobe, welches Fenster ueberhaupt Deltas traf. Der Grenzen-Abschnitt ist
nachgezogen - Punkt 1 lautete "nur Vollabzuege" und heisst jetzt praeziser
"gefunden wird nur zwischen Vollabzuegen, datiert wird mit den Deltas".

**Und noch eine Luecke, auf die das gestossen ist.** Der Feldkatalog leitet
Spalten und Typen aus den Manifesten der gebauten Tabellen ab. Das Manifest von
`source_change` trug **kein `schema`** - als einzige Silver-Tabelle. Folge: Der
Abschnitt im Katalog war **leer**, eine Ueberschrift mit einer Kopfzeile und
nichts darunter, und der Waechter, der jede gebaute Spalte auf eine
Beschreibung haelt, pruefte fuer diese Tabelle gar nichts. Der Werkzeugkopf
verspricht *"der Lauf scheitert und nennt die Spalte"* - er konnte es nie,
weil er keine Spalte sah.

Das Manifest traegt jetzt sein Schema, und damit scheiterte der Lauf wie
vorgesehen und nannte elf Spalten ohne Beschreibung. Alle dreizehn sind
eingetragen; der Katalog hat zum ersten Mal einen gefuellten
`source_change`-Abschnitt. Dabei fiel noch auf, dass ein Vertragswechsel allein
nicht zum Schreiben fuehrte: Die Tabelle ist append-only, und ohne neues Paar
hielt der Lauf sich fuer fertig. Jetzt publiziert er auch, wenn sich Vertrag
oder Schema bewegt haben.

**Zahlen.** 1'486 -> **1'494 Tests**, Standardlauf 1'413. `docs/referenz/` und
`docs/feldkatalog.md` neu gebaut.

---

## 03.10.2026 · Chicago bewegt sich anders als Detroit, und jetzt sieht man es (direkt auf main)

**Entschieden: ein Vollschnappschuss je Stadt und Monat.** Damit ist Punkt 3
aus Abschnitt 8 von `datenhistorie.md` beantwortet und die offene Flanke des
Nachtrags vom 1.10. geschlossen - `source_change` hoert nicht mehr nach den
fuenf Detroit-Schnappschuessen auf zu wachsen.

**Chicagos zweiter Vollabzug** lief am 3.10. um 09:30 UTC: **259'638 Zeilen**
gegen 259'272 am 5.9., Vollstaendigkeit nachgewiesen, Schema-Fingerabdruck
unveraendert. `silver/source_change` waechst von 4'292 auf **4'718 Zeilen**.

**Vier Asymmetrien standen dem im Weg, nicht die eine, die der Code
erwartete.** Im Modul stand *"sobald ein zweiter geladen wird, gehoert hier
eine Zeile hin"*. Das war zu optimistisch:

| Was | Chicago | Detroit |
| --- | --- | --- |
| Lademodus | `mode = full_snapshot` | `extraction_mode = FULL` |
| Startzeitpunkt | `started_at_utc` | `started_at` |
| Form der Bronze-Datei | flache Spalten | Struct `attributes` |
| Schluessel | `id` | `incident_entry_id` |

Die ersten zwei wohnen jetzt im gemeinsamen Manifestleser
(`manifeste.Lauf.vollabzug`, `manifeste.Lauf.begonnen_um`) - dieselbe Loesung
wie bei `FERTIG`, wo `complete` und `SUCCESS` beide gelten. Die anderen zwei
sind Eigenschaften der Quelle (`Quelle.struct`, `Quelle.schluessel`). Ohne das
haette das Modul auch zwei Chicago-Vollabzuege nicht gefunden: Es las nur
`extraction_mode`.

Beim Lesen der flachen Spalten kommt `storage.parquet_spalten` zum Einsatz und
nicht `DESCRIBE` - der Pfad traegt `city=` und `ingest_date=`, und daraus
haette DuckDB zwei Hive-Spalten abgeleitet und als Quellfelder verglichen. Zwei
Felder, die sich je Lauf aendern und nichts bedeuten.

**Das Testdoppel ist weg.** `FalscherLauf` war eine eigene Klasse mit drei
Attributen, kannte nur Detroits Vokabular und waere beim Umbau gruen
geblieben - ein Doppel prueft, was man ihm beigebracht hat. Jetzt baut der
Test echte `manifeste.Lauf`-Objekte, und `test_nur_vollschnappschuesse_werden_verglichen`
laeuft ueber **beide** Staedte.

**Der Befund.** Das Paar 5.9./3.10. - 28 Tage - bringt 371 neu, 49 geaendert,
5 verschwunden, 1 beruehrt. Die Gegenprobe stimmt auf die Zeile: 371 - 5 = 366,
und genau 366 Zeilen mehr hat der neue Schnappschuss. **`verschwunden` hat
damit zum ersten Mal Belege** - fuenf Delikte, die Chicago aus dem Jahrgang
2024 entfernt hat.

Die beiden Staedte bewegen sich sichtbar unterschiedlich. Bei Detroit sind
78 % aller Feldbewegungen die drei Zeitstempel, und von den fachlichen 22 % ist
`case_status` allein 70 % - die Quelle fuehrt den Verfahrensstand nach. Bei
Chicago sind 62 % der Bewegungen fachlich, und sie sind Umklassierungen:
`arrest` 15-mal, davon **13-mal von `false` auf `true`** und zweimal zurueck -
ein Haftvermerk wird auch zuruckgenommen -, dazu `fbi_code`, `description`,
`iucr` und `primary_type`. Dass diese vier dieselbe Umklassierung beschreiben,
ist gemessen und nicht behauptet: Drei Delikte bewegten alle vier Felder, eines
drei von vier, keines nur eines.

Einmal bewegte sich der Tatzeitpunkt selbst - Chicago vom 12.5. auf den
4.1.2024, Detroit ein Fall um sieben Tage. Das betrifft jede Zeitreihe und
jede Monatszelle in Gold.

`location`, `latitude`, `longitude` und `_extra` ruehrten sich **nicht**.
Chicagos `rauschen` bleibt deshalb leer, und das ist ein Messergebnis:
`location` galt als Rauschkandidat, weil es die Koordinaten doppelt fuehrt.

**`notebooks/37_quellbewegung.ipynb`** fuehrt das alles vor - mit der
Gegenprobe gegen die Bronze-Manifeste, den Beispielen woertlich aus der
Tabelle, und einem Abschnitt, der die Grenzen ausdruecklich nennt: nur
Vollabzuege, nur was zwischen zwei Aufnahmen sichtbar ist, und zwei ungleiche
Fenster von sieben und 28 Tagen, aus denen sich keine Rate je Monat rechnen
laesst. Es steht in `BELEGEN` und laeuft im Datenlauf nach dem Bau; es sind
reine Abfragen, also Sekunden.

**Zahlen.** 1'483 -> **1'486 Tests**, Standardlauf 1'405. `docs/referenz/`,
`docs/feldkatalog.md` und die drei Architektur-SVGs neu gebaut - der
Importgraph hat mit `storage/parquet.py` ein Modul mehr.

---

## 03.10.2026 · Vier Jobs weniger, und ein Waechter, der ohne Daten nicht urteilt (direkt auf main)

**Der rote Lauf.** Seit dem 1. Oktober war CI auf jedem Pull Request rot, und
zwar an einer Stelle: `test_einstieg.py` meldete `2024-01-01` und `2024-12-31`
als Erzeugungszeitstempel auf der Einstiegsseite. Es ging zwei Tage als
"Actions gehen nicht" durch. Beide Daten sind aber die Jahresgrenzen der
Faktentabelle und kommen nachweislich aus dem Release - lokal stehen sie auf
der Erlaubnisliste, und der Test ist gruen.

Der Fehler lag im Waechter. Seine Erlaubnisliste entsteht erst aus dem
Release; `data/` ist nicht versioniert, ein frischer Klon hat also keines, und
dann ist die Liste leer und **jedes** Datum ein Fremdkoerper, auch das
richtige. Er ueberspringt sich jetzt mit `kein Release - die Erlaubnisliste
waere leer`, so wie drei andere Tests derselben Datei es schon taten. Geprueft
wird damit dort, wo die Daten liegen: auf dem eigenen Rechner und im
Datenlauf. Beide Richtungen sind belegt - mit Release prueft er, ohne Release
ueberspringt er.

**Der Zuschnitt der Actions.** Bis heute lief eine Matrix aus zwei
Betriebssystemen und zwei Python-Versionen, dazu ruff und der Referenzbau:
sechs Jobs, rund **34 verrechnete Minuten** je Lauf. Windows wird zum
doppelten Satz abgerechnet und brauchte doppelt so lange wie Linux - allein
die beiden Windows-Jobs waren 26 dieser 34 Minuten. Am 1. Oktober liefen acht
Laeufe, also etwa 270 Minuten an einem Tag. Seit dem 21.9. weist GitHub den
Wochenlauf mit *"The job was not started because recent account payments have
failed or your spending limit needs to be increased"* ab; er scheiterte
zweimal nach drei Sekunden, ohne je zu starten. Dass dabei ein Schluessel
fehle, war eine Fehldiagnose: `CENSUS_API_KEY` liegt seit dem 13.9. als Secret
vor.

Drei Jobs statt sechs:

| Job | Wann | Verrechnet |
| --- | --- | ---: |
| `pruefung` - Linux 3.11, aus den Bereichen, ruff vorangestellt | jeder Pull Request und Push | ~4 |
| `windows` - Windows, Lockfile-Stand 3.13 | nur Push auf main | ~13 |
| `kanarienvogel` - Linux, `3.x` | woechentlich, darf rot werden | ~3 |

Ein Pull Request kostet damit **vier statt vierunddreissig** Minuten.

Was jeder Job traegt, und warum nicht anders: Linux **3.11** installiert aus
den Bereichen in `pyproject.toml` - das Lockfile kann es nicht, numpy 2.5
verlangt 3.12 - und ist damit der einzige Beleg, dass die Zusage
`requires-python = ">=3.11"` noch stimmt. Linux, weil die drei
PDF-Reproduktionen gegen `poppler-utils` definiert sind und sich anderswo
ueberspringen. `ruff` im selben Job statt in einem eigenen: vierzehn Sekunden
werden sonst als ganze Minute verrechnet. Windows nur auf main - es hat genau
einen Fehler gefunden, den `\r`-Fehler in beiden PDF-Werkzeugen, und das
rechtfertigt keine dreizehn Minuten je Push. Der Kanarienvogel haelt die
Zusage nach oben offen ehrlich: `pyproject.toml` nennt keine Obergrenze, und
genau das war der Zustand, in dem Python 3.14 mit `\z` statt `\Z` die S3-Seite
des hybrid-Modus still null Laeufe finden liess. Er loest absichtlich auf die
neueste Fassung auf und darf rot werden, ohne dass jemand etwas geaendert hat.

Der Job `referenz` faellt weg. Er baute die Code-Referenz und haengte sie als
Artefakt an - aber `docs/referenz/` ist versioniert, das Artefakt war eine
Kopie dessen, was ohnehin im Repository liegt, und die Tests bauen es auf
jedem Pull Request zweimal.

**Zahlen.** Die Differenz zwischen Standardlauf und ganzer Suite stand noch
als `40` in `ln1_konzept.md` und als `658 von 698` im Kopf von
`datenlauf.yml`; richtig sind **1'401 von 1'482**, also 81. 1'476 -> **1'482
Tests** durch den neuen Waechter unten.

`projektabsprache.md` nennt weiterhin 633 Tests, und das ist richtig: Das
Papier ist ein Schnappschuss der Abstimmung, kein mitwachsendes Dokument.
Falsch war seine Stichtagszeile - sie behauptete, **alle** Zahlen seien am
6. September erhoben, waehrend das Papier ausdruecklich datierte `Nachtrag`-
und `Nachgemessen`-Bloecke bis zum 20. September traegt. Sie sagt das jetzt:
Grundstand 6. September, Spaeteres mit eigenem Datum, dazu der Verweis auf den
Kopfabschnitt von `AENDERUNGEN.md` fuer die laufenden Zahlen. Die Zahl zu
aendern haette das Papier nur anders falsch gemacht.

**Und ein Waechter dafuer.** Dass diese Zeile zwei Wochen zurueckhing, hat
kein Test gesehen - sie ist keine Zahl, sondern ein Satz ueber Zahlen.
`tests/test_projektabsprache.py` prueft jetzt die eine nachpruefbare Zusage
darin: dass das genannte juengste Datum das juengste ist. Dazu, dass jeder
`Nachtrag`-Marker ein lesbares Datum traegt, dass keiner vor dem Grundstand
liegt, dass alle im selben Jahr liegen - sonst waere `vom 20. September` ohne
Jahresangabe nicht eindeutig - und dass das Muster ueberhaupt etwas findet.
Diese letzte Probe ist die Lehre vom 19.9.: Ein Muster, das nach einem Umzug
nichts mehr trifft, laesst den Vergleich auf zwei leere Mengen fallen und
bleibt gruen.

Vorgefuehrt statt behauptet: Gegen vier veraenderte Fassungen des Papiers -
Zeile nennt das alte Datum, neuer Nachtrag ohne Nachziehen, Nachtrag ohne
Datum, Zeile ganz entfernt - wird der Waechter rot; gegen das echte Papier
gruen. Der Marker `referenzstand` fehlt ihm absichtlich: Er haelt Prosa gegen
Prosa, braucht keine gebauten Daten und soll deshalb auf jedem Pull Request
laufen.

---

## 03.10.2026 · Die Hive-Falle hat jetzt eine Stelle statt drei Kommentare (direkt auf main)

DuckDB leitet aus einem Pfad im Hive-Muster Spalten ab, die in keiner Datei
stehen: unter `dataset=fact_offense/release=.../part-0001.parquet` ergaenzt
`DESCRIBE SELECT *` die Spalten `dataset` und `release`. Dreimal in zwei
Wochen hat das etwas kaputt gemacht - `load_elasticsearch` haette zwei Felder
zu viel abgebildet, die Einstiegsseite zeigte je Datensatz **24 statt 22**
Spalten, und beim Anhaengen in `build_source_change` passten die Spaltenzahlen
nicht mehr. Behoben wurde es jedes Mal an der betroffenen Stelle, mit
demselben Kommentar daneben. Drei Kommentare sind kein Schutz, sondern drei
Gelegenheiten, den vierten zu vergessen.

`storage.parquet` ist diese eine Stelle: `parquet_schema` und
`parquet_spalten` lesen das Arrow-Schema der Datei, nicht eine Abfrage
darueber. Die Begruendung steht einmal im Modulkopf; `load_clickhouse.felder`,
`load_elasticsearch.felder` und `tools/build_einstieg.messe` verweisen nur
noch darauf.

`silver_pipeline.schema_of` bleibt unveraendert. Es faehrt `DESCRIBE` ueber
Relationen mit ausgeschriebenen Spalten, und ein Vergleich der gebauten
Manifeste gegen die Arrow-Schemata zeigt beidseitig dieselben Spalten -
`crime_offense` 27 zu 27, `weather_day` 11 zu 11. Die Falle hat nur
`SELECT *`.

**Was der neue Waechter prueft.** `tests/storage/test_parquet.py` haelt beide
Seiten fest: dass der Helfer die Spalten der Datei nennt, und dass `DESCRIBE`
sie weiterhin dazuerfindet - mit Einzelpfad wie mit Dateiliste. Faellt die
zweite Haelfte eines Tages, hat DuckDB sich geaendert, und dann gehoeren die
Warnungen nachgezogen statt der Test angepasst. Eine Warnung vor einer Falle,
die es nicht mehr gibt, ist genauso irrefuehrend wie keine.

**Zahlen.** 1'470 -> **1'476 Tests**. `docs/referenz/` neu gebaut (43 Seiten),
weil `storage/parquet.py` hinzukommt.

---

## 01.10.2026 · Was die Quelle geändert hat, steht jetzt in einer Tabelle (#126)

`docs/intern/datenhistorie.md` rechnete am 16.9. vor, was beim Aufraeumen
verlorengeht: **31,9 MB Schnappschuesse fuer 102 geaenderte Zeilen.** Die
Bewegung der Quellen - Detroit aendert Eintraege noch Jahre nach der Tat - ist
selbst ein Gegenstand, und sie steckte nur implizit in den Bronze-Laeufen.

`silver_pipeline.build_source_change` zieht sie heraus:
`silver/dataset=source_change`, **append-only**, eine Zeile je geaendertem
Feld. Aus den fuenf vorhandenen Detroit-Schnappschuessen sind das **4'292
Zeilen** ueber vier Paare, in 1,3 Sekunden.

**Die Messungen des Papiers wurden nachgerechnet und stimmen** - Zeile fuer
Zeile: 102 mit echter Inhaltsaenderung, 147 nur `updated_at` bewegt, und je
Feld 249 / 121 / 89 / 14 / 1 sowie zehn echte Beschreibungsaenderungen. Ein
Waechter mit dem Marker `referenzstand` haelt das fest. Das Papier hatte von
Hand gemessen; jetzt misst der Code dasselbe.

**Was ohne Normalisierung passiert waere.** `ESRI_OID` ist die Zeilennummer
der ArcGIS-Antwort und bewegt sich bei **88'677 von 88'685** Zeilen; 150 von
160 Beschreibungsaenderungen waren reine Leerzeichen. Faktor **870** Rauschen,
in dem die hundert echten Aenderungen nicht zu finden sind.

**Eine Mehrdeutigkeit im Papier war aufzuloesen.** Abschnitt 5.1 nennt die
Option *"ohne Zeitstempel"*, begruendet die Empfehlung aber damit, dass eine
nur beruehrte Zeile "eine eigene Beobachtung" sei. Beides zusammen geht nicht.
Aufgeloest: Zeitstempel zaehlen nicht als Inhaltsaenderung, werden aber
aufgezeichnet, und eine Zeile, an der sich nur sie bewegt haben, traegt
`art = 'beruehrt'`. Davon gab es im ersten Paar 147.

**Das Aufraeumen kennt die Tabelle jetzt.** Neue Regel: Ein Vollschnappschuss,
dessen Unterschied noch nicht gezogen ist, bleibt stehen. Sie steht am
**Ende** der Kette, und das ist Absicht - sie ist die einzige Regel, die von
allein vergeht. Stuende sie weiter vorn, verdeckte eine voruebergehende
Bedingung die dauerhafte, und ein Lauf saehe nach *"einmal ziehen, dann darf
es weg"* aus, wo in Wahrheit ein Delta darueber haengt.

**Zwei Fehler beim Bauen, beide lehrreich.**

1. **Ein Paar ohne Aenderung war nicht von einem ungeprueften zu
   unterscheiden.** Zwischen den beiden Schnappschuessen vom 18.9. (07:51 und
   11:02) hatte sich in drei Stunden nichts bewegt - also schrieb der
   Vergleich keine Zeile, und die neue Aufraeumregel haette die beiden Laeufe
   **fuer immer** gesperrt. Jetzt traegt ein solches Paar eine Markierungszeile
   mit `art = 'unveraendert'`, und das ist selbst eine Beobachtung.
2. **Zum dritten Mal in zwei Wochen die Hive-Spalten.** Beim Anhaengen an den
   Bestand passten die Spaltenzahlen nicht: DuckDB leitet aus dem Pfad
   `dataset=source_change` eine Spalte `dataset` ab, die in keiner Datei
   steht. Dieselbe Falle traf am 28.9. `load_elasticsearch` (dort als Warnung
   im Docstring festgehalten) und am 1.10. die Einstiegsseite, wo sie zwei
   Spalten zu viel anzeigte. Konsequenz hier: Die Spalten stehen ausgeschrieben
   in `SPALTEN`, kein `SELECT *`.

**Fuer die Analyse bereit, ohne Zusatzcode.** `build_analysis_db` findet
Silver-Tabellen von selbst; `source_change` ist damit sofort in DuckDB
abfragbar. Erste Befunde: `3072 -> 3002` ist mit 43 Faellen die haeufigste
Umcodierung - genau der Code, den das Papier mit 1'404 Anklagen und
`mapping_status = ambiguous` markiert hat. Und es gibt deutliche
Umklassierungen, etwa 43-mal von Koerperverletzung auf Sachbeschaedigung.

**Offen und draengend.** Papier 5.2 empfahl einen Vollschnappschuss je Stadt
und Monat. Nicht umgesetzt: `run_all` laedt Detroit mit `--mode delta`. **Nach
den fuenf vorhandenen Schnappschuessen entsteht kein neues Vergleichspaar
mehr** - die Tabelle hoert auf zu wachsen, nicht weil sich nichts aendert,
sondern weil wir nicht mehr hinsehen.

**Zahlen.** 1'445 → **1'470 Tests**.
## 01.10.2026 · Die Einstiegsseite — eine Datei, kein Dienst (#127)

Wer ankommt, will wissen: Was liegt hier, und wo frage ich es? Das brauchte
bisher jemanden, der es erklaert. `tools/build_einstieg.py` schreibt
`docs/einstieg.html` - **erzeugt, nicht gepflegt.** Dieselbe Bauart wie
`build_referenz.py` und `build_architekturbilder.py`.

Kein zusaetzlicher Dienst: Die Frage *"was liegt hier?"* braucht keinen
laufenden Prozess, sondern eine Antwort, die stimmt. Auf der Seite stehen
Release-Kennung, Vertragsversion und Code-Verweis, die Datensaetze mit Zeilen-
und Spaltenzahlen, die Kennzahlen beider Staedte, die Gueteziffern gegen die
Schwellen des Publish-Gates, und die drei Zugaenge mit je einem Beispiel.
**Jede Zahl wird beim Erzeugen gemessen.**

**Kein Zeitstempel - und das ist die Entscheidung, die die Seite traegt.** Ein
*"zuletzt erzeugt am ..."* waere verlockend und machte zwei Laeufe
unvergleichbar; ein festgehaltener Dienstzustand waere schlimmer: eine Seite,
die behauptet, Kibana laufe, weil es vor drei Tagen lief. Fuer alles Lebendige
nennt sie den Befehl (`serving.pruefe_stand`) statt eines Ergebnisses von
gestern. Ein Test prueft, dass **kein** Datum darauf steht, das nicht aus dem
Release kommt.

**Die Rate je 1'000 ist nicht neu erfunden.** Sie kommt aus derselben Abfrage,
mit der `tests/test_aenderungen.py` die Zahl hier im Protokoll bewacht. Eine
zweite Definition waere eine zweite Wahrheit.

**Was beim Bauen schiefging, und was es lehrt.** Die erste Fassung zeigte
ueberall **zwei Spalten zu viel** - 24 statt 22 bei `fact_offense`. Ursache:
`DESCRIBE SELECT * FROM read_parquet(...)` zaehlt die Hive-Spalten mit, die
DuckDB aus dem Pfad ableitet, und im Release sind das **zwei**: `dataset` und
`release`. Der Docstring von `load_elasticsearch.felder` warnt seit dem 28.9.
genau davor - und zwar vor der ersten; die zweite steuert das
Release-Verzeichnis bei. Jetzt kommt die Spaltenzahl aus dem Arrow-Schema, und
ein Waechter rechnet sie gegen die Dateien nach.

Ausserdem gefunden und behoben: kleingeschriebene Staedtenamen in einer von
zwei Tabellen, `0,0 MB` fuer alles unter 50 KB (jetzt `< 0,1`), zwei
abgeschnittene Beispielabfragen, eine unsinnige CSS-Regel.

**Zahlen.** 1'435 → **1'445 Tests**.

---

## 01.10.2026 · Vier Orte, und niemand verglich sie (#124)

Es gibt inzwischen vier Stellen, die behaupten, die Daten zu zeigen: die
Arbeits-Gold-Schicht (auf der die DuckDB-Sichten liegen), ClickHouse,
Elasticsearch und die Kibana-Dashboards. Jede prueft sich **beim Laden** gegen
das Release. Danach prueft niemand mehr, ob sie noch dasselbe sagen.

Das Szenario ist nicht ausgedacht: Ein neues Release entsteht, ClickHouse wird
nachgezogen, Elasticsearch vergessen. Die Dashboards zeigen weiter den alten
Stand - ohne Hinweis, weil der Alias brav irgendwohin zeigt und alle Zahlen in
sich stimmig sind. **Jede Stelle ist konsistent, und das Ganze ist falsch.**

`serving.pruefe_stand` stellt eine Frage an alle vier und nimmt das Release als
Massstab. Dass jede Tabelle und jeder Index die Release-Kennung im Namen
traegt, war bisher Lesbarkeit; jetzt ist es die Grundlage der Antwort.

Vorgefuehrt: Alias auf einen alten Index umgelegt, Werkzeug gelaufen -
*weicht ab, z.B. fact_offense-19990101t000000z*, Rueckgabewert 1, mit dem
Befehl, der es zusammenbraechte. Zurueckgelegt, wieder gruen.

**Was das Werkzeug gefunden hat, bevor es fertig war.** Drei Fehler, alle in
Sachen, die seit Tagen als erledigt galten:

1. **Der Compose-ClickHouse war unbenutzbar.** Der Einstiegspunkt meldet
   *"neither CLICKHOUSE_USER nor CLICKHOUSE_PASSWORD is set, disabling network
   access for user 'default'"* - der Dienst antwortete nur von innen. Der
   Healthcheck merkte nichts davon, weil `/ping` keine Anmeldung braucht: Der
   Container stand auf **healthy** und war trotzdem nicht ansprechbar. Behoben
   mit `CLICKHOUSE_SKIP_USER_SETUP`.
2. **`load_clickhouse` war nicht wiederholbar.** `CREATE TABLE IF NOT EXISTS`
   plus bedingungsloser Insert heisst: Ein zweiter Lauf fuegt ein zweites Mal
   ein. Aus 345'073 Zeilen wurden 690'146. Aufgefallen ist das, als ein Lauf
   nach einem gescheiterten Abgleich wiederholt wurde - also genau dann, wenn
   man es am wenigsten gebrauchen kann. Jetzt `CREATE OR REPLACE TABLE`, das
   ClickHouse atomar ausfuehrt.
3. **Die Zahlen kamen als Text.** ClickHouse liefert `UInt64` in JSON je nach
   Einstellung als `"345073"` statt `345073`; JSON kann 64 Bit nicht
   verlustfrei als Zahl. Unter `:latest` ging es gut, unter dem in
   `docker-compose.yml` gepinnten **24.8** schlug jeder Abgleich an, obwohl
   nichts fehlte. Der Testklient verliess sich auf eine Servervoreinstellung;
   die Fassung im Modul setzt sie ausdruecklich.

**Und die Fehlermeldung stuerzte dabei selbst ab.** `f"{wert:,}"` wirft bei
allem, was keine Zahl ist - die Meldung ueber einen Abgleichsfehler war also
genau dann unbrauchbar, wenn die Abweichung der *Typ* war. Jetzt nennt sie
Wert und Typ, und das war es, was den Fehler sichtbar machte.

**Der ClickHouse-Klient ist ins Modul gezogen.** Bis hierher weigerte sich
`load_clickhouse.main`, ohne `--trocken` zu laufen: Ein Klient werde gereicht
und nicht gebaut. Als Trennung gedacht, hiess das praktisch, dass das Modul
seine eigene Aufgabe nicht erledigen konnte und jeder Aufrufer denselben
Klienten neu schrieb - der Test tat es, `pruefe_stand` haette es wieder getan.
`python -m serving.load_clickhouse` laeuft jetzt zum ersten Mal durch; das
Release liegt dafuer lesend in ClickHouses `user_files`.

**Nebenbei: die Ports haengen jetzt an 127.0.0.1.** Keiner dieser drei Dienste
verlangt eine Anmeldung, und Docker schreibt seine Weiterleitungen an der
Rechnerfirewall vorbei.

**Zahlen.** 1'404 → **1'435 Tests**.

---

## 28.09.2026 · Kibana, und die Dashboards stehen als Code (#123)

Ein im Browser zusammengeklicktes Dashboard lebt in Kibanas eigenem Index. Es
laesst sich nicht lesen, nicht vergleichen, nicht begruenden, und es ist weg,
sobald jemand den Container neu aufsetzt. Alles andere in diesem Projekt ist
reproduzierbar; das waere die eine Stelle, an der man sich auf einen Zustand
verlaesst, den niemand nachbauen kann.

`serving/build_kibana` beschreibt die Dashboards deshalb und legt sie ueber die
Saved-Objects-Schnittstelle an. **Drei Bretter, 13 Tafeln, 17 Objekte.**

**Eine Beschreibung, zwei Darstellungen.** Jede `Tafel` sagt einmal, was sie
zeigt. Daraus entsteht beides: das Lens-Dokument fuer Kibana **und** die
gleichwertige Elasticsearch-Abfrage. Ein Test stellt sie wirklich und prueft,
dass etwas zurueckkommt. Damit ist nicht nur belegt, dass das JSON angenommen
wurde, sondern dass die Tafel auch etwas anzeigen *kann* — ein Dashboard, das
sauber importiert und leer bleibt, ist bei erzeugten Dashboards der Normalfall.

**Die erste Datei mit Docker.** Bis hierher liefen ClickHouse und
Elasticsearch von Hand gestartet, und das ging, solange sie nichts voneinander
wollten. Kibana will: Es braucht Elasticsearch unter einem aufloesbaren Namen,
und auf Dockers Standardbruecke gibt es keine Namensaufloesung. Ein Netz, das
jemand von Hand anlegt, ist genau die Voraussetzung, die beim Nachbauen fehlt —
also `docker-compose.yml`, mit allen drei Diensten und benannten Volumes.

**Was Kibana nicht prueft, und wir jetzt schon.**

- *Das Zeitfenster.* Kibana zeigt beim Oeffnen die letzten 15 Minuten; unsere
  Daten enden 2024. Ohne `timeRestore` oeffnet sich jedes Dashboard leer, und
  nichts deutet darauf hin, dass nur der Zeitraum falsch steht. Das Fenster
  kommt aus dem Release.
- *Gruppieren auf `text`.* `source_offense_description` liegt als `text` mit
  `.keyword`-Unterfeld. Eine Tafel, die das Feld direkt gruppiert, importiert
  anstandslos und bleibt leer. Ein Test haelt die Entscheidung gegen die echte
  Abbildung im Index — und prueft auch die Gegenrichtung, damit niemand
  vorsorglich ein `.keyword` an ein Feld haengt, das schon `keyword` ist.
- *Verweise ins Leere.* Kibana legt ein Dashboard auch dann an, wenn seine
  Tafeln fehlen; beim Oeffnen steht dann *Could not locate that panel*.
- *Kacheln, die nichts anzeigen.* Ein XY-Diagramm zeigt genau einen
  Gruppierungs- und einen Aufteilungsverweis. Eine dritte Gruppierung laege in
  den Spalten und wuerde nirgends verwendet.

**Zwei Fehler im eigenen Entwurf, gefunden am Bild.**

1. Drei Bretter haben je eine Tafel `gesamt`, zwei davon heissen verschieden —
   *Delikte insgesamt* und *Treffer*. Ohne den Brettnamen in der Kennung
   ueberschrieb das letzte Anlegen die anderen. Jetzt traegt jede Kennung ihr
   Brett, und ein Test haelt die Eindeutigkeit fest.
2. Der Tagesverlauf war nach Haeufigkeit sortiert (0, 12, 17, 16, …) und damit
   eine Rangliste statt eines Verlaufs. `Eimer` kennt jetzt eine Ordnung, und
   sie gilt in beiden Darstellungen gleich.

**`unique_count` schaetzt.** Kibana setzt es auf `cardinality` um, und das ist
HyperLogLog — bis zur Genauigkeitsschwelle exakt, darueber ungefaehr, ohne dass
die Kachel es sagt. Die Schwelle wird jetzt gesetzt statt der Voreinstellung
ueberlassen. Gemessen liegen die beiden Kacheln bei **1'146** Tracts und
**429** Quellcodes, weit darunter.

**Die Bilder entstehen, statt abgelegt zu werden.**
`tools/build_dashboardbilder.py` fotografiert die laufenden Dashboards nach
`docs/bilder/`. Ein Werkzeug und kein Test: Es braucht die Dienste, geladene
Daten und einen Chrome, und das gehoert in die Hand dessen, der die Abgabe
baut. Kibanas eigene Bildausgabe (*Reporting*) braucht eine kostenpflichtige
Lizenz.

**Der README kannte die Analyseplattform bisher gar nicht** — auch ClickHouse
nicht. Abschnitt 2.6 traegt sie jetzt nach, mit Ports, Zusagen und der
Begruendung, warum die Ports verschoben sind.

**Zahlen.** 1'353 → **1'404 Tests**. Der Standardlauf sammelt davon **1'327**;
das Konzept nennt beide.

---

## 28.09.2026 · Elasticsearch neben ClickHouse — für die Fragen, die SQL schlecht stellt (#122)

Zwei Kopien derselben Daten sind ein Fehler, solange beide dasselbe können.
Diese kann etwas anderes, und das ist gemessen und nicht behauptet:

- **Volltext.** `source_offense_description` trägt **421** verschiedene
  Beschreibungen. Wer „explosive" sucht, findet in Elasticsearch **12** Fälle
  über **drei** Beschreibungen hinweg, ohne eine davon zu kennen. In ClickHouse
  wäre das `LIKE '%EXPLOSIVE%'` über 345'073 Zeilen.
- **Umkreis.** **342'726** der 345'073 Zeilen tragen Koordinaten. *Alle Delikte
  im Umkreis von 500 m* ist eine `geo_distance`-Zeile — im Chicagoer Loop sind
  das **3'394**. Genau diese Frageform braucht eine Wirkungsanalyse zu einer
  ortsgebundenen Massnahme.

**Drei Indizes, nicht fünf.** `dim_date` (Kalender) und `dim_city_day`
(Wetterzahlen) tragen weder Text noch Ort. Sie liegen in ClickHouse und
gehören nicht ein zweites Mal abgelegt — dasselbe Argument, mit dem
`serving/__init__` gegen materialisierte Tabellen argumentiert.

**Dieselbe Zusage wie bei ClickHouse.** Geladen wird in einen Index, dessen
Name das Release trägt; erst nach bestandenem Abgleich zeigt der **Alias**
darauf. Elasticsearch legt einen Aliaswechsel atomar um, wenn Entfernen und
Hinzufügen in einem Aufruf stehen.

**Eindeutigkeit wird erzwungen statt geschätzt.** Elasticsearch hat keine
exakte Zählung verschiedener Werte — `cardinality` schätzt (HyperLogLog) und
trägt keinen Nachweis. Stattdessen ist der Schlüssel die Dokumentkennung: Zwei
gleiche Schlüssel ergeben ein Dokument, und die Zeilenzahl fällt. Die
Zeilenprüfung **ist** damit die Schlüsselprüfung. Ein Test hält das fest.

**Was der Lauf gegen einen echten Dienst gefunden hat.** Das Testdoppel hatte
`GET /_alias/<name>` als gutmütig nachgebildet. Der echte Dienst antwortet mit
**404**, solange der Alias nicht existiert — also beim allerersten Laden immer,
und `ignore_unavailable` hilft dort nicht, es gilt für fehlende Indizes.
Gefragt wird deshalb die Gesamtliste und in Python gefiltert. Dieselbe Lehre
wie beim ClickHouse-Teil: Ein Doppel prüft, was man ihm beigebracht hat.

**Gemessen statt angenommen.** Kein einziger der 345'073 Zeitstempel trägt
Bruchteile einer Sekunde. Elasticsearchs `date` löst Millisekunden auf und
verliert hier also nichts — aber das ist eine Messung und keine Eigenschaft der
Welt, und deshalb hält `pruefe_zeitgenauigkeit` sie fest, statt sie zu glauben.

**Der Lauf.** 351'440 Dokumente in drei Indizes, in 10 Sekunden, jeder gegen
das Release abgeglichen (Zeilen, Schlüssel, Verteilung). Release
`2026-09-21T12-55-05Z`, unverändert — es wurde nichts neu gebaut.

**Nebenbei richtiggestellt.** Konzept 10 versprach, `python -m pytest` liefere
die Gesamtzahl. Der Standardlauf wählt die Referenzwächter ab und sammelt
**1'276** von 1'353; die Zeile nennt jetzt beide.

**Zahlen.** 1'322 → **1'353 Tests**.

---

## 22.09.2026 · Ein Pfadmuster fand unter Python 3.14 keinen einzigen Lauf (direkt auf main)

Zehn Tests in `tests/storage/` wurden auf meiner Maschine rot, auf einem
sauberen `main` und ohne dass jemand Code angefasst hätte. Die Ursache lag
nicht im Projekt, sondern eine Schicht darunter.

`glob_regex` in `storage/backend.py` baut aus einem Muster wie
`**/run_*/manifest.json` einen regulären Ausdruck — Segment für Segment, und
jedes Segment über `fnmatch.translate`. Das hängt an jedes Ergebnis einen Anker
für das **Stringende**. Der musste weg, sonst stünde mitten im Pfadmuster ein
Stringende; die Zeile schnitt dafür ein `\Z` ab.

**Python 3.14 schreibt `\z`.** Kleingeschrieben. Das Abschneiden griff nicht
mehr, der Anker blieb stehen:

```
^(?s:station=[^/]*)\z/(?s:run_[^/]*)\z/(?s:manifest\.json)\z$
```

Ein Stringende vor einem `/` ist eine Bedingung, die nichts erfüllt. Jedes
Muster mit einem Platzhalter in einem **nicht letzten** Segment traf ab da auf
gar nichts. Muster, deren einziger Platzhalter hinten stand, liefen weiter —
deshalb fielen von acht Glob-Fällen genau fünf um und nicht alle.

`Storage.laeufe` und `list_files` schicken jeden S3-Schlüssel durch diesen
Filter. Die S3-Seite des `hybrid`-Modus fand damit **null Läufe**, still und
ohne Fehlermeldung: leere Listen, ein `KeyError: 'fact_offense'`, ein
„Kein vollständiger Bronze-Lauf". Alle zehn roten Tests hingen an dieser einen
Zeile.

Sie schneidet jetzt beide Schreibweisen ab.

### Ändern sich dadurch die Zahlen? Nein — nachgemessen, nicht angenommen

Auf 3.12 und 3.13 erzeugen alte und neue Fassung **byte-identische** Ausdrücke;
für `run_*`, `manifest.json`, `**`, `dataset=*`, `a*b*c` und `*` einzeln
verglichen. `fnmatch.translate` liefert dort ausschliesslich `\Z`, und genau
das schnitt die alte Zeile ab. Der Unterschied besteht allein unter 3.14, und
dort nur zwischen „kaputt" und „richtig".

Die volle Testsuite gegen drei Interpreter:

| | Suite | `referenzstand` |
| --- | ---: | ---: |
| 3.12.8 | 1'214 grün | 75 grün |
| 3.13.0 | 1'215 grün | 75 grün |
| 3.14.6 | 1'214 grün | 75 grün |

3.13 zählt einen Test mehr, weil `test_ein_zweiter_lauf_liefert_dieselben_dateien`
nur dort läuft — die Marke in `docs/referenz/erzeugt-mit.json` nennt 3.13, und
unter 3.14 überspringt sich der Test.

Alle Zahlen der Abgabe entstanden unter 3.13. Sie gelten unverändert für
Release `2026-09-21T12-55-05Z`.

### Zwei Dinge, die dabei sichtbar wurden

**Die API-Referenz war überholt**, sobald die Zeile geändert war — der Wächter
auf 3.13 hat es gefangen, `docs/referenz/` ist neu gebaut (drei Dateien,
Zeilennummern und die neue Konstante). Unter 3.14 hätte niemand es gemerkt:
Dort überspringt sich derselbe Wächter.

**Getestet wird, was nicht zugesagt ist.** `pyproject.toml` sagt
`requires-python = ">=3.11"` ohne obere Grenze; die CI-Matrix fährt `3.11` und
`3.13`. 3.14 ist damit eine Version, die das Projekt verspricht und nie prüft —
weshalb dieser Fehler auf jeder Maschine grün war ausser meiner.

---

## 22.09.2026 · Auch die vier Dimensionen kommen nach ClickHouse (direkt auf main)

Das Modul war auf `fact_offense` verdrahtet. Jetzt trägt es fünf `Ziel`-Sätze —
je Tabelle Sortierung, Schlüssel, Verteilung für den Abgleich, optional
Partitionierung und `LowCardinality`.

### Was der Versuch mit ClickHouses eigener Ableitung gezeigt hat

Die Dimensionen von Hand über `CREATE TABLE … AS SELECT * FROM file(…)` zu
laden lief **sofort in denselben Fehler**, den `ddl()` abfängt: *Sorting key
contains nullable columns*. Parquet meldet alles als nullbar, also auch jeden
Sortierschlüssel. Man kommt mit `assumeNotNull()` durch — und hat dann eine
Tabelle, die nicht sagt, welche Spalten wirklich leer sein dürfen.

### Drei Entscheidungen, die nicht ableitbar sind

**`LowCardinality` nur für die grossen zwei.** Bei 85 Zeilen (`dim_offense`),
366 (`dim_date`) oder 732 (`dim_city_day`) ist das Wörterbuch teurer als der
Text. Nur `fact_offense` und `dim_tract` tragen welche.

**Die Verteilung meidet Wahrheitswerte.** DuckDB liefert `True`, ClickHouse
über TSV `1` — der Abgleich schlüge an, ohne dass etwas fehlt. Deshalb nur Text
und ganze Zahlen.

**`dim_tract` gruppiert über `(state_fips, county_fips)`, nicht über `city`.**
Letzteres trägt bei 5'227 der 6'282 Tracts NULL, und wie zwei Engines NULL
sortieren, ist nichts, worauf ein Nachweis ruhen sollte.

### Der Schlüssel darf zusammengesetzt sein

`dim_city_day` hat 732 Zeilen, aber nur 366 verschiedene Daten — über `date`
allein hätte der Abgleich die Hälfte nicht geprüft. Der Schlüssel ist jetzt ein
Tupel, gezählt über `count(DISTINCT (a, b))` beziehungsweise `uniqExact(a, b)`.

### Und ein Fehler, der genau die Warnung war, die ich selbst gegeben hatte

Der erste Ladelauf von `dim_tract` scheiterte am Abgleich: *`('17', '001', 19)`
fehlt in ClickHouse*. Nichts fehlte. Mein HTTP-Klient las TSV und verwandelte
alles Ziffernförmige in `int` — aus County `'001'` wurde die Zahl `1`. Genau
die führenden Nullen, vor denen Projektabsprache Punkt 2 warnt und die ich zwei
Antworten zuvor als Elasticsearch-Falle beschrieben hatte.

Behoben mit `FORMAT JSONCompact`, das die Typen mitliefert. Das `Klient`-
Protokoll sagt jetzt ausdrücklich, dass `abfrage` Werte mit ihrem Typ
zurückgeben muss — wer TSV liest und rät, baut sich diesen Fehler ein.

### Geladen und geprüft

Gegen ClickHouse 26.9.1, aus Release `2026-09-21T12-55-05Z`:

| Ziel | Zeilen | Schlüssel | Spalten |
| --- | ---: | ---: | ---: |
| `fact_offense` | 345'073 | 345'073 | 22 |
| `dim_offense` | 85 | 85 | 11 |
| `dim_tract` | 6'282 | 6'282 | 14 |
| `dim_date` | 366 | 366 | 11 |
| `dim_city_day` | 732 | 732 | 11 |

Alle fünf Abgleiche bestanden, alle fünf Sichten umgelegt, zusammen unter einer
Sekunde.

### Ein Mangel in den eigenen Integrationstests

Nach dem Laden aller fünf war die Sicht `fact_offense` plötzlich weg — die
Dimensionen standen, die Fakten nicht. Ursache: Die beiden Integrationstests
liefen in `default` und räumten im `finally` `DROP VIEW fact_offense` auf.
`sicht_umlegen` benennt die Sicht immer nach dem Ziel, also legen sie dieselbe
Sicht an wie ein echter Ladelauf — **und löschen beim Aufräumen eine, die ihnen
nicht gehört.**

Auf einem ClickHouse, das einen echten Stand bedient, hätte ein Testlauf ihn
abgeschaltet. Behoben: Jeder Test bekommt eine eigene Datenbank
(`pruefung_<zufall>`), die danach ganz verschwindet. `default` bleibt unberührt
— nachgeprüft.

**Zahlen.** 1'317 → **1'322 Tests**.

---

## 22.09.2026 · Der erste Schritt zur Analyseplattform: ClickHouse (direkt auf main)

`serving/load_clickhouse.py`. Noch kein Docker, keine laufende Datenbank — der
Teil, der die Arbeit macht: DDL und Ladeschicht für `fact_offense`.

### Die Zusage, die nicht verlorengehen darf

Alles bis hierher ruht auf unveränderlichen Läufen: Ein Stand ist ganz da oder
gar nicht. Eine Datenbank kennt das nicht. Deshalb lädt das Modul **nie** in
`fact_offense`, sondern in `fact_offense_<Release>`, prüft, und legt erst dann
die Sicht darauf um. Fällt die Prüfung, bleibt der alte Stand stehen — dieselbe
Zusage wie beim `.part`-Umbenennen in `storage`.

### Abgelesen gegen entschieden

Die Spaltenliste kommt aus dem Parquet des Releases, damit eine neue
Gold-Spalte nicht stillschweigend fehlt. Entschieden sind Sortierung,
Partitionierung und `LowCardinality`. Ein Test hält beides gegeneinander: Für
jede Spalte muss ein Typ entschieden sein, sonst bricht der Bau — statt zu
raten.

### Drei Dinge, die erst beim Bauen auffielen

**Parquet markiert jede Spalte als nullbar.** Übernähme man das, wären alle 22
Spalten `Nullable` — gemessen sind es **acht**. Die Nullbarkeit wird jetzt
gezählt, nicht geglaubt.

**`nibrs_code` trägt drei NULL** (die unmapped-Zeilen aus Chicago) und wäre der
natürliche dritte Sortierschlüssel gewesen. Ein nullbarer Sortierschlüssel
verlangt in ClickHouse `allow_nullable_key`. Drei Zeilen von 345'073 sind
diesen Schalter nicht wert; die Sortierung ist `(reporting_city, date)`, und
`ddl()` weist zurück, wenn eine Schlüsselspalte NULL bekommt.

**`Nullable(LowCardinality(String))` verweigert ClickHouse** — die Schachtelung
muss andersherum. Fällt ohne laufende Datenbank nicht auf; ein Test hält es
jetzt fest.

### Der Abgleich

Zeilenzahl, `count(distinct offense_id)` und die Verteilung über Stadt ×
`mapping_status` × `geo_status`. Eine Prüfsumme über den Inhalt wäre stärker,
liesse sich zwischen zwei Engines aber nicht ehrlich vergleichen — sie hängt an
der Textdarstellung von Zahlen und Zeitstempeln.

### Zwölf Tests, keiner braucht ClickHouse

`FalscheDatenbank` ist ein paar Listen, wie `FakeS3Client` in `storage`. Die
beiden wichtigsten sind die Gegenproben: Eine fehlende Zeile und eine
verschobene Verteilung lassen die Sicht **stehen**. Nur eine Prüfung fasst das
echte Release an — ob für jede Gold-Spalte ein Typ entschieden ist; sie trägt
`referenzstand`.

**Zwei eigene Fehler unterwegs**, beide im Test und nicht im Modul: Das
Beispiel-Parquet liess DuckDB `41.7` als `DECIMAL` lesen statt als `DOUBLE`,
und der gefälschte Klient ordnete die Verteilungsabfrage der Zeilenzahl zu,
weil auch sie `count()` enthält. Das Modul hat sich in beiden Fällen korrekt
geweigert.

Dazu ein dritter, den ein bestehender Wächter fand: `args.data_root` muss durch
`for_root` gehen, sonst scheitert der Lauf im `s3`-Modus. Nachgezogen.

### Nachgereicht: gegen ein echtes ClickHouse

Der Docker-Daemon lief eine Stunde später, und damit liess sich prüfen, was
erzeugter Text nie zeigt. **Die Schachtelung war der Beweis wert**:
`Nullable(LowCardinality(String))` sah richtig aus und wird von ClickHouse
verweigert — ohne laufende Datenbank wäre das bis zum ersten Ladelauf
unentdeckt geblieben.

Gegen ClickHouse 26.9.1, aus dem Release `2026-09-21T12-55-05Z` geladen:

| | |
| --- | --- |
| Zeilen | 345'073, Abgleich bestanden, Sicht umgelegt |
| auf der Platte | 17,4 MiB in 12 Parts (Parquet: 14,3 MB) |
| `reporting_city` | `LowCardinality(String)` |
| `nibrs_code` | `LowCardinality(Nullable(String))` |
| `offense_id` | `String` — ohne NULL kein Nullable |

**Der Sortierschlüssel wirkt messbar.** Dieselben Fragen wie in Notebook 34:

| Abfrage | gelesene Zeilen von 345'073 |
| --- | ---: |
| Stadt + Code + ein Tag | **8'192** |
| Code + ein Monat, beide Städte | **30'684** |
| Deliktfamilie, ohne Stadt- und Datumsfilter | 345'073 |

8'192 ist eine Granule — ClickHouse überspringt den Rest, weil
`(reporting_city, date)` die Sortierung ist. Die Zeiten liegen bei 3 bis 5 ms
und damit **nicht** unter DuckDB (0,4 bis 4,5 ms). Bei diesem Umfang gewinnt
ClickHouse nichts; der Gewinn läge bei vielen gleichzeitigen Lesern.

**Die Gegenprobe am echten System:** Ein Ladelauf, der nur 1'000 statt 345'073
Zeilen schreibt, lässt die Sicht stehen. Die halbe Tabelle liegt daneben und
stört niemanden — genau wie ein abgebrochener `.part`-Upload.

Zwei Tests halten das fest; sie überspringen sich, wo kein ClickHouse läuft
(`CLICKHOUSE_URL`, Vorgabe `http://localhost:18123/`).

**Zahlen.** 1'303 → **1'317 Tests**.

---

## 22.09.2026 · Ein drittes Architekturbild: der Systemkontext (direkt auf main)

Die beiden bisherigen Bilder zeigen je eine **Innenansicht** — wer wessen Code
benutzt, und was `run_all` tut. Was fehlte, war die Aussensicht: woher die
Daten kommen, wer die Strecke anstösst, wo sie liegt und womit sie gebaut ist.

`docs/bilder/architektur-kontext.svg`, erzeugt von demselben Werkzeug wie die
anderen beiden. Vier Bänder, weil das vier verschiedene Fragen sind:
**Entwicklungswerkzeuge**, **Systemkontext** mit den fünf Quellen, **Datenfluss**
über die vier Schichten, **Steuerung** links mit gestrichelten Pfeilen, und
**Speicherorte** unten.

### Jede Zahl darin ist gelesen, keine geschrieben

Das ist der Punkt, an dem das erste Bild zwei Tage zuvor gescheitert war — es
führte seine Kantenzahl als feste `19` mit, während der Graph 23 hatte. Hier
kommen sie alle aus dem Code:

| im Bild | gelesen aus |
| --- | --- |
| die fünf Quellen | `run_all.STUFEN`, über das Modul je Stufe mit `quelle` |
| die vier Schichten | `run_all.GRUPPEN` |
| die vier Steuerungsmodule | das Verzeichnis `orchestration/` |
| `local \| s3 \| hybrid` | `storage.config.BACKENDS` |
| DuckDB 1.5.5 | **`requirements.lock`**, nicht die installierte Umgebung |
| 14 Notebooks, 6 Generatoren | die Verzeichnisse selbst |

Die DuckDB-Version aus der Sperrdatei statt aus `importlib.metadata` zu lesen
ist kein Detail: Sonst hinge das Bild am Rechner, auf dem es entsteht, und der
Reproduzierbarkeitstest wäre anderswo rot.

**Warum DuckDB erst ab Silver eingerahmt ist.** Raw und Bronze entstehen mit
Python und pyarrow — dort wird abgelegt, nicht gerechnet. Erst Silver rechnet,
und in Serving kommt die zweite Rolle dazu: derselbe Motor ist der Zugang für
eigene Abfragen. Der gestrichelte Rahmen sagt das, statt es der Bildunterschrift
zu überlassen.

### Fünf neue Wächter

Reproduzierbarkeit und Wohlgeformtheit gelten jetzt für alle drei Bilder
(`ALLE` statt `(PAKETE, FLUSS)`). Dazu vier eigene: die Zahlen im `aria-label`,
jede Quelle und jede Schicht als sichtbarer Kasten, die gepinnte
DuckDB-Version, und die Speichermodi gegen `BACKENDS`. Kommt eine sechste
Quelle dazu, fällt der Test — statt dass sie still fehlt.

### Beim Zeichnen aufgefallen

Drei Kollisionen im ersten Entwurf: Die Beschriftung *Datenfluss* lag im
Pfeilbündel der Quellen, die Untertitel der Speicherkästen sassen auf der
Kastenkante, und der DuckDB-Rahmen reichte eine Zeile zu weit nach unten in die
Speicherorte hinein. Alle drei sind Rechenfehler in den Masszahlen, keine
Geschmacksfragen — und sie fallen nur auf, wenn man das Bild ansieht statt nur
das SVG zu lesen.

`docs/architektur.md` heisst jetzt *„in drei Bildern"*, die Übersicht steht als
Abschnitt 1 davor, die übrigen sind nachnummeriert.

**Zahlen.** 1'298 → **1'303 Tests**.

---

## 21.09.2026 · Das Release der Abgabe (direkt auf main)

**`2026-09-21T12-55-05Z`**, 21 Dateien, 42,5 MB, Commit `1fc6bba` — dem Kopf
von `main` — mit **`git_dirty: false`**. Alle 21 Prüfsummen nachgerechnet.

Bis hierher zeigte `AKTUELL` auf ein Release, das ein Notebook-Lauf nebenbei
erzeugt hatte: Im `hybrid`-Modus bildet **jeder grüne Gesamtlauf** ein Release
und legt den Zeiger um, und Notebook 36 ruft `run_all` dreimal je Durchlauf.
Zeiger, Code und Dokumentation standen dadurch auf drei verschiedenen Commits.
Jetzt auf einem.

### Ändern sich dadurch die Zahlen? Nein — nachgemessen, nicht angenommen

Vor dem Bau wurde je Tabelle ein Abdruck über den **sortierten Inhalt** aller
Spalten genommen, danach noch einmal. **Alle dreizehn Tabellen sind identisch**,
in Zeilenzahl und Inhalt:

| | Zeilen |
| --- | ---: |
| `silver/crime_offense` | 348'311 |
| `silver/tract` · `place` · `weather_day` | 6'282 · 2'206 · 55'465 |
| `gold/fact_offense` | 345'073 |
| `gold/dim_tract` · `dim_offense` · `dim_date` · `dim_city_day` | 6'282 · 85 · 366 · 732 |
| `serving/comparison_day` · `_week` · `_month` | 13'264 · 2'506 · 620 |
| `serving/partition_quality` | 24 |

Das Gate ebenso: `inside_city` 97,451 %, `exact` 95,4905 %, `unmapped`
0,0009 %.

**Warum es auch nicht anders sein konnte:** Zwischen dem Commit des vorigen
Release und `main` hat sich unter `src/crime/` **genau eine Zeile** geändert —
eine Zahl in einem Docstring von `build_comparison`. Keine Logik. Dazu kommt
die Idempotenz, die Notebook 36 mit drei Neubauten belegt.

**Für die Abgabe heisst das:** Jede Zahl in `ln1_konzept.md`,
`leistungsnachweise.md`, im README und in den Notebooks gilt unverändert für
Release `2026-09-21T12-55-05Z`. Es gibt nichts nachzuziehen.

Lokal liegen noch vier Releases (161 MB): dieses, das erste saubere vom
19.9. und die beiden, die weiter unten als Beleg zitiert werden. Alles übrige
steht auf SeaweedFS.

---

## 20.09.2026 · Das erste Architekturbild zählte 19 Kanten, hatte aber 23 (direkt auf main)

Christian ist beim Lesen von `architektur.md` über das erste Bild gestolpert.
**Zu Recht, und schlimmer als gedacht.**

### Das Bild log über sich selbst

`tools/build_architekturbilder.py` rechnet die gezeichneten Pfeile aus — und
schrieb die Gesamtzahl daneben als feste `19`. Der Importgraph hat **23**
Kanten. In der Fusszeile stand damit *„Nur 6 der 19 Kanten sind gezeichnet"*,
und das Dokument schrieb es ab.

Das ist der unangenehmste Fall dieser ganzen Durchsicht: Das Bild wird aus dem
Code erzeugt, ein Test prüft die byteweise Reproduzierbarkeit, und genau
deshalb glaubt man ihm. Eine hartkodierte Zahl darin ist ein gezeichnetes Bild
mit einem Generator davor.

Zwei weitere Fehler im selben Bild: Die Beschreibung nannte *„Zuoberst
gold_pipeline"* — zuoberst steht längst `orchestration`, das Gold und Serving
anstösst. Und die Fusszeile endete auf *„manifeste alle ausser "* mit nichts
dahinter, weil inzwischen jedes Paket `manifeste` benutzt und die Liste leer
blieb. Alle drei rechnet der Generator jetzt.

### Das Dokument dazu

| Aussage | stand da | gemessen |
| --- | --- | --- |
| Kanten im Importgraph | 19 | **23** |
| gezeichnete Pfeile | drei | **sechs** |
| Kanten auf die Fundamente | sechzehn | **siebzehn** |
| Ingestion-Pakete | fünf | **vier** |
| Produktionscode | 10'569 Zeilen | **12'704** |
| Prosa | 11'600 Zeilen | **12'983** |
| Docstrings | 295 | **339** |
| Test-Docstrings | 512 | **733** |
| Dokumente | zwölf | **sechzehn** |

Der Kopfsatz *„mehr Erklärung als Code"* stimmt weiterhin — aber der Abstand
ist von einem Zehntel auf zwei Prozent geschmolzen. Das steht jetzt dort.

### Die Würfel fehlten ganz

Auf die Frage, ob das Dokument die drei festen Würfel vermerkt: **nein**, mit
keinem Wort. Und sie liegen auch nicht dort, wo man sie vermutet — nicht in
Gold, sondern in **Serving**. Gold hält den Stern und aggregiert nicht;
`serving.build_comparison` baut `comparison_day`, `_week`, `_month` und dazu
`partition_quality`, das je Stadt und Monat die Güte der Zuordnungen darunter
ausweist. Neuer Abschnitt *„Gold ist der Stern — die Würfel liegen in
Serving"*.

Nebenbei trug der Modulkopf von `build_comparison` noch die alte Zeilenzahl
344'617; jetzt 345'073.

### Der Wächter, der das hätte fangen müssen

`test_die_bildbeschreibung_nennt_die_echten_zahlen` gab es bereits — er prüfte
aber nur die **Paketzahl** im `aria-label`. Die Kantenzahl lief daneben frei.
Er prüft jetzt beide, dazu die Fusszeile und die Stufenzahl des zweiten Bildes
(die er vorher zwar auslas, aber nie verglich).

Dazu neu `test_das_dokument_nennt_dieselben_kanten_wie_der_graph`. Ein erster
Entwurf davon suchte die Zahl *irgendwo* im Text und ging durch, obwohl die
Aussage daneben zurückgedreht war — die Zahl stand noch an einer zweiten
Stelle. Er prüft jetzt die **Sätze** und liest dabei auch ausgeschriebene
Zahlwörter.

**Zahlen.** 1'297 → **1'298 Tests**.

---

## 20.09.2026 · Ein Wächter hält die Dokumentzahlen gegen das Release (#121)

`tests/test_dokumentzahlen.py`, vier Tests, Marke `referenzstand`. Er schliesst
die Lücke, durch die in dieser Woche die halbe Dokumentation veraltet ist, ohne
dass etwas rot wurde.

### Wie er prüft

**Nicht** „steht Zahl X an Stelle Y" — das wäre eine zweite Liste, die selbst
veraltet. Sondern umgekehrt: Er misst die Kennzahlen aus `release.json` und den
Schichten darunter, sammelt jede Tausenderzahl aus den Dokumenten und meldet
jede, die einer Kennzahl **nahe** ist, ohne eine zu sein. Das ist genau die
Signatur einer veralteten Fassung.

Die Schwelle liegt bei **0,3 %**. Die tatsächlich gefundenen Abweichungen lagen
zwischen 0,001 % und 0,14 %; die nächstgelegene echte Nachbarzahl (`88'278`
gegen `88'686`) bei 0,46 %. Gegengeprobt: `348'311` in `README.md` zu `347'957`
zurückgedreht meldet er

```
README.md:40  347'957 sieht aus wie eine veraltete Fassung von
              silver/crime_offense = 348'311
```

Zahlen auf `'000` bleiben aussen vor — „rund 348'000" ist eine Näherung, keine
Kennzahl. Zeilen, die einen Lauf oder eine datierte Messung festhalten, stehen
in `SCHUTZ` und dürfen veralten; das ist ihr Zweck.

**Wann er läuft.** Weder auf Pull Requests noch im Datenlauf — beide hätten den
falschen Datenstand, der eine gar keinen, der andere einen frischeren als die
Dokumente. Er gehört zu `python -m pytest -m referenzstand`, gegen den
gepinnten Stand, und dort vor allem vor einer Abgabe.

### Der volle `referenzstand`-Lauf deckte zehn weitere Stellen auf

Zum ersten Mal in dieser Woche komplett gefahren. Er fand, was der
Zahlensweep nicht sehen konnte:

| Dokument | stand da | gemessen |
| --- | --- | --- |
| `zaehlperspektiven.md` erste Woche 2024 | 6'694 Taten | **6'711** |
| letzte Woche 2024 | 1'647 Taten | **1'650** |
| `ASSAULT AND BATTERY/SIMPLE ASSAULT` | 16'837 Zeilen | **16'806** |
| Codes mit mehreren Beschreibungen | 34 Chicago, 43 Detroit | **35** und **42** |
| `ambiguous` mit Zeilen 2024 | 16 (5'140 Zeilen) | **17** (5'122), übrige **drei** |
| Läufe im Silver-Manifest | drei Chicago, zwei Detroit | **sieben** und **acht** |
| Detroit-Zeilen in Silver | 88'685 | **88'686** |
| `datenhistorie.md`, Code `3072` | 1'443 Anklagen, 1'403 Taten | **1'404** und **1'365** |

### Eine eigene Korrektur

Meine Nachführung von Detroits Mehrfamilien-Vorfällen war **falsch**: Ich hatte
auf allen Silver-Zeilen gerechnet und kam auf 6'758 (8,4 %). Das Dokument
rechnet auf der **Tatebene**, also auf `fact_offense`, und dort sind es
**4'233 (5,3 %)**, der Überhang **4'569 statt 7'377**. Aufgefallen ist es dem
bestehenden Wächter `test_die_mehrfamilien_vorfaelle_stimmen`, nicht mir. Der
neue Wächter rechnet jetzt ebenfalls auf der Tatebene, und ein Kommentar
dort sagt, warum.

### Zwei Wächter spiegelten selbst einen überholten Stand

`test_der_manifesteintrag_nennt_die_zahl_der_laeufe` verlangte fest `(3, 2)`
Läufe; beide Städte laden inzwischen Deltas, und die Zahl wächst mit jedem. Und
`test_die_mehrdeutigen_beschreibungen_stimmen` prüfte Chicagos
Beschreibungs-Mehrdeutigkeit gegen einen Vertrag, den es seit dem 19.9. nicht
mehr gibt — seit beide IUCR-Hälften in `source_offense_description` stehen, ist
der Anteil null. Er prüft jetzt die Null.

Ausserdem trug `tools/build_feldkatalog.py` Detroits Überzählung mit „3,9 %"
hartkodiert; der Feldkatalog ist erzeugt, und eine Handkorrektur darin hätte der
nächste Lauf überschrieben.

**Zahlen.** 1'293 → **1'297 Tests**, davon 75 abgewählt.

---

## 20.09.2026 · Alle Dokumente gegen Release `2026-09-19T23-05-26Z` nachgeführt (#121)

Die Frage war: Stimmen die Referenzzahlen in den Dokumenten noch mit dem
aktuellen Release? **Bei den meisten nicht.** 117 verschiedene Tausenderzahlen
stehen in den fünfzehn Dokumenten, und ausgerechnet die am häufigsten
wiederholten waren die veralteten — `259'272` allein 23-mal, `347'957` und
`344'617` je zwölfmal.

Nachgeführt sind **81 Zeilen in neun Dokumenten** plus die Stand-Tabelle in
dieser Datei, der Einseiter und die Literalliste im Wächter.

### Die Kennzahlen

| | stand da | Release `…23-05-26Z` |
| --- | --- | --- |
| `silver/crime_offense`, Zeilen | 347'957 | **348'311** |
| `gold/fact_offense`, Taten | 344'617 | **345'073** |
| Chicago, Taten | 259'272 | **259'625** |
| Chicago, Fälle und Vorfälle | 259'243 | **259'596** |
| Detroit, Anklagen | 88'685 | **88'686** |
| Detroit, Taten | 85'345 | **85'448** |
| Detroit, Fälle und Vorfälle | 80'229 | **80'230** |
| `weather_day` | 55'449 | **55'465** |
| Detroit, Delikte in der Rate | 84'658 | **84'761** |
| Detroit, Rate je 1'000 | 132,6 | **132,7** |

### Die abgeleiteten Tabellen

`mapping_status` auf Tatebene: Chicago 247'877/3'697/7'695/3 →
**248'187/3'718/7'717/3**, Detroit 81'195/1'403/2'747/0 →
**81'325/1'365/2'758/0**. `geo_status` in `eine-zahl.md`: `outside_city` 6'007 →
**6'010**, `missing_coordinate` 1'748 → **2'098**.

In `zaehlperspektiven.md` mussten drei Tabellen neu gerechnet werden. Die
auffälligste: Detroits Vorfälle in mehr als einer Deliktfamilie stiegen von
4'148 (5,2 %) auf **6'758 (8,4 %)**, der Überhang beim Summieren je Familie von
4'474 auf **7'377 (9,2 %)**. Das ist kein Rundungsdrift, sondern eine Folge der
angeschlossenen Arrest Charges.

### Die Prozentangaben

| | stand da | gemessen |
| --- | --- | --- |
| Chicago ohne Koordinate | 0,67 % | **0,81 %** |
| Chicago Verortungsquote | 99,33 % | **99,19 %** |
| Detroit zählt zu hoch | 3,9 % | **3,8 %** |
| Zeilen in der doppelten Stunde | 48 | **49** |

### Was stehen bleibt, und warum

Historische Belege sind **nicht** angefasst: die Manifestauszüge des Laufs
`run_20260905T174633859259Z` in `eine-zahl.md` und `ln1_konzept.md` 8.3, die
datierten Messungen in `ausblick.md` („gemessen am 13.9.2026", „am 14.9.2026"),
die Speicher-Evaluation mit Detroits damaligen 88'685 Zeilen, der Satz über die
beiden Vollschnappschüsse, und `datenhistorie.md` als Ganzes — das Dokument
*ist* der Verlauf.

### Geprüft und richtig

`6'282` Tracts, `2'206` Orte, `13'264`/`2'506`/`620`/`24` in Serving, `251'516`
Chicago-Delikte, `2'661'953` und `638'635` Einwohner, Rate `94,5`, Fallebene
`124,6`, `10'475` im Auffang `90Z`, `97,0 %` echte NIBRS-Delikte, Detroit
`0,29 %` ohne Koordinate, die ACS-Lücken (Wayne 9,6 % und 6,4 %, Cook 1,7 % und
0,3 %), `83,35 %`/`83,44 %`/`93,0 %`/`49,4 %` zu H7, `55,9 %` gegen `54,6 %` am
17.9., und die sieben Prüfsummen in `docs/quellen/README.md`.

**Was dabei auffiel:** `test_architektur_dokument.py` hält den Einseiter gegen
den langen Text und die Stand-Tabelle — dieser Wächter hat die Inkonsistenz
sofort gemeldet. Für die übrigen 80 Zeilen gibt es keinen. Ein Wächter, der die
Kennzahlen der Dokumente gegen `release.json` hält, wäre die eigentliche
Lösung; er bräuchte die Marke `referenzstand`.

---

## 20.09.2026 · Der Cachezustand in H6 war behauptet, nicht gemessen (#121)

Christian ist beim Lesen von Notebook 36 über diese Zeile gestolpert:

```python
print(f"   Cachezustand: warm -- die Daten lagen vom vorigen Lauf im "
      f"Seitencache des Betriebssystems")
```

**Zu Recht.** Im Block „Umgebung" wird alles andere gemessen —
`platform.system()`, `duckdb.__version__`, die Dateigrösse aus `stat()`. Der
Cachezustand war der einzige fest verdrahtete String, und er trug eine
Begründung mit sich, die selbst eine Annahme über das Betriebssystem ist.

Inhaltlich war die Aussage plausibel: Die drei Läufe folgen unmittelbar
aufeinander, und H2 liest kurz davor alle sechs Tabellen. Plausibel ist aber
nicht gemessen, und genau das ist der Anspruch dieses Notebooks.

### Jetzt wird es gezeigt

Wer alle Parquet-Dateien liest und dabei einen Durchsatz erreicht, den keine
SSD liefert, hat sie aus dem Arbeitsspeicher gelesen. Gemessen: **61,6 MB in 9
Dateien in 4 ms, also 16 bis 18 GB/s** — ein Mehrfaches dessen, was eine
NVMe-SSD schafft. Die Zelle prüft die Schwelle selbst und schreibt
„Cachezustand: unklar", wenn der Durchsatz unter 10 GB/s liegt; dann wäre er
auch von Platte möglich.

### Und dass es für den Befund nicht trägt

Der wichtigere Teil. Das vollständige Lesen kostet 4 ms; selbst zwanzigmal
langsamer wären es 0,1 s gegen rund 27 s Laufzeit. Der warme Cache ist hier
also **keine Einschränkung**, sondern eine Randnotiz — anders als in den
Notebooks 31 und 33, wo Lesen gegen Lesen verglichen wird und er den
gemessenen Vorteil tatsächlich drückt. Auch das steht jetzt gerechnet in der
Zelle statt als Vorbehalt in der Prosa.

---

## 20.09.2026 · Das erste Release aus sauberem Arbeitsbaum (#121)

**Neues Release** `2026-09-19T23-05-26Z`, 21 Dateien, 42,2 MB — und das erste
mit **`git_dirty: false`**. Commit `8bc6fd6`.

Bis hierher trug jedes Release `git_dirty: true`. Damit reicht der Commit als
Herkunftsnachweis nicht: Was im Arbeitsbaum stand, ist nirgends festgehalten,
und ein Wiederaufbau aus dem Commit könnte etwas anderes ergeben. Die Zahlen,
die in `ln1_konzept.md` und `leistungsnachweise.md` stehen, haben jetzt eine
zitierfähige Kennung.

Gebaut wurde die ganze Kette neu (`run_all --ohne-ingestion --release`), damit
auch die Manifeste von Silver und Gold den sauberen Commit tragen und nicht nur
das Release selbst.

| | |
| --- | ---: |
| `gold/fact_offense` | 345'073 |
| `gold/dim_tract` | 6'282 |
| `gold/dim_offense` | 85 |
| `gold/dim_date` | 366 |
| `gold/dim_city_day` | 732 |
| `serving/comparison_day` | 13'264 |
| `serving/comparison_week` | 2'506 |
| `serving/comparison_month` | 620 |
| `serving/partition_quality` | 24 |

Gate: `inside_city` 97,451 %, `exact` 95,491 %, `unmapped` 0,0009 % — alle drei
weit über beziehungsweise unter ihren Schwellen.

### 25 Releases lokal aufgeräumt

Es waren 28 lokale Releases à rund 42 MB aufgelaufen, zusammen 1,1 GB. Der
Grund: `run_all` bildet je grünem Lauf ein Release, und die Notebooks 31, 33 und
36 rufen `run_all` auf — Notebook 36 allein dreimal je Durchlauf. Beim
Gegenlesen der Notebooks sind so an einem Tag zwanzig entstanden.

Lokal entfernt wurden 25, **1,06 GB frei**. Behalten sind drei: das aktuelle und
die beiden, die weiter oben in dieser Datei als Beleg zitiert werden
(`2026-09-17T19-42-24Z`, `2026-09-19T15-12-28Z`).

**Auf SeaweedFS steht alles unverändert.** Der Modus ist `hybrid`; die 25 zeigen
in `release liste` jetzt `oben` statt `beide` und sind mit
`python -m orchestration.release holen <Kennung>` wieder da. Gelöscht wurde
nichts, was nur einmal existierte.

### Eine Ungenauigkeit, die dabei auffiel — korrigiert

Der Kommentar an `GATE_MINDESTENS` nannte als gemessenen Wert `inside_city`
97,55 %. Das Release misst **97,451 %**. `exact` (95,49) und `unmapped` (0,0009)
stimmen weiterhin.

Mitgezogen ist der Schnappschuss in
`test_das_gate_haelt_die_gemessene_abdeckung_aus`: Er führte acht Anteile, von
denen sechs veraltet waren (`outside_city` 1,87 statt 1,8689,
`missing_coordinate` 0,58 statt 0,6799, `no_tract` 0,0 statt 0,0003, `ambiguous`
1,48 statt 1,473, `fallback_90Z` 3,03 statt 3,0356). Sie tragen jetzt die Werte
aus Release `2026-09-19T23-05-26Z` und sagen im Docstring, woher sie stammen.
Ebenso die beiden Vergleiche in `test_die_schwellen_liegen_unter_dem_gemessenen_stand`,
die den Fünf-Punkte-Abstand prüfen.

**Warum das niemand gemerkt hat:** Der Schnappschuss steht als Zahl im Test,
damit er ohne gebaute Daten läuft — und genau deshalb kann er von den Daten
wegdriften, ohne dass etwas rot wird. Ein Wächter, der ihn gegen
`release.json` hält, wäre die eigentliche Lösung; er bräuchte die Marke
`referenzstand` und liefe damit nicht auf Pull Requests.

---

## 20.09.2026 · Notebook 36: zwei Nummernkreise heissen beide H1 bis H6 (#121)

Das Hypothesen-Notebook prüft H1 bis H6 und zitiert sie wörtlich. **Kapitel 3.3
von `ln1_konzept.md` führt ebenfalls Hypothesen unter H1 bis H8 — und es sind
andere.** H3 heisst im Notebook *Zeitliche Konsistenz*, im Konzept *Die
Deliktschlüssel beider Städte lassen sich vollständig auf NIBRS abbilden*. Wer
die Nummern vergleicht, vergleicht Verschiedenes.

Die Notebook-Fassung stammt aus **Artans Konzeptfassung**, die nicht im
Repository liegt; genau deshalb zitiert das Notebook sie wörtlich, und
`tests/test_notebook_hypothesen.py` erzwingt das. Beide Nummerierungen sind also
in ihrem eigenen Dokument richtig. Das Notebook trägt jetzt oben einen
Hinweiskasten, der die Kollision benennt. **Welche Nummerierung in der Abgabe
gilt, entscheidet Artan** — hier wird nichts umbenannt.

### Vier Zahlen waren veraltet

| Stelle | stand da | gemessen |
| --- | --- | --- |
| H3, doppelte Stunde | 48 Chicagoer Zeilen | **49** (dreimal im Text) |
| H6, Bilanz | Median 2 bis 3 Sekunden | **Median 27 s**, Spannweite 27 bis 31 s |
| H6, Ergebnis | „zwei Grössenordnungen unter dem Budget" | **Faktor 22**, also rund eine |
| Was nicht gezeigt wird | „Sechzehn Zuordnungen" offen | **17** mit `match = nibrs_ermessen` |

Der Rest hält: `verified = true` in allen fertigen Läufen, drei Neubauten mit
identischem sortiertem Inhalt über sechs Tabellen, vier Rechnerzeitzonen mit
demselben UTC-Zeitpunkt, 71,3 % der Chicagoer Zeilen unter mehrdeutiger
Kategoriebezeichnung, alle vier Reproduzierbarkeits-Voraussetzungen belegt,
`git_dirty = false`, neun gepinnte Läufe.

### Die Hypothesentabelle des Konzepts war überholt

Beim Gegenlesen von Notebook 34 fiel auf, dass Kapitel 8.5 und die H1-Zeile in
3.3 auf einem älteren Datenstand ruhen. Beide sind nachgeführt, jeweils mit
datierter Anmerkung:

| Stelle | stand da | gemessen |
| --- | --- | --- |
| 8.5 Delikte Tatebene | 344'617 | **345'073** (Chicago 259'625, Detroit 85'448) |
| 8.5 Auffang `90Z` | 10'442 | **10'475** (7'717 / 2'758) |
| 3.3 H1: Sexualdelikte Chicago | 6,5-Faches | **12,0-Faches** |
| 3.3 H1: Sexualdelikte Detroit | 5,1-Faches | **5,2-Faches** |
| 3.3 H1: Betrug, Faktor | 18 | **20** (3,78 % gegen 0,19 %) |

**Die Prozentsätze und damit beide Aussagen sind unverändert** — 100 % Abdeckung,
97,0 % echte NIBRS-Delikte, und die Geo-Lücke trifft Sexualdelikte in beiden
Städten gleichgerichtet, Betrug nur in Chicago. Der Zuwachs kommt aus Detroits
Delta-Läufen und den nachgezogenen Chicago-Deltas, nicht aus geänderten
Zuordnungen.

---

## 20.09.2026 · Notebook 35: der Beispielfall trug erfundene Koordinaten (#121)

Das Kontrollen-Notebook hält der Nachrechnung als einziges fast lückenlos stand
— 31 harte und 11 weiche Kontrollen über sechs Stufen, jede zweimal vorgeführt.
Geprüft und unverändert: die 2'098 Chicagoer Delikte ohne Koordinate, die 29
Delikte Unterschied zwischen Tat- und Fallebene, Chicagos Anteil von drei
Vierteln aller Zeilen, 14 Stufen in 4 Gruppen, `compare_with_tiger` als einziger
Vollständigkeitsvergleich, der nur warnt und `verified` auf `true` lässt, und
alle sechs Verweise am Ende. Auch die „dreizehn Stufen" in 6.3 stimmen: Am
15.9.2026 waren es dreizehn, die vierzehnte kam danach.

### Der Fehler steckt im Beispielfall

Abschnitt „Ein Fall von Anfang bis Ende" sagt ausdrücklich, der Fall werde
nachgebaut **„mit den Werten, die er im echten Jahrgang trägt"**. Die
Koordinaten trugen das nicht:

| | stand da | in Bronze |
| --- | --- | --- |
| `latitude` | `41.79` | **`41.766555312`** |
| `longitude` | `-87.60` | **`-87.623323691`** |

Rund 2,6 Kilometer daneben. Alles andere am Fall stimmt auf die Stelle: ids
27932 und 27933, die Zeitpunkte 2024-01-01T00:56 und 2024-01-03T20:59, `iucr`
0110, `arrest` false — und `JH100028` ist tatsächlich der erste Mordfall des
Jahrgangs 2024 mit genau zwei Zeilen.

### Die Zahl in „Zwei Arten von Kontrolle" wird jetzt gerechnet

Dort stand *„von den 31 harten Kontrollen brechen 28 tatsächlich ab"* — beides
von Hand gezählt, während die Landkarte darunter eine Datenstruktur ist, die
sich zählen lässt. Die Liste trägt jetzt `HART_OHNE_ABBRUCH` mit den drei
Ausnahmen (`GATE_MINDESTENS`, `ERWARTETE_QUELLEN`, `gepinnte_laeufe`), eine
Zusicherung prüft, dass alle drei überhaupt als hart geführt sind, und die
Auszählung gibt „31 harte, davon 28 abbrechend" selbst aus. Kommt eine
Kontrolle dazu, wandert die Zahl mit.

---

## 20.09.2026 · Sechs Notebooks trugen ihre Ausgaben mit — mein Fehler (#121)

Notebooks liegen in diesem Repository **ohne** gespeicherte Ausgaben. Beim
Durchgehen der Notebooks habe ich sie mit
`nbconvert --execute --inplace` ausgeführt und damit die Ausgaben eingecheckt —
in 21, 22, 31, 32 und 33, alle fünf bereits gepusht. Aufgefallen ist es erst bei
34, weil dort als einzigem ein Wächter steht:
`test_das_notebook_speichert_keine_ausgaben`, mit der Begründung *„So halten es
die übrigen dreizehn auch."*

Sie hielten es so — nur prüfte es niemand. Alle sechs sind geleert (70 Zellen),
und der Wächter gilt jetzt für **alle vierzehn**:
`tests/test_notebooks.py::test_kein_notebook_speichert_seine_ausgaben`.

Warum die Konvention gilt: Eine gespeicherte Ausgabe ist eine Zahl, die niemand
nachrechnet. Sie veraltet still, sie bläht jeden Diff auf, und sie behauptet
einen Stand, den die Datei daneben längst nicht mehr hat — genau das Problem,
das diese ganze Durchsicht aufräumt.

### Notebook 34 selbst

Der Inhalt hält der Nachrechnung fast vollständig stand: die 3,7 % Detroiter
Anklagenüberhang, 16 und 38 Prozent Überzählung der naiven Regel, 78 nur
berührte Detroit-Tracts, 5'249 Chicagoer Grenzfälle auf 23'143 anteiligen
Einwohnern (227 gegen 94,5 Delikte je 1'000), Raten 94,5 gegen 132,7, der
einzelne Fall von 251'516 in der Gegenrichtung, 967 Zeilen unter `90I`, die
Geo-Lücke mit 0,81 % gegen 0,29 % und dem Faktor 20 bei Betrug — alles
nachgemessen und unverändert.

Vier Stellen waren es nicht:

| Stelle | stand da | jetzt |
| --- | --- | --- |
| Kopf, Aufzählung | Punkte `1.`, `0.`, `2.` | fortlaufend |
| Kopf, Standdatum | 12. September 2026 | 20. September 2026 — der Text nannte selbst schon den 17.9. |
| 2.2 Überschrift | „das Tatebene" | „die Tatebene" |
| 6. Grenzen | „die 42 amtlichen Kategorien aus dem User Manual 2025.0" | **38** aus dem Handbuch, **4** aus der Codeliste 2011 |

Die letzte ist die inhaltliche: `config/nibrs_offense_categories_2025.csv` führt
42 Kategorien, aber nur 38 davon (28 Group A, 10 Group B) stammen aus dem
Handbuch. Die vier übrigen — *Bad Checks*, *Drunkenness*, *Peeping Tom*,
*Runaway* — gehören zu den zurückgezogenen Codes und stehen nur in der Fassung
2011. Notebook 32 und `feldkatalog.md` sagen „28 + 10" und meinen das Handbuch;
Notebook 34 sagte „42" und schrieb sie alle dem Handbuch zu. Beide Zahlen
stimmen, die Zuschreibung stimmte nicht. Die Spalte `source` der Datei sagt es je
Zeile.

**Zahlen.** 1'292 → **1'293 Tests**.

---

## 20.09.2026 · Notebook 33 zählte noch drei Silver-Tabellen (#121)

Die Serving-Evaluation vergleicht Sichten gegen Kopie über „die drei
Silver-Tabellen, 410'000 Zeilen". Seit `place` dazukam sind es **vier**, und die
Zahlen darunter wachsen mit:

| Aussage | stand da | gemessen |
| --- | --- | --- |
| Tabellen und Zeilen | drei, 410'000 | **vier, 412'264** |
| Parquet zusammen | 36 MB | **49,4 MB** |
| Platzfaktor Kopie zu Sichten | das 150-fache | **gut das 200-fache** (0,3 gegen rund 62 MB) |

Der Befund selbst ist davon unberührt und hat sich sogar verstärkt: Sichten
bleiben gleich schnell bis knapp schneller, alle vier Gegenproben liefern
identische Ergebnisse, und die Kopie zeigt nach einem Neubau der Quelle weiter
den alten Stand (1 statt 100 Zeilen), während die Sicht sofort nachzieht.

### Der Faktor wird jetzt gerechnet

Die Zelle in Abschnitt 2 gibt ihn selbst aus, statt ihn in der Prosa
festzuschreiben. Er hängt an der Zahl der Silver-Tabellen und schwankt zudem um
ein paar Prozent, weil DuckDB seine Datei nicht byteweise gleich gross baut —
zwei Läufe ergaben 225 und 227. Eine feste Zahl im Text wäre genau die Sorte
Angabe, die beim nächsten Silver-Neubau still falsch wird.

### In den Abgabedokumenten nachgeführt

`ln1_konzept.md` 7.3 nannte das 150-fache; korrigiert auf gut das 200-fache. In
`projektabsprache.md` 7.1 bleibt das Messprotokoll von damals stehen — es ist ein
Protokoll, kein Ist-Zustand — und trägt jetzt eine datierte Anmerkung mit den
Zahlen des heutigen Stands. Die Millisekunden-Werte in beiden Dokumenten liegen
weiter im Rahmen der Neumessung und bleiben unverändert.

---

## 19.09.2026 · Die sieben amtlichen Unterlagen haben jetzt eine Herkunft (#121)

`docs/quellen/` hielt sieben Binärdateien — 8,8 MB PDF und XLSX —, aus denen die
Referenztabellen in `config/` reproduziert werden. **Keine einzige trug einen
Quellenverweis.** Kein Herausgeber, keine Fassung, keine Adresse, keine
Prüfsumme. Wer ein Dokument neu holen oder prüfen wollte, ob es noch das richtige
ist, musste raten. Für Belege, auf denen jede Deliktzuordnung des Projekts ruht,
ist das die schwächste Stelle der ganzen Kette.

### Neu: `docs/quellen/README.md`

Je Dokument Titel, Herausgeber, Fassung, Umfang, Adresse, Grösse, SHA-256 und
wofür es gebraucht wird. **Fünf der sieben sind per Prüfsumme belegt** — am
19.09.2026 unter der angegebenen Adresse heruntergeladen und byteweise mit der
hier liegenden Datei verglichen, alle fünf identisch:

| Dokument | Adresse | belegt |
| --- | --- | --- |
| `nibrs_technical_specification_2025.pdf` | `le.fbi.gov/file-repository/2025-0-nibrs-technical-specification-062625.pdf` | Prüfsumme |
| `nibrs-user-manual-2025-0-062625.pdf` | `le.fbi.gov/file-repository/nibrs-user-manual-2025-0-062625.pdf` | Prüfsumme |
| `NIBRS_Offense_Codes.pdf` | `ucr.fbi.gov/nibrs/2011/resources/nibrs-offense-codes` | Prüfsumme |
| `isp_nibrs_code_table_2026.xlsx` | `isp.illinois.gov/…/NIBRS Code Table 2026.xlsx` | Prüfsumme |
| `illinois_nibrs_iepd_2023.xlsx` | `isp.illinois.gov/…/2025 nibrs_CodesTables.xlsx` | Prüfsumme |
| `micr_manual_1110_2024.pdf` | `michigan.gov/…/micr-assets/MICR-Manual_1110.pdf` | nur Adresse |
| `micr_appendix_f_2009.pdf` | `michigan.gov/…/micr-assets/2009/diappf.pdf` | nur Adresse |

Die beiden Michigan-Dokumente lassen sich von hier aus nicht nachziehen:
`michigan.gov` beantwortet **jeden** automatisierten Abruf mit HTTP 403, auch mit
Browser-Kennung. Das stand schon in Notebook 32 und ist der Grund, warum sie
überhaupt als Datei im Repository liegen.

### Ein Dateiname führte in die Irre

`illinois_nibrs_iepd_2023.xlsx` stammt aus der ISP-Arbeitsmappe
**`2025 nibrs_CodesTables.xlsx`**. Die `2023` im lokalen Namen gehört zum Blatt
`OffenseILUCRCode` (Fassung 2023.0), nicht zur Arbeitsmappe — gebraucht wird das
Blatt `OffenseCode`. Der Name bleibt, weil `tests/config/test_nibrs_offense_codes.py`
ihn führt; der Herkunftsnachweis sagt jetzt, was wirklich zu holen ist.

Nebenbei sichtbar geworden: Michigan führt die Handbuchreihe inzwischen als
`MICR-Manual_1122` (Juli 2025) und `_1130` weiter. Unsere Fassung 1110 ist
überholt — sie bleibt, weil `config/micr_nibrs_mapping.csv` gegen sie gebaut ist;
ein Wechsel ist ein eigener Schritt mit eigenem Abgleich.

### Der Wächter dazu

`tests/test_quellenverzeichnis.py`, 18 Tests. Jede Datei in `docs/quellen/`
braucht einen Eintrag mit Adresse, Belegstufe und Verwendungszweck; jeder Eintrag
braucht seine Datei; **und die genannte SHA-256 muss zur Datei passen.** Der
letzte Punkt fängt den Fehler, den sonst niemand bemerkt: ein Dokument
austauschen und den Eintrag stehen lassen.

### Notebook 32 nebenbei nachgeführt

| Aussage | stand da | gemessen |
| --- | --- | --- |
| 6.1 angeschlossene Arrest Charges | „20 der 23" | **alle 23** — die drei offenen sind seit dem Anschluss von `3072`, `5421`, `5422` zugeordnet |
| 6.2 MICR-Codes mit mehr als einer Kategorie | „zwei von 97" | **zwei von 96** |
| 8. Zahl der Dokumente | „alle sechs Dokumente" | **sieben** — Abschnitt 1.1 führt sieben |
| 3. Ablage der Codeliste | „liegt als PDF unter `docs/`" | `docs/quellen/` |

Geprüft und unverändert: die 81 amtlichen Codes, 54 Chicago- und 63
Detroit-Zielcodes, die vier zurückgezogenen Codes, 66 wörtliche und 15 erklärte
Bezeichnungen gegen Illinois, 103 zu 8 bei der ISP-Gegenprobe, 152 gegen 81
Detroit-Beschreibungen, 97,0 % echte NIBRS-Delikte und 10'475 im Auffang `90Z`,
Detroits Abdeckung bei 100,00 %.

**Zahlen.** 1'274 → **1'292 Tests**.

---

## 19.09.2026 · Notebook 31 stand noch vor seinem eigenen Entscheid (#121)

Das Speicher-Notebook ist die Begründung dafür, dass Detroit auf Parquet
umgestellt wurde. Es war aber durchgehend in der Zeitform von **vor** dieser
Umstellung geschrieben: „Detroit legt NDJSON ab", „Heute übernimmt Detroits
NDJSON beide Rollen", „Detroit kann die fehlende Raw-Schicht bekommen". Alles
drei ist seit dem 11. beziehungsweise 14.09.2026 überholt — Detroit schreibt
Parquet und hat eine eigene Raw-Schicht. Wer das Notebook heute liest, hielt den
Ist-Zustand für den Plan.

### Drei Faktoren waren veraltet

Neu gemessen am Lauf `run_dd30…` (88'686 Zeilen, ganzer Tatjahrgang 2024):

| Aussage in Abschnitt 7 | stand da | gemessen |
| --- | --- | --- |
| Parquet gegen NDJSON | rund 19-mal kleiner | **rund 14-mal** (89,4 gegen 6,5 MB) |
| Parquet gegen gzip-NDJSON | rund 1,8-mal kleiner | **rund 1,7-mal** (10,9 gegen 6,5 MB) |
| fünf Spalten über alle Zeilen | rund 6-mal schneller | **rund 5-mal** |

Ebenso sprach Abschnitt 1 von einer „120-MB-Datei"; das rekonstruierte NDJSON
misst 89,4 MB.

### Neu: die Vorhersage gegen die Wirklichkeit

Das Notebook hatte 81 % Platzersparnis versprochen. Der neue Abschnitt 9 rechnet
nach, was davon eingetroffen ist:

| | Modell (Abschnitt 6) | umgesetzt |
| --- | --- | --- |
| Raw | 10,9 MB | 10,4 MB |
| Bronze | 6,5 MB | **16,7 MB** |
| zusammen | 17,4 MB | **27,1 MB** |
| gegenüber 89,4 MB NDJSON | 81 % weniger | **70 % weniger** |

Die Lücke steckt vollständig in Bronze: **ohne `_feature_json` wären es 6,0 MB
statt 16,7** — das Modell hat Bronze also fast auf das MB genau getroffen. Die
10,7 MB Differenz sind eine Entscheidung, die nach dieser Evaluation fiel: Bronze
behielt die Spalte mit dem geparsten Quellfeature, obwohl Raw seit dem 14.9. die
HTTP-Bytes ohnehin aufbewahrt. Die Antwort der Quelle liegt damit zweimal auf der
Platte — bewusst, denn das geparste Feature „genügt für die Auswertung, ist aber
kein Beweis" (Modulkopf `extract_detroit`).

**Die 81 % sind damit nicht erreicht und dürfen nicht als erreicht zitiert
werden.** Erreicht sind 70 %, und die Begründung für die Differenz steht jetzt im
Notebook.

### Geprüft und unverändert

Der Befund selbst hält in jedem Punkt: `count(*)` liest bei Parquet nur die
Metadaten (`COLUMN_DATA_SCAN` gegen `READ_JSON_AUTO`), das vollständige
Materialisieren bleibt bei Faktor 1,3, und NDJSON rät sein Schema über alle drei
Stichprobengrössen stabil — das Argument *für* NDJSON, das das Notebook
ausdrücklich stehen lässt. Auch der Verweis auf Absprache 4.2 („Hängt von 4.1
ab") stimmt weiterhin.

---

## 19.09.2026 · Notebook 22 zählte vier Flag-Aussagen falsch (#121)

Die Wetterquelle ist die am gründlichsten erkundete des Projekts — und genau in
den ausgezählten Feststellungen steckten die Fehler. Alle vier am Lauf vom
17.09.2026 nachgemessen:

| Aussage | stand da | gemessen |
| --- | --- | --- |
| 5.5: was die Zeilen vor dem Messbeginn tragen | „nur `TAVG` und einige Wolkenparameter" | **nur `TAVG` und `TAVG_ATTRIBUTES`** — genau zwei Schlüssel, keine Wolkenparameter |
| 5.6 / Appendix B: das Quellenflag `Z` | „bei Detroits `SNOW` auch `Z`" | `0`, `1`, `W`, `X`, `Z` an **beiden** Stationen in **allen** vier Grössen |
| 5.8: der literale Text `null` | „in 919 Zeilen `T,,0,null`" | **1'090** Zeilen: 919 als `,,0,null`, 171 als `T,,0,null` — die Zahl gehörte zum anderen Muster |
| Appendix B: Spurenmengen | „rund 4'200 Zeilen je Station" | **4'192** an O'Hare, **4'493** an Detroit Metro |

Dazu zwei Genauigkeiten: `TMAX` ist an O'Hare in 84,9 % der Zeilen belegt, an
Detroit Metro in 94,2 % — die bisherigen „rund 85 %" galten nur für O'Hare, weil
dort 4'402 Zeilen vor dem Messbeginn liegen statt 1'515. Und O'Hares
`SNOW_ATTRIBUTES` führt die Beobachtungszeit nicht durchgehend leer, sondern
1'094-mal als `2400`.

### Die Feststellungen standen in falscher Reihenfolge

5.9 stand vor 5.8 — beide Nummern werden aus Abschnitt 2, 6.7 und Appendix B
heraus referenziert. Getauscht.

### Eine Zahl war falsch, eine hielt stand

Abschnitt 6.1 sprach von „24 MB", die man mit einem `HEAD` spart. Die beiden
Standardstationen liefern zusammen **21,1 MB** (10,9 + 10,1). Korrigiert.

Beim Nachrechnen des Jahresbedarfs habe ich dagegen zuerst danebengegriffen: Die
8,3 GB aus Projektabsprache 3.1 sind die **Platte** (23,3 MB je Lauf × 365), das
Netz sind 7,5 GB. Beides stimmt, die Tabelle ist korrekt. Im Notebook steht jetzt,
welche Spalte gemeint ist.

### Geprüft und unverändert

112 gegen 116 Quellspalten, die vier `I`-Beanstandungen bei O'Hares `SNOW`
(1999-01-09 bis 2011-01-24, vier von 24'603), leeres Q-Flag bei `TMAX`, `TMIN`
und `PRCP` an beiden Stationen, die Feldzahlen je Spalte (3/3/4 und `SNOW` 4
gegen 3), Reihenbeginn 1946-10-09 mit `TMAX` ab 1958-11-01, 100 % Belegung ab
den 1960ern, der Nachlauf der Quelle, das gepinnte Schema mit 15 Spalten, die
Stationsliste, `join_keys`, `value_encoding` und der Manifest-Nachweis. Auch
Feststellung 5.9 hält: Der Vergleich der Läufe vom 7. und 8.9. ergibt je Station
2 neue Zeilen, 0 entfernte, O'Hare 0 geänderte und Detroit genau 1 — die Zeile
vom 2026-09-02, die nachträglich `SNWD` bekommen hat.

---

## 19.09.2026 · Der räumliche Join rechnet nicht um — und das ist messbar (#121)

Notebook 21 behauptete in 5.3: „[der Unterschied NAD83/WGS84] wird beim Join
ausdrücklich umgerechnet statt stillschweigend gleichgesetzt". Derselbe Satz
stand als Kommentar in `download_tiger.py`, und `projektabsprache.md` 
plante den Join von Anfang an „mit Umrechnung WGS84 → NAD83".

**Es gibt keine Umrechnung.** `build_crime_offense` joint mit
`ST_Within(ST_Point(longitude, latitude), geom)`; `ST_Transform` kommt in der
ganzen Pipeline nicht vor. Die beiden Bezugssysteme werden gleichgesetzt.

### Warum das mehr ist als ein falscher Kommentar

Die Rechtfertigung lautete überall „der Unterschied liegt unter einem Meter,
also folgenlos". Tatsächlich sind es ein bis zwei Meter, und die Messung am
Tatjahrgang 2024 zeigt, dass diese Grössenordnung sehr wohl entscheidet:

| Abstand zur Grenze des eigenen Tracts | Anteil der verorteten Fälle |
| --- | --- |
| näher als 1 cm | 1,11 % |
| näher als 8 cm | 11,31 % |
| näher als ~1 m | **25,37 %** |
| näher als ~9 m | 30,90 % |
| näher als ~90 m | 53,36 % |

Eine Gleichverteilung innerhalb der Tracts liesse 6,00 % im Ein-Meter-Streifen
erwarten — gemessen ist es gut das Vierfache. Der Grund ist nicht das Datum,
sondern die Verortung: Beide Städte setzen ihre Koordinaten auf Strassenachsen,
und TIGER schneidet die Tract-Grenzen entlang genau derselben Strassen.

### Was das für H7 bedeutet

Detroit liefert sein eigenes Tract mit (`census_block_2020_geoid`). Die
Nachrechnung auf dem aktuellen Stand ergibt 79'874 vergleichbare Zeilen und
**83,44 % Übereinstimmung** — praktisch dieselben 83,35 %, mit denen
`ln1_konzept.md` und `leistungsnachweise.md` H7 als falsifiziert bewerten. Beide
Dokumente schliessen das Koordinatensystem als Erklärung aus. Das hält nicht:

| Abweichende Fälle (13'228) | Abstand zu dem Tract, **das Detroit nennt** |
| --- | --- |
| näher als ~1 m | 6'537 — 49,42 % |
| näher als ~9 m | 12'309 — **93,05 %** |
| näher als ~90 m | 13'162 — 99,50 % |

Der Punkt sitzt also fast immer auf der gemeinsamen Kante beider Tracts. Die
Abweichung ist eine Frage der Kante, keine falsche Verortung.

**Geändert wurde nur die Sachaussage**, in beiden Dokumenten als datierte
Anmerkung neben der bestehenden Argumentation. Die Bewertung von H7 ist Artans
und bleibt unangetastet — sie gehört aber nochmals angesehen.

### Was sonst noch fehlte

Notebook 21 dokumentierte die Quelle nur zur Hälfte: Die zweite TIGER-
Auslieferung `place` — die Stadtgrenzen, ohne die es keinen Nenner für eine Rate
gibt — kam im ganzen Notebook nicht vor, auch nicht im Aufruf unter 9. Wer sich
daran hielt, lud nur Tracts. Ergänzt in Kopf, 1., 3., 8., 9. und Appendix A.

### Geprüft und unverändert

`STATES`, beide Vintage-Vorgaben, `EXPECTED_CRS`, die Pflichtdateien, die drei
ACS-Variablen, der Sentinel `-666666666` (Michigan: 146 Tracts, bestätigt), die
Missing-Key-Falle (HTTP 200, `text/html`), die Schema-Drift über `GEOIDFQ`, der
Kreuzabgleich TIGER/ACS (3'017 zu 3'017, deckungsgleich) und die FIPS-Tabelle.

---

## 19.09.2026 · Notebook 13 widersprach sich selbst (#121)

**Anlass.** Die Textkontrolle, nachdem heute Vormittag die Laufauswahl repariert
wurde. Hier war die Ausbeute am grössten — das Notebook trug noch die Welt vor
dem Delta-Umbau.

**Der schwerste Befund: eine Zusammenfassung, die dem eigenen Schritt 7
widerspricht.** Das Ergebnis schloss mit

> *„… und dass die Lücke hier nicht systematisch nach Delikttyp verzerrt ist."*

Schritt 7 desselben Notebooks zeigt das Gegenteil, mit Zahlen: Sexualdelikte
1,84 %, Familiendelikte 2,27 %, `OTHER` 2,65 % — das Sechs- bis Neunfache des
Schnitts von 0,29 %. Wer nur die Zusammenfassung liest, zieht den falschen
Schluss. Sie sagt jetzt, was gemessen wurde: **dieselbe Schlagseite wie bei
Chicago, nur um eine Grössenordnung kleiner** — 16 von 869 Sexualdelikten gegen
Chicagos 171 von 1'746.

**Das Argument stand auf dem Kopf.** Schritt 12 hiess: *„sie ist der Grund,
warum die Pipeline bei vollen Snapshots bleibt"*, und schloss mit *„Detroit lädt
deshalb den vollen Jahrgang neu — was bei 88'685 Zeilen und 97 Sekunden die
einfachere und die richtigere Variante ist."* Seit dem 18.9. ist genau das
Gegenteil der Fall. Die Messung trägt jetzt die richtige Folgerung: Sie sagt
nicht, dass kein Delta geht, sondern **worauf** es gehen muss.

**Sieben Zahlen nachgeführt:**

| | war | ist |
| --- | ---: | ---: |
| umklassierte Delikte zwischen zwei Ständen | 10 in 20 Stunden | **113 in knapp 7 Tagen** |
| Überzählung durch Zeilen statt Taten | 3,9 % | **3,7 %** |
| Anklage weicht von der Tat ab | 3,6 % | **3,5 %** |
| Chicagos Geo-Lücke zum Vergleich | 0,7 % | **0,81 %** |
| Zuordnung aus dem MICR-Handbuch | 94,4 % | **94,5 %** |
| Sommer über Februar | 25 % | **33 %** |
| vorliegende Schnappschüsse | zwei, 20 Stunden | **fünf, knapp 7 Tage** |

**Eine Folge ergänzt.** Schritt 2 sagt richtig, dass Löschungen erst der
Vergleich zweier Schnappschüsse zeigt. Seit dem Delta-Umbau entstehen keine
neuen mehr — die fünf vorliegenden sind das Fenster. Das steht jetzt dabei, mit
dem Verweis auf die offene Entscheidung in `datenhistorie.md` 5.2.

**Was geprüft wurde und hält:** die 46 Raw-Antworten, `ESRI_OID` als Nicht-
Schlüssel, die 15 Zeilen mit leerer statt fehlender Beschreibung, 152 gegen 81
beziehungsweise 79 Beschreibungen ungetrimmt/getrimmt, ein Viertel ohne
`updated_in_ibr_at`, die drei Zeilen mit `updated_at` vor der Tat, kein Tag
ohne Fall, kein Schema-Drift.

---

## 19.09.2026 · Notebook 12 verschwieg, wohin es schreibt (#121)

**Anlass.** Die Textkontrolle, nachdem heute Vormittag schon die Technik daran
repariert wurde — Projektwurzel, Delta-Modus, Ausgabeverzeichnis, Parquet statt
NDJSON.

**Der Befund.** Das Notebook sagte nur: *„`RUN_DOWNLOAD` ist absichtlich
zunächst `False`."* Warum das hier mehr wiegt als bei Chicago, stand nirgends.

`02_chicago_bronze_ingestion` schreibt in ein Wegwerfverzeichnis unter
`$TMPDIR` und räumt danach auf — dort ist ein eingeschalteter Download
harmlos. **Notebook 12 schreibt in den echten Bestand** unter `data/`. Ein
Lauf erzeugt dort einen unveränderlichen Bronze-Lauf und rückt bei `DELTA` das
Wasserzeichen vor. Das steht jetzt als Warnkasten darin, zusammen mit dem
Gegenstück: Nach SeaweedFS publiziert das Notebook **nicht**, das tut nur
`main()` der CLI.

Dieselbe Unterscheidung prüft seit heute
`tests/test_notebooks.py::test_ein_ladendes_notebook_schreibt_nicht_unbemerkt_in_den_bestand`
— jetzt steht sie auch dort, wo sie jemand liest.

**Eine Zusage war zu schwach formuliert.** Zum DuckDB-Import stand nur
*„derselbe Quelllauf wird übersprungen"*. `load_run` kann mehr, und das ist die
interessantere Hälfte: Bei bekannter Run-ID mit **anderen Bytes** bricht es ab
— *„Run-ID bereits mit anderen Bytes importiert"*. Dieselbe Kennung mit anderem
Inhalt ist ein Widerspruch, kein Update. Die drei Ausgänge stehen jetzt als
Tabelle darin.

**Zwei ungenutzte Importe** entfernt (`SOURCE_TIMEZONE`, `datetime`).

**Was geprüft wurde und hält:** Parquet mit ZSTD, Raw vor Bronze
veröffentlicht, `DELTA` und `FULL` nach `full/year=…` partitioniert, `DAILY`
ohne Jahresfilter und ohne Wasserzeichen, die Kategoriesumme gegen
`downloaded_count`, `__MISSING__` für fehlende Kategorien, die vier Zeilen ohne
Änderungsstempel.

---

## 19.09.2026 · Notebook 11 begründete seine Ladestrategie falsch (#121)

**Anlass.** Dieselbe Kontrolle wie bei 01, 02 und 03, jetzt auch für die
**Texte**, nicht nur die Zahlen. Das Notebook sagt über sich selbst: *„Es
behauptet so wenig wie möglich. Jede Zahl wird von einer Zelle gerechnet."*
Genau daran habe ich es gemessen.

**Der Hauptbefund.** Abschnitt 5 begründete die ID-basierte Paginierung so:

> *„Der Layer meldet **kein** `supportsPagination`. Ein `resultOffset` ist damit
> nicht verlässlich."*

Gegen den Dienst geprüft: Er meldet **`supportsPagination: true`**. Die
Begründung trägt nicht.

**Die Entscheidung bleibt trotzdem richtig**, nur aus einem anderen Grund — und
der ist der bessere. Es geht nicht darum, dass Offsets nicht *gehen*, sondern
darum, dass sie nichts *belegen*: Bei Offset-Paginierung steht erst am Ende
fest, welche Zeilen man hat. Die feste ID-Liste steht **vor** dem ersten
Datenabruf fest, liegt als `snapshot_ids_sha256` im Manifest, und der Lauf
bricht ab, wenn die geladene Menge abweicht.

Dass der Weg gangbar ist, ist dabei ebenfalls nachgemessen: `returnIdsOnly`
liefert **827'419 IDs in einem Zug**, bei einem Abruflimit von 2000 Zeilen.

**Zwei weitere Korrekturen.**

*„Zeitraum: ab 2016 belastbar"* — der Dienst sagt etwas anderes. 2016 trägt
**6'367** Fälle, 2017 dagegen **83'092**. Belastbar ist der Bestand ab 2017;
2016 ist der eine Monat ab Dezember, mit dem die Quelle beginnt.

*„`arrest_charge` ist fünfstellig"* — bei 88'684 von 88'686 Zeilen. Zwei tragen
statt einer Kennziffer die Zeichen `%` und `/`.

**Eine Lücke geschlossen.** Die Entscheidungstabelle in Abschnitt 9 kannte den
Delta-Ladeweg nicht — das Notebook trug noch den Stand vom 11.9. Die
Entscheidung steht jetzt darin, mit der Begründung aus Abschnitt 8: Über die
Hälfte des Jahrgangs wird mehr als ein Jahr nach der Tat noch geändert, ein
Delta nach Tatdatum sähe keine dieser Korrekturen.

**Stand der Dokumentation** von 11.9. auf 19.9. gesetzt — nach den Eingriffen
von heute und gestern wäre das alte Datum eine Behauptung gewesen.

---

## 19.09.2026 · Notebook 03 verschwieg einen eigenen Befund (#121)

**Anlass.** Dieselbe Kontrolle wie bei 01 und 02, diesmal für Chicagos
Datenqualität. Das Notebook ist **technisch das sauberste von allen**: Es
entdoppelt korrekt und sagt es auch, alle Prüfungen laufen, jede Zahl in der
Prosa deckt sich mit der Ausgabe. Es *verschweigt* aber einen Befund, den es
selbst ausdruckt.

**Der Fund.** In der Distriktverteilung stehen zwei Nummern, die es in Chicago
nicht gibt — `031` mit 14 Fällen und `061` mit **331**. Die Prosa nannte nur
`031` und erklärte es als Erfassungsartefakt. `061` kam nirgends vor, obwohl es
23-mal grösser ist.

Nachgemessen ist es kein Artefakt:

```
Beat 6100 / District 061 / community_area 0 :  334 Zeilen
davon ohne Koordinate                       :  331
häufigste Delikte: Criminal Sexual Assault 116,
                   Offense Involving Children 60, Sex Offense 42
```

**Chicago markiert die unterdrückten Orte doppelt.** Wo die Stadt die Koordinate
zurückhält, setzt sie auch Distrikt, Beat und Community Area auf Werte
ausserhalb des Schemas. Diese 331 Zeilen sind **16 % aller Zeilen ohne
Koordinate** — ein zweiter, unabhängiger Beleg für den Befund aus Schritt 6,
und er stand die ganze Zeit in der Ausgabe.

**Warum das mehr ist als eine Ergänzung.** Wer nach District gruppiert und `061`
für einen Erfassungsfehler hält — so wie es die Prosa nahelegte —, wirft genau
die Delikte weg, bei denen die Stadt den Ort bewusst schützt. Das steht jetzt
ausdrücklich im Ergebnis.

**Ausserdem präzisiert:** *„eine Handvoll Zeilen, bei denen `beat` und `district`
nicht zusammenpassen"* sind **20**.

---

## 19.09.2026 · Alle vierzehn Notebooks Satz für Satz gegengelesen (#121)

**Anlass.** Bei 01, 02 und 13 war es dasselbe Muster: Der Code stimmt, die Prosa
daneben ist älter als er. Also alle vierzehn durchgegangen und jede Zahl in der
Prosa gegen die Ausgabe derselben Zelle gehalten.

### Zwei Notebooks lasen ihren eigenen Bestand falsch

Das ist der schwerwiegendere Teil. `11_detroit_source` und `32_nibrs_source`
lesen Bronze über `read_parquet` **aller** Laufdateien — ohne Entdopplung. Mit
einem Lauf war das richtig. Heute liegen acht Detroit-Läufe übereinander, und
das Notebook rechnete auf **452'980 Zeilen** für einen Jahrgang von 88'686:

```
Zeilen (Delikte)            : 452,980      →   88,686
Vorfaelle (case_id)         :  80,234      →   80,234
davon mit >1 Delikt         : 100.0%       →    9.4%
Delikte je Vorfall im Mittel:   5.65       →    1.11
```

*„Delikte je Vorfall im Mittel: 5,65"* und *„100 % der Vorfälle haben mehr als
ein Delikt"* — beides stand so im Beleg-Notebook zur Quelle. Beide Notebooks
entdoppeln jetzt wie Silver: je Schlüssel die Fassung mit dem jüngsten
Änderungsstempel. Bei Notebook 32 betraf es beide Städte (Chicago 260'852 →
259'625).

Damit fielen auch abgeleitete Zahlen an ihren Platz: Detroits Randleerzeichen
von 145'374 auf 28'058, „ohne Koordinate" von 1'298 auf 259.

### 24 Zahlen in der Prosa nachgeführt

| Notebook | Beispiel | war | ist |
| --- | --- | ---: | ---: |
| 03 | Chicagoer Fälle ohne Koordinate | 0,7 % | **0,81 %** |
| 11 | Chicago Zeilen / Fälle | 259'272 / 259'243 | **259'625 / 259'596** |
| 11 | Detroit Taten / Fälle | 85'345 / 80'229 | **85'448 / 80'230** |
| 11 | die drei offenen MICR-Codes | 1'647 Zeilen | **1'594** |
| 22 | Schneeflag-Ausnahmen | 4 von 24'593 | **4 von 24'603** |
| 31 | gesparter Platz | 85 % | **81 %** |
| 32 | Zeilen auf `90Z` | 10'442 | **10'475** |
| 34 | Chicagos Geo-Ausfall insgesamt | 0,67 % | **0,81 %** |
| 34 | Betrug, Faktor zwischen den Städten | 18 | **20** |
| 35 | Chicagoer Delikte ohne Koordinate | 1'748 | **2'098** |

Dazu die Zahlen in der SVG-Grafik von Notebook 34 — sie trug noch 347'957 und
344'617 und damit den Referenzstand vom 17.9.

### Was geprüft wurde und stimmt

**H4 hält weiterhin**: 185'228 von 259'625 Zeilen (71,3 %) stehen unter einer
mehrdeutigen Kategoriebezeichnung. Die Hypothese hängt an Chicagos
`primary_type` und ist von der heutigen Änderung an
`source_offense_description` **nicht** berührt — das war die naheliegende
Sorge und sie trifft nicht zu.

Ebenfalls unverändert richtig: Notebook 03 entdoppelt korrekt und meldet es
auch; Notebook 21 und 33 arbeiten auf Silver und sind davon nicht betroffen;
die 434 IUCR- und 128 MICR-Zeilen, die 81 amtlichen NIBRS-Codes und die vier
zurückgezogenen stehen unverändert.

### Der Befund hinter dem Befund

Zwei der drei ernsten Fehler dieser Woche haben dieselbe Ursache: **Ein
Notebook, das „den Bestand" lesen will, liest in Wahrheit alle Läufe.** Das
war richtig, solange es einen gab. Seit beide Städte Deltas laden, ist es
falsch — und es fällt nicht auf, weil das Ergebnis plausibel aussieht.

Gegenprobe nach allen Korrekturen: **14 von 14 grün**, kein neuer Bronze-Lauf.

---

## 19.09.2026 · Notebook 02: eine Zusage, die nur lokal gilt (#121)

**Anlass.** Dasselbe Durchsehen wie bei Notebook 01, diesmal für die
Chicago-Ingestion. Das Notebook **läuft** und der weitaus grösste Teil stimmt —
nachgemessen: 22 Quellfelder plus `_extra` ergeben 23 Spalten, davon 19 der
Quellfelder `string`, zwei `bool`, eines `struct`; Keyset-Pagination über
`id > <letzte>`; `.{run_id}.part`; `STALE_PARTIAL_HOURS = 24`;
`whole_records: true`; `derived_from` zeigt auf den Raw-Lauf. Alles wie
beschrieben.

**Der Fund.** Schritt 9 versprach:

> *„Bei einem Testlauf bleibt es bewusst bei `None`. Der nächste Lauf wäre also
> weiterhin ein Vollabzug."*

Die Ausgabe desselben Notebooks sagte daneben:

```
Wasserzeichen im Datenordner: 2026-09-17T15:43:58.000
Nächster Modus              : delta
```

**Warum.** Der Testlauf schreibt in einen Ordner unter `$TMPDIR` — das isoliert
das **Schreiben**. `previous_watermark()` liest aber über die Ablage, und die
steht auf `hybrid`: Sie sieht damit auch die Läufe auf SeaweedFS. Ein leerer
Testordner heisst deshalb nicht, dass es kein Wasserzeichen gibt. Der Testlauf
startete als **Delta**, während der Text einen Vollabzug beschrieb.

**Kein Schaden, und das ist nachgesehen.** Publiziert wird in `main()`, nicht in
`write_run()` — das Notebook ruft beide direkt auf. Ein Testlauf schreibt also
weder nach `data/` noch nach SeaweedFS.

**Korrigiert statt kaschiert.** Beide Stellen sagen jetzt, wovon es abhängt: bei
`STORAGE_BACKEND=local` steht `None`, bei `hybrid` und `s3` das Wasserzeichen des
Projekts. Beides ist richtig — die Funktion beantwortet *„was haben wir schon
geladen"*, und in der hybriden Ablage gehören die Läufe auf dem Server dazu. Wer
den Vollabzug sehen will, nimmt `FORCE_FULL = True` oder startet lokal.

**Ein Begriff, den es nicht gibt.** *„Staging-Schicht"* stand an fünf Stellen —
in Notebook 02, Notebook 21 und zweimal in `download_acs.py`. Die Schicht heisst
**Silver**. Ein Leser der Abgabe hätte nach einer Schicht gesucht, die es nie
gab.

---

## 19.09.2026 · Chicagos Beschreibung trägt jetzt beide IUCR-Hälften (#121)

**Silver-Vertrag 2 → 3, Gold-Vertrag 4 → 5.**

**Das Problem.** Chicago beschreibt ein Delikt in **zwei** Feldern, und Silver
führte nur das zweite:

| Quelle liefert | Silver behielt |
| --- | --- |
| `THEFT` + `$500 AND UNDER` | `$500 AND UNDER` |
| `MOTOR VEHICLE THEFT` + `AUTOMOBILE` | `AUTOMOBILE` |
| `BATTERY` + `SIMPLE` | `SIMPLE` |

„AUTOMOBILE" ist kein Delikt. Schlimmer: Dieselbe Beschreibung stand unter
verschiedenen Delikttypen.

```
SIMPLE                →  BATTERY / ASSAULT / STALKING           31'632 Zeilen
AGGRAVATED - HANDGUN  →  ASSAULT / CRIMINAL SEXUAL ASSAULT /
                         BATTERY                                 6'413 Zeilen
TO VEHICLE            →  CRIMINAL TRESPASS / CRIMINAL DAMAGE    15'857 Zeilen
```

**23,7 % aller Chicagoer Zeilen** trugen eine Beschreibung, die für sich
genommen mehrdeutig war. Der `source_offense_code` daneben war eindeutig — zwei
Spalten für dieselbe Sache, und nur eine hielt.

**Die Lösung.** `source_offense_description` trägt für Chicago beide Hälften,
getrennt durch `": "`:

```
0486  BATTERY: DOMESTIC BATTERY SIMPLE
0820  THEFT: $500 AND UNDER
0910  MOTOR VEHICLE THEFT: AUTOMOBILE
```

Das Trennzeichen ist geprüft: `":"` kommt in **keinem** Chicagoer Quelltext vor.
`" - "` wäre kollidiert — es steht 43'139-mal in den Beschreibungen selbst
(`AGGRAVATED - KNIFE / CUTTING INSTRUMENT`).

Drei Randfälle sind abgefangen: fehlt eine Hälfte, steht die andere allein;
sind beide gleich, steht sie einmal (180 Zeilen, etwa `INTIMIDATION`).

**Detroit bleibt unverändert** — dort ist `offense_description` bereits
vollständig (`ASSAULT AND BATTERY/SIMPLE ASSAULT`).

**Das Ergebnis, gemessen.**

| | vorher | nachher |
| --- | ---: | ---: |
| mehrdeutige Beschreibungen, Chicago | 23,7 % | **0,00 %** |
| Zeilen Chicago | 259'625 | 259'625 |

Die Zeilenzahlen bewegen sich nicht — es ist eine reine Deutungsänderung. Genau
dafür gibt es die Vertragsversion.

**Warum jetzt und nicht nach der Abgabe.** Ich hatte empfohlen, es zu
verschieben und in der Präsentation aktiv zu benennen. Christian hat anders
entschieden: zu grosses Problem, sofort umsetzen. Die Entscheidung war richtig
— eine Spalte, die in fast einem Viertel der Zeilen das Falsche behaupten kann,
ist kein Nachtrag wert.

**Nachgeführt.** `zaehlperspektiven.md` 3 (der Befund ist für Chicago erledigt,
für Detroit steht er unverändert — dort hat er eine andere Ursache),
`datenhistorie.md` 8 Punkt 6 (war die offene Freitagsfrage), der Feldkatalog
über sein Werkzeug, Notebook 01, und die Testfixturen in
`test_build_crime_offense.py`.

**Neues Release** `2026-09-19T15-12-28Z`, 21 Dateien.

---

## 19.09.2026 · Notebook 01 beschrieb einen Plan, nicht die Umsetzung (#121)

**Anlass.** Eine Nachfrage zu einem Absatz in
[`01_chicago_source.ipynb`](../../notebooks/01_chicago_source.ipynb). Das
Notebook trägt den Stand **3.9.2026** — es beschreibt, was wir *vorhatten*. An
drei Stellen ist die Umsetzung anders ausgefallen, an einer war die Aussage
schlicht falsch.

**Die falsche Aussage.** *„Homicide erhält die Kennzeichnung
`record_granularity = VICTIM`, die übrigen Kategorien `record_granularity =
INCIDENT`."* Ein solches Feld gibt es für Chicago **nirgends** — weder als
Spalte noch im Manifest. `record_granularity` existiert nur in Detroits
Bronze-Manifest, als Angabe für den ganzen Lauf mit dem Wert
`INCIDENT_OFFENSE`.

Die Sache dahinter stimmt und ist gelöst — nur anders: Chicago führt bei
Tötungsdelikten **eine Zeile je Opfer**, im Jahrgang 2024 sind das **597 Zeilen
auf 568 Fälle**, und alle **25** Chicagoer Fälle mit mehr als einer Zeile
tragen NIBRS `09A`. Getrennt wird das über `counts` (Tatebene) und
`counts_case` (Fallebene).

**Zwei bewusst verworfene Pläne**, die im Notebook noch als Absicht standen:

| geplant | umgesetzt |
| --- | --- |
| „Das Ingestion-Skript soll sich nur auf die benötigten Spalten beschränken" | ohne `$select`, alle 22 Quellfelder gepinnt — *„a new field lands in EXTRA_COLUMN rather than being lost"* |
| „Der ursprüngliche Wert aus `primary_type` bleibt unverändert erhalten" | in Bronze ja; Silver führt ihn **nicht** weiter, dort steht Chicagos `description` als `source_offense_description` |

Der zweite Punkt ist die offene Frage aus
[`datenhistorie.md`](datenhistorie.md) 8 von der anderen Seite: `0820` heisst
in Silver nur noch *„$500 AND UNDER"* — ohne das `THEFT` aus `primary_type`
bedeutungslos.

**Was dagegen exakt stimmt.** Gegen den Live-Endpunkt nachgemessen: Appendix A
nennt **31 Felder mit identischen Namen und identischen Positionen** — 22
Quellfelder plus 9 von Socrata berechnete. Die 22 decken sich eins zu eins mit
dem gepinnten `FIELDS` im Code. Und Entscheidung 4 wurde ausgeführt:
`case_number` kommt **25-mal** mehrfach vor und taugt deshalb nicht als
Deliktschlüssel — in Silver ist `id` der `offense_id`, `case_number` der
`event_id`.

**Nachgeführt statt umgeschrieben.** Die verworfenen Pläne stehen weiter da,
mit einem datierten Nachtrag daneben. Ein Quellnotebook, das nur den Endstand
zeigt, verschweigt die Entscheidung — und die ist hier das Interessante.

**Eine Randzahl.** *„ohne die jeweils jüngsten sieben Tage"* — am 19.9.2026
gemessen sind es acht. Jetzt als „rund sieben" mit dem Messwert daneben.

---

## 19.09.2026 · Drei Notebooks liefen nicht mehr (#121)

**Anlass.** Alle vierzehn Notebooks einmal ausgeführt und ihren Inhalt gegen
den gebauten Stand gehalten. **Elf liefen, drei nicht.**

| Notebook | Ursache | seit |
| --- | --- | --- |
| `12_detroit_bronze_ingestion` | sucht das Paket im Projekt-Root, es liegt unter `src/crime/` | dem Umzug des Codes |
| `13_detroit_data_quality` | nimmt den jüngsten Lauf als Jahresschnappschuss | dem Delta-Umbau, 18.9. |
| `35_kontrollen` | baut eine Minimaltabelle mit „genau den Spalten, die `reconcile` liest" | der Erweiterung von `reconcile` |

**Notebook 13 ist der inhaltlich wichtigste Fall.** Es beschreibt Detroits
Jahrgang und nahm dafür `laeufe[-1]`. Seit dem 18.9. ist das ein **Delta** mit
3'184 Zeilen — eine Änderungsmenge, kein Bestand. Schritt 3 verglich damit
einen Vollschnappschuss gegen ein Delta, fand keine Feldunterschiede und stürzte
beim Sortieren einer leeren Tabelle ab.

Es trennt jetzt Schnappschüsse von Deltas und rechnet auf dem jüngsten
Vollschnappschuss. Schritt 3 vergleicht den **ältesten gegen den jüngsten** —
alle fünf ziehen dasselbe Abfragefenster, sind also vergleichbar, und die
weiteste Spanne ist die stärkste Evidenz. Statt drei Stunden liegen nun
**6 Tage 22 Stunden** dazwischen: 1'129 geänderte Beschreibungen, davon 113 mit
wirklich anderem Wert.

**Eine Zahl ist dabei gewandert.** Das Notebook misst den Anteil des Jahrgangs,
der mehr als ein Jahr nach der Tat noch geändert wurde. Dokumentiert waren
**54,6 %**; auf dem Schnappschuss vom 18.9. sind es **55,9 %**. Nachgeführt in
README 2.1, `architektur-ist-und-ziel.md`, dem Einseiter, dem Docstring von
`build_delta_where` und den beiden Testdateien. Die Aussage wird dadurch
stärker, nicht schwächer — und der Weg der Zahl steht jetzt im README.

**Was den Fund verzögert hat.** Der wöchentliche Datenlauf führt **8 der 14**
Notebooks aus; die sechs ladenden bleiben bewusst aussen vor, weil sie an sechs
fremden Diensten hängen. Notebook 12 gehört dazu — es war seit Wochen kaputt,
und kein roter Lauf zeigte darauf.

Die Lücke schliesst jetzt `tests/test_notebooks.py` von der anderen Seite:
**ohne Ausführung, ohne Netz.** Geprüft wird, dass jede Wurzelprobe auf einen
vorhandenen Pfad zeigt, dass jeder importierte Name der Strecke existiert und
dass ein ladendes Notebook nicht unbemerkt in den Bestand schreibt. Genau das
hätte Notebook 12 auf jedem Pull Request gefangen.

**Zwei Regeln des Wächters waren zuerst falsch** — und die Notebooks hatten
recht:

* `02_chicago_bronze_ingestion` lädt mit `RUN_DOWNLOAD = True`, schreibt aber
  in ein Wegwerfverzeichnis unter `tempfile.gettempdir()` und räumt auf. Dort
  ist der eingeschaltete Download richtig; ohne ihn wäre die Vorführung
  wertlos. Die Regel lautet jetzt: **Schalter aus oder Wegwerfverzeichnis.**
* `32_nibrs_source` legt bewusst den Projekt-Root auf `sys.path` — es
  importiert `tests.config.*`, nicht die Strecke. Die Regel gilt jetzt nur für
  Notebooks, die ein Paket aus `src/crime` importieren.

**Gegenprobe.** Nach den Reparaturen alle vierzehn ausgeführt: **14 von 14
grün**, und kein einziger neuer Bronze-Lauf dabei entstanden.

**Zahlen.** 1'229 → **1'274 Tests**.

---

## 19.09.2026 · Die internen Dokumente liegen in `docs/intern/` (#121)

**Der Entscheid dahinter.** Der Inhalt der Vertiefungen **wandert in das
Word-Dokument**; verwiesen wird von dort nicht zurück. Damit ist `docs/` kein
Anhangsordner, sondern Quellmaterial — und alles, was nicht einfliesst, hat
darin nichts zu suchen.

**Was verschoben wurde.** Fünf Dokumente nach [`docs/intern/`](.):
`AENDERUNGEN.md`, `projektabsprache.md`, `leistungsnachweise.md`,
`datenhistorie.md`, `DETROIT_PIPELINE_ANLEITUNG.md`. Wer jetzt `docs/` öffnet,
sieht zwölf Dokumente, die alle in die Abgabe einfliessen — und keines, das
offene Entscheide oder Lücken auflistet.

**Zuerst das Netz, dann der Sprung.** Die Dokumentnamen stehen 448-mal in 143
Dateien, und es gab keinen Wächter über tote Verweise. `tests/test_verweise.py`
kam deshalb **vor** dem Umzug: Er prüft jeden relativen Verweis in README,
Dokumenten und Notebook-Zellen. Vorher null tote Verweise, nachher null — der
Umzug ist damit nicht behauptet sauber, sondern gemessen.

Der Wächter hat einen zweiten Test bei sich, der zählt, wie viel er überhaupt
findet (31 Dateien, 255 Verweise). Ein Prüfer, dessen Muster nicht mehr passt,
meldet sonst nichts und sieht dabei grün aus.

**Was der Umzug angefasst hat.** 20 Dateien mit Verweisen, dazu zehn mit
Pfadkonstanten in Python (`PROJECT_ROOT / "docs" / "AENDERUNGEN.md"`) — die
zweite Form hatte die erste Ersetzung nicht erfasst, und 22 Tests brachen mit
Fehlern ab. Das ist genau der Fall, für den es den Verweis-Wächter allein nicht
tut: Er liest Markdown, nicht Python.

**Eine stille Abschwächung verhindert.** Der Abgleich zwischen Wegweiser und
Konzept 11.5 vergleicht verlinkte Dokumentnamen. Nach dem Umzug stand dort
`intern/AENDERUNGEN.md`, und das alte Muster `[\w.-]+\.md` traf das nicht mehr
— der Vergleich wäre auf **zwei leere Mengen** zusammengefallen und weiter grün
gewesen. Verglichen wird jetzt der Dateiname ohne Ordner.

**Zahlen.** 1'226 → **1'274 Tests**. In `docs/` liegen 12 Dokumente statt 17.

---

## 19.09.2026 · Die Abgabe liegt gar nicht im Repository (#121)

**Die Korrektur.** Gestern stand hier, die Abgabe sei `ln1_konzept.md`. Sie ist
es nicht: Die Abgabe entsteht als eigenes **Word-Dokument**, und das Konzept ist
seine Hauptquelle. Damit ist **kein** Dokument in `docs/` die Abgabe — die
Einteilung von gestern war eine Ebene zu tief angesetzt.

**Was sich dadurch ändert.** Wenig am Inhalt, viel an der Beschriftung:

| | gestern | heute |
| --- | --- | --- |
| `ln1_konzept.md` | „die Abgabe" | **Hauptquelle** des Word-Dokuments |
| Kapitel 11.3 | „Anhang zu diesem Leistungsnachweis" | „Vertiefungen, die in die Abgabe einfliessen" |
| Kapitel 11.5 | „nicht Teil der Abgabe" | „fliessen nicht ein" — plus der Hinweis, dass sie beiliegen, wenn das Repository abgegeben wird |
| `docs/README.md` | „Abgabe — was zum LN gehört" | „Abgabe — was in das Word-Dokument fliesst" |

**Was dabei richtig bleibt.** Der Befund von gestern — ein Verweis auf die
eigene Mängelliste mitten im Hypothesen-Kapitel — war nicht weniger schlimm,
sondern genauso: Dieser Text wandert ins Word-Dokument, und der Satz wäre
mitgewandert.

**Der neue Punkt, der vorher nicht sichtbar war.** Die Fassung im Repository
ist die **belastbarere**: Jede Zahl darin wird von der Testsuite gegen die
gebauten Daten gehalten. Im Word-Dokument gilt das nicht mehr — dort ist eine
Zahl so aktuell wie der Tag, an dem sie kopiert wurde. Beide Dokumente sagen das
jetzt, mit der praktischen Folge: **spät übertragen**, und danach
`python -m pytest -m referenzstand` laufen lassen.

**Zwei neue Wächter.** Einer prüft, dass sich **kein** Dokument in `docs/` zur
Abgabe erklärt. Die Behauptung ist billig hingeschrieben und teuer, wenn sie
falsch ist: Sie entscheidet, welcher Text lektoriert wird. Wer sie wieder
aufstellen will, muss den Test ändern — und trifft damit eine Entscheidung,
statt einen Satz stehen zu lassen. Der zweite hält fest, dass der Wegweiser
sagt, **wo** die Abgabe stattdessen liegt.

Der Eintrag vom 18.9. hat einen Nachtrag bekommen, statt umgeschrieben zu
werden. Er beschreibt, was damals galt.

**Zahlen.** 1'224 → **1'274 Tests**.

---

## 18.09.2026 · Die Abgabe zeigte auf ihre eigene Mängelliste (#121)

> **Nachtrag vom 19.9.2026.** Die Prämisse dieses Eintrags stimmte nur einen
> Tag: `ln1_konzept.md` ist ebenfalls nicht die Abgabe. Sie entsteht als
> eigenes Word-Dokument. Was hier beschrieben ist, bleibt richtig und wichtig —
> der Verweis auf die Mängelliste stand im Text, der ins Word-Dokument wandert.
> Siehe den Eintrag vom 19.9.

**Der Befund.** `leistungsnachweise.md` sagte in Zeile 8 über sich selbst:
*„Die Abgabe selbst ist `ln1_konzept.md` — dieses Dokument ist Arbeitsgrundlage
und **nicht Teil der Abgabe**."* Das Konzept verlinkte es trotzdem — und einmal
an der teuersten Stelle:

> Kapitel 3 · Forschungsfragen und Hypothesen:
> *„Der Entscheid über Auswahl und Formulierung ist offen; siehe
> `leistungsnachweise.md` Abschnitt 2.3."*

Wer dem Verweis mitten im Kernkapitel folgte, landete in *„Anforderungen,
Stand, Lücken"*. Der Satz bleibt — der Entscheid **ist** offen —, der Verweis
nach draussen ist weg.

**Der zweite Befund, umgekehrt.** Das Konzept verwies auf **keines** der vier
Dokumente, die ausdrücklich für LN1 geschrieben wurden:
`architektur-ist-und-ziel.md`, `architektur-einseiter.html`,
`zaehlperspektiven.md`, `eine-zahl.md`. Sie existierten, aber die Abgabe wusste
nichts von ihnen — gelesen hätte sie niemand.

**Kapitel 11 gegliedert.** Aus einer Tabelle mit 42 Zeilen, in der Code,
Notebooks, Anhänge, amtliche Quellen und interne Arbeitspapiere durcheinander
standen, wurden fünf:

| | |
| --- | --- |
| 11.1 | Der Code |
| 11.2 | Die Notebooks: der Rechenweg |
| **11.3** | **Anhang zu diesem Leistungsnachweis** — die vier verwaisten sind jetzt darin |
| 11.4 | Amtliche Quellen und die daraus erzeugten Crosswalks |
| **11.5** | **Interne Arbeitsgrundlagen — nicht Teil der Abgabe**, mit dem Vorbehalt im Vorspann |

**Eine falsche Zahl dabei gefunden.** Der Feldkatalog-Eintrag nannte *„133
Spalten in 9 Tabellen"*. Nachgezählt sind es **174 Spalten in 13 Tabellen** —
die vier Serving-Tabellen aus #108 fehlten, und die Zahl war schon vorher zu
niedrig.

**Drei Wächter dazu.** Der wichtigste hält Wegweiser und Kapitel 11 auf
**dieselbe** Einteilung: Was in `docs/README.md` als Anhang steht, muss in 11.3
stehen, und was intern ist, in 11.5. Zwei Orte, eine Wahrheit — sonst driften
sie, und genau das war der Ausgangszustand.

Der zweite verbietet Verweise auf Mängellisten im Fliesstext der Abgabe. Er
schlug beim ersten Lauf **ein zweites Mal** an: `AENDERUNGEN.md` in Kapitel 5.2.
Diese Stelle bleibt — sie ist eine Selbstkorrektur (*„hier stand bis heute …"*)
und zeigt auf den **Beleg**, nicht auf eine Lücke. Der Wächter nennt deshalb
drei Dokumente namentlich, statt „intern" pauschal zu verbieten; die Begründung
steht als Kommentar daneben.

**Was das für die Einteilung heisst.** `architektur.md`, `storage-architektur.md`
und `ausblick.md` waren im Wegweiser vom Vormittag als *intern* eingeordnet.
Das war falsch: Das Konzept verweist auf alle drei, LN1 verlangt die
Storage-Evaluation ausdrücklich, und ein Ausblick gehört in einen solchen
Bericht. Sie stehen jetzt im Anhang. Abgabe und Anhang sind damit **zehn**
Dokumente, intern **fünf**.

**Zahlen.** 1'222 → **1'274 Tests**.

---

## 18.09.2026 · docs/ sagt jetzt, welches Dokument für wen ist (#121)

**Was.** Ein Wegweiser [`docs/README.md`](../../README.md), zwei neue Ordner
[`quellen/`](../quellen/) und [`archiv/`](../archiv/), und die Einteilung in **Abgabe,
intern, erzeugt** ist aufgeschrieben statt erinnert.

**Der Befund vorher.** Fünfzehn Markdown-Dateien, zwei HTML-Seiten und **8,8 MB
amtliche PDFs** lagen flach nebeneinander. Nichts daran sagte, welches Dokument
in den Leistungsnachweis gehört und welches nur wir brauchen — und bei einigen
ist der Unterschied wesentlich: `leistungsnachweise.md` ist *über* den LN und
benennt Lücken; in der Abgabe wäre das ein Eigentor.

| | vorher | nachher |
| --- | ---: | ---: |
| Dateien direkt in `docs/` | 24 | 17 |
| davon Binärdateien | 8,8 MB | 0 |

**Was verschoben wurde.** Die sieben amtlichen Unterlagen nach `quellen/` —
NIBRS-Spezifikation und -Handbuch, Michigans MICR-Handbücher, Illinois'
Codetabellen. Sie bleiben im Repository, weil `tests/config/` die Crosswalks
daraus **neu baut und byteweise vergleicht**; ein Crosswalk ohne seine Quelle
wäre eine Behauptung. `DETROIT_TIMEZONE_AENDERUNGEN.md` (11 Zeilen, Stand
9.9.2026) nach `archiv/` — der Inhalt steht seither im Code und hier.

**Was der Umzug gekostet hat.** Elf Dateien mit Pfadangaben: drei Werkzeuge,
vier Crosswalk-Tests, das Konzept, zwei Notebooks und ein Bericht. Die
erzeugten CSVs blieben unberührt — sie führen den **Dateinamen ohne Pfad** als
Herkunft, und genau deshalb hat der Umzug keinen einzigen Byte-Vergleich
gebrochen.

**Was dabei aufgefallen ist.** Notebook 32 überschrieb seine Tabelle mit *„Sechs
Dokumente, und warum jedes einzeln nötig war"* — die Tabelle hatte **sieben**
Zeilen. Der Fehler stand dort, seit das siebte Dokument dazukam.

**Sechs Wächter** in `tests/test_dokumentwegweiser.py`. Ein Wegweiser, den
niemand nachführt, ist schlimmer als keiner: Er sieht nach Ordnung aus. Geprüft
wird deshalb in beide Richtungen — jedes Dokument steht darin, kein Verweis
darin ist tot, kein Dokument steht in zwei Abschnitten (die Einteilung wäre dann
nicht entschieden), und `docs/` enthält keine losen PDFs mehr.

Die Ausnahme ist `feldkatalog.md`: Anhang der Abgabe **und** erzeugt. Beides ist
wahr, und der Wegweiser muss es an der ersten Stelle dazusagen — auch das ist
getestet.

**Was bewusst nicht geschah.** Kein Dokument wurde umbenannt und keines in einen
Unterordner verschoben. Die Dokumentnamen stehen **448-mal in 143 Dateien**, und
es gibt keinen repo-weiten Wächter über tote Verweise. Der kommt zuerst; alles
Weitere danach.

---

## 18.09.2026 · Der Standardlauf ist wieder grün (#121)

**Was.** `python -m pytest` wählt den Marker `referenzstand` ab. Die Wächter
sind nicht abgeschaltet, sie haben einen eigenen Aufruf:

```bash
python -m pytest                     # alles ausser dem Referenzstand
python -m pytest -m referenzstand    # genau diese 71 Wächter
python -m pytest -m ""               # beides zusammen, alle 1'274
```

**Warum.** Am Morgen meldete die Suite **34 Fehlschläge**. Keiner davon war ein
Fehler: Alle 34 halten eine dokumentierte Zahl gegen die *gebauten* Daten, und
die Daten sind seit dem gepinnten Referenzstand weitergelaufen — vier
Chicago-Deltas und Detroits neuer Ladeweg. Ein normaler Zwischenzustand, aber
er hatte zwei Kosten: Die Suite sah kaputt aus, obwohl sie es nicht war, und
**ein echter Fehlschlag wäre in diesem roten Rauschen nicht aufgefallen**.

Das war keine neue Erkenntnis — der Datenlauf wählt den Marker seit dem
13.9. ab, und `-m "not referenzstand"` stand als Empfehlung im README. Nur
musste man sie kennen und tippen. Jetzt ist die Vorgabe das, was man ohnehin
will, und die Ausnahme braucht das Argument.

**Was gleich bleibt.** Die Summenzeile nennt die abgewählten weiterhin
(`71 deselected`) — stumm abwählen wäre der nächste Verwirrungsgrund. Und
`datenlauf.yml` behält sein eigenes `-m "not referenzstand"`: Was in GitHub
Actions läuft, soll in der Workflow-Datei stehen und nicht in einer Vorgabe,
die drei Verzeichnisse weiter jemand ändert.

**Was der Umbau gekostet hat, bevor er saß.** Der erste Entwurf des Wächters
übersprang sich stillschweigend. Grund: Er gab `--collect-only -q` mit, und
zusammen mit dem `-q` aus `addopts` wurde daraus `-qq` — dann druckt pytest
statt der Summenzeile nur noch die Zahlen je Datei, und die Regex fand nichts.
Zwei Tests standen auf grün, ohne je etwas geprüft zu haben. Der Wächter misst
seither die **Ausgabe** statt der Einstellung.

**Zahlen.** 1'211 → **1'274 Tests** (fünf neue in
`tests/test_referenzstand_marker.py`). Standardlauf: 1'145 ausgeführt, 71
abgewählt. Frischer Klon: 1'125 von 1'145, die übrigen 20 brauchen Daten.

---

## 18.09.2026 · Detroit lädt Deltas — auf `updated_at`, nicht auf dem Tatdatum (#121)

**Was.** Detroits Ingestion lädt seit heute wie Chicagos: ein Wasserzeichen,
14 Tage Rückgriff, und nur noch das Geänderte. `--mode delta` ist der Modus des
Gesamtlaufs; `--mode full` bleibt für Backfills und Bestandsabgleiche.
Bronze-Vertrag **2 → 3**.

**Warum das vorher nicht ging — und warum es jetzt geht.** Der erste Versuch
scheiterte an einer Messung: **54,6 %** des Jahrgangs 2024 wurden mehr als ein
Jahr nach der Tat noch geändert (Notebook 13, Schritt 12). Ein Delta nach
*Tatdatum* hätte keine dieser Korrekturen gesehen, und Detroit lud seither jedes
Mal den ganzen Jahrgang.

Die Messung sagt aber nicht, dass kein Delta geht, sondern **worauf** es gehen
muss. Über vier volle Schnappschüsse (11.9., 12.9., 17.9., 18.9.) haben wir
nachgerechnet, ob `updated_at` als Änderungsmarke trägt:

* **1'270** Zeilen änderten sich inhaltlich — Beschreibung, Code, Kategorie,
  Fallstatus, Tatzeitpunkt oder Koordinate.
* **Jede einzelne** trug dabei einen neuen `updated_at`. **Keine** änderte sich
  ohne bewegten Stempel.
* Umgekehrt bewegte sich der Stempel **499**-mal ohne inhaltliche Änderung. Das
  kostet doppelt geladene Zeilen, die Silver über `incident_entry_id` und den
  jüngsten `updated_at` ohnehin dedupliziert.
* **4** von 88'686 Zeilen tragen gar kein `updated_at`, stabil über alle vier
  Schnappschüsse.

**Wie die Abfrage aussieht.** Zwei Bedingungen, und je eine allein wäre falsch:
der Jahrgang nach `incident_occurred_at` — sonst kämen Fälle aus jedem Tatjahr —
und darin `updated_at >= Wasserzeichen − 14 Tage`. Die vier Zeilen ohne Stempel
kommen über `OR updated_at IS NULL` immer mit; sie hätten sonst nie wieder eine
Chance, in einen Lauf zu geraten.

**Was das kostet und bringt.** Der erste Lauf auf einem leeren Rechner findet
kein Wasserzeichen und lädt voll: 88'686 Zeilen in 100 s. Der zweite lud
**3'184 Zeilen in 7 s**.

**Was dabei aufgefallen ist.** Drei Dinge, die ohne den Umbau still geblieben
wären:

1. **`_extract_where` kannte den Modus nicht** und brach mit *„Nicht
   unterstuetzter Extraction Mode: DELTA"* ab. Die Vertragstabelle dort ist
   Absicht — sie verhindert, dass ein Umbau einen Jahresbestand nach Update-Zeit
   zieht. DELTA brauchte deshalb einen eigenen Eintrag, und zwar mit **zwei**
   Feldern: `window_field` trägt das Fenster (Tatzeit), `date_field` die Auswahl
   (Änderungszeit). Bei FULL und INCREMENTAL ist es dasselbe Feld, bei DELTA
   nicht.
2. **Die Delta-Bedingung wurde zweimal gebraucht** — einmal zum Bauen der
   Abfrage, einmal zum Prüfen, dass die übergebene Abfrage die richtige ist.
   Zwei getippte Fassungen derselben Zeichenkette wären früher oder später zwei
   verschiedene; sie steht jetzt als `delta_bedingung()` an einer Stelle.
3. **Die Aufräumregel trug die Antwort schon.** `DELTA_MODI` kennt `delta` und
   `incremental`, und Detroits neues `extraction_mode: DELTA` fällt darunter —
   ein Delta hält seitdem auch bei Detroit alles bis zum nächsten vollen Lauf
   fest. Ein Test hält das fest, weil beide Städte den Modus **anders schreiben**
   (`mode` gegen `extraction_mode`) und ein Tippfehler dort still die Basis eines
   Deltas löschen würde.

**Was das für die Historie heisst.** Löschungen sind nur zwischen zwei vollen
Schnappschüssen erkennbar. Fünf davon liegen für Detroit vor; **neue kommen ohne
Beschluss keine mehr dazu.** Das verschiebt nichts an der Empfehlung in
[`datenhistorie.md`](datenhistorie.md) 5.2 — es macht sie dringlicher und gilt
jetzt für beide Städte.

**Wächter.** 1'179 → **1'274 Tests**. 25 davon in
`tests/detroit_pipeline/test_detroit_delta.py`, und dort wendet der
Fake-Client den Delta-Filter *wirklich* an, statt immer alles zu liefern — ein
Fake, der alles zurückgibt, bestünde auch einen Test, dessen Abfrage nichts
einschränkt. Dazu fünf CLI-Tests, der Detroit-Fall in `test_aufraeumen.py` und
einer in `test_build_crime_offense.py`: Ein Delta darf den Bestand darunter
nicht verschwinden lassen. Fiele der, wäre es der Tabelle nicht anzusehen — sie
wäre nur kürzer, um alles, was sich nicht geändert hat.

---

## 18.09.2026 · Dieselbe Architektur auf einer A4-Seite (#120)

**Was.** [`architektur-einseiter.html`](../architektur-einseiter.html) — das
Architekturkapitel aus #119 als **ein Blatt zum Ausdrucken**, mit zwei
gezeichneten Bildern: der Datenfluss über die sechs Schichten, und der geplante
Verbund hinter Cloudflare. Dazu die fünf Kennzahlen, die drei Ladestrategien,
und die Tabelle, was bei zehn Städten zuerst bricht.

**Gemessen, nicht behauptet.** Ein Test druckt das Blatt mit Chrome nach PDF
und zählt die Seiten; bei zwei Seiten fällt er. Er trägt `referenzstand` und
überspringt sich ohne Chrome — die Prüfung gehört an den Rechner, an dem
jemand wirklich druckt.

**Was die Wächter dabei gefunden haben.** Der Einseiter nennt Detroits
**54,6 %** — der Anteil des Jahrgangs, der mehr als ein Jahr nach der Tat noch
geändert wurde, und der Grund für den Vollschnappschuss. Ein Test hält beide
Dokumente auf dieselben Zahlen, und dabei fiel auf, dass der **lange Text die
Ladestrategien überhaupt nicht behandelte**. Er hat jetzt eine Tabelle dazu —
Delta mit Überlappung, Vollschnappschuss, eingefrorene Vintage — samt der
Zeile, die erklärt, warum die Publish-Sperre am 17.9. umgebaut werden musste:
Sie hielt einen abgelösten NOAA-Lauf für einen fehlenden.

**Sechs weitere Wächter:** dieselben Zahlen wie im langen Text, die Testzahl
gegen das README, die Trennung von Ist und Ziel, keine Bilder von aussen
(sonst wäre der Ausdruck ein weisses Rechteck), und eine Beschreibung je Bild.

**Zahlen.** 1'173 → **1'179 Tests**. Frischklon 1'098 von 1'179.

**Nachlesen.** `docs/architektur-einseiter.html` ·
`tests/test_architektur_dokument.py` · PR #120

---

## 18.09.2026 · Ein Architekturkapitel für LN1 — Ist und Ziel getrennt (#119)

**Was.** [`architektur-ist-und-ziel.md`](../architektur-ist-und-ziel.md), als
Kapitel für den Leistungsnachweis gedacht. Zwei Teile, und die Trennung ist
die Aussage: **Teil A** beschreibt, was läuft, mit Zahlen aus dem
Referenzstand; **Teil B** beschreibt die Ziel-Architektur und sagt an jeder
Stelle, was sie kosten würde.

**Teil A** führt die sechs Schichten mit ihrer je einen Aufgabe und dem, was
sie ausdrücklich nicht tun; die zehn Pakete mit den zwei Regeln, die sie
zusammenhalten (keine Zyklen, das Fundament hängt an nichts); die vierzehn
Stufen; die drei Betriebsarten der Ablage mit ihren vier Zusagen; die Herkunft
über `derived_from`, `contract_version` und `code_version`; die 42 Kontrollen,
von denen 28 abbrechen; und was heute wo läuft — **eine Entwicklungsmaschine,
ein CI-Dienst, ein Objektspeicher**.

**Teil B** ist Christians Zielbild: Docker-Verbund auf einem privaten Server,
Cloudflare-Tunnel ohne offenen Port, Anmeldung über Cloudflare Access,
Elasticsearch und Kibana als Auswertung, `homepage` als Dienstübersicht, eine
eigene Admin-Oberfläche, Grafana für den Betrieb, tägliche und wöchentliche
Sicherung, vorbereitet für einen automatisierten Rollout nach Google Cloud,
und eine skalierbare Ingestion.

**Der Widerspruch, den der Text auflöst.** `ausblick.md` 5 hat OpenSearch
geprüft und verworfen — *„die falsche Form, nicht die falsche Grösse“*.
Diese Bewertung war richtig für die damalige Frage: *Ersetzt es DuckDB?* Nein.
Elasticsearch kommt jetzt als **Serving-Index neben dem Stern**, und dafür
sprechen drei messbare Dinge: Kibana ist eine fertige Oberfläche samt Karte für
die 1'055 Tract-Umrisse; Volltext ist keine hypothetische Anforderung, weil
23,3 % der Chicagoer Beschreibungen mehrdeutig sind; und eine DuckDB-Datei ist
für einen Leser gedacht, ein Index für mehrere. **Bedingung:** abgeleitet,
jederzeit neu aufzubauen, mit der Release-Kennung versehen — Parquet bleibt die
Quelle der Wahrheit.

**Zwölf Wächter**, alle ohne gebaute Daten. Sie halten Teil A gegen den Code
(Stufen je Gruppe, Pakete, Schichten, Kontrollen, Betriebsarten, Testzahlen
gegen das README, Referenzzahlen gegen dieses Dokument) und **Teil B gegen die
Abwesenheit**: Solange der Text sagt, nichts davon sei gebaut, darf kein
`docker-compose.yml` und kein Elasticsearch in `requirements.txt` stehen.
Entsteht eines, fällt der Test — und der Baustein gehört dann nach Teil A, mit
Zahlen. Ein weiterer prüft, dass der Widerspruch zum Ausblick benannt bleibt.

**Drei Lücken, die die Wächter beim Schreiben gefunden haben:** Das Paketbild
nannte vier Pakete nur silbenweise umbrochen; Teil A hatte keine Zahlentabelle,
obwohl er sich darauf berief; und drei der sieben Bausteine in Teil B nannten
keinen Preis. Alle drei geschlossen, bevor der Text stand.

**Zahlen.** 1'161 → **1'173 Tests**. Frischklon 1'092 von 1'173.

**Nachlesen.** `docs/architektur-ist-und-ziel.md` ·
`tests/test_architektur_dokument.py` · PR #119

---

## 18.09.2026 · Ohne Ablage ein Satz, kein Stapel (#118)

**Was passiert ist.** Christians Lauf brach ab, weil `s3.datenwerft.ch` nicht
mehr antwortete. Die erste Hälfte war richtig: *„Laeufe nicht geholt … Nichts
gebaut“*. Danach druckte derselbe Lauf **sechzig Zeilen botocore-Stapel** —
das Aufnehmen des Bestands für das Manifest griff erneut nach S3, und dort war
nichts abgefangen. Das README sagt an genau dieser Stelle „ein Satz statt
eines boto3-Tracebacks“ zu.

**Der Bau.** `bronze_laeufe` und `aktualitaet` laufen jetzt in einem
`try`/`except StorageError`: Der Lauf gilt als gescheitert, das Protokoll wird
trotzdem geschrieben — mit `inventory_error` und dem, was lokal sichtbar ist.
Dazu ein Schlussfang in `main()`, damit kein Weg übrigbleibt, der einen Stapel
druckt. Die Meldung nennt jetzt auch den Ausweg:

```
Die Ablage antwortet nicht: SeaweedFS: ConnectionClosedError bei LIST raw/…
Ohne SeaweedFS baut nichts. Entweder die Verbindung herstellen
('python -m storage' prueft sie), oder lokal weiterarbeiten:
STORAGE_BACKEND=local in .env.
```

Beides am echten Ausfall geprüft: Exit-Code 1 ohne Stapel, und
`STORAGE_BACKEND=local` fährt dieselbe Strecke in drei Sekunden durch.

**Die Ursache lag nicht im Projekt.** Eingegrenzt in drei Messungen: TCP stand,
TLS mit SNI `www.cloudflare.com` klappte an derselben Adresse, TLS mit SNI
`s3.datenwerft.ch` wurde zurückgesetzt. Ein Gerät auf dem Netzweg liest den
Hostnamen im ClientHello und schneidet gezielt ab. Nebenbei lieferte der
Resolver des Netzes andere Cloudflare-Adressen als 1.1.1.1, 8.8.8.8 und
9.9.9.9 — nicht die Ursache, aber ein Hinweis. Das Rezept steht jetzt in
`storage-architektur.md` 14, damit die nächste Eingrenzung eine Minute dauert
statt einer Stunde.

**Nicht geändert: die 403-Wiederholung.** Im Log steht je neuer Datei einmal
*„ClientError bei HEAD … Versuch 1 von 4, Pause 1 s“*. Das ist SeaweedFS'
Antwort auf ein fehlendes Objekt und seit `ee08274` bewusst als vorübergehend
eingestuft (Abschnitt 14). Es kostet rund eine Sekunde je neuem Objekt — bei
Detroits 46 Raw-Dateien etwa 60 der 168 Sekunden. Korrekt, nur langsam; eine
Abkürzung würde die Zusage unveränderlicher Läufe berühren und gehört
besprochen, nicht nebenbei gebaut.

**Zahlen.** 1'158 → **1'161 Tests**. Frischklon 1'080 von 1'161.

**Nachlesen.** `src/crime/orchestration/run_all.py` ·
`docs/storage-architektur.md` 14 · `tests/orchestration/test_run_all.py` ·
PR #118

---

## 17.09.2026 · Ein abgelöster Vollschnappschuss ist kein Rückschritt (#116)

**Der Abbruch.** Christians Gesamtlauf mit Ingestion scheiterte um 21:30:

> `silver/dataset=weather_day`: hier gebaut 19:30 UTC, auf SeaweedFS 16:05
> UTC; dort stecken 1 Bronze-Lauf/Läufe, die hier fehlen
> (`run_20260908T201217784384Z`)

Die Meldung widerspricht sich selbst: Der hiesige Stand war **neuer** und
ruhte auf einem **neueren** NOAA-Lauf (`run_20260917T193036783822Z`, 55'465
Zeilen gegen 55'449). Der Lauf vom 8.9. war nicht verloren — er lag die ganze
Zeit unter `data/bronze`.

**Die Ursache.** Die Publish-Sperre verglich die Laufkennungen als Mengen: was
der Stand oben nennt und der hiesige nicht, galt als fehlend. Das stimmt für
Chicagos **Deltas**, die sich ergänzen und alle gelesen werden. Für NOAA
stimmt es nicht: Die Quelle liefert **Vollschnappschüsse**, und
`build_weather_day` nimmt über `newest_complete_run` nur den jüngsten. Nach
dem ersten Neuladen wäre `weather_day` damit nie wieder publizierbar gewesen —
dieselbe Sperre hätte auch `tract` und `place` getroffen, sobald TIGER oder
ACS neu geladen werden.

**Der Bau.** Ein Lauf zählt jetzt nur als fehlend, wenn er hier **nicht
erreichbar** ist — lokal oder auf SeaweedFS, gelesen aus den Manifesten
(Detroit nennt seine Kennung `pipeline_run_id`). Die Absicht der Regel bleibt
unberührt: Wer einen Lauf gelöscht oder nie geholt hat und daraus neu baut,
verdrängt einen reicheren Stand — und genau dann ist der Lauf auch nicht
erreichbar. Der Zwischenstand wird nach jedem `hole_lauf` verworfen.

**Nachweis.** Fünf neue Tests, darunter das Gegenstück: derselbe Aufbau ohne
den alten Lauf in Bronze bricht weiterhin ab. Christians Lauf geht seither
durch — acht Stufen, Release `2026-09-17T19-42-24Z` mit 21 Dateien publiziert.

**Was dabei in Bewegung geraten ist.** Der Lauf hat mit frischer Ingestion
gebaut; die Quellen hatten sich seit dem 5.–8. September bewegt.
`orchestration.drift` misst: `silver/crime_offense` +354 Zeilen (+0,10 %),
`gold/fact_offense` +433 Taten (+0,13 %), Detroits Rate 132,6 → **132,7**
(+0,1, „über der Toleranz“). Chicagos Rate, beide Einwohnerzahlen und die
Fallebene stehen unverändert. **Der Referenzstand im Kopf dieses Dokuments ist
bewusst nicht nachgezogen** — das ist eine Verabredung des Teams, keine Zahl,
die ein Lauf verschiebt.

**Auch `docs/feldkatalog.md` bleibt beim Referenzstand.** Er wird aus den
Manifesten erzeugt und stand nach dem Lauf auf 348'311 statt 347'957 — einmal
regeneriert und committet. Das war falsch: Sein Wächter
`test_ein_zweiter_lauf_liefert_dieselbe_datei` trägt `referenzstand`, der
Katalog gehört also zu den Dokumenten, die den **gepinnten** Stand zeigen, und
nicht zu denen, die dem Lauf folgen. Zurückgenommen; er ist jetzt rot wie die
übrigen 35 Wächter, bis der Referenzstand nachgezogen oder die Daten
zurückgeholt sind.

**Christians Entscheidung (17.9.2026): nicht nachziehen.** Der Referenzstand
bleibt der Bau vom 16:05 UTC, die Drift ist gemessen und steht in
[`datenhistorie.md`](datenhistorie.md) 8. **33 der 70 `referenzstand`-Wächter
sind auf einem Rechner mit frischen Daten rot** — das ist ihre Aufgabe. CI und
frischer Klon sind davon nicht berührt, dort gibt es keine Daten. Wann
nachgezogen wird, ist Punkt 6 für den Freitag.

**Und der Grund, warum er zweimal mitgewandert ist.** Nicht Unachtsamkeit:
`test_ein_zweiter_lauf_liefert_dieselbe_datei` **führt das Werkzeug im Projekt
aus**. Das Werkzeug kennt kein Ausgabeverzeichnis und schreibt immer nach
`docs/feldkatalog.md`; scheitert der Vergleich, blieb die neu erzeugte Datei
im Arbeitsbaum liegen und landete im nächsten `git add -A`. Derselbe Bau
steckt in `tests/test_architekturbilder.py` für die beiden SVG. Beide stellen
den vorherigen Inhalt jetzt in einem `finally` wieder her — ein Test darf
messen, verändern darf er nichts.

**Zahlen.** 1'153 → **1'158 Tests**. Frischklon 1'077 von 1'158.

**Nachlesen.** `src/crime/storage/backend.py` (`verfuegbare_laeufe`,
`vergleiche_stand`) · `tests/storage/test_stand.py` · PR #116

---

## 17.09.2026 · Das README auf den heutigen Stand gebracht (#115)

**Was.** Christian hatte den Eindruck, diverse Stellen im README zeigten noch
den alten Verlauf. Das Dokument ist Zeile für Zeile gegen die Wirklichkeit
gehalten worden. Elf Stellen waren veraltet, keine davon falsch gerechnet —
alle waren **stehengeblieben**, während der Umbau sie überholt hat.

| Stelle | war | ist |
| --- | --- | --- |
| Schichtenbild | endete bei `serving` | `… ─▶ serving ─▶ releases` |
| Schichtentabelle | `serving` = nur DuckDB-Sichten | dazu vier Vergleichstabellen; eigene Zeile für `releases` |
| Dokumentenliste | ohne `storage-architektur`, `ausblick`, `projektabsprache`, `leistungsnachweise` | alle vier verlinkt |
| Paketbaum 1.1 | sieben Pakete | zehn — `manifeste`, `storage`, `orchestration` fehlten |
| 2.0 Gesamtlauf | ohne Holen und Release | beide Schritte erklärt, drei Schalter genannt |
| 2.2 NIBRS | „Beide Städte zu 100 % zugeordnet“ | Detroit vollständig, Chicago bis auf drei Zeilen (`unmapped`) |
| 2.3 Befehle | ohne `serving.build_comparison` | mit, und an der richtigen Stelle vor der Datenbank |
| 2.3 `SHOW TABLES` | „fünf Gold-, vier Silver- und zwei Metasichten“ | 15 Sichten, die vier Serving-Sichten dazu |
| 3 Wenn etwas klemmt | ohne Ablage und Release | zwei Zeilen, mit Verweis auf `storage-architektur.md` 14 |
| 4 Tests | „Die 40 Tests, die ein PR überspringt“ | 81 — und 70 tragen `referenzstand` |
| 4 Datenlauf | „sechs Notebooks … 03, 13, 31, 32, 33, 34“ | acht, mit 35 und 36 |

**Nachgeprüft und richtig geblieben:** alle Zahlen im Kopf (347'957, 344'617,
94,5 und 132,6), die vier Silver-Zeilenzahlen, die Verortungsquoten (Chicago
99,3 %, Detroit 99,7 %), Detroits 3,9 %, die 1'055 Tract-Umrisse mit 0,55 MB.
Sie stehen unter Wächtern und haben sich deshalb nicht bewegt — die elf
veralteten Stellen waren genau die, die **keiner** hatten.

**Zahlen.** Unverändert 1'153 Tests.

**Nachlesen.** `README.md` · PR #115

---

## 17.09.2026 · Ein Release ist der ganze Stand oder keiner (#114)

**Wie es auffiel.** Christian hat gefragt, ob der lokale `serving/`-Ordner noch
gebraucht wird. Statt zu antworten, wurde er beiseitegeschoben und ein Release
gebildet. Es entstand — mit **11 statt 21 Dateien**, ohne die vier
Vergleichstabellen, ohne die Karte, und mit `status: complete`. Ein Teilstand,
dem man es nicht ansieht, ist schlimmer als gar keiner.

**Die Ursache.** `storage.release.PFLICHT` verlangte genau eine Tabelle:
`gold/dataset=fact_offense`. Alles andere wurde eingesammelt, wenn es dalag,
und sonst eben nicht. `storage` kann das auch nicht besser wissen — es kennt
Dateien, nicht die Schichten darüber; ein Import aus `serving` wäre der
Zyklus, den der Wächter über den Importgraphen schon einmal gemeldet hat
(#109).

**Der Bau.** Die Pflichtliste wird jetzt **hereingereicht**, wie der Haken für
die Datenbank: `orchestration.release.VOLLSTAENDIG` leitet sie aus den
Schichten selbst ab — `gold_pipeline.TABELLEN` (neu, und `build_gold` prüft
seinen Bauplan dagegen), `serving.build_comparison.TABELLEN` und
`export_geojson.GEOJSON_NAME`. Zehn Einträge, keiner abgeschrieben; kommt eine
Tabelle dazu, steht sie von allein darin. Ohne `serving/` bricht das Bilden
jetzt ab, nennt jede fehlende Tabelle und legt nichts an — Exit-Code 1.

**Die Antwort auf die Frage:** Ja, `data/serving/` wird gebraucht. Er ist
nicht nur Arbeitsstand, sondern die **Quelle**, aus der das Release
zusammengesetzt wird (`sammle` liest `gold/dataset=*` und `serving/`). Löschen
darf man ihn jederzeit — er ist abgeleitet, und `run_all --ohne-ingestion`
baut ihn in Sekunden neu; nur ein Release lässt sich in der Zwischenzeit nicht
bilden. 920 KB.

**Nebenbei aufgeräumt.** Zwei Release-Verzeichnisse aus meinen eigenen
Proben (`16-31-45Z`, `18-36-15Z`) sind entfernt; der lokale Zeiger steht
wieder auf dem Release, das Christian um 18:31 UTC selbst gebildet und
publiziert hat — 21 Dateien, vollständig, lokal und auf SeaweedFS derselbe
Stand.

**Zahlen.** 1'149 → **1'153 Tests**. Frischklon 1'072 von 1'153.

**Nachlesen.** `src/crime/orchestration/release.py` (`VOLLSTAENDIG`) ·
`src/crime/gold_pipeline/__init__.py` (`TABELLEN`) ·
`tests/storage/test_release.py` · PR #114

---

## 17.09.2026 · Die drei Modi geprüft — und die fünfte Entscheidung für Freitag (#111)

**Was.** Etappen 5 und 6 des Umbaus nach dem externen Rat.

**Die Modi, als Matrix.** Beim Durchsehen fiel ein Widerspruch auf, den
keiner der drei Einzeltests sehen konnte, weil jeder nur seinen Modus sah:
`s3` ist definiert als *ohne lokalen Bestand* — und das automatische Holen
von Raw und Bronze (#110) hätte ihn genau damit gefüllt. Seither holt der
Gesamtlauf **nur im Hybridmodus** von selbst; in `s3` liest Silver Bronze
direkt von SeaweedFS, und von Hand geht `python -m storage holen --wirklich`
weiterhin. `tests/storage/test_modi.py` hält die Matrix fest, und
`storage-architektur.md` 6a sagt dasselbe — ein Test prüft, dass beide
übereinstimmen:

| Modus | holt Raw/Bronze | Release | publiziert | lokale Kopie bleibt |
| --- | --- | --- | --- | --- |
| `local` | nein | nur mit `--release` | nein | ja |
| `hybrid` | **ja** | nach jedem grünen Lauf | ja | ja |
| `s3` | von Hand | nach jedem grünen Lauf | ja | nein |

**Die fünfte Entscheidung.** `datenhistorie.md` 5.5: Was von den Releases
bleibt? Seit #109 entsteht neben der Quellhistorie eine zweite — *was wir
wann gesagt haben* —, und sie wird nur angehäuft; `aufraeumen` fasst Releases
nicht an. Gemessen: 42,3 MB je Release, rund 2,2 GB im Jahr bei wöchentlichem
Lauf. Drei Möglichkeiten stehen mit Kosten und Verlust nebeneinander;
**empfohlen** ist *gepinnt + die letzten n* mit demselben Register wie für
Läufe (`config/referenzstand.csv`) und n = 8. Nicht vor Freitag; bis dahin
wird nichts gelöscht. Der Ausblick sagt es jetzt an derselben Stelle, und ein
Wächter hält die Zahl an beiden Orten gleich.

**Damit ist der Umbau nach dem Rat vollständig** — sechs Etappen in vier
Pull Requests (#108 bis #111): Aggregate in Serving, Release je Kennung mit
Zeiger, Holen von Releases und Läufen, die Modi geprüft, die Löschfrage
vorbereitet.

**Zahlen.** 1'142 → **1'149 Tests**. Frischklon 1'068 von 1'149.

**Nachlesen.** `tests/storage/test_modi.py` · `docs/datenhistorie.md` 5.5 ·
`docs/storage-architektur.md` 6a · PR #111

---

## 17.09.2026 · Holen: Releases herunterladen, Raw und Bronze auf jeden Rechner (#110)

**Was.** Etappen 3 und 4 des Umbaus nach dem externen Rat, in einem Zug,
weil sie sich eine Grundlage teilen: `Storage.hole` bringt ein Objekt geprüft
und unteilbar in die lokale Wurzel — in eine `.part`-Datei, Grösse und MD5
gegen das ETag, dann `rename`; was identisch da ist, wird nicht erneut
geladen. Darauf ruhen zwei Dinge:

**Releases holen.** `python -m orchestration.release holen [KENNUNG|aktuell]`
holt `release.json` zuerst und dann jede Datei darin, jede gegen ihre SHA-256
aus dem Manifest — nicht nur gegen das ETag. Eine Datei, die nicht zum
Manifest passt, wird verworfen und der Abbruch gemeldet. `--nur-datenbank`
holt allein `serving/analyse.duckdb` — die Schritte 3 bis 5 des Rats für ein
Dashboard, das nichts anderes braucht — und legt den Zeiger bewusst nicht um:
Nur die Datenbank ist kein ganzer Stand. `--einsetzen` setzt die Tabellen
danach Tabelle für Tabelle unteilbar an die festen Pfade `gold/dataset=…` und
`serving/dataset=…`; wer dort liest, liest dann den freigegebenen Stand.

**Raw und Bronze auf jeden Rechner.** Bis heute galt „kein automatisches
Herunterladen". Für Silver und Gold bleibt das richtig — ein stiller Cache
wäre eine zweite Wahrheit mit eigenem Alter. Für Läufe gilt es nicht: Sie sind
unveränderlich, eine Kopie kann nicht veralten, und Christian will den ganzen
Bestand auf jedem Rechner. Jeder Gesamtlauf in einem Modus mit S3 holt
deshalb **zuerst** alle Raw- und Bronze-Läufe, die oben liegen und lokal
fehlen — Raw vor Bronze, je Lauf `manifest.json` zuletzt, so dass ein
abgebrochener Download nirgends als Lauf gilt. Scheitert das Holen, läuft
nichts weiter: Silver auf einem halben Bronze wäre der Stand, den niemand
erklären kann. `--ohne-holen` schaltet es ab; von Hand `python -m storage
holen [--wirklich]`.

**Gemessen.** Am 17.9. liegen 14 Raw- und 15 Bronze-Läufe oben und
dieselben lokal — `python -m storage holen` meldet *nichts zu tun*. Ein
`release holen` ohne publiziertes Release nennt den fehlenden Pfad, statt
etwas zu erfinden.

**Was sich damit umkehrt.** `storage-architektur.md` 13 und README 2.5 sagten
„kein automatisches Herunterladen". Sie sagen es jetzt nur noch für Silver
und Gold; Abschnitt 5a beschreibt das Holen. Der Modul-Docstring von
`storage.backend` ebenso.

**Zahlen.** 1'119 → **1'142 Tests** (zwölf für das Holen, sieben für das
Release-Holen und -Einsetzen, vier für den Lauf). Frischklon 1'061 von 1'142.

**Nachlesen.** `src/crime/storage/backend.py` (`hole`, `hole_lauf`,
`fehlende_laeufe`) · `src/crime/storage/release.py` (`hole`, `einsetzen`) ·
`tests/storage/test_holen.py` · PR #110

---

## 17.09.2026 · Der Veröffentlichungsstand ist gebaut: ein Release je Kennung (#109)

**Was.** Etappe 2 des Umbaus nach dem externen Rat. `storage.release` bildet
nach jedem grünen Gesamtlauf ein Verzeichnis je Kennung —
`data/releases/release=2026-09-17T16-31-45Z/` — mit den fünf Gold-Tabellen,
den vier Serving-Tabellen, dem GeoJSON, einer **selbständigen**
`analyse.duckdb` und `release.json`. Publiziert wird es unveränderlich wie ein
Lauf, `release.json` zuletzt; erst danach wird `releases/AKTUELL.json`
umgelegt — ein Objekt, dessen Ersetzung lokal wie auf S3 unteilbar ist. Alle
Tabellen wechseln gemeinsam; ein Abbruch an jeder Stelle lässt den alten Stand
gültig. Die festen Pfade `gold/dataset=…` werden weiterhin bedient.

**Gemessen am Referenzstand.** 21 Dateien, **42,3 MB** — 14 MB Parquet plus
eine **26,5 MB** grosse Datenbank mit zehn Tabellen. `release.json` trägt
SHA-256 je Datei, die Vertragsversionen (`gold` 4, `serving/comparison_*` 1),
den Code-Stand, das Publish-Gate und die Herkunft bis zu den fünf Bronze-Läufen
und den drei Crosswalk-Prüfsummen. Ein Jahr wöchentlicher Releases: rund 2 GB.

**Die Datenbank im Release hält Tabellen, nicht Sichten.** Die
Arbeitsdatenbank `data/serving/analyse.duckdb` bleibt Sichten — ihre Pfade
sind absolut, auf einem anderen Rechner wäre sie wertlos. Ein Release ist
unveränderlich; eine Kopie darin kann nicht veralten. `release_info` nennt
Kennung und Zeitpunkt, damit ein Dashboard sagen kann, welchen Stand es zeigt.

**Je Modus.** `local`: nur mit `run_all --release`, bleibt lokal. `hybrid`:
nach jedem grünen Gesamtlauf von selbst, lokale Kopie bleibt. `s3`: wie
`hybrid`, lokale Kopie danach entfernt. Ein Release entsteht nur nach einem
vollständigen grünen Lauf bis einschliesslich Serving; ein halber Stand
bekommt keine Kennung. **Scheitert das Publizieren, ist der Lauf gescheitert.**

**Ein Importzyklus, vom Wächter gefunden.** Der erste Entwurf liess
`storage.release` die Datenbank selbst bauen — ein Import aus `serving` in
einem Fundament. `test_die_fundamente_haengen_an_nichts` hat es beim ersten
vollen Lauf gemeldet. Seither reicht der Aufrufer den Haken:
`orchestration.release` kennt `serving`, `storage.release` kennt nur Dateien.
Die Befehle heissen deshalb `python -m orchestration.release erstellen | liste
| aktuell`, nicht `python -m storage release`.

**Und ein Beinahe-Commit.** `data/releases/` war nicht in `.gitignore` — 42 MB
wären untracked in den ersten Commit gewandert. Jetzt ignoriert wie `serving/`.

**Nachgezogen.** Ausblick 6 führt den Bau als *gebaut* statt *offen*, der
Wächter prüft das Gegenteil von vorher; `storage-architektur.md` 6a, 9, 12;
README 2.5; Datenflussbild („serving: lokal gebaut; als Release publiziert").
Bewusst noch nicht umgestellt: die Leser der festen Pfade — der feste Pfad ist
die Arbeitskopie, das Release der freigegebene Stand.

**Offen, für Freitag.** Releases werden aufgehoben; welche und wie lange,
entscheidet `datenhistorie.md` (Etappe 6).

**Zahlen.** 1'095 → **1'119 Tests** (17 für das Release, 7 für den Lauf).
Frischklon 1'038 von 1'119.

**Nachlesen.** `src/crime/storage/release.py` ·
`src/crime/orchestration/release.py` · `tests/storage/test_release.py` ·
PR #109

---

## 17.09.2026 · Vier Vergleichstabellen in Serving — der Würfel, den es doch gibt (#108)

**Was.** Eine neue Stufe `serving/comparison` (`serving.build_comparison`)
leitet aus Gold vier Tabellen ab: `comparison_day`, `comparison_week`,
`comparison_month` — je Stadt, Periode und NIBRS-Kategorie, Taten und
Fälle — und `partition_quality` je Stadt und Monat mit den Anteilen von
`mapping_status` und `geo_status`. Sie liegen unter `data/serving/dataset=…`,
bekommen Sichten in `analyse.duckdb` (jetzt 13 statt 9) und stehen im
Feldkatalog (174 Spalten in 13 Tabellen).

**Warum, obwohl Notebook 34 gemessen hat, dass sie nichts sparen.** Die
Ablehnung der Aggregate ruhte allein auf dem Geschwindigkeitsargument.
Christian hat entschieden, dass für ein Studienprojekt ein zweites zählt: Beide
Bauweisen sollen **gebaut** nebeneinander stehen, und der externe Rat vom
17.9. hatte die Tabellen als Teil des Veröffentlichungsstands vorgeschlagen.
Die Messung bleibt richtig, die Folgerung daraus war zu eng.

**Wo sie liegen — und wo nicht.** In **Serving**, nicht in Gold. Gold bleibt der
Stern und die Quelle der Wahrheit; Serving ist das, was ein Dashboard liest
und was ein Release enthält. Die Tabellen sind jederzeit aus Gold neu
erzeugbar und erreichen SeaweedFS nie an einem festen Pfad, nur als Teil
eines Release (Etappe 2). Konzept 5.2 sagt seither *„Keine vorberechneten
Aggregate in Gold"* — eine Sachkorrektur in Artans Dokument, die Struktur
bleibt.

**Die Gegenprobe ist hart.** Jede der drei Vergleichstabellen muss sich je
Stadt auf `fact_offense` aufsummieren, Taten wie Fälle — sonst bricht der Bau
ab. Das geht, weil jede Tat genau eine Kategorie trägt und `counts_case` genau
eine Zeile je Fall markiert (`zaehlperspektiven.md`). Gemessen: 344'617 Taten,
339'472 Fälle, in allen drei Tabellen. Die drei Chicagoer Taten ohne Code
tragen die Kategorie `unmapped`, damit sie zählbar bleiben; ein **vorhandener**
Code ohne Kategorie bricht ab.

**Teilperioden sind ausgewiesen.** `days_in_window` gegen `days_in_period`:
Die Woche ab 30.12. hat sieben Tage, zwei davon im Fenster, 1'647 Taten. Wer
das nicht liest, sieht am Jahresende einen Einbruch, der keiner ist.

**Nachgezogen.** 14 statt 13 Stufen (`run_all`, Architekturbilder, Konzept 5.3,
`architektur.md`); Absprache 7.3 mit einer Zeile für `comparison`;
Ausblick 6 sagt jetzt, was ein Release enthält, statt was nicht;
`sternschema-und-wuerfel.md` samt HTML-Zwilling mit einem vierten Punkt;
Notebook 34 unterscheidet die nachgebauten Würfel vom Bestand;
Leistungsnachweis-Dokument: dreizehn Sichten statt neun. Vertragsversion
`serving/comparison_*` = 1 im Register.

**Zahlen.** 1'082 → **1'095 Tests** (zehn für die Stufe, drei angepasste
Wächter). Frischklon 1'014 von 1'095.

**Nachlesen.** `src/crime/serving/build_comparison.py` ·
`tests/serving/test_build_comparison.py` · PR #108

---

## 17.09.2026 · Der Würfel wird gebaut statt behauptet — und Notebook 34 war kaputt (#107)

**Der Anlass.** Christian hat eingewandt, die Ablehnung der Aggregate ruhe auf
einem Geschwindigkeitsargument — für ein Studienprojekt könne ein Würfel aber
**Nachweiswert** haben. Das ist ein eigenes Kriterium, und es fehlte in der
Abwägung.

**Die Antwort: bauen, aber im Notebook.** Notebook 34 *zählte* bisher nur, wie
viele Zeilen `fact_tract_month` und `fact_city_day` hätten. Jetzt werden beide
Würfel wirklich gebaut, gegen den Stern gestellt und mit denselben drei Fragen
geprüft:

| Frage | Stern | tract_month | city_day |
| --- | ---: | --- | --- |
| nur Ladendiebstahl 23C, Jahr | 16'773 | nur Familie 23 | nur Familie 23 (77'752) |
| der 9. November, beide Städte | 960 | nur Monate | 960 |
| ein Tract, ganzes Jahr | 3'878 | 3'878 | nur Städte |

Dazu die Gegenprobe (die Würfelzellen summieren sich auf 344'617 Taten — ein
Würfel ist nicht falsch, er ist **ärmer**) und der faire Gegentest: Dieselbe
Frage kostet auf dem Stern 0,73 ms und auf dem Würfel 0,23 ms. Der Würfel
gewinnt, und der Gewinn ist unsichtbar.

**Gebaut werden sie im Notebook und nirgends sonst** — nicht in `data/gold/`,
nicht im Veröffentlichungsstand. Eine Tabelle in der Pipeline ist ein
Bauauftrag, ein Test und eine zweite Stelle, an der Zahlen auseinanderlaufen;
eine im Notebook ist ein Beleg, der bei jedem Lauf neu entsteht. Die Zusage
aus Konzept 5.2 bleibt.

### Dabei gefunden: Notebook 34 lief seit dem 14.9. nicht mehr

**Was.** Am 14.9.2026 um 12:34 UTC wurde die doppelte Zuordnung GEOID →
Stadtname entflochten (`9d287a1`): `silver_pipeline.STUDIENSTAEDTE` trägt
`'Chicago'`, der abgeleitete `gold_pipeline.STADT_SCHLUESSEL` trägt
`'chicago'`. Das Notebook importierte weiter `STUDIENSTAEDTE` und griff mit
`werte['chicago']` zu — **`KeyError`**. Damit war alles ab der
Einwohnerrechnung tot: Stadtzuordnung, Mehrheitsregel, die Raten 94,5 und
132,6, der Vergleich der Kategorien.

**Warum es niemand sah.** Der Datenlauf jenes Tages lief um **06:05 UTC**,
sechs Stunden vor dem Commit. Der nächste ist montags. Drei Tage lang war ein
Beleg der Abgabe kaputt, ohne dass etwas rot wurde — derselbe Fall wie
Notebook 32 nach der `city=`-Umbenennung, und aus demselben Grund: Der einzige
Ort, an dem diese Notebooks ausgeführt werden, läuft wöchentlich.

**Eine zweite Stelle wäre schlimmer gewesen.** Die Zelle mit der Rate filtert
`WHERE t.city = ?`. Mit dem grossgeschriebenen Wert hätte sie **nicht
gescheitert, sondern null Zeilen gezählt** — ein stiller falscher Wert statt
eines Abbruchs. Sie kam nur nicht dazu, weil der `KeyError` vorher fiel.

**Behoben.** Beide Zellen benutzen jetzt `STADT_SCHLUESSEL`, und die Namen
werden aus der Konstante abgeleitet statt eingetippt. Der Kommentar an
`STADT_SCHLUESSEL` hatte den Fall wörtlich vorhergesagt: *„Wer die falsche
importierte, bekam stillschweigend etwas anderes."* Genau das ist passiert.

**Gegengeprüft.** Das Notebook läuft wieder vollständig durch und liefert die
bekannten Zahlen: Mehrheitsregel 2'661'953 und 638'635 Einwohner, Raten 94,5
und 132,6, Grenzvariante 95,6.

**Nebenbei angeglichen:** Die ältere Zelle zählte die Würfelzeilen ohne
`WHERE counts` und nannte deshalb 95'609 statt 95'219 — zwei Zahlen für
dieselbe Tabelle in benachbarten Zellen. Jetzt rechnen beide auf der Tatebene.

**Acht neue Wächter** in `tests/test_notebook_sternschema.py`, alle ohne
gebaute Daten und damit auf jedem Pull Request: dass jeder importierte Name
existiert, dass die beiden Zuordnungen sich wirklich in der Schreibweise
unterscheiden (sonst wäre die Falle weg und die Prüfung überflüssig), dass das
Notebook `STADT_SCHLUESSEL` benutzt und `STUDIENSTAEDTE` nur im Kommentar,
dass beide Würfel gebaut werden, dass sie **nicht** in `data/gold` landen,
dass die Gegenprobe drinsteht, keine Ausgaben gespeichert sind und die
Abschnitte fortlaufend nummeriert bleiben.

**Zahlen.** 1'074 → **1'082 Tests**.

**Nachlesen.** `notebooks/34_gold_sternschema.ipynb` ·
`tests/test_notebook_sternschema.py` · PR #107

---

## 17.09.2026 · Der Veröffentlichungsstand bekommt eine Release-Kennung (#106)

**Was.** Ein externer Rat hat den Bau aus `ausblick.md` Abschnitt 6 bestätigt
und in zwei Punkten verbessert. Der Abschnitt ist nachgezogen. **Gebaut wird
nichts** — das bleibt LN2, Priorität 8.

**Was der Rat bestätigt hat.** Versionierte Parquet-Dateien plus ein Verweis
auf den freigegebenen Stand, atomar umgelegt; Parquet als Bestand, DuckDB als
bequemes Serving-Paket; und dass der Nutzen erst entsteht, wenn ein Dashboard
danebensteht. Das stand seit dem 15.9. so im Abschnitt, bis hin zum Namen des
Verweises (`AKTUELL.json` gegen `current_release.json`).

**Was übernommen wird.**

1. **Eine Kennung je Release statt je Tabelle.** Der erste Entwurf liess jede
   Tabelle ihre eigene Version tragen. Das ist beweglicher — und genau die
   Beweglichkeit ist die Möglichkeit, aus der ein gemischter Stand entsteht,
   also das Problem, das der Abschnitt löst. Gold wird ohnehin immer als
   Ganzes gebaut.
2. **`analyse.duckdb` gehört ins Release.** Sie entsteht heute in Stufe 7 und
   bleibt lokal; jeder von uns baut seine eigene. Mit Prüfsumme im Release
   wäre sie ein Download und für beide derselbe Stand. Der Bestand bleibt
   Parquet — die DuckDB-Datei hängt an einer Version und an Extensions.

**Was nicht übernommen wird.** Der vorgeschlagene Verzeichnisbaum enthielt
`comparison_day/week/month.parquet` und `quality/partition_quality.parquet`.
Die drei `comparison_*` sind **vorberechnete Aggregate** — der Würfel, den
Notebook 34 gemessen und Abschnitt 5 verworfen hat, diesmal in dreifacher
Ausführung. Konzept 5.2 sagt *„Keine vorberechneten Aggregate"* zu.
`partition_quality` wäre eine zweite Ablage für Zahlen, die in jedem Manifest
unter `checks` stehen. Der Rat kannte unsere fünf Gold-Tabellen nicht; das ist
kein Widerspruch in der Sache, aber ein Grund, einen Verzeichnisbaum nicht
ohne die Tabellen dahinter zu lesen.

**Was ein Release kostet, gemessen.** 14 MB `fact_offense`, 296 KB
`dim_tract`, drei Dimensionen je 12–16 KB, 808 KB Serving — **rund 15 MB**.
Ein Jahr wöchentlicher Releases wären etwa 780 MB. Das Aufheben ist damit kein
Kostenproblem, sondern eine Aufräumregel.

**Keine fünfte Entscheidung für Freitag.** `datenhistorie.md` stellt vier
Fragen, die offen sind und Artan brauchen. Der Veröffentlichungsstand ist
entschieden, nur noch nicht gebaut. Beide Dokumente verweisen jetzt
gegenseitig darauf, dass eine Release-Historie die **veröffentlichten Stände**
festhält und nicht die **Quelländerungen** — sonst landet am Freitag eine
Entscheidung auf dem Tisch, die gar nicht ansteht.

**Zahlen.** 1'071 → **1'074 Tests**. Die drei neuen halten fest, dass die
Lücke noch besteht (`release=` kommt im Storage-Backend nicht vor), dass die
drei Aggregate namentlich abgelehnt bleiben und in Gold nicht auftauchen, und
dass beide Dokumente aufeinander verweisen.

**Nachlesen.** `docs/ausblick.md` 6 · `docs/datenhistorie.md` 8 ·
`tests/test_ausblick.py` · PR #106

---

## 17.09.2026 · Die Beschreibung ist nicht das Delikt (#105)

**Was.** Der schwächste Punkt in `docs/zaehlperspektiven.md` 3 lautete:
*„Gleiche Beschreibung heisst nicht gleiches Delikt. Textvarianten sind
Kandidaten für ein Review, keine Regel zum Zusammenlegen."* Die Überschrift
behauptete das eine, der Satz darunter das Gegenteil, und belegt war keines von
beidem. Nachgemessen ist der Befund viel stärker.

**Chicago: 23,3 % der Zeilen tragen eine mehrdeutige Beschreibung.** 60'478
Stück. Der Grund ist strukturell: Die IUCR-Bezeichnung besteht aus zwei
Hälften, und Silver führt nur die zweite (`description`, nicht `primary_type`).

| in Silver | IUCR | die volle Bezeichnung | NIBRS |
| --- | --- | --- | ---: |
| `SIMPLE` | 0460 | BATTERY · SIMPLE | 13B |
| | 0560 | ASSAULT · SIMPLE | 13C |
| `AGGRAVATED - HANDGUN` | 0261 | CRIMINAL SEXUAL ASSAULT · … | 11A |
| | 041A | BATTERY · … | 13A |

`SIMPLE` allein steht **31'565-mal** und meint einmal Körperverletzung, einmal
Bedrohung. In Detroit sind 54 Beschreibungen betroffen; `ASSAULT AND
BATTERY/SIMPLE ASSAULT` deckt **26 verschiedene NIBRS-Codes** über 16'837
Zeilen ab, weil die MICR-Beschreibung eine Ebene über dem Code steht.

**Die Umkehrung gilt auch:** 34 der 53 Chicagoer und 43 der 50 Detroiter
NIBRS-Codes tragen mehr als eine Beschreibung. Damit ist die ursprüngliche
Aussage über Textvarianten nicht falsch — sie war nur die kleinere Hälfte.

**Die Regel daraus:** nie nach `source_offense_description` gruppieren, immer
nach `nibrs_code` oder `source_offense_code`. Der Text ist zum Lesen da, nicht
zum Zählen.

**Gleich mitkorrigiert: „die 16 Zuordnungen".** Der Abschnitt über den
Crosswalk sprach von 16 Zuordnungen, die wir als `ambiguous` entschieden haben.
Gemessen sind es **20 in den Crosswalks**, von denen **16** Zeilen im Jahrgang
2024 haben (5'140 Zeilen). Vier Entscheidungen sind getroffen, aber nicht
belegt — sie betreffen Codes, die 2024 nicht vorkommen.

**Was geprüft und nicht geändert wurde.** Die übrigen Behauptungen des
Abschnitts halten: Das Publish-Gate prüft tatsächlich nur Abdeckung
(`GATE_MINDESTENS` = inside_city 90 %, exact 85 %; `GATE_HOECHSTENS` =
unmapped 1 %), Silver führt keinen Freigabestatus, und eine Tat ohne Datum
bliebe wirklich schon am Jahresfilter hängen — beide Ingestionen filtern mit
einem Bereichsvergleich auf dem Datumsfeld, den NULL nicht besteht.

**Vier neue Wächter**, alle mit `referenzstand`: die Prozentzahl und die
Zeilenzahl der mehrdeutigen Chicagoer Beschreibungen, der grösste Detroiter
Fall, die Umkehrung je Stadt, und die 20 gegen die 16.

**Zahlen.** 1'067 → **1'071 Tests**.

**Nachlesen.** `docs/zaehlperspektiven.md` · `tests/test_zaehlperspektiven.py`
· PR #105

---

## 17.09.2026 · „31 davon brechen ab" waren 28 (#103)

**Was.** `docs/zaehlperspektiven.md` eröffnete den Abschnitt *Was die Prüfungen
nicht beweisen* mit „42 Kontrollen stehen auf der Strecke, 31 davon brechen
ab". Die 42 und die 31 stimmen — die Behauptung über die 31 nicht.

**Drei der 31 brechen nichts ab.** Das Notebook definiert *hart* als „bricht
ab, nichts wird geschrieben". Danach gemessen:

| | was sie ist | was sie tut |
| --- | --- | --- |
| `GATE_MINDESTENS` | Schwellenwerte | `pruefe_gate` prüft dagegen und bricht ab |
| `ERWARTETE_QUELLEN` | Liste der Bestände | `veraltete_quellen` prüft dagegen |
| `gepinnte_laeufe` | Register des Referenzstands | **schützt** — der Lauf wird beim Aufräumen übergangen |

Sie sind zu Recht als hart geführt: „hart" ist die Einstufung der Sache, nicht
ihrer Wirkung. Falsch war nur, die Einstufung mit dem Abbruch gleichzusetzen.
**28 der 42 Kontrollen brechen tatsächlich ab.**

**Die Ironie gehört zum Befund.** Der Satz stand als erster in einem Abschnitt,
der davor warnt, eine Zahl für einen Beweis zu halten — und war selbst genau
das. Gefragt hat wieder Christian, nicht ein Test.

**Geprüft wurde vorher.** Dass 31 Einträge „hart" tragen, ist beim Schreiben
des Dokuments aus der Landkarte ausgelesen worden; dass jeder davon abbricht,
wurde angenommen. Der Unterschied zwischen *ausgelesen* und *angenommen* ist
der ganze Fehler.

**Damit das nicht wieder passiert.** Vier Wächter in
`tests/test_notebook_kontrollen.py` — sie laufen ohne gebaute Daten auf jedem
Pull Request mit: die drei Zahlen des Dokuments gegen die Landkarte, die drei
Ausnahmen namentlich, und die Gegenprobe, dass die beiden Schwellen wirklich
Konstanten sind und `gepinnte_laeufe` wirklich nicht wirft. Wird eine davon zur
abbrechenden Prüfung, fällt der Test — und die 28 stimmen wieder nicht.

Notebook 35 sagt es jetzt selbst, direkt unter der hart/weich-Tabelle.

**Zahlen.** 1'061 → **1'065 Tests**.

**Nachlesen.** `docs/zaehlperspektiven.md` · `notebooks/35_kontrollen.ipynb` ·
`tests/test_notebook_kontrollen.py` · PR #103

---

## 17.09.2026 · Der Rückgriff auf Bronze war falsch beschrieben (#102)

**Was.** Der letzte Absatz von
[`docs/zaehlperspektiven.md`](../zaehlperspektiven.md) sagte, ein Widerspruch in
den Bronze-Feldern brauche „den Rückgriff auf den Bronze-Lauf, aus dem die
Zeile stammt — das Manifest nennt ihn namentlich". Beides stimmt nicht.

**Was stimmt.** Anklagetext (`charge_description`, `arrest_charge`),
Quellkategorie (`offense_category`, `primary_type`, `fbi_code`) und der
Zeitpunkt der letzten Quelländerung (`updated_on`, `updated_at`) stehen
tatsächlich nicht in Silver. Nur eben gar nicht statt „nicht durchgängig":
Silvers 28 Spalten führen keine davon.

**Was falsch war.** Das Manifest nennt unter `derived_from` **alle** Läufe, aus
denen die Tabelle entstanden ist — drei für Chicago, zwei für Detroit —, nicht
den einen je Zeile. **Silver führt überhaupt keine Zeilen-Herkunft.** Und für
Detroit gibt es den einen Lauf gar nicht: Gemessen stehen **alle 88'685
Detroiter Zeilen in beiden Schnappschüssen**; bei Chicago sind es 42 von
259'272, die in mehr als einem Lauf vorkommen. Wer zurückverfolgen will, sucht
den Schlüssel in den genannten Läufen; die Zeilen-Lineage selbst liegt in den
Bronze-Manifesten.

**Wie es dazu kam.** Der Satz stammt sinngemäss aus Artans README, wo er über
*seine* Prüfskripte gesagt war, und ist beim Übernehmen nicht nachgemessen
worden — im Unterschied zu allen Zahlen desselben Dokuments. Gefragt hat
Christian, nicht ein Test.

**Damit das nicht wieder still altert.** Drei neue Wächter in
`tests/test_zaehlperspektiven.py`: Sie halten die sieben genannten Spaltennamen
gegen das tatsächliche Silver-Schema, prüfen die Zahl der Bronze-Läufe gegen
das Manifest und die 88'685 gegen die Tabelle. Ein Absatz, der Spaltennamen
nennt, veraltet sonst schneller als einer, der Zahlen nennt.

**Zahlen.** 1'058 → **1'061 Tests**.

**Nachlesen.** `docs/zaehlperspektiven.md` · `tests/test_zaehlperspektiven.py`
· PR #102

---

## 17.09.2026 · Vier Prüfungen aus Artans SQL-Sammlung geerntet (#101)

**Was.** Artan hat am Wochenende 37 DuckDB-Abfragen gegen die gebauten
Schichten geschrieben und im Branch `sql_check_scripts` abgelegt — entgegen der
Absprache, dass Silver und Gold bei Christian liegen. Der Branch wird **nicht
gemergt und nicht gelöscht**: Er bleibt als Nachweis stehen. Vier seiner
Prüfungen sind in den Bau übernommen worden, und zwei Abschnitte seines README
als Dokumentation.

**Warum nicht mergen.** Die Abfragen laufen, wenn jemand daran denkt. Eine
Prüfung, die im Bau steht, läuft immer — und bricht ab, statt eine Zeile in
einer Ergebnisdatei zu erzeugen, die niemand liest. Dazu kommt, dass die
Zeilenzahlen im README (259.615 / 88.686) zwei Läufe alt waren und die
mitgelieferte `validation_results.json` einen Zustand festhält, der nicht mehr
gilt; ein Ergebnis mit Verfallsdatum im Repository wäre schlechter als keines.

**Die vier, in `silver_pipeline.build_crime_offense.reconcile`:**

| | was sie prüft | hart? | was sie verhindert |
| --- | --- | --- | --- |
| **S04** | keine Zeile mit `counts_case`, die nicht auch `counts` trägt | hart | die beiden Zählperspektiven liessen sich nicht mehr ineinander überführen |
| **Z05** | jeder UTC-Zeitpunkt ergibt zurückgerechnet dieselbe Ortszeit | hart | eine vertauschte Stadtzeitzone verschöbe jede Stundenverteilung |
| **M03** | jede Zeile trägt den Code, den der Crosswalk **heute** nennt | hart | eine geänderte Mapping-CSV ohne Neubau — Silver driftet von seiner Referenz weg |
| **S03** | Zeilen ohne `event_id`, Leerraum zählt als fehlend | **weich** | nichts — sie macht sichtbar, worauf eine Abfrage von Hand achten muss |

**S03 ist weich, und das ist der lehrreichste Teil der Ernte.** Als harte
Prüfung eingebaut, machte sie sofort einen bestehenden Test rot:
`test_ohne_fallnummer_ist_die_zeile_ihr_eigener_fall`. `event_id` ist die
**Fallnummer der Quelle**, und die darf fehlen; der Bau setzt sie dann auf NULL
und zählt die Zeile über `coalesce(event_id, offense_id)` als ihren eigenen
Fall — sonst fielen alle Zeilen ohne Nummer in einen einzigen Fall zusammen.
Hart eingebaut hätte S03 einen Bestand unbaubar gemacht, den der Entwurf
ausdrücklich vorsieht.

Artans Sorge bleibt trotzdem richtig, sie trifft nur eine andere Stelle: nicht
den Bau, sondern **jede Abfrage von Hand**. `count(DISTINCT event_id)`
überspringt NULL stillschweigend. Die Zahl steht deshalb im Manifest, und der
Hinweis steht in `docs/zaehlperspektiven.md`. Heute ist sie null, weil beide
Quellen durchgehend Fallnummern liefern — dass sie null *ist*, heisst nicht,
dass sie null *sein muss*.

**M03 ist die eigentliche Lücke.** Der Bau wendet den Crosswalk als Join an und
ist im Moment des Baus zwangsläufig konsistent. Die Lücke öffnet sich erst
danach: Wird die CSV geändert und Silver nicht neu gebaut, behauptet die
Tabelle etwas anderes als ihre Referenz. Das Manifest hielt die Prüfsumme der
CSV zwar fest — nur verglich sie niemand mit der Datei auf der Platte.

**Gegengeprüft, nicht angenommen.** Jede der vier ist gegen eine eingebaute
Verletzung gehalten worden: eine Zeile als Fall ohne Tat, eine um eine
Stunde verschobene Ortszeit, ganz Detroit mit Chicagos Zone gerechnet, ein
geänderter `ibr_code`, ein geändertes `match`, eine auf `false` gesetzte
Zuordnung. Alle brechen ab; ohne diese Gegenprobe wäre eine grüne Prüfung nur
eine Vermutung. Genauso geprüft ist, dass S03 **nicht** abbricht, sondern
zählt — und dass Z05 die nicht existente Ortszeit aussen vor lässt, sonst
schlüge sie bei jedem Vorstellen der Uhr an.

**Eine Grenze, die dabei sichtbar wurde.** Beim Zurückstellen der Uhr hat
Detroit schon EST, während Chicago noch CDT hat — für genau eine Stunde im Jahr
fallen beide Zonen zusammen. **30 der 88'685** Detroiter Zeilen liegen darin
und blieben einem vertauschten Zonennamen gegenüber blind. Die übrigen
**88'655** fielen auf. Das steht als Kommentar an der Prüfung, nicht als
Fussnote irgendwo.

**Nicht übernommen: A06.** Sie vergleicht die Zeilenzahl von `fact_offense`
mit der Zahl der `counts`-Zeilen in Silver. Beide Wege messen 344'617 — weil
Gold genau diese Auswahl übernimmt. Eine Prüfung, die zwei Namen für dieselbe
Rechnung gegeneinanderhält, kann nicht scheitern.

**Was als Dokumentation geblieben ist.**
[`docs/zaehlperspektiven.md`](../zaehlperspektiven.md) — die vier Arten zu zählen,
was sich aus ihnen nicht addieren lässt, und was die 42 Kontrollen **nicht**
beweisen. Die Gliederung ist Artans; alle Zahlen sind am Referenzstand neu
gemessen, weil die seinen veraltet waren. Zwei Befunde daraus sind neu:
**5,2 %** der Detroiter Vorfälle enthalten Delikte aus mehr als einer
NIBRS-Familie — wer Vorfälle je Familie zählt und addiert, liegt **4'474**
(5,6 %) zu hoch. Und die letzte Woche des Jahrgangs hat zwei Tage: 1'647 Taten
gegen 6'694 in einer vollen Woche.

**Die Landkarte in Notebook 35** führt jetzt **42 Kontrollen** statt 41,
31 hart statt 30: `gegen_crosswalk` ist als eigener Ort im Code dazugekommen.
Der Wächter über die Liste hat dabei einen ersten Versuch abgelehnt, der
`reconcile` zweimal aufführte — einmal hart, einmal weich. Ein Ort im Code,
ein Eintrag; die weiche Zählung steht im Manifest, nicht in der Landkarte.

**Zahlen.** 1'035 → **1'058 Tests** (zehn Gegenproben zu den neuen Prüfungen,
elf Wächter über das neue Dokument). `silver/crime_offense` bleibt bei 347'957
Zeilen — die Prüfungen zählen alle null, sie sollen es bleiben.

**Nachlesen.** `src/crime/silver_pipeline/build_crime_offense.py` ·
`docs/zaehlperspektiven.md` · `tests/test_zaehlperspektiven.py` · PR #101

---

## 16.09.2026 · Was beim Aufräumen verlorenginge (#100)

**Was.** [`docs/datenhistorie.md`](datenhistorie.md) misst, was die Quellen
zwischen zwei Läufen tatsächlich verändern, und schlägt vor, wie sich das
behalten lässt, ohne die Läufe aufzuheben. Entscheidungsvorlage für den 18.9.

**Warum.** Für die Auswertung zählt der aktuelle Stand. Die Bewegung der
Quellen ist aber selbst ein Gegenstand — *was ändert sich, wie oft, welcher
Art, und was verschwindet.* Heute steckt diese Information implizit in den
Bronze-Läufen; sobald `aufraeumen` einen löscht, ist sie weg.

**Die Messung.** Detroit hat zwei vollständige Schnappschüsse desselben
Bestands, 21 Stunden auseinander:

| | Zeilen |
| --- | ---: |
| in beiden | 88'685 |
| neu, verschwunden | 0, 0 |
| **echte Inhaltsänderung** | **102** |
| nur `updated_at` bewegt | 147 |

Darunter **14 geänderte Deliktcodes**, und die haben ein Muster: durchweg vom
spezifischen zum allgemeinen Code, `3072 → 3002`, `4801 → 4800`, `1178 → 1108`
und so fort. `3072` trägt allein 1'403 zählende Taten, alle als `ambiguous`
markiert — eine Umcodierung dort verschiebt die Vergleichszahl.

**Die Falle, ohne die der Vorschlag nicht trüge.** Ein naiver Vergleich meldet
**88'677** geänderte Zeilen statt 102, Faktor 870. Zwei Quellen erzeugen das
Rauschen: `ESRI_OID` ändert sich bei praktisch jeder Zeile und ist eine
ArcGIS-Zeilennummer ohne Aussage; und 150 der 160 Beschreibungsänderungen sind
reine Leerzeichen, weil die Quelle auf feste Breite auffüllt. Echt sind zehn,
darunter `BURGLARY - FORCED ENTRY` → `DAMAGE TO PROPERTY`.

**Der Vorschlag.** Nicht die Läufe aufheben, sondern den Unterschied
herausziehen, bevor sie gelöscht werden dürfen. 31,9 MB lagern, um 102 Zeilen
zu bewahren, ist das falsche Verhältnis. Eine append-only Silver-Tabelle mit
einer Zeile je geändertem Feld, dazu eine neue Vorbedingung in `aufraeumen`.

**Vier Entscheidungen stehen offen**, jede mit Empfehlung und Folge: welche
Felder als Änderung zählen, ob Löschungen erkennbar sein sollen, wie oft
geladen wird, und ob die Tabelle vor oder nach der Harmonisierung liegt.

**Wächter.** Neun Tests gegen die gepinnten Läufe. Einer fand beim ersten Lauf
einen Fehler im Dokument: Ich hatte eine Gold-Zahl genannt und Silver
darübergeschrieben, 1'403 zählende Taten gegen 1'443 Anklagen. Genau die
Granularität, die man an dieser Stelle verwechselt.

**Zahlen.** 1'026 → **1'035 Tests**.

---

## 16.09.2026 · Der Einstieg von Notebook 36 sagte noch das Alte (#99)

**Was.** Ein Absatz. `notebooks/36_hypothesen.ipynb` fasste im Einstieg
zusammen, eine Hypothese sei *„in einem Teil nicht erfüllt"*. Seit #98 ist H3
eingelöst, und der Abschnitt zu H3 sagt das auch — nur die Zusammenfassung
ganz oben nicht.

**Warum das mehr ist als ein Tippfehler.** Der Einstieg ist die Stelle, die
jemand liest, der nicht das ganze Notebook durchgeht. Hätte er sie
übernommen, stünde in der Präsentation ein Befund, den es nicht mehr gibt.

**Was jetzt dort steht.** Alle sechs halten. Zwei tragen eine Einschränkung,
die im Konzept nachgezogen gehört: H1 ist für die drei Referenzquellen anders
zu formulieren, und H6 beruft sich auf einen Referenzrechner, den niemand
festgelegt hat. Dazu die Geschichte von H3 als das, was sie ist — eine
Hypothese, die beim ersten Lauf nicht hielt und noch am selben Tag eingelöst
wurde.

**Zahlen.** Unverändert 1'026 Tests.

---

## 16.09.2026 · H3 eingelöst: die zwei Stunden im Jahr (#98)

**Was.** `silver/crime_offense` führt `local_time_ambiguous` und
`local_time_nonexistent`, `reconcile` zählt beide je Stadt ins Manifest, und
`local_time_ambiguous` geht bis `gold/fact_offense` mit. Silver-Vertrag 1 → 2,
Gold-Vertrag 3 → 4.

**Warum.** H3 verlangt, dass *„nicht existente oder mehrdeutige lokale
Quellzeiten ausdrücklich als Sonderfälle ausgewiesen"* werden. Die Messung in
`notebooks/36_hypothesen.ipynb` hatte gezeigt, dass die Unabhängigkeit von der
Rechnerzeitzone hält, die Ausweisung aber fehlt: **48 Chicagoer Zeilen** liegen
in der Stunde, die es am 3. November zweimal gab, und nichts machte sie
sichtbar.

**Wie erkannt wird.** Ohne jedes Wissen über Wechseldaten, allein aus der
Zeitzonendatenbank:

* *Nicht existent:* Hin und zurück gerechnet kommt eine **andere** Ortszeit
  heraus. Die Uhr wurde vorgestellt, die genannte Zeit gab es nie.
* *Mehrdeutig:* Eine Stunde vor **oder** nach dem gewählten Zeitpunkt führt auf
  **dieselbe** Ortszeit. Die Uhr wurde zurückgestellt, es gab sie zweimal.

Beide Prädikate sind gegen sieben Zeitpunkte geprüft, davon vier Randfälle
einschliesslich der Minuten knapp davor und danach.

**Warum Detroit beide Spalten trägt, obwohl sie dort immer falsch sind.** Die
Quelle liefert Millisekunden seit Epoch, also einen **Zeitpunkt**; daraus
entsteht immer eine eindeutige Ortszeit. Mehrdeutig wird es erst, wenn eine
Quelle Wanduhrzeit **ohne Zone** liefert, und das tut nur Chicago. Die Spalte
steht trotzdem in beiden Städten, damit die Tabelle eine Granularität hat und
nicht zwei.

**Warum es bis Gold mitgeht.** Weil `hour_of_day` dort gerechnet wird. Eine
Stundenverteilung zählt die 48 Zeilen in einen der beiden Töpfe; ohne die
Spalte wäre nicht zu sehen, welche das sind. Dieselbe Überlegung wie bei den
Spurenmengen am Vortag.

**Was dabei sonst noch stimmte.** Der Modul-Docstring behauptete, `reconcile`
zähle diese Fälle. Das tat er nicht. Jetzt tut er es, und ein Test hält
Docstring und Code aneinander.

**Wächter.** Drei neue Tests, dazu ein angepasster. Der wichtigste prüft beide
Prädikate gegen sieben Zeitpunkte; zwei weitere halten fest, dass die Spalten
in der Endauswahl stehen und dass `reconcile` sie zählt. Zwei davon fallen
gegen den Stand von gestern.

**Zahlen.** 1'023 → **1'026 Tests**. Silver-Vertrag 1 → 2, Gold 3 → 4.
Zeilenzahlen und Raten ändern sich nicht.

---

## 16.09.2026 · Die Hypothesen H1 bis H6, nachgewiesen (#97)

**Was.** [`notebooks/36_hypothesen.ipynb`](../../notebooks/36_hypothesen.ipynb)
misst die sechs Hypothesen aus Kapitel 3 der Konzeptfassung und weist je
Hypothese aus, ob sie hält. Kapitel 4 verlangt drei getrennte Evidenzarten und,
wo gemessen wird, drei Wiederholungen mit Median und Spannweite. Genau so ist
es gemacht.

| | Hypothese | Ergebnis |
| --- | --- | --- |
| H1 | gelieferte IDs == Erwartungsmenge | hält, wörtlich für Chicago und Detroit |
| H2 | Wiederholung erzeugt denselben Inhalt | hält, drei Neubauten, sechs Tabellen |
| H3 | Tageszuordnung zeitzonenunabhängig, Sonderfälle ausgewiesen | **hält zur Hälfte** |
| H4 | Codes zeigen mehr Mehrdeutigkeit als Namen | hält deutlich, 71 % der Zeilen |
| H5 | fixierter Eingabestand, gleiches Ergebnis | hält für den gepinnten Stand |
| H6 | Aufbau unter zehn Minuten | hält, Median 2,3 s |

**Der Befund, für den sich das Notebook gelohnt hat.** H3 verlangt, dass
*„nicht existente oder mehrdeutige lokale Quellzeiten ausdrücklich als
Sonderfälle ausgewiesen"* werden. Die Unabhängigkeit von der Rechnerzeitzone
hält über vier Zonen von Kiritimati bis Anchorage. Die Ausweisung fehlt:
**48 Chicagoer Zeilen** liegen in der doppelten Stunde am 3. November, und
weder eine Spalte noch das Manifest noch eine Warnung nennt sie.

**Und ein Docstring, der etwas Falsches behauptete.**
`silver_pipeline.build_crime_offense` sagte, `reconcile` zähle die Fälle in
der nicht existenten Stunde. Das tut er nicht — `checks` enthält keinen
solchen Zähler. Der Satz ist korrigiert und benennt die Lücke jetzt offen; ein
Test hält fest, dass er nicht zurückkommt, solange es den Zähler nicht gibt.

**Was H4 so deutlich macht.** Chicago liefert zu jeder Zeile den Code `iucr`
**und** die Kategorie `primary_type`. Damit lässt sich direkt zählen, was eine
Zuordnung nach Namen verlöre: 19 von 31 Bezeichnungen decken mehr als einen
NIBRS-Code ab, `THEFT` allein sieben. **185'004 von 259'272 Zeilen**, also
71,4 Prozent, liegen unter einer solchen Bezeichnung.

**Drei Formulierungen, die nachgezogen gehören.** H1 braucht einen Zusatz für
Quellen ohne Identifikatormenge — TIGER, ACS und NOAA belegen Vollständigkeit
anders. H3 muss entweder eingelöst oder auf den haltenden Teil zugespitzt
werden. Und H6 beruft sich auf einen *„vereinbarten Referenzrechner"*, den
weder Konzept noch Absprache festlegen.

**Wächter.** Acht Tests. Alle sechs Hypothesen müssen als Abschnitt vorkommen,
jede ein Ergebnis nennen, in der Bilanz stehen und wörtlich zitiert sein; das
Notebook misst dreimal mit Median und Spannweite und sagt, was es nicht zeigt.

**Zahlen.** 1'015 → **1'023 Tests**. Vierzehn Notebooks, acht davon im
Datenlauf.

---

## 15.09.2026 · Ein Messwert 0 ist nicht trocken (#96)

**Was.** `gold/dim_city_day` führt jetzt `precipitation_trace` und
`snowfall_trace` mit. Die Vertragsversion von Gold steigt auf **3**.

**Warum.** NOAA kennt das Messflag `T`: gefallen, aber unter der Auflösung des
Geräts. Der Messwert ist dann `0`, und das heisst etwas anderes als *trocken*.
Silver hält den Unterschied seit jeher; Gold liess beide Spalten fallen.

Gemessen war das keine Feinheit:

| | Tage mit 0 mm Niederschlag | davon Spurentage |
| --- | ---: | ---: |
| Chicago | 241 | 45 |
| Detroit | 240 | 68 |
| **zusammen** | **481** | **113** |

Fast ein Viertel der scheinbar trockenen Tage war nicht trocken, und der
Tabelle war es nicht anzusehen. Beim Schnee sind es weitere 55 Tage.

**Woher der Befund kommt.** Aus Artans Konzeptentwurf für Leistungsnachweis 1,
Abschnitt 9.3: *„Spurenmengen von Niederschlag und Schnee müssen in Gold
erhalten bleiben. Ein Messwert 0 mit Trace-Flag bedeutet nicht dasselbe wie
sicher trocken."* Der Satz stand als Anforderung da und war nicht umgesetzt.

**Was der Feldkatalog dazu lernt.** Die beiden Beschreibungen wandern von
`JE_TABELLE` nach `GEMEINSAM` in `tools/build_feldkatalog.py` — die Spalten
bedeuten in Silver und Gold dasselbe, und zwei Einträge wären zwei Stellen, an
denen dieselbe Erklärung veralten kann.

**Wächter.** Zwei Tests. Der erste baut einen Tag mit 0 mm und Spurenflag und
einen ohne und verlangt, dass sie unterscheidbar bleiben; der zweite hält die
Vertragsversion. Beide fallen gegen den Stand von gestern.

**Zahlen.** 1'013 → **1'015 Tests**. Gold-Vertrag 2 → **3**.

---

## 15.09.2026 · Die Kontrollen an einem Ort, vorgeführt (#95)

**Was.** [`notebooks/35_kontrollen.ipynb`](../../notebooks/35_kontrollen.ipynb)
zeigt alle **41 Kontrollen** der Strecke in der Reihenfolge, in der sie
greifen — von der Ingestion bis Gold, dazu Ablage, Serving und
Orchestrierung. Jede wird **zweimal** vorgeführt: einmal mit Daten, die sie
durchlässt, und einmal mit Daten, die sie fangen soll.

**Warum.** Die Kontrollen liegen dort, wo sie wirken, und das ist richtig so.
Nur muss man dafür zehn Pakete durchsehen, um die Frage zu beantworten, die
in einem Kolloquium zuerst kommt: *Was prüft ihr eigentlich?*

**Die zweite Vorführung ist die wichtigere.** Eine Kontrolle, von der man nur
gesehen hat, dass sie schweigt, hat man nicht gesehen. Deshalb fällt im
Notebook der Vollständigkeitsnachweis über eine verlorene Seite, das
Publish-Gate über eine verdeckte Stadt, `reconcile` über einen doppelten
Deliktschlüssel und `verify` über eine Datei, die keine Parquet-Datei ist.

**Ein Fall reist durch.** `JH100028`, der erste Mordfall des Jahrgangs mit
seinen zwei Opferzeilen, geht am Schluss durch alle Schichten, und daneben
steht, welche Kontrolle ihn angesehen hat und was sie gesagt hat.

**Die Unterscheidung, die das Notebook trägt.** *Hart* bricht ab, *weich*
markiert und zählt. Hart ist richtig, wo etwas **still** schieflaufen kann;
weich, wo etwas **unvollständig** ist. Eine harte Kontrolle auf fehlende
Koordinaten hiesse, dass Chicagos Jahrgang gar nicht entsteht — 1'748 Delikte
tragen keine. Die weiche macht die Lücke abfragbar statt unsichtbar.

| Schicht | hart | weich |
| --- | ---: | ---: |
| Ingestion | 9 | 6 |
| Ablage | 5 | 1 |
| Silver | 6 | 1 |
| Gold | 4 | 1 |
| Serving | 2 | 1 |
| Orchestrierung | 4 | 1 |
| **gesamt** | **30** | **11** |

Zwei Beobachtungen aus dieser Verteilung stehen im Notebook: Die Ingestion
trägt die meisten harten Kontrollen, weil nur dort noch etwas über die
**Quelle** zu sagen ist. Und genau **eine** Kontrolle verhindert eine
Veröffentlichung, nämlich das Publish-Gate; alle anderen brechen ab, bevor
etwas entsteht.

**Es läuft überall.** Das Notebook erzeugt seine Beispiele selbst und braucht
kein gebautes `data/`. Es läuft ab sofort im wöchentlichen Datenlauf mit,
damit eine Vorführung, die nicht mehr funktioniert, auffällt.

**Wächter.** Sieben Tests. Der wichtigste hält jeden in der Landkarte
genannten Namen gegen den Code — beim Schreiben stand dort
`detroit_arcgis.get_object_ids`, und das ist eine Methode von `ArcGISClient`.
Das Notebook hat es beim ersten Lauf selbst gemeldet; der Test wiederholt die
Prüfung auf jedem Pull Request, damit es nicht erst eine Woche später
auffällt.

**Zahlen.** 1'006 → **1'013 Tests**. Dreizehn Notebooks, sieben davon im
Datenlauf.

---

## 15.09.2026 · Zwei Optionen, die nirgends ankamen (#94)

**Was.** Die beiden letzten Befunde der externen Prüfung, beide klein und
beide mit derselben Form: Etwas ist ausdrücklich angeboten und wirkt nicht.

**1 · `--data-root` erreichte die Stufen nicht.** Der Gesamtlauf wertete die
Option aus und benutzte sie für Inventar und Protokoll — die dreizehn
Unterprozesse bekamen sie nie. Wer den Lauf auf ein anderes Verzeichnis
richtete, baute im Standardordner und protokollierte anderswo. Die abgefangenen
Befehlszeilen zeigten es: keine einzige trug die Option.

Jetzt trägt sie jede, und zwar **immer** — auch ohne `--data-root` steht der
aufgelöste Pfad in der Befehlszeile. Das beseitigt eine zweite Fehlerquelle:
Vater und Kind lesen dieselbe Umgebung, aber nicht mehr notwendigerweise
gleich.

**Ein Modul kannte die Option gar nicht.** `detroit_pipeline.extract_detroit`
nahm `--output-dir` und `--raw-dir` einzeln. Es hat jetzt dieselbe Option wie
die übrigen elf, und ein Test hält fest, dass jedes Stufenmodul sie kennt —
sie weiterzureichen hilft nur, wenn sie drüben ankommt.

**2 · Eigene Tabellen in der Serving-Datenbank gingen beim Neubau verloren.**
Konzept 5.2 lädt ausdrücklich dazu ein: *„wer ein Zwischenergebnis behalten
will, legt daneben `CREATE TABLE meins AS SELECT …` an"*, und die
Hinweistabelle der Datenbank sagt dasselbe. Nur entstand beim Bau eine **neue
Datei**, die die bisherige ersetzte. Die eigene Tabelle war weg, ohne Meldung.

Sie werden jetzt übernommen. Alles, was dieses Modul anlegt, sind Sichten —
was also als Tabelle dasteht, hat jemand selbst angelegt. Trägt eine davon den
Namen einer Sicht, gewinnt die Sicht und die Tabelle wird mit Meldung
übergangen: Sonst verdeckte ein eingefrorenes Zwischenergebnis stillschweigend
die Daten, über die es gerechnet wurde.

**Wächter.** Vier Tests, alle vier fallen gegen den Stand von gestern: jede
Stufe bekommt die Wurzel, jedes Stufenmodul kennt die Option, eine eigene
Tabelle überlebt den Neubau, und sie verdeckt dabei keine Sicht.

**Zahlen.** 1'001 → **1'006 Tests**.

---

## 15.09.2026 · Kontrollen, die vor der Veröffentlichung greifen (#93)

**Was.** Drei Befunde derselben externen Prüfung, alle an Kontrollen, die
Probleme zwar erkannten, ihre Veröffentlichung aber nicht verhinderten.

**1 · Das Publish-Gate rechnete über beide Städte gemittelt.** Ein Mittel
verdeckt. Vorgerechnet: 750 Chicagoer Zeilen zu 100 % exakt und 250 Detroiter
zu 70 % ergeben 92,5 % gemeinsam — bestanden, bei einer Schwelle von 85 %.
Detroits Crosswalk hätte zu einem Drittel brechen können, ohne dass etwas rot
wird. Chicago ist dreimal so gross wie Detroit; der Gesamtanteil trägt deshalb
Chicagos Zahl.

Das Gate prüft jetzt den Gesamtanteil **und jede Stadt für sich**, mit
denselben Schwellen: Wer den Vergleich zweier Städte baut, muss ihn für beide
tragen können. Die Zahlen je Stadt stehen im Nachweis, damit nachlesbar ist,
worauf entschieden wurde. Der echte Stand trägt es bequem — Chicago 95,61 %,
Detroit 95,14 % exakt.

**2 · Eine fehlende Quelle galt als frisch.** Geprüft wurde nur, was
`aktualitaet` gefunden hatte, und das sind genau die *vorhandenen* Quellen.
Bei vier fehlenden von fünf kam `{}` heraus, also „alles in Ordnung" — obwohl
der Docstring seit jeher sagte, eine Quelle ohne fertigen Lauf zähle als
unendlich alt. Jetzt tut der Code das auch.

Die Liste der erwarteten Bestände ist **abgeleitet, nicht gepflegt**: Jede
Ingestion-Stufe nennt in `STUFEN`, welchen Bronze-Bestand sie füllt. Eine
sechste Quelle taucht in der Prüfung auf, sobald sie eine Stufe hat.

**3 · Die Frische wurde nach allen dreizehn Stufen geprüft.** Der Lauf endete
zwar mit `failed`, aber Gold und Serving waren gebaut — aus Daten, die er
selbst als zu alt erkannt hatte. Eine Kontrolle, die erst nach der
Veröffentlichung greift, ist ein Protokoll, keine Kontrolle. Der Lauf ist
jetzt zweigeteilt: laden, prüfen, ableiten.

**Was offen bleibt.** Geprüft wird das Ladedatum, nicht der Inhalt. Ein frisch
geladener, inhaltlich alter Bestand fällt damit nicht auf. Und die
Census-Vintage ist bewusst eingefroren; für sie wäre eine eigene Regel
richtig, statt sie an derselben Achttagesschwelle zu messen. Beides steht im
Ausblick.

**Wächter.** Sieben Tests. Vier fallen gegen den Stand von gestern: die
verdeckte Stadt, die fehlende Quelle, die Reihenfolge, die abgeleitete
Quellenliste. Drei sind Gegenproben — der Gesamtanteil allein lässt den Fall
weiterhin durch (die Korrektur hängt also an den Städtezahlen, nicht an einer
nebenbei verschärften Schwelle), zwei gute Städte gehen durch, und die
Städtezahlen stehen im Nachweis.

**Zahlen.** 995 → **1'001 Tests**.

---

## 15.09.2026 · Gleiche Grösse ist kein gleicher Inhalt (#92)

**Was.** Drei Befunde einer externen Prüfung an der Ablage, alle nachgestellt
und behoben.

**1 · Die Integritätsprüfung nahm Byteanzahl für Inhalt.** Liess sich das ETag
eines S3-Objekts nicht als MD5 lesen, genügte die gleiche Grösse für
„identisch" — der Upload unterblieb. In der Gegenprobe galten drei Bytes `NEU`
als identisch mit drei Bytes `ALT`, und oben blieb der alte Inhalt stehen. Ein
ETag ist nicht immer eine Prüfsumme: Bei mehrteiligen Uploads setzt S3 einen
Hash über die Teil-Hashes mit angehängtem `-N`. Ist es unbrauchbar, wird der
Inhalt jetzt geholt und verglichen — und das kostet nur dann einen Download,
wenn die Grössen ohnehin gleich sind. **Unbekannte Prüfsumme gilt nicht als
Gleichheit.**

**2 · „Manifest zuletzt" schützt keine bestehende Tabelle.** Es schützt einen
*neuen* Lauf: ohne Manifest gilt er nicht. Wird dagegen eine vorhandene
Tabelle aktualisiert, fällt zuerst die Parquet-Datei. Bricht danach der
Manifest-Upload ab, liegt oben der neue Inhalt unter dem alten Manifest — mit
Bauzeitpunkt vom 1. August und Status `complete`. Genau so war es in der
Gegenprobe zu sehen.

Seither fällt **zuerst der Status**: Das entfernte Manifest wird auf
`publishing` gesetzt, bevor eine Datei fällt. Scheitert schon das, ist nichts
angefasst. Ein Leser sieht danach der Reihe nach den vollständigen alten
Stand, dann *keinen*, dann den vollständigen neuen.

**Damit das wirkt, musste `tabellen()` den Status lesen.** Er wurde bisher
geschrieben und nie gelesen — jede Tabelle mit Manifest galt als gebaut, auch
eine mitten im Publizieren. Jetzt gilt derselbe Massstab wie bei `laeufe()`.

**3 · Die Arbeitsverzeichnisse hiessen für alle gleich.** `.<name>.part` und
`.<name>.superseded`, und jeder Lauf räumte sie zu Beginn weg — auch die eines
anderen, der gerade schrieb. Sie tragen jetzt die Prozessnummer.

**Was offen bleibt, und warum.** Die fünf Gold-Tabellen werden weiterhin
nacheinander veröffentlicht; zwischen `fact_offense` und `dim_city_day` liegt
ein Fenster mit gemischtem Stand. Ein gemeinsamer Stand braucht Versionspfade
und einen Verweis, der umgelegt wird — ein kleiner, aber breiter Eingriff, weil
jeder Leser die Tabelle dann über den Verweis auflöst. Der Nutzen entsteht,
sobald ein Dashboard danebensteht, also für LN2. `ausblick.md` Abschnitt 6
beschreibt den Bau, `ausblick.md` Abschnitt 7 ordnet ihn ein.

**Wächter.** Neun Tests. Sechs davon fallen gegen den Stand von gestern:
gleiche Grösse ohne Prüfsumme, der abgebrochene Manifest-Upload, die
gescheiterte Entwertung, die unfertige Tabelle, das fremde
Arbeitsverzeichnis. Drei sind Gegenproben, damit die Korrektur nicht zu viel
tut: identischer Inhalt wird nicht erneut geladen, eine **neue** Tabelle wird
nicht entwertet, ein gescheiterter Lauf lässt den alten Stand stehen.

**Zahlen.** 986 → **995 Tests**.

---

## 15.09.2026 · Das dritte Abgabedokument bekommt seinen Wächter (#91)

**Was.** `leistungsnachweise.md` führte acht überholte Aussagen. Sie sind
korrigiert, und `tests/test_unterstroemungen.py` prüft jetzt **beide**
Unterströmungs-Tabellen statt nur einer, dazu die Lebenszyklus-Tabelle und
zwei Sätze im Fliesstext.

**Warum.** Dieselbe Tabelle gibt es zweimal, in `ln1_konzept.md` und in
`leistungsnachweise.md`. Der Wächter deckte nur die erste ab. Die zweite ist
genau so veraltet, wie die erste es dreimal war — nur unbemerkt, weil sie
niemand prüfte:

| Was dort stand | Was gilt |
| --- | --- |
| „keine CI, keine Alarmierung" | fünf Jobs auf jedem Pull Request seit dem 12.9. |
| Lücke „Architekturdiagramm" | zwei Bilder, aus dem Code erzeugt |
| Lücke „Katalog/Glossar der Felder" | `feldkatalog.md`, aus den Manifesten erzeugt |
| Orchestration: „grösste Lücke, heute manuelle Aufrufe" | `run_all`, dreizehn Stufen |
| „Evaluation schriftlich, Silver/Gold leer" | beides gebaut, Evaluation in Kapitel 7 |
| Lücke „Qualitätsanalyse Detroit" | Notebook 13 |
| Lücke „Detroit-Quellnotebook" | Notebook 11 |
| „233 Tests" und an anderer Stelle „633 Tests" | 986 |

**Das Dokument widersprach sich dabei selbst.** Abschnitt 1 schrieb „Silver ist
leer"; zwei Zeilen darüber stand in derselben Tabelle „vier Silver-Tabellen,
`crime_offense` mit 347'957 Zeilen".

**Zwei weitere Funde nebenbei.** `ln1_konzept.md` führte unter Orchestration
„keine Zeitplanung" — den wöchentlichen Datenlauf gibt es seit dem 13.9.
Und `projektabsprache.md` führte „Weiterhin offen: keine CI. Niemand führt
diese Tests bei einem Push aus", drei Tage nachdem die CI stand und während
sie genau diesen Satz prüfte. Beides korrigiert.

**Wächter.** Die drei bestehenden Prüfungen laufen jetzt über beide Tabellen,
dazu zwei neue: die vierspaltige Lebenszyklus-Tabelle, und ein Test gegen
Sätze im Fliesstext, der etwas als offen führt, das es gibt. Letzterer
vergleicht **exakte Formulierungen**, keine Suchmuster: Dieselben Dokumente
erwähnen vergangene Lücken absichtlich („das stand als Lücke in Tabelle 5.3"),
und ein unscharfer Treffer darauf wäre ein falscher Alarm.

Alle acht Altlasten wurden einzeln wieder eingesetzt; jede fällt durch.

**Zahlen.** 980 → **986 Tests**.

---

## 14.09.2026 · Die Referenz gehoert ins Repository (#90)

**Was.** `docs/referenz/` ist jetzt versioniert. Dazu drei Aenderungen, ohne
die das nicht geht: Der Bau setzt `PYTHONHASHSEED` und startet sich einmal
selbst neu, eine Marke `erzeugt-mit.json` haelt fest, womit die abgelegten
Seiten geschrieben wurden, und `.gitattributes` legt sie ueberall mit LF ab.

**Warum.** In diesem Projekt liegen erzeugte Artefakte im Repository — die
Crosswalks, der Feldkatalog, die beiden Architekturbilder. Die Regel dahinter
ist nicht die Groesse, sondern die Reproduzierbarkeit: Was ein zweiter Lauf
byteweise wiederholt, gehoert hinein, weil es dann pruefbar ist. #89 hatte die
Referenz wegen ihrer 7 MB davon ausgenommen und damit die Regel gegen ihr
eigenes Kriterium eingetauscht.

**Der Fehler, den das aufgedeckt hat.** Der Waechter aus #89 behauptete
*„ein zweiter Lauf liefert dieselben Dateien"* und war gruen. Er war es aus
dem falschen Grund: Er baute **zweimal im selben Prozess**. Manche
Vorgabewerte im Code sind Mengen, pdoc druckt sie mit `repr`, und die
Reihenfolge einer Menge von Zeichenketten haengt an deren Hashwerten — die
sind je Prozess zufaellig, innerhalb eines Prozesses aber fest. Zwei Baeufe im
selben Prozess konnten also gar nicht abweichen.

Fuenf Laeufe in fuenf Prozessen zeigten dann bis zu **vier verschiedene
Dateien**, ohne dass sich eine Zeile Code geaendert haette:
`frozenset({'complete', 'success'})` im einen Lauf, `frozenset({'success',
'complete'})` im naechsten. Mit festem Hash-Seed sind sechs Laeufe identisch.
Der Test ruft das Werkzeug jetzt als eigenen Prozess auf — so, wie ein Mensch
es aufruft.

**Warum eine Marke noetig ist.** pdocs Ausgabe ist nur *innerhalb* einer
Python-Version gleich. 3.13 schreibt `pathlib._local.Path`, wo 3.12 noch
`pathlib.Path` schreibt, und zeigt fuer `__init__` einen Quelltext, den 3.12
nicht hat: **19 von 25 Dateien** unterscheiden sich zwischen den beiden.
Dasselbe gilt fuer die Plattform, aus einem Grund, der sich nicht
wegkonfigurieren laesst: Ein `Path`-Vorgabewert in einer Signatur ist unter
Windows eine `WindowsPath` und sonst eine `PosixPath`, und pdoc druckt den
Klassennamen mit. `os.name` steht deshalb ebenfalls in der Marke.

Der Vergleich laeuft damit auf Linux und macOS mit der Python-Version aus der
Marke — in CI also im 3.13-Job unter Ubuntu, auf jedem Push. Dieselbe
Ueberlegung wie bei den drei PDF-Reproduktionen, die nur unter Linux laufen:
Ein Waechter, der auf der halben Testmatrix rot ist, ohne dass etwas kaputt
waere, ist keiner.

**Was `.gitattributes` klarstellt.** `docs/referenz/**` wird mit LF abgelegt,
sonst waere ein Windows-Bau auf Linux erwartbar verschieden. Die Regel gilt
**nur dort**: Die Crosswalks unter `config/` liegen mit CRLF im Repository, so
wie die Werkzeuge sie aus den amtlichen PDFs schreiben, und drei Tests
vergleichen genau diese Bytes. Eine eol-Regel darueber haette sie beim
naechsten Checkout umgeschrieben und die Reproduktion gebrochen.

**Der zweite Fehler, den erst CI zeigte.** Der Byte-Vergleich war lokal
gruen und auf beiden 3.13-Runnern rot — eine einzige Datei, `storage.html`,
und keine Ahnung woran. Die Ursache stand in einer von 12'000 Zeilen:
`S3Client` ist ein `typing.Protocol`, und Python haengt solchen Klassen ein
`__init__` aus `typing.py` an. pdoc zeigt jedes `__init__` mit Parametern —
also standen **neun Zeilen CPython** in der Seite, samt ihrer Zeilennummern.
Die verschieben sich zwischen Patchversionen; auf 3.13.0 lag die Funktion bei
Zeile 1940, auf dem Runner anderswo.

Gefiltert wird das ueber pdocs eigenen Ausstieg: `tools/pdoc_vorlage/`
ueberschreibt das Makro `is_public` und laesst Mitglieder weg, deren
Quelldatei ausserhalb von `src/crime` liegt. Ein erster Entwurf nahm zu viel
weg — `<string>` als Quelldatei heisst *erzeugt*, nicht *fremd*, und damit
verschwanden auch alle `NamedTuple`-Konstruktoren. Beide Faelle stehen jetzt
als Test.

Nebenbei: Dass der Waechter nur *„storage.html weicht ab"* sagte, war selbst
ein Mangel. Er nennt jetzt die erste abweichende Zeile.

**Zahlen.** 976 → **980 Tests**. Das Repository waechst von 9,0 auf 9,6 MB
(gemessen an zwei gepackten Klonen). Die 7,2 MB HTML kosten also rund 0,6 MB,
weil fuenfundzwanzig Seiten dasselbe CSS tragen und sich entsprechend gut
packen lassen.

---

## 14.09.2026 · Die Docstrings werden blaetterbar (#89)

**Was.** `python tools/build_referenz.py` erzeugt `docs/referenz/` — eine Seite
je Modul, mit Suche und Quelltext daneben, aus den Docstrings. Das Verzeichnis
ist nicht versioniert; es entsteht in gut einer Sekunde neu. Auf `main` baut
es ein CI-Job und haengt es als Artefakt an den Lauf, damit es auch ohne
Python zu oeffnen ist.

**Warum.** Der vorige Eintrag hielt fest, dass dieses Projekt **mehr Erklaerung
als Code** hat. Der groesste Teil davon steht in Docstrings — an der einzigen
Stelle also, an der man ihn nur findet, wenn man schon weiss, wo man suchen
muss. `architektur.md` zeigt seither den Aufbau, `eine-zahl.md` den Weg einer
Zahl. Was fehlte, war das Nachschlagewerk dazwischen.

**Die Luecke, die dabei auffiel.** `chicago_pipeline` hatte eine
**vollstaendig leere `__init__.py`** — das Paket der wichtigsten Quelle des
Projekts, ohne eine Zeile Erklaerung. Im Quelltext faellt das niemandem auf,
weil man ohnehin gleich ins Modul springt. In einer Referenz ist es eine leere
Seite. Der Docstring steht jetzt da, und ein Test haelt fest, dass jedes Paket
und jedes Modul einen hat.

**Die Startseite ist abgeleitet, nicht gepflegt.** pdoc erzeugt als Startseite
eine nackte Modulliste mit Fremdlogo. Stattdessen stehen die zehn Pakete in
der Reihenfolge des Gesamtlaufs: Fundament, dann die vier Gruppen aus
`run_all.STUFEN`, dann was zu keiner Stufe gehoert. Die Stufenzahlen kommen aus
`STUFEN`, jede Kurzbeschreibung ist die erste Zeile des Paket-Docstrings. Ein
neues Paket erscheint damit von selbst an der richtigen Stelle.

**Zwei Entwuerfe, die verworfen wurden.** Der erste gruppierte nach der Tiefe
im Importgraph — das ergab lesbare Zahlen und falsche Namen: `orchestration`
landete unter *Ableitung*, `gold_pipeline` in einer Ebene ohne Titel. Die
Tiefe bedeutet etwas anderes als die Schicht. Der zweite schrieb ueber jede
Gruppe, was die Schicht tut — und wiederholte damit bei `silver_pipeline` und
`gold_pipeline` den Docstring, der einen Zentimeter darunter nochmal stand.
Beides prueft jetzt je ein Test.

**Was pdoc nebenbei zeigte.** Rund dreissig Typannotationen kann es nicht
aufloesen. Dreiundzwanzig sind `NamedTuple`-Felder, ein bekannter Fall bei
aufgeschobenen Annotationen. Die uebrigen vier sind echt: Die Methode `list`
der drei S3-Klassen in `storage` verdeckt im Klassenkoerper das eingebaute
`list`. Zur Laufzeit stoert das nichts, und der Name bleibt, weil er die
S3-Schnittstelle spiegelt — aber er steht jetzt begruendet im Code statt
unbemerkt darin. Das Werkzeug sammelt die Warnungen ein und meldet eine Zeile
statt dreissig.

**Waechter.** 17 Tests: jedes Paket und jedes Modul hat einen Docstring, jede
erste Zeile ist ein ganzer Satz, jedes Paket bekommt eine Seite, kein Verweis
der Startseite ist tot, keine Seite traegt einen Rechnerpfad — und **ein
zweiter Lauf liefert dieselben Dateien**, dieselbe Regel wie bei den
Crosswalks, dem Feldkatalog und den Architekturbildern.

**Zahlen.** 959 → **976 Tests**.

---

## 14.09.2026 · Eine Zahl von Ende zu Ende (#88)

**Was.** [`docs/eine-zahl.md`](../eine-zahl.md) rollt die Rate **94,5** rückwärts
auf: sieben Stufen von der Folie bis zu den 26 gzip-Dateien, die die Stadt
Chicago am 5. September geliefert hat. Zähler, Nenner, Herkunftskette,
Vollständigkeitsnachweis, Rohantwort.

**Warum.** Der Lesepfad in [`architektur.md`](../architektur.md) führt durch den
Code. Er beantwortet nicht die Frage, die in einer Abgabe zuerst kommt:
*Woher wisst ihr das?* Dieses Dokument tut es an einer einzigen Zahl — und
weil der Weg alle Schichten durchläuft, kommt dabei jede wesentliche
Entscheidung des Projekts genau einmal vor, in der Reihenfolge, in der sie
wirkt.

**Der Einzelfall, der alles auf einmal trägt.** `JH100028`, der erste Mordfall
des Jahrgangs: zwei Opfer, zwei Zeilen, `offense_id` 27932 und 27933. Die
Ortszeit 00:56 ist UTC 06:56, beim zweiten Opfer springt die UTC-Zeit auf den
Folgetag. IUCR `0110` wird NIBRS `09A`, Status `exact`. Der Tract kam aus dem
eigenen Punkt-in-Polygon-Join. Beide Zeilen zählen als Tat, nur die frühere
als Fall. Vier Entscheidungen — Zeitzone, NIBRS, Raum, Granularität — an einem
Fall, den man in einer Minute vorführen kann.

**Was beim Schreiben auffiel.** Die Herkunftskette ist reicher, als sie bisher
irgendwo dargestellt war: Sie hängt nicht nur am Zähler. Der Nenner hat seine
eigene Kette über `silver/tract` zu den TIGER- und ACS-Läufen, und die drei
Crosswalks hängen mit ihrer SHA-256 daran. Das ist richtig so — eine geänderte
Zuordnungstabelle verschiebt die Zahlen genauso wie neue Daten.

**Wächter.** 13 Tests in `tests/test_eine_zahl.py`, alle gegen die gebauten
Daten statt gegen Konstanten: die Formelzeile muss aufgehen, die
`geo_status`-Tabelle muss sich auf die Gesamtzahl summieren, jeder im
Dokument genannte Lauf und jeder Abdruck muss im Manifest vorkommen, und
`JH100028` muss weiterhin genau zwei Zeilen haben. Sechs eingebaute
Falschzahlen fielen durch; die siebte zunächst nicht — die Prüfung des Zählers
hing an der Zahlenmenge des ganzen Dokuments statt an der Formelzeile. Das ist
jetzt verankert.

**Der Fehler, den der Wächter sofort fand.** Beim Umbau von Stufe 4 war
Detroits Fallzahl 80'229 aus dem Text gefallen. Der Test schlug beim ersten
Lauf an — genau der Fall, für den er da ist.

**Zahlen.** 946 → **959 Tests**. Zwölf Dokumente in `docs/`.

---

## 14.09.2026 · Zwei Architekturbilder, aus dem Code erzeugt (#87)

**Was.** [`docs/architektur.md`](../architektur.md) zeigt den Aufbau in zwei
Bildern und führt einen Lesepfad: sechs Stellen, rund 400 Zeilen, in der
Reihenfolge, in der sie sich erklären. Beide Bilder erzeugt
`tools/build_architekturbilder.py` aus dem AST und aus
`orchestration.run_all.STUFEN`.

**Warum.** Konzept 5.3 führte unter *Data Architecture* wochenlang *„kein
Diagramm der Abhängigkeitskanten"* als Lücke. Die ist damit geschlossen — und
zwar so, dass sie nicht wiederkommt: Ein gezeichnetes Bild wäre am Tag darauf
falsch, ein erzeugtes nicht.

**Der Befund, der die Aufgabe verschoben hat.** Das Projekt hat **mehr
Erklärung als Code**: rund 11'600 Zeilen Prosa (294 Docstrings, 475
Test-Docstrings, elf Dokumente) gegen 10'569 Zeilen Produktionscode. Es fehlte
also kein Text, sondern ein Weg hinein.

**Warum nur drei von neunzehn Pfeilen gezeichnet sind.** Sechzehn Kanten
zeigen auf `manifeste` und `storage`; alle zu zeichnen ergibt ein Knäuel, in
dem die drei übrigen untergehen. Die Fundamente stehen als Band darunter, die
Bildunterschrift nennt genau, wer sie benutzt. Dasselbe in lesbar, nicht
weniger.

**Die Pointe der beiden Bilder.** Im Importgraph fehlt eine Kante von
`silver_pipeline` zu `chicago_pipeline`, im Datenfluss steht sie. Kein
Widerspruch: **Die Schichten hängen an Dateien, nicht aneinander.** Silver
liest Chicagos Bronze-Läufe über die Ablage, nicht über einen Import — deshalb
erzwingt eine dritte Stadt keine Änderung an Silver, und deshalb hat der
Storage-Umbau die Pipelines nicht angefasst.

**Wächter.** Acht Tests: ein zweiter Lauf liefert dieselben Dateien, das SVG
ist wohlgeformt und hat eine Beschreibung, jedes Paket steht im Bild, die
genannten Zahlen stimmen — und der **Importgraph hat keine Zyklen**. Das
letzte ist eine Aussage über die Architektur, nicht über die Zeichnung:
`manifeste` hängt an nichts, `storage` nur an `manifeste`.

**Zahlen.** 938 → **946 Tests**.

---

## 14.09.2026 · Artans schmale Typen, im Code statt im Dokument (#86)

**Was.** Die neun Spalten, die Artan am 14.9. im Feldkatalog schmaler
eingetragen hatte, sind jetzt im Code schmal — und damit in den Daten:

| Spalte | vorher | jetzt |
| --- | --- | --- |
| `dim_date.year`, `.day_of_year` | `BIGINT` | `SMALLINT` |
| `dim_date.month`, `.quarter`, `.day_of_month`, `.day_of_week` | `BIGINT` | `TINYINT` |
| `fact_offense.hour_of_day` | `BIGINT` | `TINYINT` |
| `median_household_income_usd`, `population_below_poverty` | `BIGINT` | `INTEGER` |

**Warum es im Code stehen muss.** `docs/feldkatalog.md` wird erzeugt; eine
Handänderung ist beim nächsten Werkzeuglauf weg (#84). Erst der `CAST` in
`dim_date_query`, `fact_offense_query` und `build_tract` macht die Aussage
wahr — danach schreibt das Werkzeug sie von selbst.

**Und der Beweis, dass genau das der Unterschied ist.** Die Handänderung
hatte `median_household_income_usd` nur in `gold/dim_tract` umgestellt, nicht
in `silver/tract` — obwohl Gold den Wert von dort übernimmt. Zwei Zeilen für
dieselbe Spalte, zwei Typen. Im Code gesetzt, stimmen beide zwangsläufig
überein.

**Geprüft, dass nichts verlorenging.** `TRY_CAST` liefert bei Überlauf
stillschweigend `NULL`; deshalb vorher gemessen und nachher gezählt:
6'102 Einkommen (Maximum 250'001), 6'282 Armutszahlen (Maximum 5'819),
344'617 Tatstunden (0 bis 23) — alle unverändert, alle weit unter der Grenze.
Die **Einwohnerzahl bleibt bewusst `BIGINT`**: Sie ist der Nenner jeder Rate,
und dort ist Vorsicht mehr wert als vier Byte.

**Vertragsversionen.** `silver/tract` und `gold/*` steigen auf **2** — das
Schema ist Teil dessen, was eine Tabelle zusagt, und wer sie mit `pyarrow`
liest, bekommt jetzt einen anderen Typ. Die Zahlen selbst ändern sich nicht:
die Drift-Messung bleibt auf 0,00 in allen elf Grössen.

**Wächter.** Drei Tests halten die Typen fest, damit sie nicht still wieder
breit werden.

**Zahlen.** 935 → **938 Tests**.

---

## 14.09.2026 · Korn wird Granularität (#85)

**Was.** Der Begriff *Korn* heisst im ganzen Projekt jetzt **Granularität**,
die beiden Prägungen *Tatkorn* und *Fallkorn* heissen **Tatebene** und
**Fallebene**. 160 Stellen in 29 Dateien: Code, Tests, Notebooks, README und
die Abgabedokumente.

**Warum.** „Korn" ist eine wörtliche Übersetzung von Kimballs *grain*; im
deutschen Data Engineering ist **Granularität** der eingeführte Begriff, und
„Korn" lässt zuerst an Getreide denken. Christian hat es angemerkt, und er
hat recht: In einer Abgabe liest sich das als Übersetzungsfehler.

**Warum nicht „Tatgranularität".** Korrekt, aber unlesbar. *Ebene* ist in der
Dimensionsmodellierung eingeführt und trägt dieselbe Unterscheidung in zwei
Silben. Wo es um den Begriff geht, steht *Granularität*; wo es um die beiden
konkreten geht, *Tat-* und *Fallebene*.

**Was dabei zu beachten war.** *Korn* ist sächlich, *Granularität* weiblich —
die Artikel mussten mit (`das Korn` → `die Granularität`). Und mehrere Muster
im Code lesen Dokumenttext: `orchestration.drift` sucht `\| Fallkorn.*?` im
Kopf von `AENDERUNGEN.md`, `test_abgabedokumente` sucht
`\| Delikte \(Tatkorn\)` im Konzept. Text und Muster wurden zusammen
geändert, sonst hätte die Drift-Messung ins Leere gegriffen.

**Nicht angefasst: die datierten Einträge in dieser Datei.** Das Projekt hält
in `test_aenderungen` fest, dass sie Vergangenes beschreiben und sich nicht
ändern sollen. Nur der Kopf ist nachgezogen. Ebenso unberührt bleiben die
Manifest-Schlüssel — dort heisst es weiterhin `grain`, englisch wie alle
anderen Schlüssel.

**Mitgezogen.** `docs/bilder/korn.svg` → `granularitaet.svg`, die Testnamen,
der Schlüssel `detroit_rate_fallkorn` in `drift.py`.

**Zahlen.** 935 Tests, unverändert — eine Begriffsumstellung ändert keine Zahl.

---

## 14.09.2026 · Die Analyseplattform durchdacht — und der Würfel zum zweiten Mal verworfen (#83)

**Was.** [`ausblick.md`](../ausblick.md) hat einen Abschnitt 5: die
Analyseplattform für LN2. Messwerte, die Bewertung von Streamlit, ClickHouse
und OpenSearch, zwei Bauarten — und drei Entwurfsgrundsätze, die aus diesem
Projekt kommen und nicht aus einem Dashboard-Lehrbuch.

**Die Zahl, an der alles hängt.** DuckDB beantwortet die typischen
Dashboard-Abfragen auf der **rohen** Faktentabelle in **2 bis 7
Millisekunden**. Ein Mensch erwartet unter 200 ms. Damit ist die
Werkzeugfrage keine Leistungsfrage: ClickHouse wäre bei 344'617 Zeilen rund
tausendfach überdimensioniert, OpenSearch hat die falsche Form — unsere
Fragen sind Aggregationen über ein Sternschema.

**Ein Vorschlag, den Christian zurückgewiesen hat — zu Recht.** Der erste
Entwurf sah eine vorberechnete Datei fürs Dashboard vor. Sein Einwand: *„Dann
können wir genauso gut zurück zum Würfel."* Die Messung gibt ihm recht:

| | Zeilen |
| --- | ---: |
| `fact_offense` | 344'617 |
| Aggregat Tract × Tag × Familie | 296'651 — **86 %** davon |

14 % weniger Zeilen ist keine Aggregation. Die scheinbare Ersparnis kam
daher, dass **Spalten** wegfielen — und genau das leistet Parquet von selbst:
Eine Kartenabfrage liest vier Spalten, 0,69 MB, **5 % der Datei**. Das
Aggregat wäre grösser gewesen als die kostenlose Spaltenauswahl und hätte
dafür jede Dimension weggeworfen, die niemand vorab festgelegt hat.

**Das Format ist der Würfel** — einer, den niemand vorher entscheiden muss.
Und der Wunsch nach dynamischen Filtern ist das stärkste Argument dagegen,
nicht dafür. Dieselbe Messung hatte `fact_tract_month` und `fact_city_day`
schon einmal verworfen; Konzept 5.2 führt es als Zusage.

**Wächter.** `tests/test_ausblick.py` prüft, dass kein Aggregat in Gold
liegt und die Serving-Schicht keine Parquet-Datei **schreibt**. Zwei
Fehlversuche beim Bauen des Wächters sind lehrreich: Ein Prüfen auf
`GROUP BY` schlug an — das steht in den Docstrings als Abfragebeispiel; ein
Prüfen auf `.parquet` ebenso — das ist die Konstante zum **Lesen**.

**Zur Begriffswahl.** Der neue Abschnitt sagt **Granularität**, wo das
übrige Projekt *Korn* sagt. „Granularität" ist der eingeführte deutsche
Begriff für Kimballs *grain*. Die Umstellung betrifft 128 Stellen in 27
Dateien und steht als eigener Punkt in der Reihenfolge.

**Zahlen.** 932 → **935 Tests**.

---

## 14.09.2026 · Zwei Dinge unter einem Namen, entflochten (#82)

**Was.** Die Zuordnung der beiden Studienstädte zu ihren FIPS-Ortsnummern
stand **zweimal** im Projekt, unter demselben Namen `STUDIENSTAEDTE` und mit
**verschiedenen Werten**: in `silver_pipeline/build_place.py` gross
(`"Chicago"`), in `gold_pipeline/__init__.py` klein (`"chicago"`). Jetzt steht
die Tatsache einmal in `silver_pipeline`, und Gold leitet daraus
`STADT_SCHLUESSEL` ab. Punkt 4 der Reihenfolge in
[`ausblick.md`](../ausblick.md).

**Warum die Werte verschieden waren — und beide richtig.** Silver prüft gegen
TIGERs `name`-Feld, und dort steht *Chicago*; das ist der Nachweis, dass eine
GEOID auf den Ort zeigt, den wir meinen. Gold braucht denselben Ort als
Verbundschlüssel, und die Spalte `city` in `crime_offense` ist
kleingeschrieben. Zwei verschiedene Dinge — nur hiessen sie gleich.

**Was daran gefährlich war.** Wer die falsche importierte, bekam
stillschweigend etwas anderes. Und beim Eintragen einer dritten Stadt wäre sie
an einer der beiden Stellen gelandet: Silver hätte sie geprüft und Gold nicht
zugeordnet, oder umgekehrt — beides ohne Fehlermeldung, mit einer Rate ohne
Nenner als Ergebnis.

**Eine dritte Stadt wird jetzt an genau einer Stelle eingetragen.** Ein Test
hält die Ableitung fest, ein zweiter, dass die Definition nur noch einmal
vorkommt.

**Zahlen.** 931 → **932 Tests**.

---

## 14.09.2026 · Gepinnte Läufe: aus erklärbar wird reproduzierbar (#79)

**Was.** `orchestration.aufraeumen` hat eine **Regel 0**: Was in
`config/referenzstand.csv` steht, wird nie aufgeräumt. `--pinnen LN1` trägt
den Stand ein, auf dem die gebauten Gold-Tabellen ruhen. Artans Punkt 1,
Stufe B ([`ausblick.md`](../ausblick.md)).

**Warum.** Die Aufbewahrungsregel von #65 behält, was **das aktuelle** Silver
nennt. Nach einem Neubau werden die Läufe des vorigen Stands entbehrlich — und
eine veröffentlichte Zahl von letzter Woche wäre nicht mehr nachzubauen. Für
den Arbeitsalltag war die Regel richtig, für die Historisierung falsch. Der
Konflikt fiel bei der Analyse von Artans Punkten auf (#76).

**Abgeleitet, nicht getippt** — das ist der Ertrag der geschlossenen
Herkunftskette (#77): Weil ein Gold-Manifest seine Silver-Quelle samt deren
Herkunft nennt, stehen die Bronze-Läufe darin. `--pinnen` liest sie heraus.
Gegen die echten Daten: **neun Läufe über alle fünf Quellen**. Der NOAA-Lauf
vom 7.9. ist nicht dabei — Silver nimmt den jüngsten, also ruht keine Zahl
auf ihm. Genau das soll ein Referenzstand leisten.

**Versioniert, nicht in `data/`.** Ein Referenzstand ist eine Verabredung des
Teams, kein Zustand eines Rechners; seit die Läufe auf SeaweedFS liegen,
gelten die Kennungen für beide. Die Datei gehört mit committet.

**Damit ist Absprache 7.1 beantwortet.** Dort stand die Frage *„Wie kommen wir
zum gleichen Datenstand?"* mit dem Vorschlag, einen Referenzstand zu
verabreden. Er ist jetzt kein Zettel, sondern eine Datei — und die Läufe
dahinter überleben jedes Aufräumen.

**Wächter.** Zehn Tests in `tests/orchestration/test_aufraeumen.py`: gepinntes
überlebt, wird nicht gelöscht, Detroits nackte UUID wird erkannt, zweimal
pinnen schreibt nicht doppelt, und gepinnt wird nur, was es auch gibt.

**Zahlen.** 924 → **931 Tests**.

---

## 14.09.2026 · Jeder Lauf sagt, welcher Code ihn gemacht hat (#78)

**Was.** Jedes Manifest — fünf Quellen, vier Silver-Tabellen, fünf
Gold-Tabellen — trägt jetzt zwei Angaben: `contract_version` (was geladen
oder gedeutet wird) und `code_version` (welcher Git-Commit, und ob der
Arbeitsbaum sauber war). Dazu ein Register *Vertragsversionen* weiter oben in
dieser Datei. Artans Punkt 2 ([`ausblick.md`](../ausblick.md)).

**Warum.** Am 11.9. wurde Detroits Abfragefenster von UTC auf Ortszeit
umgestellt. Läufe davor enthielten 66 Fälle aus 2023 und vermissten 56 vom
Jahresende 2024 (Konzept 8.6). Zwei Läufe, gleiche Struktur, gleiche Quelle —
**anders geladen**. Ohne Vermerk im Lauf selbst sieht man das keinem an.

**Drei Fragen, die leicht verwechselt werden.** *Welcher Code lief* beantwortet
der Commit — automatisch und genau, aber er springt auch bei einem Tippfehler
im Kommentar. *Hat sich die Bedeutung geändert* beantwortet die
Vertragsversion — bewusst gesetzt, grob, fachlich. Und *ab wann gilt das Neue*
braucht **keine eigene Antwort**: Weil Läufe unveränderlich und zeitgestempelt
sind, ist es eine Abfrage — der erste Lauf mit der höheren Zahl. Kein Register,
das jemand pflegen muss und das veraltet.

**`git_dirty` ist wichtiger, als es aussieht.** Ein Lauf aus einem veränderten
Arbeitsbaum lässt sich aus dem Commit allein nicht nachbauen. Wer das später
wissen will, findet es im Manifest, statt es zu vermuten.

**Detroit war das Vorbild** und behält seine drei feineren Verträge
(`bronze_`, `raw_`, `window_contract_version`); `contract_version` ist die
gemeinsame Angabe aller fünf Quellen und steht dort auf **2**, weil diese Zahl
seit dem 11.9. in den Daten steht. Alle anderen starten bei 1 — rückwirkend
Nummern zu vergeben hätte eine Ordnung vorgetäuscht, die es damals nicht gab.

**Wächter.** `tests/test_vertragsversionen.py` hält jede Zahl im Code gegen
das Register. Wer eine Version erhöht und das Register vergisst, fällt durch —
mit der Meldung, was zu schreiben ist. Eine Versionsnummer ohne Begründung ist
schlimmer als keine: Sie sieht nach Ordnung aus.

**Ohne Git** — installiertes Paket, kein Repository — bleibt `code_version`
bei `None`. Ein Lauf darf daran nie scheitern; auch das ist ein Test.

**Zahlen.** 896 → **924 Tests**.

---

## 14.09.2026 · Die Herkunftskette ist geschlossen (#77)

**Was.** Jede abgeleitete Tabelle trägt einen `input_fingerprint` über ihre
Eingaben. Wer auf einer anderen ruht, nennt sie nicht mehr nur als **Pfad**,
sondern als **Stand**: Bauzeitpunkt, Eingabe-Abdruck und — wörtlich — deren
eigene Herkunft. Referenzdateien unter `config/` tragen ihre SHA-256. Artans
Punkt 1, Stufe A ([`ausblick.md`](../ausblick.md)).

**Warum.** Gold nannte seine Silver-Quelle als
`{"path": "data/silver/…/part-0001.parquet"}`, und ein Pfad zeigt auf das,
was gerade dort liegt. Wurde Silver neu gebaut, zeigte derselbe Satz auf
etwas anderes — und nichts verriet es. Dasselbe galt für die Crosswalks, die
aus amtlichen PDFs erzeugt werden und sich ändern können, ohne dass ihr Pfad
sich ändert.

**Was jetzt von einer Gold-Zahl aus lesbar ist:**

```text
gold/fact_offense    input_fingerprint e7ec6a4a…
  ruht auf silver/crime_offense, gebaut 2026-09-14T11:37:57, Abdruck 1608aec7…
      Chicago  3 Läufe, erster run_20260905T174633859259Z
      Detroit  2 Läufe
      tract    gebaut 2026-09-14T11:37:56, Abdruck 215d02b2…
      iucr_nibrs_mapping.csv  ed36120081941cff…   (+ zwei weitere)
```

**Ein Entwurfsfehler, den ein Test gefangen hat.** Die erste Fassung hashte
die Herkunft **mitsamt den absoluten Pfaden**. Damit hätten Christian und
Artan für denselben Stand verschiedene Abdrücke bekommen — im gemeinsamen
Speicher wäre die Zusage wertlos gewesen. Gehasht wird jetzt nur das
Kennzeichnende (`manifeste.kennzeichen`): Lauf-Kennungen, Prüfsummen und die
Abdrücke der Vorgänger. Pfade und Bauzeitpunkte fallen heraus — sie sagen,
*wo* und *wann*, nicht *was*.

**Nebenbei aufgeräumt:** `run_all.fingerabdruck` war eine zweite Fassung
derselben Rechnung und kommt jetzt aus `manifeste` — „derselbe Stand" heisst
überall dasselbe.

**Was das nicht ist.** Keine Historisierung: Silver und Gold werden weiterhin
ersetzt. Die Kette **erklärt** jede heutige Zahl vollständig; sie **reproduzieren**
lässt sich eine vergangene erst mit Stufe B (gepinnte Läufe), weil die
Aufbewahrungsregel alte Bronze-Läufe sonst wegräumt.

**Zahlen.** 883 → **896 Tests**.

---

## 14.09.2026 · Artans zwei Punkte analysiert: Lineage und Ladelogik (#76)

**Was.** [`docs/ausblick.md`](../ausblick.md) — Material für LN2. Zwei Punkte
von Artan, analysiert gegen den Code, dazu die Gedankenspiele zu Skalierung
und Cloud mit Messwerten.

**Artans Punkt 1: Stichtagskonsistenz.** *„Werte vom Tag X → Silver-Load Y →
Bronze Load XY am Tag X."* Die Kette ist links stark und rechts gerissen:
Silver nennt jeden Bronze-Lauf **namentlich**, Gold nennt seine Silver-Quelle
nur als **Pfad** — und ein Pfad zeigt auf das, was gerade dort liegt. Dasselbe
gilt für die Crosswalks. Von einer Gold-Zahl aus lässt sich heute nicht sagen,
welcher Silver-Stand gemeint war.

Der billige Teil der Lösung braucht **keine** Historisierung: Es genügt, dass
Gold die *Identität* des Silver-Stands festhält (Zeitpunkt und Fingerabdruck
seiner Eingaben) — dann schliesst sich die Kette transitiv bis zu Raw.

**Ein Konflikt, den dabei niemand gesucht hat:** Die Aufbewahrungsregel von
#65 behält, was **das aktuelle** Silver nennt. Nach einem Neubau werden die
Läufe des vorigen Stands entbehrlich — und wären beim nächsten `--loeschen`
weg. Für den Arbeitsalltag richtig, für die Historisierung falsch. Es braucht
eine vierte Regel: *gepinnt bleibt.*

**Artans Punkt 2: die Ladelogik versionieren.** *„Nicht nur in GitHub, sondern
ab wann die Daten anders geladen werden."* Der Anlass steht im Projekt schon:
Am 11.9. wurde Detroits Fenster von UTC auf Ortszeit umgestellt; Läufe davor
enthielten 66 Fälle aus 2023. Zwei Läufe, gleiche Struktur, anders geladen —
ohne Vermerk sieht man das keinem an.

**Und es gibt bereits ein Vorbild: Detroit.** `window_contract_version: 2`,
`bronze_contract_version: 2`, `raw_contract_version: 1` — genau das, was Artan
vorschlägt, nur für eine Quelle und verteilt über drei Module. Chicago, Census
und NOAA haben nichts Vergleichbares; die Silver-Manifeste halten `"tool":
"duckdb 1.5.5 …"` fest, also die **Engine**, nicht unseren Code.

Der Vorschlag trennt drei Fragen, die leicht verwechselt werden: *welcher Code
lief* (Git-Commit, automatisch), *hat sich die Bedeutung geändert*
(Vertragsversion, von Hand), *ab wann gilt das Neue*. Die dritte braucht keine
eigene Antwort: Wenn jeder Lauf seine Vertragsversion trägt und Läufe
unveränderlich sind, ist „ab wann" eine **Abfrage** — der erste Lauf mit
Version 2 — und kein Register, das jemand pflegen muss.

**Dazu Skalierung und Cloud**, gemessen: 23,1 s für die ganze Ableitung. Was
zuerst bricht, ist nicht die Engine, sondern der Vollneubau; der einzige echte
Blocker für eine dritte Stadt sind zwei handgeschriebene CTEs. Für die Cloud
hat der Storage-Umbau die Entkopplung schon erledigt — es fehlen zwei
Konfigurationsfelder (`region_name`, `addressing_style` sind fest verdrahtet).

**Wächter.** `tests/test_ausblick.py`: Solange das Dokument eine Lücke
**behauptet**, muss sie noch da sein. Wer eine schliesst, fällt durch und zieht
den Ausblick mit — und die Meldung nennt den Abschnitt. Dieselbe Drift hatte
Tabelle 5.3 dreimal erwischt.

**Zahlen.** 873 → **883 Tests**.

---

## 13.09.2026 · Die Datenablage hat ein Architekturdokument (#75)

**Was.** [`docs/storage-architektur.md`](../storage-architektur.md) beschreibt
den ganzen Aufbau auf 15 Abschnitten: das Problem, den relativen
Ablagepfad, die drei Modi mit Fluss-Diagrammen, jede Umgebungsvariable und
wann sie nötig ist, Lesen, Publizieren, die beiden Konfliktregeln, den
veralteten Stand, was immer lokal bleibt, DuckDB mit S3, die API, die
Werkzeuge, was bewusst fehlt, die Fehlerbilder und wo der Code liegt.

**Warum getrennt.** README 2.5 sagt, wie man es **bedient**; Konzept 7.4
ordnet es in den Lebenszyklus ein. Beide sollen nicht zum Handbuch
anwachsen. Beide verweisen jetzt auf das neue Dokument, und es verweist
zurück.

**Die Frage, die es auslöste.** *Wenn man lokal arbeitet, muss man das
`.env` für S3 nicht ausfüllen, oder?* — Richtig, und zwar vollständig:
`local` ist die Vorgabe, `STORAGE_BACKEND` darf ganz fehlen, keine
`S3_`-Variable wird gelesen, `boto3` nie importiert. Das steht jetzt als
Tabelle in README 1.3 und in Abschnitt 4 des Dokuments — vorher stand im
README eine Beispiel-`.env`, die alle fünf Zeilen zeigte und damit den
falschen Eindruck erweckte, sie gehörten dazu.

**Wächter.** `tests/storage/test_dokumentation.py` hält die Variablentabelle
an der Konfiguration fest: Jede Variable, die `config.py` liest, muss darin
stehen; keine erfundene daneben; und **jede genannte Vorgabe muss die echte
sein** — die Stelle, die am leisesten veraltet. Zwei Gegenproben haben
gezeigt, dass die Prüfung zubeisst. Dazu: alle drei Modi beschrieben, die
drei Merksätze vorhanden, die genannten Code-Dateien existieren, das README
verweist.

**Zahlen.** 865 → **873 Tests**.

---

## 13.09.2026 · Das Konzept auf den Storage-Umbau nachgeführt — und vier veraltete Stellen (#74)

**Was.** `ln1_konzept.md` beschreibt die wählbare Ablage dort, wo sie
hingehört: Kapitel 7. Dazu vier Sachkorrekturen, die beim Durchsehen
aufgefallen sind.

**Kapitel 7.2 widersprach dem Gebauten.** Die Bewertungstabelle führt *„Cloud
(S3, BigQuery) — verworfen"*. Das galt der **Skalierung** und gilt weiter;
zurückgekommen ist S3 für eine Frage, die in der Tabelle nicht vorkam: wie
zwei Leute an denselben Stand kommen. Die Zeile bleibt deshalb stehen — sie
ist der damalige Entscheid —, und ein datierter Nachtrag sagt, was sich
geändert hat und warum die beiden Einwände (Kosten, fremde Zugänge) auf ein
selbstgehostetes SeaweedFS nicht zutreffen.

**Kapitel 7.4** hat einen neuen Abschnitt *Wo diese Struktur liegt, ist
wählbar*: die drei Modi als Tabelle und die drei Regeln, die aus dem
gemeinsamen Bestand mehr machen als einen Netzordner — publizieren erst nach
der Prüfung, Läufe unveränderlich, veralteter eigener Stand wird erkannt.
Dazu `serving/` im Verzeichnisbaum, das dort fehlte.

**Die vier veralteten Stellen.**

| Wo | Stand | Richtig |
| --- | --- | --- |
| Kurzfassung | „627 automatisierte Tests" | 865 |
| Kurzfassung | „alle drei Silver-Tabellen" | vier; Gold und Serving fehlten ganz |
| 5.1 und 5.2 | „neun Sichten" | elf — die Hilfssichten `tabellen` und `herkunft` fehlten in der Aufzählung |
| 7.3 | „Die Silver-Schicht liest beide Formate" | der NDJSON-Rückfall ist seit dem Zeitzonen-Befund bewusst entfernt; ausserdem „vier der fünf Quellen" statt aller fünf |

**Die Testzahl stand an drei Stellen und nur eine war bewacht.** Die
Kurzfassung sagte 627, die geprüfte Tabelle 5.3 sagte 864 — dasselbe
Dokument, zwei Zahlen, und die falsche stand vorn. `test_abgabedokumente.py`
prüft jetzt **jede** Stelle im Konzept.

**Kapitel 10** nennt den Rückgriff auf SeaweedFS: Wer `hybrid` setzt, muss
die Quellen nicht selbst laden. Der Reproduktionsweg darüber stimmt
unverändert — `requirements.txt` enthält `-e .[dev]`, installiert das Projekt
also editierbar.

**Zahlen.** 864 → **865 Tests**.

---

## 13.09.2026 · Ein veralteter lokaler Stand wird gemeldet, nicht publiziert (#73)

**Was.** Bei Silver- und Gold-Tabellen vergleicht die Ablage jetzt den
lokalen Stand mit dem auf SeaweedFS — `built_at_utc` und die Bronze-Läufe
aus `derived_from`. Ist der lokale älter oder ruht er auf weniger Läufen:
**beim Lesen** eine Warnung (gelesen wird trotzdem lokal), **beim
Publizieren** eine Absage. `python -m storage` zeigt es je Tabelle,
`publish_table(..., erzwingen=True)` dreht bewusst zurück.

**Warum.** Christian hat gefragt, was passiert, wenn Artan lokal einen
anderen Stand hat. Gemessen: Er liest **still** seine alte Fassung —
344'607 statt 348'300 Zeilen, genau die Sorte Zahl, die auf eine Folie
kommt. Und veröffentlicht er sie, verdrängt sein Stand vom 8.9. den vom
13.9. für alle, ohne Spur. Die Läufe unter `bronze/` und `raw/` waren nie
betroffen: Sie sind unveränderlich und ergänzen einander, statt sich zu
verdrängen — auch das ist jetzt ein Test.

**Warum Lesen warnt und Publizieren absagt.** „Lokal zuerst" ist die Regel
und bleibt es; wer offline arbeitet, soll weiterarbeiten. Ein Rückschritt im
**gemeinsamen** Bestand ist dagegen nichts, was man aus Versehen tun darf.
Der Bau bleibt dabei lokal fertig — nur das Hochladen unterbleibt, mit einem
Satz statt eines Tracebacks (die fünf Silver- und Gold-Kommandos fangen
`StorageError` jetzt mit).

**Zwei Signale, weil eines nicht reicht.** Die Uhrzeit fängt den Fall
„heute gebaut, aber ohne den Lauf, den ein anderer längst geladen hat"
nicht. Die Lauf-Mengen fangen ihn. Umgekehrt nennt Gold unter
`derived_from` Silver-Tabellen statt Läufe — dort zählt allein die Uhrzeit.

**Gegen den echten Bucket geprüft** (nur lesend, mit einer nachgestellten
Kopie): *„hier gebaut 08.09.2026 10:00 UTC, auf SeaweedFS 13.09.2026 14:06
UTC; dort stecken 4 Bronze-Läufe, die hier fehlen."*

**Der Ausweg** ist immer `python -m orchestration.run_all --ohne-ingestion`
— danach ruht der Stand auf allen Läufen, den lokalen und denen von
SeaweedFS.

**In Artans Dokumenten.** Konzept 5.3, Zeile *Data Management*: die
Umsetzung nennt den Vergleich. README 2.5: *Wenn dein lokaler Stand älter
ist.*

**Zahlen.** 837 → **864 Tests**.

---

## 13.09.2026 · Bestehende Läufe nachpublizieren — und Aussetzer aushalten (#72)

**Was.** `python -m storage publizieren` zeigt, welche fertigen lokalen
Läufe unter `raw/` und `bronze/` auf SeaweedFS fehlen, und bringt sie mit
`--wirklich` hoch — Raw vor Bronze, je Lauf das Manifest zuletzt,
idempotent, kein Sync in die Gegenrichtung. Dazu wiederholt der S3-Client
vorübergehende Fehler (403, 5xx, Verbindungsabbruch) bis zu viermal mit
Pause, bevor sie ein Fehler sind; endgültige (falscher Schlüssel, kein
Bucket) sofort.

**Warum.** Christians erster Hybridlauf brachte Silver und Gold nach
SeaweedFS — Bronze und Raw nicht, weil `--ohne-ingestion` die Stufen
übersprang, die sie publizieren. Für Artan wäre das kein Detail: Silver
liest **alle** Chicago-Läufe; ohne den Vollschnappschuss vom 5.9. baut er
kein `crime_offense`. Beim Nachpublizieren antwortete SeaweedFS auf das
erste HEAD mit 403 und Sekunden später auf denselben Schlüssel mit 404 —
ein Aussetzer, kein Rechteproblem. boto3 wiederholt 403 nicht von sich aus.

**Stand auf SeaweedFS danach.** 146 Objekte, 251 MB: raw 98 (94 MB),
bronze 30 (93 MB), silver 8 (49 MB), gold 10 (15 MB). Alle 29 lokalen Läufe
sind oben; ein zweiter Aufruf sagt *Nichts zu tun*.

**Zahlen.** 832 → **837 Tests**.

---

## 13.09.2026 · Die Ablage sagt, wenn SeaweedFS nicht antwortet (#71)

**Was.** `python -m storage` prüft die Ablage vor der ersten Pipeline:
Modus, Wurzel, Endpoint, Bucket (nie die Schlüssel), DNS-Auflösung, eine
Listung von `silver/`. Und jede Transportstörung aus boto3 wird zu einem
Satz — *SeaweedFS nicht erreichbar: https://…* oder *lehnt ab: Code* — statt
zu einem Traceback aus `botocore/endpoint.py`.

**Warum.** Christians erster Versuch im Hybridmodus fiel mit genau diesem
Traceback. Der Befund: `s3.datenwerft.ch` hat keinen DNS-Eintrag. Das kann
kein Schlüssel heilen, und die Pipeline sollte es in einem Satz sagen.

**Zahlen.** 827 → **832 Tests**.

---

## 13.09.2026 · Die Ablage ist wählbar: lokal, SeaweedFS oder hybrid (#70)

**Was.** Ein Paket `src/crime/storage/` abstrahiert, wo die Schichten
liegen. `STORAGE_BACKEND=local` (Vorgabe) ist der bisherige Zustand,
unverändert. `hybrid` liest lokal, wenn die Datei da ist, sonst von SeaweedFS
(`s3://urban-crime/…`, dieselbe Struktur wie `data/`), und schreibt lokal,
prüft, publiziert dann gezielt. `s3` liest immer von SeaweedFS, schreibt lokal
als Arbeitskopie, publiziert und entfernt die Kopie. Alle Befehle bleiben
gleich; die Konfiguration kommt aus `.env`.

**Die drei Sätze, die es zusammenfassen.**

```
Hybrid READ:    lokal zuerst, S3 als Rückfall
Hybrid WRITE:   lokal, prüfen, dann gezielt nach S3 publizieren
Serving DuckDB: immer lokal
```

**Publizieren ist gezielt, nicht sync.** Je Lauf oder Tabelle die Dateien,
die dieser Lauf erzeugt hat, `manifest.json` zuletzt — das Manifest auf S3
ist das Zeichen, dass ein Lauf vollständig oben ist, wie das Umbenennen
lokal. Nach jedem Upload wird das Objekt zurückgelesen (Existenz, Grösse,
MD5 gegen das ETag). Läufe (`run_…`) sind unveränderlich: identisch schon
oben → übersprungen; anders schon oben → Fehler. Silver- und Gold-Tabellen
werden **überschrieben** — lokal werden sie ebenso ersetzt, nicht angehäuft.

**Welche Pipelines publizieren.** Alle sechs Ingestion-Stufen (Raw zuerst,
Bronze danach), die vier Silver-Tabellen, die fünf Gold-Tabellen — jeweils
erst nach den bestehenden Prüfungen. `data/serving/` bleibt in jedem Modus
lokal; die Sichten in `analyse.duckdb` zeigen je Datei dorthin, wo sie liegt.
`orchestration.aufraeumen` räumt weiterhin nur lokal auf.

**Was Version 1 bewusst nicht tut.** Kein automatisches Herunterladen (was
fehlt, wird von S3 gelesen, nicht kopiert), keine Synchronisation zurück,
kein Dual-Write, nur `local` als Lesepriorität.

**Wächter.** 58 Tests unter `tests/storage/` gegen ein S3 im Speicher, ohne
SeaweedFS: Pfadauflösung je Modus, Rückfall, Vereinigung lokaler und
entfernter Läufe (ein unfertiger lokaler Lauf verdeckt keinen fertigen auf
S3), Reihenfolge und Verifikation beim Publizieren, Konflikte, und die
Pipelines im Hybridmodus — Silver publiziert nach der Prüfung und nicht,
wenn sie scheitert; Chicago und Detroit Raw vor Bronze; die
Auswertungsdatenbank bleibt lokal. `boto3` ist neue Abhängigkeit; im
local-Modus wird es nie importiert.

**Nebenbei.** `manifeste.Lauf` und `Tabelle` tragen jetzt ihren relativen
Ablagepfad (`relativ`); `--data-root` hat keine feste Vorgabe mehr, sondern
folgt `LOCAL_DATA_ROOT` (Vorgabe weiterhin `data`).

**In Artans Dokumenten.** Konzept 5.3 (Umsetzung und Lücke der Zeile *Data
Management*), Kapitel 11 (Zeile *Wo die Daten liegen*). Absprache 7.1:
datierter Nachtrag — der gemeinsame Datenstand hat jetzt einen Ort.

**Zahlen.** 769 → **827 Tests**.

---

## 13.09.2026 · Die Drift bekommt eine Toleranz (#69)

**Was.** `orchestration.drift` wird rot, wenn eine Grösse die Toleranz
überschreitet: eine **Rate je 1'000** um ≥ 0,1 (die Rundung, in der sie
zitiert wird), eine **Zeilen- oder Fallzahl** um > 1 %. Die Tabelle hat eine
Spalte *Toleranz*, das JSON `within_tolerance` und `exceeded` je Grösse, und
die Laufseite eine Annotation, die sagt, welche Grösse wie weit weg ist.
`--nur-melden` schaltet das ab; der Datenlauf tut das nicht.

**Warum.** Christian war sich nach #67 nicht mehr sicher, ob *Drift statt
Rot* richtig ist — zu Recht. Rot bei jeder Abweichung war ein Alarm, der
jede Woche klingelt; eine Tabelle ohne Konsequenz ist ein Alarm, den niemand
hören muss. Die Schwelle ist das, was auf einer Folie stünde: Das
Wochenrauschen der Quellen liegt weit darunter (13.9.: Raten 0,0, Zahlen bis
0,13 %), ein Quellenausfall, ein halber Full Load, eine Schemaänderung weit
darüber. Und wenn die Drift die Schwelle erreicht, ist das genau der Moment,
den Referenzstand nachzuziehen.

**Nicht gebaut ist keine Drift.** Fehlt eine Tabelle, bleibt der Schritt
grün — die Strecke davor ist dann schon rot.

**In Artans Dokumenten.** Konzept Kapitel 9 (Grenze *Referenzstand*), README
(*Drift statt Rot*, mit dem Weg zur Zusammenfassung).

**Zahlen.** 762 → **769 Tests**.

---

## 13.09.2026 · Der Datenlauf weist die Drift aus, statt zu scheitern (#67)

**Was.** Die Wächter, die dokumentierte Zahlen gegen die gebauten Daten
halten, tragen den Marker `referenzstand` — zwölf Testfunktionen, mit Parametern 25 Fälle, in
`test_aenderungen.py`, `test_abgabedokumente.py` und `test_feldkatalog.py`.
Der wöchentliche Datenlauf wählt sie ab (`-m "not referenzstand"`) und ruft
danach `orchestration.drift`: je Grösse dokumentiert, gemessen, Drift und
Prozent — als Tabelle in der Job-Zusammenfassung und als `drift.json` im
Artefakt. Das Werkzeug scheitert nie; fehlt eine Tabelle, steht *nicht
gebaut* in der Zeile.

**Warum.** Der erste Datenlauf mit Schlüssel war rot — und zwar genau an den
Zahlenwächtern: 348'300 Silver-Zeilen statt 347'957, 84'685 Detroit-Taten
statt 84'658. Die Quellen bewegen sich jede Woche; ein Alarm, der jede Woche
klingelt, ist keiner. Christians Entscheid: *die Zahl lieber als Drift
ausweisen statt zu scheitern.* Die Wächter gelten weiter — für den
Referenzstand auf dem eigenen Rechner, wo sie hingehören.

**Was rot jetzt heisst.** Die Strecke bricht, eine Quelle ist älter als acht
Tage, oder ein Test fällt, der auf frischen Daten gelten muss (Einwohnerprobe,
„kein Delikt in der falschen Stadt", das Fallkorn je Fall genau einmal).

**Wächter.** `test_datenlauf_workflow.py`: der Marker wird abgewählt, die
Drift kommt nach den Tests mit `if: always()`, in die Zusammenfassung und ins
Artefakt; und jeder Test, der eine Zahl gegen Parquet hält, trägt den Marker —
sonst wäre der Lauf beim nächsten Wächter wieder jede Woche rot.

**In Artans Dokumenten.** Konzept Kapitel 9: die Grenze *Keine Alarmierung*
sagt nicht mehr, der Lauf scheitere an den Zahlen; neue Grenze *Die Dokumente
beschreiben einen Referenzstand, nicht den Tag.* README: *Drift statt Rot.*

**Zahlen.** 752 → **761 Tests**.

---

## 13.09.2026 · Ein zweites Korn: der Fall — die Städte zählen verschieden (#66)

**Was.** `silver/crime_offense` und `gold/fact_offense` tragen eine neue
Spalte `counts_case`: je Fall zählt eine Zeile, die mit dem schwersten
Delikt, für beide Städte nach derselben Rangfolge (`FALLKORN_RANG`, die
Hierarchieregel des UCR Handbook auf NIBRS übersetzt; bei gleichem Delikt die
früheste Zeile). Additiv — `counts` und alle bisherigen Zahlen bleiben.

**Warum.** Christian hat gefragt, ob Chicagos Mordfälle je Opfer erfasst
sind und ob das berücksichtigt ist. Dokumentiert war es (Notebook 01, 03),
umgesetzt nicht — die dort angekündigte Kennzeichnung `record_granularity =
VICTIM` wurde nie gebaut. Die Messung ergab dann mehr: Die 25 Mordfälle mit
2–3 Zeilen (593 Zeilen, 564 Fälle) sind die **einzigen** Mehrfachzeilen in
ganz Chicago 2024. Chicago führt je Vorfall ein Delikt. Detroit führt jedes:
85'345 Taten auf 80'229 Fälle, 4'658 Fälle mit 2–4 Taten. Das Tatkorn (#38)
hatte Detroits Anklagen angeglichen, nicht die Zählweise der Städte.

**Gemessen.**

| | Chicago | Detroit |
| --- | ---: | ---: |
| Taten (`counts`) | 259'272 | 85'345 |
| Fälle (`counts_case`) | 259'243 | 80'229 |
| Rate je 1'000, Tatkorn → Fallkorn | 94,5 → 94,5 | 132,6 → **124,6** |

Die Reihenfolge bleibt, der Abstand schrumpft um acht Punkte. In Detroit
entschied die Rangfolge in 4'576 Fällen; am meisten verschiebt sich
Sachbeschädigung (290: 10'519 Taten, 8'698 Fälle) — der typische Beifang
eines Einbruchs.

**Für beide Städte gleich.** Christians Rückfrage — *wenn Detroit es gleich
macht, müsste man es nicht für beide so machen?* — ja. Eine Regel nur für
Chicago wäre die nächste Schieflage; die Rangfolge liegt deshalb auf der
NIBRS-Achse, nicht auf MICR, und der Code kennt keinen Sonderweg je Stadt.
Silver prüft beim Bau, dass je Fall mit zählender Zeile genau eine
`counts_case` trägt.

**Korrigiert.** Notebook 11 behauptete „dieselbe Körnung wie bei Chicago".
Die Zelle sagt jetzt das Gegenteil, mit den Zahlen.

**Datenlauf.** Der erste Lauf mit gesetztem `CENSUS_API_KEY` ging durch —
Ingestion, Silver, Gold, Serving, sechs Notebooks. Rot war der Testschritt,
und zwar genau die Zahlenwächter: 348'300 Silver-Zeilen statt 347'957,
84'685 Detroit-Taten statt 84'658. Die Quellen haben sich über Nacht bewegt;
Kapitel 9 beschreibt genau dieses Verhalten.

**In Artans Dokumenten.** Konzept 5.2 (Abschnitt *Das Korn*: zweites Korn
mit Tabelle), Kapitel 9 (neue Grenze *Die Städte zählen verschieden*),
Tabelle 8 (Zeile `crime_offense`), Feldkatalog 133 Spalten. Welche Zählweise
auf die Folie kommt, ist ein Entscheid für Freitag.

**Zahlen.** 744 → **752 Tests**. Neu im Kopf: die Fallkorn-Zeile, bewacht.

---

## 13.09.2026 · Eine Aufbewahrungsregel — und der Lauf vom 11.9. bleibt (#65)

**Was.** `orchestration.aufraeumen` sagt je Quelle, welche Raw- und
Bronze-Läufe bleiben müssen und welche entbehrlich sind. Gelöscht wird nur mit
`--loeschen`, und dann Raw und Bronze zusammen. Punkt 8 der
Schwachstellenliste — der letzte.

**Die Regel.** Es bleiben (1) der jüngste Lauf und der davor, (2) jeder Lauf,
den ein Silver-Manifest unter `derived_from` nennt, (3) die Basis eines
Delta-Laufs — Chicago lädt seit dem vollen Schnappschuss vom 5.9. nur
Änderungen, 42 Zeilen je Lauf; ohne den Schnappschuss darunter wären sie
wertlos. Alles andere ist entbehrlich.

**Was sie heute freigibt: nichts.** Zehn Läufe über sechs Quellen, jeder hat
einen Grund. Die 178 MB aus der Schwachstellenliste sind also keine Altlast,
sondern der Bestand, den die Regel verlangt — das wusste vorher niemand, weil
es keine Regel gab.

**Der Lauf vom 11.9.** Detroits Bronze-Lauf `1cca323d…` hat kein
Raw-Gegenstück: Er ist vom 11.9. 12:50, Detroits Raw-Schicht kam am 12.9.
mit #39. Er bleibt trotzdem. Er ist der *vorherige Schnappschuss*, und nur
mit ihm zeigt Notebook 13 (Schritt 3), dass Detroit abgeschlossene Fälle
nachträglich ändert — 68'655 von 88'685 `ESRI_OID` anders, zehn Delikte in
zwanzig Stunden umklassiert. Notebook 13 speichert keine Ausgaben; ohne den
Lauf wäre der Befund nur noch eine Behauptung. Das Werkzeug meldet ihn als
„ohne Raw".

**Ein Fehler nebenbei.** `manifeste.versteckt()` hielt jeden Pfadteil mit
Punkt am Anfang für ein `.part`-Verzeichnis — auch `..`. Unter
`--data-root ../data` fand der Leser stumm nichts, und `run_all` hätte
dasselbe getroffen. Behoben, mit Test.

**Bewusst nicht.** Die Regel läuft nicht von allein. `data/` ist nicht
versioniert, sie gilt je Rechner, und Löschen bleibt ein Handgriff, den man
sieht. In GitHub Actions läuft jeder Datenlauf auf einer frischen Maschine.

**In Artans Dokumenten.** Konzept 5.3: die Lücke *keine Aufbewahrungsregel*
gestrichen, die Umsetzung ergänzt; Kapitel 11 um die Zeile zum Werkzeug.
Absprache 4.3: datierter Nachtrag. README 2.4 neu.

**Zahlen.** 731 → **744 Tests**.

---

## 13.09.2026 · Verantwortliche je Datensatz (#64)

**Was.** Absprache 7.3 hat eine Tabelle *Verantwortliche je Datensatz*: jede
Stufe des Run-Controllers, der Datensatz dahinter, das Modul, wer zuständig
ist, und wo es belegt ist. Punkt 7 der Schwachstellenliste.

**Warum.** Die Schritt-Tabelle in 7.3 sagte, wer *baut* — nicht, wen man
fragt, wenn eine Quelle klemmt. Tabelle 5.3 des Konzepts führte das als Lücke
unter *Data Management*: „niemand ist für einen Datensatz benannt".

**Was drinsteht.** Stand nach der Arbeitsteilung vom 12.9.: alle sechs
Ingestion-Stufen, Silver, Gold und Serving bei Christian; Hypothesen und die
vier Abgabedokumente bei Artan. Das ist keine Wunschverteilung, sondern der
Befund aus der Git-Historie — jeder Pull Request an der Datenstrecke seit #2
ist von Christian. Eine Stellvertretung regelt die Tabelle bewusst nicht:
bei zwei Personen ist der andere der einzige Ausweg.

**Wächter.** `tests/test_unterstroemungen.py` liest die Tabelle und hält sie
gegen `run_all.STUFEN`: Kommt eine Stufe dazu, fällt der Test, bis sie in der
Absprache einen Verantwortlichen hat. Ein zweiter Test lässt nur Christian,
Artan oder „beide" als Namen zu.

**In Artans Dokumenten.** Absprache 7.3: die Tabelle als datierter Nachtrag,
unter dem bestehenden Entscheid. Konzept 5.3: die Lücke aus der Zeile
*Data Management* gestrichen, die Umsetzung um den Verweis ergänzt.

**Zahlen.** 729 → **731 Tests**.

---

## 13.09.2026 · Die Aktualität wird geprüft, nicht nur aufgezeichnet (#63)

**Was.** `run_all --maximal-alter-tage N`: Ist der jüngste Lauf einer Quelle
älter, scheitert der Lauf und nennt Quelle und Alter. Der Datenlauf gibt
**acht Tage** mit. Punkt 6 der Schwachstellenliste.

**Warum.** Das Gesamtmanifest nannte seit #58 je Quelle den jüngsten Lauf —
und niemand las es. *„Aktualität wird aufgezeichnet, nicht geprüft"* stand als
Lücke in Tabelle 5.3. Eine Zahl, die niemand gegen etwas hält, ist keine
Kontrolle.

**Wann geprüft wird, hängt vom Modus ab.** Bei `--ohne-ingestion` **vor** der
ersten Stufe: Die Daten werden dabei nicht frischer, und ein Gold auf
veraltetem Bronze wäre genau die Zahl, die dann auf einer Folie landet. Mit
Ingestion **danach**: Jetzt sollten alle Quellen frisch sein — sind sie es
nicht, hat eine Quelle nichts Neues geliefert, und das will man erfahren.

**Gegen die echten Daten probiert.** Schwelle ein Tag:

```
Zu alt: city=chicago (7.1 Tage), city=detroit (1.1 Tage),
dataset=acs5_tract (6.9 Tage), dataset=noaa_ghcnd (4.6 Tage),
dataset=tiger_place (1.2 Tage), dataset=tiger_tract (6.9 Tage).
Erlaubt: 1.0 Tage.
```

Nichts gebaut. Mit dreissig Tagen: sieben Stufen in zwei Sekunden.

**Warum acht Tage im Datenlauf.** Wochentakt plus Reserve, NOAAs vier Tage
Nachlauf eingeschlossen. Eine Quelle, die eine Woche lang nichts Neues
liefert, lässt den Montagslauf rot werden.

**Was weiterhin fehlt, und jetzt ehrlich so heisst.** Kapitel 9 sagte „keine
Alarmierung und keine Freshness-Kontrolle". Die zweite gibt es jetzt; die
erste nicht: Der Lauf wird rot, aber niemand wird angerufen. Wer es erfahren
will, muss auf *Actions* sehen.

**Zahlen.** 722 → **729 Tests**.

**Nachlesen.** `src/crime/orchestration/run_all.py` · PR #63

---

## 13.09.2026 · Ein Manifest-Leser statt elf (#62)

**Was.** `src/crime/manifeste/`: `fertige_laeufe()` und `tabellen()`, dazu
`Lauf` und `Tabelle`, die die je Quelle verschieden benannten Schlüssel
auflösen — `run_id`/`pipeline_run_id`, `completed_at_utc`/`finished_at`,
`row_count`/`downloaded_count`. Zehn Stellen lesen jetzt darüber. Punkt 5 der
Schwachstellenliste.

**Warum.** „Manifeste einsammeln" war an **elf Stellen** implementiert, jede
ein wenig anders: sieben kannten nur `complete`, Detroits Leser nur
`SUCCESS`, der Controller beide; drei übersprangen versteckte
`.part`-Verzeichnisse, die übrigen nicht; die Ingestion warf bei kaputtem
JSON, der Controller warnte. Als der Controller entstand, musste er jede
dieser Eigenheiten einzeln nachvollziehen — und **vier der elf Stellen
stammten vom selben Tag.**

**Was je Aufrufer verschieden bleibt, ist ein Parameter.** Das Glob-Muster.
Der Fehlertyp — die Ingestion sagt `IngestionError`, Silver `TransformError`,
und ihre Tests hängen an diesen Typen. Und ob ein kaputtes Manifest wirft oder
nur warnt: Für eine Pipeline ist es ein Fehler in der eigenen Schicht, für den
Controller, der nur inventarisiert, eine Warnung.

**Was bewusst nicht hineingehört.** Detroits `validate_manifest` ist kein
Leser, sondern ein Zulassungstor mit Prüfsummen, Zeilenzahlen und
Schema-Fingerabdruck. Es prüft, ob ein Lauf *gilt*; der Leser findet nur, ob
er *fertig* ist. Und `serving.discover()` globbt Parquet-Dateien, keine
Manifeste.

**Der Beleg, dass es gegriffen hat.** Nach dem Austausch war **jeder
funktionale Test auf Anhieb grün** — Ingestion, Silver, Controller,
Feldkatalog. Ruff meldete genau eines: `read_manifest` in
`build_crime_offense` war jetzt ungenutzt, weil es der alte Leser war. Und
`read_manifest_file`, Detroits Sonderweg, hatte keinen Aufrufer mehr —
entfernt.

**Eine Lehre für die eigene Kette.** Der erste Versuch, diesen Eintrag zu
schreiben, scheiterte an einem `„…"`-Zitat, das einen Python-String zu früh
schloss — und der Pull Request ging trotzdem hinaus, weil `pytest | tail` den
roten Exit-Code verschluckte. Seither läuft die Kette mit `pipefail`.

**Zahlen.** 708 → **722 Tests**; 14 neue halten fest, was elf Stellen je für
sich richtig oder falsch machten.

**Nachlesen.** `src/crime/manifeste/__init__.py` · PR #62

---

## 13.09.2026 · Die Notebooks laufen im Datenlauf — und Notebook 32 war kaputt (#61)

**Was.** Der Datenlauf führt nach dem Bau die sechs Notebooks aus, die Zahlen
belegen: 03, 13, 31, 32, 33, 34. Mit Ausgaben als Artefakt. Punkt 4 der
Schwachstellenliste.

**Warum — und der Beweis kam vor dem Bau.** Beim lokalen Probelauf der sechs
fiel **Notebook 32** sofort: *„Kein Detroit-Bronze-Lauf"*, obwohl zwei da
lagen. Es suchte noch unter `bronze/detroit/` — dem Pfad von vor #39, der seit
gestern `city=detroit/` heisst. **Einen Tag lang still kaputt**, und niemand
hat es gemerkt, weil es niemand ausführte. Diese Notebooks sind die Belege der
Abgabe; ein Beleg, der nicht mehr läuft, ist keiner. Genau das hatte die
Analyse als Risiko benannt, und genau so ist es eingetreten.

**Die Linie.** Notebooks, die **Zahlen belegen**, laufen. Notebooks, die
**laden** (01, 02, 11, 12, 21, 22), laufen nicht — sie würden im Lauf
zusätzliche Bronze-Läufe erzeugen. Ein Formtest hält fest, dass jedes Notebook
im Repository auf einer der beiden Listen steht: Ein neues muss eingeordnet
werden, es kann nicht unbemerkt dazukommen.

**Warum im Datenlauf und nicht auf Pull Requests.** Sie brauchen `data/`.
Ohne gebaute Schichten haben sie nichts zu belegen.

**Was dazukam.** `nbconvert` und `ipykernel` als Dev-Abhängigkeiten; das
Lockfile aus einer frischen Installation neu eingefroren, jetzt 68 Pakete.

**Zahlen.** 705 → **708 Tests**. Lokal laufen alle sechs Notebooks in unter
40 Sekunden zusammen.

**Nachlesen.** `.github/workflows/datenlauf.yml` · PR #61

---

## 13.09.2026 · Ein wöchentlicher Datenlauf, damit die Wächter nicht nur lokal laufen (#60)

**Was.** `.github/workflows/datenlauf.yml`: montags 06:00 UTC und von Hand.
Lädt alle fünf Quellen, fährt den Controller, und lässt dann die **ganze**
Suite laufen — die 40 datengebundenen Tests eingeschlossen. Punkt 3 der
Schwachstellenliste.

**Warum.** `tests.yml` prüft auf jedem Pull Request 665 von 705 Tests. Die 40
übrigen brauchen gebaute Daten, und das sind ausgerechnet die Wächter: Zahlen
in den Abgabedokumenten gegen die Parquet-Dateien, die Einwohnerprobe, „kein
Delikt in der falschen Stadt". Alles, was am 12.9. an Absicherung entstand,
hatte einen blinden Fleck — **es lief nur, wenn jemand lokal `pytest`
tippte.** CI bewies den Code, nicht die Daten.

**Was ein rotes Ergebnis bedeutet.** Das ist der Kern, und er ist kein
Mangel: Die Quellen bewegen sich — Detroit ändert Einträge noch Jahre nach
der Tat, Chicago liefert Deltas. Wenn ein frischer Lauf andere Zahlen baut als
die in `ln1_konzept.md`, sind die Dokumente gegenüber der Quelle veraltet.
Genau das soll jemand erfahren, **bevor** er die alte Zahl auf eine Folie
setzt. Rot heisst: *„der dokumentierte Stand und die Quelle sind auseinander"*
— der Freshness-Alarm, den es bisher nicht gab.

**Was der Lauf braucht.** `CENSUS_API_KEY` als Repository-Secret. Ohne ihn
antwortet die Census-API mit HTTP 200 und einer HTML-Seite; der erste Schritt
prüft das Secret deshalb vorab und sagt, was fehlt — statt nach zwanzig
Minuten Ingestion bei Stufe 5 von 13 zu sterben. **Das Secret kann nur ein
Repository-Inhaber setzen; bis zum ersten grünen Lauf ist der Workflow eine
Einrichtung, kein Nachweis.** Tabelle 5.3 sagt es so.

**Was er nicht tut.** Daten committen. `data/` bleibt ausgeschlossen; was
bleibt, ist das Gesamtmanifest als Artefakt — auch bei Rot, gerade dann.

**Sieben Formtests** halten fest: Zeitplan und Handstart, nicht auf Pull
Requests, Controller vor den Tests, Secret vor der Strecke, Manifest auch bei
Rot, kein `git commit`.

**Zahlen.** 698 → **705 Tests**.

**Nachlesen.** `.github/workflows/datenlauf.yml` · PR #60

---

## 13.09.2026 · Die Unterströmungen gegen das Projekt geprüft — und drei Zeilen Werkzeug (#59)

**Was.** Tabelle 5.3 neu geschrieben und mit einem Wächter versehen; `ruff`,
ein Lockfile und Windows in der CI-Matrix. Punkte 1 und 2 der
Schwachstellenliste vom 13.9.

**Warum die Tabelle einen Wächter braucht.** Sie war **dreimal** veraltet,
während die Arbeit lief, die sie beschreibt: ein Feldkatalog als Lücke, den es
seit #57 gab; eine Orchestrierung als „bewusst offen", die seit #58 gebaut war;
eine leere Lücken-Spalte bei Software Engineering, wo kein Linter und kein
Lockfile existierten. Dieselbe Drift wie bei den Zahlen — nur in Worten.

Wörter lassen sich nicht gegen Parquet halten, aber jede Zeile behauptet oder
vermisst etwas, das als **Datei** existiert oder nicht. `test_unterstroemungen.py`
prüft: Was *Umsetzung* nennt, muss es geben; was *Lücke* nennt, darf es nicht
geben; und die Testzahl stimmt — eine dritte Stelle neben README und dieser
Datei.

**Was jetzt in der Tabelle steht — ehrlich.** Die grösste Lücke ist neu
benannt: **Die 40 datengebundenen Wächter laufen nur lokal.** CI beweist den
Code, nicht die Daten. Dazu: niemand ist für einen Datensatz verantwortlich,
keine Aufbewahrungsregel, keine Zeitplanung, die Notebooks laufen nicht in CI.

**Drei Zeilen Werkzeug.**

| | Was | Was es sofort fand |
| --- | --- | --- |
| `ruff` | Pyflakes plus `raise … from`; bewusst schmal, keine Stilregeln | **12 echte Funde**: 7 ungenutzte Importe, 3 `raise` ohne `from` in Chicagos Ingestion (verschluckt die Ursache), 8 Semikolon-Einzeiler — und einen Einzeiler-Import im Wächter selbst, noch bevor der lief |
| `requirements.lock` | exakte Versionen aus einer frischen Installation | die Drift war real: der Rechner hatte `numpy 2.5.2`, der frische Klon `2.5.3` |
| Windows in CI | `windows-latest` × Python 3.11 / 3.13 | Artan entwickelt darauf — eine Anleitung mit PowerShell und ein CI, das sie nie ausführt, widersprechen sich |

Importsortierung und `zip(strict=)` sind **nicht** aufgenommen: rund 60
Änderungen ohne einen gefangenen Fehler.

**Was erst die vier CI-Runden gezeigt haben.** Der erste Lauf war dreimal
rot, und jeder Fehler war eine eigene Lehre:

| Fund | Lehre |
| --- | --- |
| `numpy==2.5.3` verlangt Python ≥ 3.12 — beide 3.11-Jobs scheiterten an der Installation | **Ein Lockfile gilt je Interpreter.** 3.13 installiert aus dem Lock, 3.11 aus den Bereichen — und prüft damit, dass „3.11 oder neuer" noch stimmt |
| Windows 3.11 meldete *„No module named pytest"* statt des Installationsfehlers | **PowerShell bricht bei gescheitertem `pip` nicht ab.** Der Schritt läuft jetzt unter `bash` mit `set -e` |
| beide PDF-Werkzeuge trennen bewusst auf `\n` (Seitenvorschub), liessen unter Windows aber `\r` an jeder Zeile | echter Portabilitätsfehler, behoben — Artan hätte ihn auf seinem Rechner ebenso getroffen |
| auch danach: *„Code ohne Kategorie: Arson"* — Windows' `pdftotext` ist ein anderer Poppler-Build und setzt `-layout` anders | **Die drei PDF-Reproduktionen sind gegen `poppler-utils` unter Linux definiert** und überspringen sich unter Windows mit genau dieser Begründung, statt den Regex aufzuweichen |

Eine eigene Aussage musste ich dabei zurücknehmen: „die beiden MICR-Tests
bestanden unter Windows" — sie waren im ersten Lauf ebenfalls rot, mein
Log-Filter hatte nur den letzten Fehler gezeigt. Und eine Beobachtung bleibt
unerklärt: Das MICR-Werkzeug schreibt sein *FEHLER* nachweislich auf stderr,
CI sah trotzdem ein leeres stderr. Die Zusicherung zeigt deshalb künftig auch
stdout.

**Zahlen.** 694 → **698 Tests**; im frischen Linux-Klon 658, unter Windows
drei weniger.

**Nachlesen.** `docs/ln1_konzept.md` 5.3 · `tests/test_unterstroemungen.py` · PR #59

---

## 12.09.2026 · Ein Run-Controller, und drei Lücken, die er aufgedeckt hat (#58)

**Was.** `python -m orchestration.run_all` fährt Ingestion, Silver, Gold und
Serving in der richtigen Reihenfolge und schreibt ein Gesamtmanifest.

**Warum jetzt.** Die Annahme, die den Controller lange nach hinten schob, war
falsch: *„ein Jahrgang, einmal geladen, danach stabil."* **Die Quellen bewegen
sich dauernd** — Chicago und Detroit ändern Einträge noch Jahre nach der Tat;
Notebook 13 misst 10 umklassierte Delikte in 20 Stunden und 54,6 % des
Jahrgangs, die mehr als ein Jahr nach der Tat noch angefasst wurden. Damit ist
*„auf welchem Stand beruht diese Zahl?"* keine Formalie.

### Was er tut

| | |
| --- | --- |
| Reihenfolge | 13 Stufen, seriell. `tract` vor `crime_offense`, **beide** TIGER-Auslieferungen, Gold nach Silver |
| Abbruch | bei der ersten gescheiterten Stufe — jede weitere baute sonst auf einem halben Stand |
| Herkunft | `data/pipeline_run.json` nennt **jeden** Bronze-Lauf, auf dem das Ergebnis ruht |
| Fingerabdruck | ein Hash über die Eingaben. Zwei Läufe auf demselben Stand tragen denselben |
| Aktualität | wann jede der sechs Quellen zuletzt geladen wurde |

`--ohne-ingestion` leitet nur neu ab, ohne die Quellen anzufassen — **2
Sekunden** für Silver, Gold und Serving zusammen. `--trocken` zeigt den Plan.

### Was er bewusst nicht tut

Keine Prozesssperre: Ingestion-Läufe sind unveränderlich, Silver und Gold
werden atomar umbenannt — schlimmstenfalls gewinnt der zweite Lauf, und der
schreibt denselben Stand. Keine Wiederaufnahme: Jede Stufe ist idempotent und
die Strecke läuft in Minuten; „nochmal starten" löst dasselbe billiger als ein
Zustandsautomat, den niemand testet.

### Drei Lücken, die er aufgedeckt hat

Ein Controller, der alle Manifeste einsammelt, stolpert über jede
Uneinheitlichkeit:

| Lücke | Behoben |
| --- | --- |
| `silver/crime_offense` hatte als **einziges** Manifest keinen `status` | ergänzt — ausgerechnet die Tabelle, die den Vergleich trägt, sagte nicht, ob ihr Bau durchlief |
| dieselbe Tabelle hatte **keine `row_count`** — die Zahl stand nur je Stadt verschachtelt | ergänzt, wie bei jeder anderen Tabelle |
| **zwei Statusvokabulare**: acht Module schreiben `complete`, Detroit `SUCCESS`; dazu `completed_at_utc` gegen `finished_at` | der Controller nimmt beide und sagt an einer Stelle, warum |

Das dritte habe ich **nicht** vereinheitlicht: Es würde jedes bereits
geschriebene Manifest ungültig machen, für einen kosmetischen Gewinn.

**Zahlen.** 681 → **694 Tests**; im frischen Klon laufen 654 davon.

**Nachlesen.** `src/crime/orchestration/` · PR #58

---

## 12.09.2026 · Ein Feldkatalog, der nicht veralten kann (#57)

**Was.** `docs/feldkatalog.md` — **131 Spalten in 9 Tabellen**, je mit Typ und
Bedeutung. Dazu das Werkzeug, das ihn erzeugt, und vier Tests, die ihn
vollständig halten.

**Warum.** Kapitel 9 nannte als Grenze: *„Kein Feldkatalog. Die Bedeutung der
Felder steht in den Modul-Docstrings und Manifesten, aber nicht an einer Stelle
zusammen."* Das war die letzte offene Umsetzungs-Grenze.

**Warum erzeugt und nicht geschrieben.** Ein Feldkatalog ist genau die Sorte
Dokument, die still veraltet — und in diesem Projekt ist das mit Zahlen schon
**zweimal** passiert. Spaltennamen und Typen kommen deshalb aus den
**Manifesten** der gebauten Tabellen; sie stimmen per Konstruktion. Von Hand
gepflegt wird nur, was sich nicht ableiten lässt: die Bedeutung.

**Wie eine neue Spalte dazukommt.** Der Lauf **scheitert** und nennt sie:

```
1 Spalten ohne Beschreibung:
  gold/fact_offense.geo_status
```

Der Umweg ist Absicht — wer eine Spalte hinzufügt, soll einen Satz darüber
schreiben müssen. Gegenprobe gemacht.

**Vier Tests** halten fest: jede gebaute Spalte hat eine Beschreibung, keine
Beschreibung zeigt ins Leere, jede Spalte steht auch im Dokument (sonst wäre
es nicht neu erzeugt worden), und ein zweiter Lauf liefert dieselbe Datei —
dasselbe Verfahren wie bei den drei Crosswalk-Werkzeugen.

**Ein Fund beim Bauen.** Weil der Katalog das Korn aus den Manifesten liest,
fiel auf, dass `silver/crime_offense` dort noch **„ein Delikt"** stand. Seit
dem Tatkorn-Umbau ist eine Zeile eine **Anklage**. Das Korn ist die Aussage,
die eine Tabelle über sich selbst macht — jetzt lautet sie *„eine Anklage; je
Tat ist eine Zeile mit `counts` markiert"*, und ein Test hält sie fest.

**Zahlen.** 673 → **681 Tests**; im frischen Klon laufen 641 davon.

**Nachlesen.** `docs/feldkatalog.md` · PR #57

---

## 12.09.2026 · Der räumliche Join ist jetzt unabhängig geprüft (#56)

**Was.** Notebook 34 hat einen Abschnitt 3.2: die Stadtzuordnung gegen eine
zweite, unabhängige Referenz gehalten — und die 6'445 Fälle ohne
Stadtzuordnung nach Ursache klassifiziert.

**Warum.** Kapitel 9 nannte als Grenze: *„Der räumliche Join ist nicht
unabhängig validiert."* Der Grund war H7 — Detroits eigene
`census_block_2020_geoid` widerspricht Detroits eigenen Koordinaten und taugt
nicht als Referenz. Die zweite Referenz lag aber die ganze Zeit im Projekt:
**`silver/place`, die Stadtgrenze selbst.** Die Mehrheitsregel geht den Umweg
über den Tract; denselben Punkt kann man **direkt** gegen die Ortsgrenze
halten. Andere Geometrie, andere Operation, dieselbe Frage.

### Das Ergebnis

| Mehrheitsregel | direkte Ortsgrenze | Fälle |
| --- | --- | ---: |
| chicago | chicago | 251'515 |
| detroit | detroit | 84'658 |
| (keine) | chicago | **5'249** |
| (keine) | ausserhalb | 1'185 |
| (keine) | detroit | 12 |
| chicago | ausserhalb | **1** |

**Kein einziger Fall wird der falschen Stadt zugeordnet.** Keine Zeile sagt
*Chicago* per Regel und *Detroit* per Ortsgrenze oder umgekehrt. Das ist die
Zusage, auf der jeder Städtevergleich ruht, und sie ist damit bestätigt. Ein
Test hält sie fest.

Die Abweichungen liegen **alle in einer Richtung**: Die Regel schliesst aus,
was drin ist. Genau **ein** Fall von 251'516 wird fälschlich eingeschlossen.

### Die 6'445, klassifiziert

| | Chicago | Detroit |
| --- | ---: | ---: |
| in der meldenden Stadt (Tract gehört der Nachbargemeinde) | 5'249 | 12 |
| in einer Nachbargemeinde (Oak Park, Evanston, Warren …) | 716 | 415 |
| in keiner Gemeinde (nicht eingemeindet) | 42 | 11 |

Die mittlere Gruppe gehört **zu Recht** nicht in den Zähler — dort hat die
Stadtpolizei jenseits der Stadtgrenze erfasst. Die erste ist ein Fehler der
**Regel**, nicht der Daten.

### Und die Rate? Sie ist verzerrt — messbar

**Die Randtracts sind überdurchschnittlich deliktdicht.** Die 5'249 Chicagoer
Fälle sitzen auf rund 23'100 anteiligen Einwohnern: **227 Delikte je 1'000**
gegen 94,5 im Stadtschnitt. Plausibel — Gewerbestreifen, Verkehrsachsen,
Flughafenumland, wo viele Menschen sind und wenige wohnen.

| Stadt | Delikte | Einwohner | Rate |
| --- | ---: | ---: | ---: |
| Chicago, Mehrheitsregel | 251'516 | 2'661'953 | **94,5** |
| Chicago, mit den Grenzfällen | 256'765 | 2'685'096 | **95,6** |
| Detroit | 84'658 | 638'635 | **132,6** (unverändert) |

**Für die Präsentation.** Der Abstand schrumpft leicht: 132,6 gegen 94,5 sind
40 % mehr, gegen 95,6 noch 39 %. Die Aussage bleibt, ihre Grösse verschiebt
sich um gut einen Prozentpunkt — und das ist jetzt **gemessen statt unbekannt**.

**Warum die Regel trotzdem bleibt.** Eine Zuordnung je Punkt machte den Zähler
genauer und den Nenner unmöglich: Einwohnerzahlen gibt es nur je Tract. Man
bekäme eine exakte Zahl oben und eine geschätzte unten — schlechter als zwei
Zahlen, die derselben Regel folgen.

**Zahlen.** 672 → **673 Tests**.

**Nachlesen.** `notebooks/34_gold_sternschema.ipynb` Abschnitt 3.2 · PR #56

---

## 12.09.2026 · `mapping_status` und `geo_status`, und ein Publish-Gate (#55)

**Was.** Zwei neue Spalten und eine Schwelle, unter der Gold nicht
veröffentlicht wird. Aus der Schwachstellenanalyse, Massnahme 1 und 3.

**Warum.** Drei bekannte Schwächen standen bisher nur in der Dokumentation:
die 90Z-Auffangzuordnungen, die Randfälle ausserhalb der Stadtgrenze, die
fehlenden Koordinaten. Jede Auswertung musste sie selbst herleiten — und
konnte sie ebenso gut vergessen. Als Spalten sind sie **abfragbar**.

### `mapping_status` — darf ich diese Zeile vergleichen?

`nibrs_match` sagt, *woher* eine Zuordnung stammt. `mapping_status` fasst das
zu der Frage zusammen, die eine Auswertung stellt:

| Wert | Bedeutung | Chicago | Detroit |
| --- | --- | ---: | ---: |
| `exact` | ein amtliches Dokument bildet den Code so ab | 95,61 % | 94,65 % |
| `ambiguous` | **wir** haben entschieden, weil die Quellen auseinandergingen | 1,43 % | 1,63 % |
| `fallback_90Z` | gültiger Code, aber der Auffang — für einen Deliktvergleich wertlos | 2,97 % | 3,72 % |
| `unmapped` | kein Code | 3 Zeilen | 0 |

**Die Kategorie `ambiguous` ist der eigentliche Gewinn.** Dahinter stecken 17
IUCR-Codes, bei denen Chicagos Einordnung und NIBRS auseinandergehen — Chicago
führt `0760` als *Burglary from Motor Vehicle*, NIBRS zählt das als `23F Theft
from Motor Vehicle`. Beides vertretbar, aber es ist eine **Entscheidung und
keine Ableitung**. Dasselbe gilt für Detroits drei Codes, die wir über die
File-Class-Angabe aufgelöst haben. Bisher sahen diese 5'340 Zeilen aus wie
jede andere.

### `geo_status` — warum eine Zeile in einer Tract-Auswertung fehlt

| Wert | Zeilen |
| --- | ---: |
| `inside_city` | 336'174 |
| `outside_city` | 6'445 |
| `missing_coordinate` | 1'997 |
| `no_tract` | 1 |

`located` sagte bisher nur *dass* eine Zeile fehlt. Der Unterschied zählt: Ohne
Koordinate hat die **Quelle** nichts geliefert, ausserhalb der Stadt hat
**unsere Mehrheitsregel** entschieden. Das erste ist eine Lücke, das zweite
eine Entscheidung — eine Auswertung darf sie nicht in einen Topf werfen.

Die Spalte entsteht in **Gold** und nicht in Silver: Die vierte Stufe braucht
die Stadtgrenze, und die kennt erst `dim_tract`.

### Das Publish-Gate

Gold wird nur gebaut, wenn die Abdeckung trägt. Zwei Prüfungen:

* **Ohne Spielraum:** Kommt ein Statuswert vor, den der Code nicht kennt, hat
  jemand die Einstufung geändert — der Bau bleibt stehen. Dasselbe in Silver
  für eine unbekannte Herkunft in einem Crosswalk.
* **Mit Spielraum:** `inside_city` ≥ 90 %, `exact` ≥ 85 %, `unmapped` ≤ 1 %.

**Die Schwellen sind Böden, keine Ziele.** Gemessen liegen die Werte bei
97,55 %, 95,49 % und 0,0009 %. Der Abstand ist Absicht: Das Gate soll einen
*Einsturz* abfangen — einen gebrochenen räumlichen Join, einen Crosswalk, der
ins Leere läuft —, nicht die normale Bewegung der Quelle. Ein eng gezogenes
Gate wäre schlimmer als keines: Es würde bei jeder Datenbewegung rot, und die
erste Reaktion wäre, es hochzusetzen statt hinzusehen. Ein Test hält fest,
dass mindestens fünf Prozentpunkte Luft bleiben.

**Messen und Entscheiden sind getrennt.** `abdeckung()` misst und schreibt ins
Manifest, `pruefe_gate()` entscheidet und wird nur vom Bau gerufen. Sonst
hätte eine Testfixture mit zwei Zeilen das Gate gerissen — sie hat
naturgemäss schräge Anteile.

**Für die Präsentation.** Jede Grafik kann jetzt die Abdeckung danebenstellen,
ohne sie neu herzuleiten. Und die Frage *„sind die 3 % auf 90Z vergleichbar?"*
hat eine Spalte statt einer Fussnote.

**Zahlen.** 662 → **672 Tests**. An den Daten ändert sich nichts; die beiden
Spalten kommen dazu.

**Nachlesen.** `MAPPING_STATUS` in `build_crime_offense.py`, `GATE_MINDESTENS`
in `gold_pipeline/__init__.py` · PR #55

---

## 12.09.2026 · CI — die Tests laufen jetzt auch ohne uns (#54)

**Was.** `.github/workflows/tests.yml`: die Suite auf jedem Pull Request und auf
`main`, unter Python **3.11 und 3.13**. Dazu sieben veraltete Statuszeilen in
`leistungsnachweise.md` nachgezogen.

**Warum.** Bis heute liefen die Tests nur, wenn jemand daran dachte. **Zweimal**
ist dabei eine Zahl in den Abgabedokumenten veraltet, ohne dass etwas rot wurde
— gefunden hat es beide Male ein Zufall. Seit es Wächter für diese Zahlen gibt,
müssen sie auch automatisch laufen.

**Was CI prüft — und was nicht.** In einem frischen Klon laufen **628 der 662
Tests**. Die übrigen 34 überspringen sich selbst, weil sie gebaute Daten
brauchen und `data/` nicht versioniert ist. Das ist eine ehrliche Grenze: Die
Zahlen *gegen die Parquet-Dateien* prüft nur ein lokaler Lauf. Was in CI läuft,
ist trotzdem das Wesentliche — die Reproduzierbarkeit der Crosswalks aus den
amtlichen PDFs, die Form der Dokumente, und **beide Wächter über die Testzahl**.

**Ein Fund beim Proben.** Der Probelauf in einem frischen Klon zeigte, dass
`openpyxl` **nirgends deklariert** war. Lokal ist es installiert, in CI wäre es
das nicht — und damit hätten sich **sechs Tests stillschweigend übersprungen**:
genau die, die die 81 NIBRS-Bezeichnungen gegen Illinois' IEPD-Arbeitsmappe
halten, also gegen die *zweite* Quelle. Die Codeliste hätte in CI wieder nur
eine Quelle gehabt. Jetzt steht `openpyxl` in den Testabhängigkeiten: **622 →
628** Tests im frischen Klon.

**Die Matrix ist kein Selbstzweck.** Das README sagt „Python 3.11 oder neuer".
Mit zwei Versionen im Lauf ist das eine geprüfte Aussage statt einer
Behauptung.

**Sieben Statuszeilen nachgezogen.**

| Stand da | Tatsächlich |
| --- | --- |
| Storage „nicht evaluiert" | Notebook 31 misst, Kapitel 7 schreibt es aus |
| „Silver ist leer" | vier Tabellen, 347'957 Zeilen |
| „für Chicago fertig" | beide Städte, seit Notebook 13 |
| „Detroit-Quellnotebook fehlt" | Notebook 11 |
| „Bronze-Format ist offen" | Parquet, Absprache 4.1 |
| Arbeitsteilung „verschoben" | geregelt am 12.9. |
| Absprache 4.2 „Entscheid: Hängt von 4.1 ab" | Variante A, umgesetzt in PR #39 |

**Der erste Lauf fiel durch — und das war nützlich.** `pdftotext` fehlt auf
`ubuntu-latest`. Mein Probelauf hatte das nicht gezeigt, weil er auf dem Mac
lief, wo poppler installiert ist: **Ein frischer Klon allein ist keine treue
CI-Simulation, die Systemwerkzeuge kommen vom Host.** Dabei kam noch eine
Ungleichbehandlung heraus — zwei Tests übersprangen sich bei fehlendem
`pdftotext` sauber, zwei andere fielen rot. Jetzt teilen sie sich eine
Bedingung, und CI installiert `poppler-utils`, damit die Reproduzierbarkeit
der Crosswalks dort wirklich geprüft wird statt übersprungen.

**Nachgemessen statt geschätzt:** **628 von 662** Tests laufen im CI-Lauf, 34
überspringen sich mangels `data/`. Beide Matrix-Jobs grün in je 1 min 50 s.

**Nachlesen.** `.github/workflows/tests.yml` · PR #54

---

## 12.09.2026 · Ein Widerspruch im Konzept, und ein Reproduktionsweg, der nicht lief (#53)

**Was.** Aus einer externen Schwachstellenanalyse: zwei Befunde geprüft und
behoben, plus die Herkunft von `dim_offense`.

### Der Widerspruch

Kapitel 5.2 sagte unter *Was ausdrücklich nicht geliefert wird*:

> **Keine zeilenweisen Falldaten.** Gold ist aggregiert; wer einzelne Fälle
> braucht, geht auf Silver.

`fact_offense` führt `offense_id`, `occurred_at_local`, `latitude`,
`longitude` — **eine Zeile je Tat**. Der Satz war falsch, und er widersprach
der eigenen Kernbegründung: Notebook 34 und die Erklärseite argumentieren
ausführlich *„Gold behält deshalb das Korn"*. Ein Überbleibsel des
Würfel-Entwurfs, beim Umstieg auf das Sternschema nie nachgezogen.

**Warum das mehr wiegt als eine veraltete Zahl.** Eine falsche Zahl ist ein
Fehler; ein Widerspruch zwischen zwei Kapiteln desselben Dokuments ist eine
Einladung zur Nachfrage — ein Prüfer liest 5.2 und öffnet `fact_offense`.

Der Abschnitt sagt jetzt, was tatsächlich gilt: **keine vorberechneten
Aggregate**, und was ein Dashboard zeigt, ist eine engere Auswahl als Gold —
Aggregate je Tract und Zeitraum, ohne Identifikatoren und Punktkoordinaten.
Die alte Fassung steht als Korrekturhinweis dabei, statt spurlos zu
verschwinden.

### Der Reproduktionsweg

Kapitel 10 nachgespielt. Drei Fehler:

| Stand da | Problem |
| --- | --- |
| `extract_detroit --year 2024` | **gibt es nicht** — der Aufruf ist `--mode full --years 2024` |
| `download_tiger` ohne `--auslieferung` | lädt nur Tracts. Ohne `place` bekommt `dim_tract` **keine Stadtzuordnung** — und das scheitert nicht, es liefert still ein Gold ohne Städte |
| Silver mit zwei von vier Tabellen | `build_place` und `build_crime_offense` fehlten, Gold und Serving ganz |

Jetzt stehen alle 15 Befehle da, und **jeder ist nachgeprüft**: `--help` läuft
bei allen durch. Ein Reproduktionsabschnitt, der nicht läuft, ist in einer
Abgabe schlimmer als keiner — er behauptet Reproduzierbarkeit.

### Die Herkunft von `dim_offense`

Ihr `derived_from` war **leer** — ausgerechnet bei der Dimension, die
entscheidet, was in beiden Städten als welches Delikt zählt. Die übrigen vier
Gold-Tabellen nannten ihre Silver-Quellen korrekt; diese fiel durch, weil sie
nicht aus Silver kommt, sondern aus zwei Dateien unter `config/`. `Quelle`
trägt jetzt eine Schicht, und das Manifest nennt sie.

**Was aus der Analyse *nicht* übernommen wurde.** Der Befund *„Detroit hat
keinen automatisch fortgeschriebenen Wasserstand"* ist keine Lücke, sondern
eine gemessene Entscheidung: 54,6 % des Jahrgangs wurden mehr als ein Jahr nach
der Tat noch geändert, ein Wasserstand nach Tatdatum verpasst genau diese
Korrekturen. Ein voller Snapshot dauert 97 Sekunden.

**Zahlen.** 660 → **662 Tests**. An den Daten ändert sich nichts.

**Nachlesen.** `docs/ln1_konzept.md` 5.2 und 10 · PR #53

---

## 12.09.2026 · Die Tract-Umrisse als GeoJSON, für eine Karte (#52)

**Was.** `python -m serving.export_geojson` schreibt
`data/serving/tracts.geojson` — die **1'055 Tract-Umrisse** der beiden Städte,
0,55 MB.

**Warum.** Eine Choroplethenkarte färbt Flächen ein, braucht also Polygone.
`gold/dim_tract` führt aber nur **Zentroide**; die Umrisse liegen in
`silver/tract` als WKB, ein Format, das kein Browser liest. Das war die Lücke
zwischen dem, was gebaut ist, und dem, was ein Dashboard bräuchte.

**Warum die Geometrie nicht nach Gold wandert.** `dim_tract` deckt beide
Countys ab, nicht nur die Städte — mit Geometrie wäre die Dimension **26 MB
statt 0,4 MB**, und jedes `SELECT *` darauf schleppte sie mit. Gold soll klein
bleiben.

**Zahlen — die Vereinfachung ist gemessen, nicht geschätzt.**

| Toleranz | Datei | Fläche je Tract | Stadtfläche gesamt |
| --- | ---: | ---: | ---: |
| keine | 2,94 MB | – | – |
| **0,00002 (~2 m)** | **0,55 MB** | −0,0002 % | −0,011 % |
| 0,0001 (~11 m) | 0,42 MB | −0,0008 % | −0,055 % |
| 0,0005 (~56 m) | 0,37 MB | −0,0826 % | – |

Der ganze Gewinn liegt in den ersten zwei Metern. Die letzte Spalte misst die
**Vereinigung** aller Tracts einer Stadt und beantwortet damit die Frage, ob
zwischen Nachbarflächen Lücken aufreissen, wenn eine gemeinsame Grenze zweimal
unabhängig vereinfacht wird — 0,011 % entspricht einem Saum von Zentimetern.

**Keine Kennzahl in der Datei.** Je Fläche nur `geoid`, `city`, `tract_name`.
Wer einfärben will, verbindet über `geoid` mit `dim_tract` und `fact_offense`.
Die Einwohnerzahl mitzugeben wäre eine zweite Wahrheit, die nach einem
Gold-Neubau still den alten Nenner zeigt — derselbe Grund, aus dem die
Auswertungsdatenbank Sichten hält und keine Kopien.

**Für die Präsentation: was das Bild belegt.** Die 1'055 Flächen einmal
gezeichnet, bestätigen zwei Entscheidungen der Pipeline:

* **Detroit hat zwei Löcher** — Hamtramck und Highland Park, zwei
  eigenständige Städte, vollständig von Detroit umschlossen. 14 Tracts dort
  tragen keine Stadtzuordnung; die Mehrheitsregel hat sie korrekt
  ausgeschlossen. Wären sie dabei, wäre Detroits Nenner zu gross und die Rate
  zu niedrig.
* **Chicagos abgetrennter Block im Nordwesten** ist O'Hare. Tract 9800 hat dort
  **null Einwohner** — genau die Sorte Fläche, für die die Rate `NULL` ist und
  nicht null.

**Zahlen.** 649 → **660 Tests**.

**Nachlesen.** `src/crime/serving/export_geojson.py` · PR #52

---

## 12.09.2026 · Vier fehlende Einträge — und eine Regel, die sich widersprach (#51)

**Was.** Die Einträge zu **#25, #28, #31 und #37** nachgetragen, die Kopfregel
entwirrt, und ein Abschnitt *Bewusst ohne Eintrag* angelegt.

**Warum.** Auf die Frage, ob diese Datei nachgeführt sei, lautete die ehrliche
Antwort: **nein.** Vier gemergte Pull Requests hatten keinen Eintrag, und es
war kein Zufall, dass es ausgerechnet vier waren — im Kopf standen **zwei
Regeln, die sich widersprechen**:

> „Ein Eintrag je gemergtem Pull Request" · „Refactorings, Testarbeit und
> Aufräumen stehen deshalb bewusst **nicht** hier."

Beides zusammen geht nicht. Wo zwei Regeln gelten, gilt keine — und die Praxis
wurde uneinheitlich: #45 (Testarbeit) bekam einen Eintrag, #37 (ebenfalls
Testarbeit) nicht.

**Was gefehlt hat.**

| PR | Warum er hingehört |
| --- | --- |
| **#25** | der Zeitzonen-Fix: Detroits Jahresfenster war in UTC gezogen — 66 Fälle aus dem falschen Jahr, 56 fehlende vom Jahresende |
| **#28** | die ganze Auswertungsumgebung, samt der Messung Sichten gegen Kopie (0,3 MB gegen 45,1 MB) |
| **#31** | die NIBRS-Codeliste bekam eine zweite Quelle — vorher hätte ein Tippfehler beide Städte gleichzeitig verschoben |
| **#37** | aus „die Crosswalks sind reproduzierbar abgeleitet" wurde eine geprüfte Zusage statt einer Behauptung |

**Die neue Regel.** Ein Eintrag entsteht, wenn sich etwas ändert, das die Abgabe
**behauptet** — eine Zahl, eine Zusage, oder eine korrigierte Aussage in einem
Abgabedokument. Alles andere kommt unter *Bewusst ohne Eintrag*, mit
Begründung.

**Damit es nicht wieder passiert.** Zwei Tests: Die PR-Nummern müssen
**lückenlos** sein — jede ist entweder ein Eintrag oder ausgelassen —, und
keine darf beides sein. Der erste braucht kein Netz: Eine fehlende Nummer
fällt schon an der Lücke auf. Gegenprobe gemacht, `#27` aus der Liste
genommen: *„Diese Pull Requests sind weder Eintrag noch ausgelassen: [27]"*.

**Zahlen.** 647 → **649 Tests**.

**Nachlesen.** `tests/test_aenderungen.py` · PR #51

---

## 12.09.2026 · Das README überarbeitet (#49)

**Was.** Neu geschrieben: eine Erklärung, worum es im Projekt geht, die
Einrichtung, der vollständige Ladeweg aller fünf Quellen, die Fehlerbehebung
und die Tests. Von 484 auf 376 Zeilen — kürzer und trotzdem vollständiger.

**Warum.** Das README beschrieb Chicago und das Wetter ausführlich und
**Detroit, Gold und Serving gar nicht**. Wer danach vorging, kam bis Bronze und
dann nicht weiter. Drei Aussagen waren zudem überholt:

| Stand da | Richtig |
| --- | --- |
| „239 bestandene Tests" | **647** |
| `crime_offense` ○ offen, „drei Tabellen" | gebaut, **vier** Tabellen — `place` fehlte ganz |
| kein Wort zu Gold, Serving, Detroit-Ingestion | jetzt mit Befehl und Begründung |

**Die Lücke, die am meisten gekostet hätte.** `CENSUS_API_KEY` war **nirgends
erwähnt**, obwohl er für die ACS-Daten Pflicht ist — und die Census-API
antwortet ohne Schlüssel mit **HTTP 200** und einer HTML-Seite „Missing Key".
Wer dem README folgte, wäre an dieser Stelle ohne verständliche Meldung
steckengeblieben.

**Neu gegenüber vorher.** Der Ladeweg steht jetzt als Reihenfolge da — Ingestion
je Quelle, dann Silver in der richtigen Abfolge (`tract` vor `crime_offense`),
dann Gold und Serving mitsamt einer lauffähigen Beispielabfrage. Dazu sieben
neue Zeilen in der Fehlerbehebung: der fehlende Census-Schlüssel, `.env` aus
dem falschen Verzeichnis, fehlendes Detroit-Bronze, die alten NDJSON-Bestände
und die gesperrte DuckDB-Datei.

**Damit es nicht wieder veraltet.** `tests/test_abgabedokumente.py` prüft jetzt
auch das README: die fünf Zeilenzahlen, beide Raten und die Testzahl selbst.
Gegenprobe gemacht — eine Zahl auf den alten Stand gesetzt, der Test fällt mit
`assert 84648 == 84658`. **639 → 647 Tests**, die acht neuen sind diese Prüfung.

**Nachlesen.** `README.md` · PR #49

---

## 12.09.2026 · Die Erklärung zu Würfel und Stern auch als Markdown (#48)

**Was.** `docs/sternschema-und-wuerfel.md`, inhaltsgleich mit der HTML-Fassung,
plus die drei Diagramme als eigenständige Dateien unter `docs/bilder/`.

**Warum.** Die übrigen Dokumente in `docs/` sind Markdown; eine HTML-Datei
lässt sich im Repository weder überfliegen noch im Pull Request kommentieren.
GitHub stellt Markdown direkt dar, HTML nicht.

**Worauf dabei zu achten war.** Im HTML erben die Diagramme Farbe und Tokens
vom Dokument: `currentColor` für die Linien, `var(--signal)` für die
Hervorhebung. Als eigene Datei in einem `<img>` erbt eine Grafik **nichts** —
`currentColor` fiele auf Schwarz zurück und `var(--signal)` wäre schlicht
ungültig; die hervorgehobene Zelle wäre verschwunden. Jede der drei Dateien
trägt ihre Farben deshalb selbst, in einem `<style>`-Block mitsamt
`prefers-color-scheme` fürs dunkle Thema.

**Geprüft.** Alle sechs Verweise des Dokuments lösen auf, und jede SVG-Datei
rendert eigenständig — also ohne das HTML-Stylesheet ringsum.

**Nachlesen.** `docs/sternschema-und-wuerfel.md` · PR #48

---

## 12.09.2026 · Würfel und Sternschema werden erklärt, nicht vorausgesetzt (#47)

**Was.** Notebook 34 bekommt vor Abschnitt 1 einen Erklärteil mit drei
Diagrammen, und `docs/sternschema-und-wuerfel.html` fasst dasselbe als Seite
zusammen.

**Warum.** Das Notebook **mass** die Entscheidung, erklärte aber nie, was ein
Würfel und was ein Sternschema ist. Wer die Begriffe nicht schon kennt, liest
Messwerte ohne zu wissen, wofür. In einer Abgabe ist das die Stelle, an der
nachgefragt wird.

**Die drei Diagramme.**

| Diagramm | Was es zeigt |
| --- | --- |
| Der Würfel | die drei gewählten Achsen, eine hervorgehobene Zelle — und darunter, was in ihr nicht mehr steckt |
| Das Sternschema | `fact_offense` in der Mitte, vier Dimensionen aussen, jede Kante mit ihrem JOIN-Schlüssel |
| Die Kornleiter | vier Balken nach Zeilenzahl: Silver, Gold, und die zwei verworfenen Würfel |

**Zahlen — die Kornleiter ist gerechnet, nicht geschätzt.** Der verworfene
`fact_tract_month` hätte **95 219** Zeilen gehabt, `fact_city_day` **11 156**.
Damit lässt sich der Handel beziffern: Der Schritt von Silver zu Gold kostet
**3 340** Zeilen (Detroits Mehrfachanklagen), der Schritt zum Würfel **249 398**
— und mit ihnen jede Frage, die feiner ist als Monat und Deliktfamilie.

**Für die Präsentation.** Die Seite hat einen Abschnitt *„Wann ein Würfel
trotzdem richtig ist"*. Die Entscheidung gilt für **diese** Datenmenge, nicht
allgemein — bei zwei Grössenordnungen mehr kehrt sie sich um, und der Würfel
liesse sich aus dem Stern jederzeit nachbauen. Umgekehrt nicht. Das ist die
ehrlichere Fassung als „Sternschema ist besser".

**Nachlesen.** `notebooks/34_gold_sternschema.ipynb` · `docs/sternschema-und-wuerfel.html` · PR #47

---

## 12.09.2026 · Querverweise zwischen Silver und Gold (#46)

**Was.** Drei Verweise in `ln1_konzept.md`, damit beide Schichten
auffindbar sind, ohne den Aufbau zu ändern.

**Warum.** Silver steht in Kapitel 8 (Transformation), **Gold in 5.2**
(Serving). Das ist begründet — Gold entstand aus der Serving-Entscheidung, nicht
aus einer Qualitätsfrage. Wer aber die Schichten sucht, findet sie nicht
nebeneinander und schliesst im Zweifel, Gold sei nicht beschrieben. Genau diese
Frage kam auf.

**Wo.**

| Stelle | Verweis |
| --- | --- |
| Kapitel 8, vor 8.1 | Kasten: Gold ist in 5.2 beschrieben, die Reihenfolge bleibt Bronze → Silver → Gold → Serving, der Verzeichnisbaum steht in 7.4 |
| 5.2, beim Sternschema | Gold setzt auf `silver/crime_offense` auf und ordnet an, deutet aber nichts Neues — gedeutet wird in 8.2 |
| 5.1, Lebenszyklus-Tabelle | Zeile *Transformation* nennt Gold und sagt, dass es in 5.2 steht |

Beide Ankerlinks sind gegen die Überschriften geprüft, damit kein toter Verweis
entsteht — der wäre schlimmer als keiner.

**Nachlesen.** `docs/ln1_konzept.md` Kapitel 5.1, 5.2 und 8 · PR #46

---

## 12.09.2026 · Die Zahlen in den Abgabedokumenten werden jetzt bewacht (#45)

**Was.** `tests/test_abgabedokumente.py` — 14 Tests, die die Zahlen in
`ln1_konzept.md` und `projektabsprache.md` gegen die gebauten Parquet-Dateien
prüfen.

**Warum.** Der Neubau von Silver und Gold hat **fünf Zahlen stehen lassen**,
und alle Tests blieben grün, weil keiner diese Dateien ansieht. Gefunden wurden
sie erst auf die Frage hin, wo Silver und Gold eigentlich dokumentiert sind:

| Stelle | stand da | richtig |
| --- | ---: | ---: |
| Konzept 1, Detroits Korn | 85'335 Taten | **85'345** |
| Konzept 5.2, `fact_offense` | 344'607 | **344'617** |
| Konzept 5.2, Detroits Korn | 85'335 | **85'345** |
| Konzept 5.2, Detroits Rate | 84'648 · 132,5 | **84'658 · 132,6** |
| Absprache 5.2 | 344'607 | **344'617** |

Das ist die teuerste Art Fehler in einer Abgabe: Eine Zahl auf einer Folie
stimmt nicht mit der im Konzept überein, und niemand weiss mehr, welche gilt.
`AENDERUNGEN.md` war schon bewacht — die beiden Dokumente, aus denen die Abgabe
selbst entsteht, nicht.

**Was geprüft wird.** Die Zeilenzahlen aller vier Silver- und fünf
Gold-Tabellen, Detroits Korn (Anklagen zu Taten), beide Raten je 1'000
Einwohner samt Zähler und Nenner, und die H3-Tabelle in 8.5. **Nicht** geprüft
wird der Fliesstext: Er beschreibt Entscheidungen und soll sich nicht mit jedem
Ladelauf ändern. Fehlt `data/`, wird übersprungen statt rot.

Gegenprobe gemacht: Eine Zahl absichtlich auf den alten Stand gesetzt, der Test
fällt mit `assert 344607 == 344617`.

**Nebenbei.** Kapitel 11 „Wo was liegt" nannte den **Silver**-Aufbau, aber
nicht den Gold-Aufbau, und Notebook 03 (Datenqualität Chicago), aber nicht
Notebook 13. Beide ergänzt. Ausserdem im Docstring von `build_gold.py` derselbe
überholte Absatz wie in Notebook 34: `dim_offense` führt seit dem
Kategorien-Werkzeug 42 amtliche Kategorien.

**Zahlen.** 625 → **639 Tests**.

**Nachlesen.** `tests/test_abgabedokumente.py` · PR #45

---

## 12.09.2026 · Die Geo-Lücke beider Städte auf einer Achse (#44)

**Was.** Notebook 34 hat einen Abschnitt 5.2: Der Ausfall fehlender
Koordinaten, gemessen für beide Städte über `dim_offense.nibrs_category` statt
je Stadt über ihre Hauskategorien.

**Warum.** H1 war je Stadt vorgeprüft — Chicago in Notebook 03, Detroit in
Notebook 13. Nur stand die Frage dort in **unvergleichbaren** Kategorien:
Chicago kennt „Delikte an Kindern", Detroit „Family Offense". Ob dieselbe
Ursache wirkt, liess sich so nicht sagen. Genau dafür gibt es `dim_offense`.

**Zahlen.** Verglichen wird das Vielfache des jeweiligen Stadtschnitts (Chicago
verliert 0,67 %, Detroit 0,29 %):

| NIBRS-Kategorie | Chicago | Detroit |
| --- | ---: | ---: |
| Sex Offenses | 4,39 % · **6,5×** | 1,50 % · **5,1×** |
| Fraud Offenses | 3,48 % · **5,2×** | 0,19 % · 0,6× |
| Prostitution Offenses | 1,94 % · 2,9× | 0,33 % · 1,1× |

**Das Ergebnis ist geteilt — und das ist der Punkt.**

* **Sexualdelikte** fehlen in **beiden** Städten stark überproportional.
  Gleiche Richtung, vermutlich gleiche Ursache: die zurückgehaltene Adresse.
  Dieser Teil der Lücke verzerrt den Städtevergleich **nicht**.
* **Betrug** fehlt **nur** in Chicago — Faktor 18 zwischen den Städten.
  Plausibel ist Betrug ohne Tatort (Telefon, online), den Chicago mitführt und
  Detroits Vorfallsbericht so nicht kennt. Hier ist Chicagos Zahl die
  untererfasste.

**Für die Präsentation.** Der Vergleich der **Gesamtraten** trägt: 0,67 % gegen
0,29 % Ausfall verschieben keine Rangfolge. Ein Vergleich **je Delikttyp**
trägt bei Sexualdelikten, weil die Verzerrung gleichgerichtet ist — bei
**Betrug nicht**. Wer die Städte dort gegeneinanderstellt, muss die Abdeckung
danebenstellen.

**Eine frühere Aussage korrigiert.** In der Übergabe vom selben Tag stand, der
Geoausfall sei „in beiden Städten in denselben Kategorien verzerrt". Das war zu
stark: Es gilt für Sexualdelikte, nicht für Betrug. Die Messung oben ersetzt
die Aussage.

**In den Dokumenten korrigiert.** `leistungsnachweise.md`: die
Reihenfolge-Empfehlung unter Tabelle 5 ist eingelöst und sagt jetzt das
Ergebnis. `ln1_konzept.md`: H1 in Kapitel 3.3 und die Schwellenstelle in 3.4
stehen auf der gemeinsamen Achse statt auf zwei Hauskategorien. Ausserdem die
Grenze „Keine Familienbezeichnungen" in Notebook 34 — `dim_offense` führt seit
dem Kategorien-Werkzeug 42 amtliche Kategorien, die Familie ist nur noch ein
technisches Präfix.

**Nachlesen.** `notebooks/34_gold_sternschema.ipynb` Abschnitt 5.2 · PR #44

---

## 12.09.2026 · Der Stand in `leistungsnachweise.md` nachgezogen (#43)

**Was.** Acht Zeilen in den beiden Planungstabellen standen als offen, obwohl
sie erledigt sind. Jede ist vor der Änderung gegen die gebauten Daten geprüft
worden, nicht aus dem Gedächtnis abgehakt.

**Warum.** Es sind die Tabellen, aus denen die Abgabe den Projektstand liest.
Vier Zeilen „offen" bei fertiger Arbeit lesen sich wie ein Rückstand, den es
nicht gibt — und die daraus abgeleitete Summe („fünf Arbeitstage zu zweit")
war damit ebenfalls falsch.

**Zahlen — womit jede Zeile belegt ist.**

| Zeile | Beleg |
| --- | --- |
| Silver: Dedup und Typen | 347'957 Zeilen, `offense_id` eindeutig, Zeitstempel und Koordinaten typisiert |
| Silver: räumlicher Join | Chicago **99,3 %**, Detroit **99,7 %** mit `tract_geoid` |
| NIBRS-Harmonisierung | beide Städte **100 %** zugeordnet — mit dem Vorbehalt aus H3: nur 97,0 % tragen ein echtes NIBRS-Delikt |
| Gold: Raten je Tract | `fact_offense` plus vier Dimensionen, Chicago 94,5 / Detroit 132,6 je 1'000 |

Aufwandssumme von „fünf Arbeitstage zu zweit" auf „rund ein Arbeitstag"
korrigiert; im Fahrplan die Pakete 7 bis 10 abgehakt.

**Nebenbei die eigene Nachlässigkeit korrigiert.** Der Neubau von Silver und
Gold vom selben Tag hatte Kapitel 8.5 in `ln1_konzept.md` nicht mitgezogen:
344'607 → **344'617** Delikte, Detroit 85'335 → **85'345**. Die 90Z-Zahlen und
die 97,0 % bleiben unverändert.

**Was bewusst stehen bleibt.** Die „Reihenfolge-Empfehlung" unter Tabelle 5
(„Detroit-Qualität zuerst") ist Argumentation, nicht Sachstand — dafür gibt es
einen Textvorschlag für Artan statt einer stillen Änderung.

**Nachlesen.** `docs/leistungsnachweise.md` Abschnitte 5 und 7 · PR #43

---

## 12.09.2026 · Ein toter Zwilling der Silver-Schicht entfernt (#42)

**Was.** `transform_detroit.py` und `parse_detroit_feature()` sind gelöscht,
samt `OFFENSE_MAPPING`, `analysis_eligible` und `canonical_category`.

**Warum.** Sie waren eine **zweite, Detroit-eigene Silver-Schicht** aus der
Zeit vor der zweiten Stadt — und sie liefen nicht mehr: `extract_detroit.py`
importiert sie seit dem Umstieg auf Parquet nicht. Am Leben hielten sie nur
noch acht Tests, die sie direkt aufriefen.

Gefährlich war daran die Kategorienzuordnung. `OFFENSE_MAPPING` war eine
Hausliste mit **sechs** Einträgen (`LARCENY → THEFT` und so weiter); alles
andere blieb `UNREVIEWED`. Daneben steht seit Juli der belegte Weg: Detroits
MICR-Code über `config/micr_nibrs_mapping.csv` auf NIBRS, **100 % der Zeilen
zugeordnet**, je Zeile mit Quellenangabe. Zwei Zuordnungen für dieselben Daten
sind in einer Abgabe eine Frage, die man nicht gut beantworten kann.

**Was dabei nicht verloren geht.** Die drei Invarianten, die der tote Code
prüfte, sind in Silver besser abgedeckt — dort gegen den Code, der wirklich
läuft:

| Alte Prüfung | Wo sie heute steht |
| --- | --- |
| `UNFOUNDED` bleibt erhalten, zählt aber nicht | `test_unfounded_wird_gekennzeichnet_nicht_entfernt` — Silver **kennzeichnet** statt zu verwerfen |
| mehrere Delikte eines Vorfalls teilen eine Analyseeinheit | die Tests zu `offense_group_id` und `counts` |
| das Ladedatum verschiebt das lokale Tatdatum nicht | die Zeitzonen-Tests zu `occurred_at_local` |

**Zahlen.** −350 Zeilen Code, **633 → 625 Tests**. An den Daten ändert sich
nichts: Silver, Gold und alle Raten bleiben gleich.

**Nebenbei: H1 gilt jetzt für beide Städte.** Kapitel 3.3 belegte H1 bisher
nur mit Chicago-Zahlen. Notebook 13 misst dieselbe Richtung für Detroit —
2,3 % fehlende Koordinaten bei Familiendelikten gegen 0,16 % bei Diebstahl.
Die Hypothese ist damit in **beiden** Städten vorgeprüft; für „bestätigt"
fehlt noch der Chi-Quadrat-Test.

**In den Dokumenten korrigiert.** `DETROIT_PIPELINE_ANLEITUNG.md` Kapitel 8
beschrieb einen Silver-Entwurf, der so nie gebaut wurde — jetzt steht dort eine
Tabelle, die Entwurfsbegriff und Umsetzung gegenüberstellt. Kapitel 10 und 11
sowie `projektabsprache.md` 5 („Beide Ordner sind leer") nachgezogen.

**Nachlesen.** `src/crime/detroit_pipeline/README.md` · PR #42

---

## 12.09.2026 · Detroits Datenqualität gemessen, Stand nachgezogen (#40)

**Was.** Notebook `13_detroit_data_quality.ipynb` prüft Detroits Bronze Schritt
für Schritt — das Gegenstück zu Notebook 03 für Chicago. Es war die letzte
benannte Lücke zwischen den beiden Städten. Silver und Gold sind dabei auf den
neuesten Bronze-Lauf nachgezogen worden.

**Warum.** Zwei Snapshots desselben Jahrgangs lagen nebeneinander, gut 20
Stunden auseinander. Der Vergleich beantwortet eine Frage, die bei Chicago
offenbleibt: **Ein abgeschlossenes Jahr ist keine Konstante.**

**Zahlen.**

* **10 Delikte in gut 20 Stunden umklassiert** — eine schwere Körperverletzung
  wird zur Schussabgabe ohne Todesfolge, eine Schlägerei zur Sachbeschädigung.
  Jede dieser Änderungen trägt einen neuen `updated_at`; die Deduplizierung in
  Silver trifft deshalb nachweislich die richtige Fassung.
* `gold/fact_offense` **344'607 → 344'617**, Detroit **84'648 → 84'658**,
  Rate **132,5 → 132,6** je 1'000. Chicago unverändert.
* **`ESRI_OID` ist kein Schlüssel:** 68'655 von 88'685 ObjectIDs waren im
  zweiten Lauf andere. Der Wert nummeriert das Abfrageergebnis, nicht den
  Datensatz — `snapshot_ids_sha256` zweier Läufe zu vergleichen sagt nichts.
* **54,6 %** des Jahrgangs wurden mehr als ein Jahr nach der Tat noch
  angefasst. Ein Delta nach Tatdatum verpasst diese Korrekturen — der Grund,
  warum Detroit den vollen Jahrgang neu lädt.
* **Die Zeitzone ist jetzt belegt, nicht angenommen:** `incident_hour_of_day`,
  `incident_time`, `incident_day_of_week` und `incident_year` stimmen ohne eine
  einzige Abweichung mit `America/Detroit` überein und weichen als UTC gelesen
  in jeder Zeile ab.
* **66 %** der `charge_description` sind mit Leerzeichen auf Feldbreite
  gepolstert: 152 scheinbare Werte gegen 79 echte.

**Für die Präsentation.** Detroits Geo-Lücke ist mit **0,29 %** kleiner als
Chicagos (0,7 %), zeigt aber dieselbe Schlagseite: Sexual- und Familiendelikte
liegen um das Sechs- bis Neunfache über dem Schnitt, vermutlich weil die
Adresse zurückgehalten wird. Bei Detroit geht es um 16 von 869 Sexualdelikten —
die Richtung stimmt, das Gewicht nicht.

**Nachlesen.** `notebooks/13_detroit_data_quality.ipynb` · PR #40

---

## 12.09.2026 · Detroit: `city=`-Partition und eine Raw-Schicht (#39)

**Was.** Detroits Bronze liegt unter `city=detroit/` statt `detroit/` — dasselbe
Muster wie Chicago. Und Detroit hat jetzt eine Raw-Schicht: jede ArcGIS-Antwort
unverändert als gzip, mit SHA-256 je Antwort.

**Warum.** Detroit war die einzige der fünf Quellen ohne Raw. Kapitel 7 macht
die Trennung von Beweis und Ableitung zum Prinzip — eine Regel mit genau einer
Ausnahme löst in einer Abgabe immer die Frage aus, warum.

**Zahlen.** 46 Antworten je Jahrgang, 84,6 MB geliefert, **10,0 MB** abgelegt
(Bronze: 16,0 MB).

**In den Dokumenten korrigiert.** `projektabsprache.md`: Raw-Schicht Detroit
*nein* → *ja*, Partitionszeile um `Hive (city)` ergänzt, der Absatz „Was noch
abweicht" um die zwei erledigten Punkte gekürzt.

**Nachlesen.** `DETROIT_PIPELINE_ANLEITUNG.md` Abschnitt 3 · PR #39

---

## 12.09.2026 · Tatkorn: Detroits Zeilen sind Anklagen (#38)

**Was.** Detroit liefert je Vorfall mehrere Zeilen — eine je Anklage. Chicago
liefert eine je Delikt. Silver behält jede Anklage und markiert je Tat **eine**
zählende Zeile; Gold nimmt nur diese.

**Warum.** Artans Fund: eine Zeile mit `offense_category` LARCENY und
`offense_description` *CSC 3rd Degree*. Sie gehört zu einem Vorfall mit zwei
Anklagen zu einer Tat. Welches Feld die Tat trägt, sagen die Daten selbst — bei
mehrzeiligen Vorfällen ist `offense_description` in 38,4 % konstant,
`charge_description` nur in 2,3 %.

Gewählt wird die Zeile, deren Anklage die Tat selbst ist (99,98 % der Fälle);
für die übrigen 19 entscheidet die **Hierarchie des MICR-Handbuchs**.

**Zahlen.**

| | vorher | jetzt |
| --- | ---: | ---: |
| Detroit | 88'685 | **85'335** (−3,8 %) |
| Gold gesamt | 347'957 | **344'607** |
| Rate Detroit je 1'000 | 137,7 | **132,5** |
| Sachbeschädigung | | **−10,8 %** |
| Waffendelikte | | **−10,5 %** |
| Assault | | −0,7 % |

**Für die Präsentation:** Der Juni/November-Bericht steht noch auf Anklagekorn
und trägt seit diesem PR einen Vorbehalt. Seine Aussagen ändern die Richtung
nicht, die Absolutzahlen schon.

**Nachlesen.** Konzept 5.2 · Notebook 32 und 34 · PR #38

---

## 12.09.2026 · Die Werkzeuge beweisen jetzt, dass sie ihre Dateien erzeugen (#37)

**Was.** Alle drei Werkzeuge unter `tools/` laufen im Test in ein temporäres
Verzeichnis, und das Ergebnis muss **byteweise** mit der versionierten CSV
übereinstimmen.

**Warum.** Das Konzept sagt an mehreren Stellen, die Crosswalks seien
reproduzierbar abgeleitet und nicht von Hand gepflegt. Geprüft hat das **nur
eines von drei** Werkzeugen. Bei den anderen beiden prüften die Tests die
fertige Datei — also das Ergebnis, nicht seine Herkunft. **Wer eine Zuordnung
von Hand hineingeschrieben hätte, wäre durch alle Tests gekommen.** Die Zusage
war damit eine Behauptung.

**Zahlen.** Zwei Mutationsproben belegen, dass der Test greift: `0560` in
Chicagos CSV von Hand auf `13B` gesetzt → *„Das Werkzeug erzeugt eine andere
Datei"*; eine Notiz in Detroits CSV umgeschrieben → *„Das Werkzeug baut den
Anschluss nicht mehr so auf"*.

Der schwierige Fall war `extend_micr_arrest_charges.py`: Es *erweitert* eine
bestehende Tabelle und füllt nur, was noch nicht zugeordnet ist — inzwischen
sind das null Zeilen, ein Lauf täte also nichts. Der Test baut deshalb eine
Fassung, in der genau die **23 vom Werkzeug erzeugten Zeilen** geleert sind,
lässt es darauf los und vergleicht. Dazu die Gegenprobe, dass ein zweiter Lauf
nichts mehr ändert.

**Der Preis.** Die Suite läuft statt in 6,6 nun in **14,8 Sekunden** — die
Werkzeuge lesen zwei PDFs und rufen Chicagos Katalog ab. Das ist der Preis
dafür, die Herkunft zu prüfen statt nur das Ergebnis.

**Nachlesen.** `tests/config/` · PR #37

---

## 12.09.2026 · Zurückgezogene und umgeschlüsselte NIBRS-Codes (#36)

**Was.** `dim_offense` sagt jetzt bei jedem Code, was er heute bedeutet.

| Code | | Auflösung | heute | Fälle |
| --- | --- | --- | --- | ---: |
| `11B` | Sodomy | umgeschlüsselt | `11A` | 179 |
| `11C` | Sexual Assault With An Object | umgeschlüsselt | `11A` | 26 |
| `90A` | Bad Checks | ersetzt | `26A` | 50 |
| `90I` | Runaway | keine Straftat | — | 969 |
| `90E`, `90H` | | offen | — | 0 |

**Warum.** „Zurückgezogen" sagt, dass ein Code weg ist, nicht wohin. Wer nach
`26A` filtert, übersieht sonst genau die Fälle, die früher `90A` hiessen.
`11B`/`11C` sind *nicht* zurückgezogen — das FBI schlüsselt sie seit 2023 beim
Veröffentlichen auf `11A` um.

**Für die Präsentation:** Ein Code mit ungeklärter Auflösung, der in den Daten
auftaucht, lässt den Gold-Bau scheitern. Das ist die Zusage, nicht die Hoffnung.

**Nachlesen.** Konzept 5.2 · Notebook 34 Abschnitt 5.1 · PR #36

---

## 12.09.2026 · Gold als Sternschema, und die Stadtgrenze (#33)

**Was.** Gold ist gebaut — aber **nicht als Würfel**. Eine Faktentabelle auf
Deliktkorn plus vier Dimensionen, statt der geplanten `fact_tract_month` und
`fact_city_day`.

**Warum.** Die Begründung für die Würfel war Geschwindigkeit, und die fiel bei
der Messung weg: Eine Abfrage „ein Delikt, ein Tag, eine Stadt" braucht direkt
auf Silver **0,6 ms**, eine vorberechnete Monatsspalte spart 0,2 ms. Der Preis
wäre dagegen konkret gewesen — die Würfel fassen 59 Delikte zu 25 Präfixen
zusammen, *„nur Shoplifting am 9. November"* wäre nicht mehr zu beantworten.

**Die Stadtgrenze ist der zweite Grund.** Bis dahin war **keine Rate je
Einwohner belegbar**: `silver/tract` deckt ganze Countys ab, Cook County hat
5,18 Mio Einwohner gegen Chicagos 2,7 Mio. TIGER/Line PLACE liefert die
Grenzen; ein Tract gehört zu der Stadt, die mehr als die Hälfte seiner Fläche
bedeckt.

| Regel | Chicago | Detroit |
| --- | ---: | ---: |
| alle berührten Tracts | 3'080'550 | 884'691 |
| Flächengewichtung | 2'651'921 | 638'570 |
| **Mehrheitsregel** | **2'661'953** | **638'635** |
| Zensus 2020 | 2'746'388 | 639'111 |

**Zahlen.** Erstmals eine Rate je Einwohner. 1,9 % der Delikte liegen in Tracts
knapp jenseits der Grenze — gemessen, nicht geschätzt.

**In den Dokumenten korrigiert.** Kapitel 5.2 beschrieb die Würfel als
Entwurf; die Messung und das Sternschema stehen jetzt dort.

**Nachlesen.** Konzept 5.2 · Notebook 34 · PR #33

---

## 12.09.2026 · Die amtliche NIBRS-Deliktgliederung (#35)

**Was.** Gruppiert wird über die **28 Group-A- und 10 Group-B-Kategorien** des
NIBRS User Manual, gelesen nach
`config/nibrs_offense_categories_2025.csv`.

**Warum.** Das Projekt hatte über die ersten zwei Zeichen des Codes gruppiert
und das „die Gliederung des Standards" genannt. Das stimmt nicht: `11` und `36`
sind **beide** *Sex Offenses*, `58`/`61`/`62` alle *Commerce Violations*, `10`
zerfällt in drei Kategorien und `90` in zehn.

**Zahlen.** 30 Kategorien belegt, **23 in beiden Städten**, die 99,5 % der Fälle
decken.

**Für die Präsentation:** Das Präfix bleibt als technischer Schlüssel, ist aber
keine amtliche Gliederung — in einer Folie sollte „Deliktkategorie" stehen,
nicht „Deliktfamilie".

**Nachlesen.** Konzept 5.2 · Notebook 32 Abschnitt 1.1 und 3.2 · PR #35

---

## 12.09.2026 · Die Auswertungsumgebung: aus vorhanden wird abfragbar (#28)

**Was.** `python -m serving.build_analysis_db` erzeugt
`data/serving/analyse.duckdb` — eine DuckDB-Datei mit **Sichten** über die
Schichten.

**Warum.** Bis dahin waren die Daten aufbereitet, aber nicht *benutzbar*. Wer
eine Frage hatte, musste wissen, dass die Delikte unter
`data/silver/dataset=crime_offense/part-0001.parquet` liegen — und das in jede
Abfrage schreiben. Das ist der Unterschied zwischen **vorhanden** und
**abfragbar**.

**Zahlen — Sichten gegen Kopie, gemessen.**

| Ad-hoc-Abfrage | Sichten | Kopie |
| --- | ---: | ---: |
| Filter und Gruppierung | 1,8 ms | 2,3 ms |
| Join Delikt × Tract | 3,6 ms | 4,3 ms |
| Drei-Wege-Join | 4,4 ms | 5,1 ms |
| **Dateigrösse** | **0,3 MB** | **45,1 MB** |

Sichten sind sogar knapp schneller — DuckDB liest Parquet nativ mit
Projektions- und Prädikat-Pushdown. Den Ausschlag gaben aber drei Dinge, die
sich nicht messen lassen: Eine Kopie **kann veralten**, ohne dass man es ihr
ansieht. Sie ist eine **zweite Wahrheit** neben den Schichten. Und sie kostet
das **150-fache** an Platz.

**Für die Präsentation.** Die Datei hält keine Daten, sondern Namen. Ein
Silver- oder Gold-Neubau ist darin sofort sichtbar, ohne Import. Als Gold
dazukam, war keine Codeänderung nötig — `discover()` nimmt auf, was in den
Schichten liegt.

**Nachlesen.** `src/crime/serving/__init__.py` · `notebooks/33_serving_evaluation.ipynb` · PR #28

---

## 11.09.2026 · Detroits letzte drei Codes (#32)

**Was.** `3072`, `5421` und `5422` sind zugeordnet. Detroits Abdeckung geht von
98,10 % auf **100 %**.

**Warum.** Sie standen mit der Notiz *„nur Detroit kann das auflösen"*. Detroit
löst es in zwei Feldern, die wir nicht gelesen hatten: `arrest_charge` trägt die
fünfstellige File Class, `charge_description` deren Namen. Beide sind über alle
1'647 Zeilen eindeutig.

**Zahlen.** `3072` bringt 1'447 Fälle nach `23C Shoplifting` — Detroits
Shoplifting-Zahl steigt von 1'740 auf 3'187. `5421`/`5422` gehen mit je 100
Fällen nach `90Z`.

**Für die Präsentation:** Der Beleg ist eine **Rechnung, kein Dokument**. Eine
Bestätigung durch Detroit steht aus; das gehört dazugesagt.

**Nachlesen.** Konzept 8.5 · Notebook 11 Abschnitt 7.1 · PR #32

---

## 11.09.2026 · Die Zielliste selbst bekommt eine zweite Quelle (#31)

**Was.** Notebook 32 prüft nicht mehr nur die Crosswalks *gegen* die 81
NIBRS-Codes, sondern die **Codeliste selbst** gegen eine zweite Abschrift.
Ausserdem ein eigenes Quellen-Notebook für Detroit.

**Warum.** Die 81 Codes waren bis dahin eine Abschrift aus einem PDF, der
niemand widerspricht. **Ein Tippfehler dort verschiebt beide Städte
gleichzeitig** — und fiele nirgends auf, weil beide Crosswalks gegen dieselbe
falsche Liste geprüft würden. Illinois' IEPD-Arbeitsmappe ist eine zweite Hand
am selben FBI-Dokument.

**Zahlen.** Alle **81** Bezeichnungen belegt statt zehn Stichproben. Die
ISP-Tabelle stand vorher nur als Warnung im Notebook (*„nicht als Crosswalk
verwendbar"*), die IEPD-Mappe gar nicht; beide sind jetzt belegende Quellen mit
eigenen Tests.

**Nachlesen.** `notebooks/32_nibrs_source.ipynb` §3.4 · `notebooks/11_detroit_source.ipynb` · PR #31

---

## 11.09.2026 · Crosswalk gegen die Landespolizei geprüft (#30)

**Was.** Chicagos Crosswalk ist gegen die ILCS-Tabelle der Illinois State Police
gegengeprüft. Sieben Codes umgebucht, acht begründete Abweichungen bleiben.

**Warum.** Artan fand `0560 ASSAULT / SIMPLE` auf `13B`. Nach Chicagos eigener
Beschreibung war das richtig — und trotzdem falsch: Illinois trennt *Assault*
als Drohung ohne Berührung von *Battery* als Berührung. **15'120 Fälle.** Jede
andere Prüfung vergleicht die Zuordnung mit Chicagos eigener Beschreibung und
konnte das nicht finden.

**Zahlen.** 111 der 432 Codes sind über den Wortlaut vergleichbar; dort stimmt
die ISP 103 mal zu und widerspricht 8 mal.

**Für die Präsentation:** Die Gegenprobe deckt **ein Viertel** der Tabelle ab
und für Detroit nichts. Kein Netz, sondern ein zweites Augenpaar.

**Nachlesen.** Konzept 8.5 · Notebook 32 Abschnitt 4.1 · PR #30

---

## 11.09.2026 · Der Zeitzonen-Befund (#29)

**Was.** Detroits Jahresfenster war in UTC gezogen statt in Ortszeit.
`2024-01-01 00:00 UTC` ist in Detroit erst der **31.12.2023 um 19:00**.

**Zahlen.** Der alte Bestand enthielt 66 Fälle aus 2023, der neue keinen.
Detroit geht von 88'695 auf 88'685.

**Für die Präsentation:** Das ist der lehrreichste Befund des Projekts, weil
derselbe Fehler **zweimal** auftrat und beide Male typrichtig war. Die Quelle
deklariert ihre Datumsfelder ausdrücklich als UTC — gelesen hatte es niemand.

**Nachlesen.** Konzept 8.6 · PR #29

---

## 11.09.2026 · Detroits Bronze wird Parquet — und das Jahr stimmt wieder (#25)

**Was.** Detroits Ingestion schreibt Bronze als Parquet mit Lauf-Verzeichnis,
Manifest und Datenvertrag — dasselbe Muster wie Chicago. Enthalten ist der
**Zeitzonen-Fix**.

**Warum.** Das Jahresfenster war in **UTC** gezogen statt in Detroiter
Ortszeit. Ein „Jahrgang 2024" enthielt damit Fälle vom 31.12.2023 und liess
welche vom Jahresende fehlen — ohne dass man es einer Zahl ansieht.

**Zahlen.** Die alten NDJSON-Bestände enthalten **66** Fälle aus dem falschen
Jahr und vermissen **56** vom Jahresende 2024. Sie werden seither nicht mehr
gelesen: `silver_pipeline` bricht mit einem klaren Fehler ab, statt sie mit
einer Warnung einzulesen, die man überliest.

**Nachlesen.** [`docs/archiv/2026-09-09-detroit-zeitzonenvertrag.md`](../archiv/2026-09-09-detroit-zeitzonenvertrag.md) · PR #25 — am 18.9.2026 ins Archiv verschoben, der Inhalt steht seither im Code und in diesem Dokument

---

## 11.09.2026 · `crime_offense`: beide Städte auf NIBRS (#24)

**Was.** Die Tabelle, die den Vergleich trägt. Beide Städte in einer
Deliktsprache, auf einer Zeitachse, mit derselben Raumeinheit.

**Warum.** Chicagos `fbi_code` ist SRS, nicht NIBRS — die beiden Namensräume
überschneiden sich nicht. Ohne gemeinsame Klassifikation ist jeder Vergleich
eine Behauptung.

**Für die Präsentation:** Das ist die Kernleistung des Projekts. Alles danach
sind Korrekturen daran.

**Nachlesen.** Konzept 8.2 · Notebook 32 · PR #24

---

## Bewusst ohne Eintrag

Damit eine Lücke in den Nummern als Entscheidung erkennbar ist und nicht als
Versehen. Jeder Pull Request ab #24 ist entweder oben ein Eintrag oder hier.

| PR | Was er war | Warum kein Eintrag |
| --- | --- | --- |
| #26 | Test-Runner nimmt `-vv` und `-s` wieder auf | Werkzeug, ändert keine Aussage |
| #27 | Tests aufgeräumt, ein Runner statt zwei | Aufräumen |
| #34 | erste Fassung der Deliktgliederung | **nicht gemergt** — ersetzt durch #35 |
| #41 | erste Fassung des toten Zwillings | **nicht gemergt** — durch das Löschen des Basis-Branches geschlossen, neu als #42 |
| #125 | erste Fassung dieser Einstiegsseite | **nicht gemergt** — GitHub schloss ihn, als beim Merge von #124 dessen Branch gelöscht wurde; er war darauf aufgebaut. Neu als #127 |
| #50 | ein überholter Kommentar in `build_analysis_db.py` | eine Zeile, ändert keine Aussage |
| #80 | `docs/detroit-schichten.html` entfernt — der Entwurf „Detroit-Schichten angleichen" aus der Zeit vor #39 | veraltet und nirgends verlinkt; was daraus wurde, steht in `DETROIT_PIPELINE_ANLEITUNG.md` und Konzept 7.3. Christian hat es entschieden |
| #81 | `docs/chicago-ingestion.html` entfernt — eine dritte, unverlinkte Beschreibung derselben Pipeline | veraltet (kein Storage-Backend, keine `contract_version`, 259 270 statt 259 272 Zeilen) und nirgends verlinkt; der Inhalt steht im Modul-Docstring, in Notebook 02, README 2.1 und Konzept 6 |
| #84 | `docs/feldkatalog.md` neu erzeugt, nachdem er von Hand bearbeitet worden war | kein inhaltlicher Entscheid, sondern die Wiederherstellung des erzeugten Stands; die Begründung steht als Anmerkung unter *Vertragsversionen* |
| #68 | `orchestration.drift` las den Fingerabdruck unter einem falschen Schlüssel (`fingerprint` statt `input_fingerprint`) — der erste Lauf zeigte `None` | Fehlerbehebung mit Test, ändert keine Aussage |
| #104 | der Übergang in `zaehlperspektiven.md` 3 neu gefasst — „Auch die 28 beweisen weniger…“ sagte nicht, was gemeint war | Formulierung, keine geänderte Aussage; die Aussage selbst war schon richtig, nur unlesbar neben dem Absatz davor. Christian hat nachgefragt |
| #112 | `datenhistorie.md` 8: die vier offenen Punkte aus dem Chat für Freitag notiert (Chicagos Beschreibung aus beiden IUCR-Hälften, die 20/16 `ambiguous`-Zuordnungen, H1/H6, „Anklage“); §5 heisst „Fünf“ statt „Vier“ | Agenda, keine geänderte Aussage; die Zahlen stehen bereits in `zaehlperspektiven.md` und sind dort bewacht. Christian hat entschieden, die Beschreibungsfrage offen zu lassen |
| #113 | README 2.5: der Release-Ablauf Schritt für Schritt, je Rolle (wer baut, wer liest); `tools/build_referenz.py` übergibt jedes Modul ausdrücklich an pdoc, weil ein Paket mit `__all__` sonst keine Unterseiten bekommt - `storage.backend`, `storage.config` und `storage.release` hatten bis dahin keine | Bedienungsanleitung und Werkzeug, keine geänderte Aussage. Christian hat gefragt, „wo ist das beschrieben“ |
| #117 | die gemessene Drift festgehalten (Christians Entscheidung: nicht nachziehen), README 1.4 erklärt die roten `referenzstand`-Wächter, und zwei Tests räumen wieder auf, statt Feldkatalog und SVG im Arbeitsbaum zu hinterlassen | Dokumentation und ein Testfehler; die Sache selbst steht im Eintrag zu #116, wo sie aufgefallen ist |


## 2026-12-02 – Mapping-Absprung aus dem Analyse-Dashboard

- Die Detailtabelle der NIBRS-Zuordnung erhält bei konfigurierter
  `DASHBOARD_KONSOLE_URL` eine Aktion rechts neben „Anteil“.
- Bestätigung zeigt Stadt, Codesystem, Quellcode und bisherige Zuordnung;
  Abbrechen bzw. Escape verlässt nur den Dialog.
- Der bestehende Mappingeditor wird mit Stadt und Quellcode geöffnet.
  Aktuelle Mappingbasis und Berechtigungen bleiben verbindlich; keine
  automatische Einreichung. Keine bestehenden Konsolen-Designelemente geändert.
- Dashboard-Release wird als Fundstelle vorbelegt. Keine neuen Backend-API-
  Endpunkte oder Datenbankmigrationen.
- Regressionstest: `node tests/platform_admin/test_mapping_handoff.mjs`, auch
  über `tests/platform_admin/test_mapping_handoff.py` in pytest eingebunden.
