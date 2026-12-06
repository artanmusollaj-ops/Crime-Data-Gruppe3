# Architektur: was gebaut ist, und wohin es geht

**Begonnen am 18.9.2026, durchgesehen am 25.11.2026.** Dieser Text ist als
Kapitel für den Leistungsnachweis gedacht. Er hat zwei Teile, und die Trennung ist die wichtigste Aussage darin:

* **Teil A — die Ist-Architektur.** Was läuft, mit Zahlen, die nachgerechnet
  werden können. Jede Angabe hier steht unter einem Test.
* **Teil B — die Ziel-Architektur.** Was für LN2 und den Betrieb geplant war.
  Vieles davon ist inzwischen gebaut; jeder Baustein sagt selbst, ob, seit
  wann und mit welchem Beleg, und was noch offen ist.

Wer die beiden Teile vermischt, schreibt eine Absichtserklärung und nennt sie
Dokumentation. Deshalb stehen sie getrennt.

---

# Teil A · Die Ist-Architektur

## A.1 Die Leitidee: eine Schicht, eine Zuständigkeit

Die Strecke führt zwei unvergleichbare Quellen in eine vergleichbare Tabelle
über. Sie tut das in Schichten, und jede Schicht hat **genau eine** Aufgabe:

```text
        Chicago ─┐
        Detroit ─┤
  Census TIGER ──┼──▶  raw ─▶ bronze ─▶ silver ─▶ gold ─▶ serving ─▶ releases
    Census ACS ──┤       │       │         │        │        │           │
     NOAA GHCN ──┤    Beweis  geparst   gedeutet  Stern   Abfragen   freigegeben
       Gebiete ──┘
```

| Schicht | Aufgabe | Was sie ausdrücklich **nicht** tut | Grösse |
| --- | --- | --- | ---: |
| **raw** | die Antwort der Quelle, Byte für Byte, mit SHA-256 | nichts deuten, nichts umformen | 431,4 MB |
| **bronze** | Parquet mit gepinntem Schema, Originaltypen | nichts deuten; Unerwartetes nach `_extra` statt in den Papierkorb | 490,8 MB |
| **silver** | deuten: Typen, Einheiten, Zeitzonen, NIBRS, Raum | nichts wegwerfen — Lücken werden gekennzeichnet, nicht gefiltert | 222,7 MB |
| **gold** | Sternschema, eine Zeile je **Tat** | nicht aggregieren | 91,2 MB |
| **serving** | abfragbar machen: Sichten, fünf Vergleichstabellen, Karte | nicht der Bestand sein | 3,1 MB |
| **releases** | ein freigegebener Gesamtstand unter einer Kennung | sich nie ändern | 470,4 MB |

Die Grössen sind **gemessen, nicht geschätzt** — `python -m
orchestration.platzbedarf` liest sie über `storage` aus den Schichten, und
[`intern/platzbedarf.md`](intern/platzbedarf.md) rechnet sie dort je Quelle auf
die Jahrgänge 2021–2026 hoch. `tests/test_platzbedarf_dokumente.py` hält diese
Tabelle und dieselbe Tabelle im
[Einseiter](architektur-einseiter.html) gegen eine frische Messung; eine Stelle
allein nachzuziehen genügt nicht.

**Der Stand in Zahlen** — der Referenzstand, auf den sich alle
Abgabedokumente beziehen — der Abgabestand vom 26.11.2026 (Release
`2026-11-26T05-27-08Z`), gepinnt am 3.12.2026:

Die beiden Zeilenzahlen sind der **Bestand** über alle sechs Jahrgänge, die
Raten darunter gelten für den **Jahrgang 2024**, vorn auf der Fallebene (je
Vorfall das schwerste Delikt), darunter auf der Tatebene. Das ist kein
Versehen, sondern der Unterschied zwischen „was liegt hier?" und „wie hoch ist
die Rate?": Ein Zähler über sechs Jahre auf einem Nenner von einem ergibt
511,7 je 1'000 — eine Zahl, die aussieht wie eine Zahl.

| | |
| --- | ---: |
| Jahrgänge | **2021–2026**, 2026 als Teiljahr |
| `silver/crime_offense` | 1'922'278 Zeilen (Detroit: eine Anklage) |
| `gold/fact_offense` | **1'900'131** Zeilen (eine Tat) |
| Chicago | 256'317 Fälle · 2'713'800 Einwohner · **94,4** je 1'000 |
| Detroit | 79'619 Fälle · 638'635 Einwohner · **124,7** je 1'000 |
| Tatebene (`fact_offense`) | Chicago 256'347 · Detroit 85'701 Taten; je 1'000: Chicago **94,5** · Detroit **134,2** |

**Warum raw und bronze getrennt sind.** Raw ist das Beweisstück: Ein Delta-Lauf
hält Datensätze so fest, wie sie in diesem Moment waren, und das lässt sich
später nicht rekonstruieren. Bronze ist daraus abgeleitet und jederzeit neu
erzeugbar. Diese Trennung kostet 431,4 MB und ist der Grund, warum sich jede Zahl
bis zur gzip-Datei zurückverfolgen lässt.

**Warum Gold nicht aggregiert.** Notebook 34 hat beide Bauweisen gebaut und
gemessen: Bei 1'900'131 Zeilen liegt jede realistische Frage direkt auf dem Stern
im einstelligen Millisekundenbereich. Ein vorberechneter Würfel spart nichts,
was ein Mensch bemerkt, und kostet drei Fragen, die er nicht mehr beantwortet.
Die Entscheidung ist ein **Messergebnis**, keine Stilfrage.

### Vier Ladestrategien für sechs Quellen

Die sechs Quellen ändern sich unterschiedlich, und die Ladestrategie folgt dem
Änderungsverhalten — nicht der Bequemlichkeit:

| Quelle | Strategie | Warum |
| --- | --- | --- |
| Chicago | **Delta** über `updated_on`, 14 Tage Überlappung | Ein Wasserzeichen sagt, ab wann; die Überlappung fängt Nachmeldungen |
| Detroit | **Delta** über `updated_at` im Tatjahrgang, 14 Tage Überlappung | Derselbe Weg, aber mit zwei Bedingungen: **55,9 %** des Jahrgangs 2024 wurden *mehr als ein Jahr nach der Tat* noch geändert — ein Delta nach Tatdatum verpasst genau diese Korrekturen |
| TIGER, ACS | **eingefroren** | Eine feste Vintage; ein erneutes Laden wäre ein anderer Jahrgang, kein neuerer Stand |
| NOAA | **Vollschnappschuss je Station** | Die Quelle liefert den ganzen Verlauf; der jüngste Lauf löst den vorigen ab |
| Polizeibezirke und Stadtteile | **Schnappschuss je Lauf** | Der *aktuelle* Stand zweier Portale, rund 1,1 MB; jeder Lauf schreibt ihn neu, ob sich eine Grenze bewegt hat, zeigt der Hash |

Die letzte Zeile ist der Grund, warum die Publish-Sperre am 17.9.2026 umgebaut
werden musste: Sie hielt einen **abgelösten** Lauf für einen **fehlenden**.

**Detroits zweite Bedingung ist die eigentliche Arbeit.** Die 55,9 % sagen
nicht, dass kein Delta geht, sondern worauf es gehen muss. Gemessen über vier
Schnappschüsse: 1'270 Zeilen änderten sich inhaltlich, **jede einzelne** mit
einem neuen `updated_at`, keine ohne. Der Jahresfilter bleibt auf der Tatzeit —
sonst kämen Fälle aus jedem Tatjahr —, ausgewählt wird darin nach
Änderungszeit. Die vier Zeilen ohne Stempel kommen über `OR updated_at IS NULL`
immer mit. Seit dem 18.9.2026 lädt ein Detroit-Lauf so **3'184 statt 88'686
Zeilen**; der erste Lauf auf einem leeren Rechner bleibt ein Vollschnappschuss.

## A.2 Der Code: zwölf Pakete, gerichtete Abhängigkeiten

Seit dem 30.10.2026 ergänzt `platform_admin` (Artans Engineering-Konsole) die vorhandenen
Pipeline-Pakete um Konsole, Review, Jobwarteschlange und kontrollierte
Release-Bereitstellung. Auf `srv01` läuft es als die Dienste `admin`
(Konsole) und `worker` (Jobwarteschlange) aus `docker-compose.srv01.yml`.

```text
  Fundament   manifeste, storage          kennt keine Schicht über sich
                     ▲
  Ingestion   chicago_pipeline, detroit_pipeline,
              census_pipeline, weather_pipeline,
              gebiete_pipeline                       je Quelle ein Paket
                     │
  Deuten      silver_pipeline
                     │
  Stern       gold_pipeline
                     │
  Abfragbar   serving
                     │
  Steuerung   orchestration               Reihenfolge, Aufräumen, Drift, Release
              platform_admin              Konsole, Review, Freigabe
```

Zwei Regeln halten das zusammen, und beide sind getestet:

1. **Keine Zyklen.** `tests/test_architekturbilder.py` liest den Importgraphen
   aus dem AST und fällt, wenn zwei Pakete einander brauchen.
2. **Das Fundament hängt an nichts.** `manifeste` und `storage` dürfen keine
   Schicht über sich importieren. Diese Regel hat beim Bau des Release-Moduls
   sofort angeschlagen: Der erste Entwurf liess `storage.release` die
   DuckDB-Datei bauen — ein Import aus `serving` in einem Fundament. Seither
   reicht `orchestration.release` den Haken herein, und `storage` kennt nur
   Dateien.

Die drei Architekturbilder in [`architektur.md`](architektur.md) werden
**aus dem Code erzeugt**, nicht gezeichnet. Ein Paket, das dazukommt, erscheint
von selbst; eine Zahl im Bild, die nicht mehr stimmt, lässt einen Test fallen.

## A.3 Orchestrierung: neunzehn Stufen, Abbruch vor dem halben Stand

`orchestration.run_all` fährt die Strecke in neunzehn Stufen:

| Gruppe | Stufen | |
| --- | ---: | --- |
| ingestion | 7 | chicago, detroit, tiger_tract, tiger_place, acs, noaa, gebiete |
| silver | 7 | tract, place, weather_day, police_area, community_area, crime_offense, source_change |
| gold | 1 | die elf Sterntabellen in einem Zug |
| serving | 4 | comparison, source_movement, analyse_db, tracts_geojson |

Die Reihenfolge ist keine Kosmetik: `silver/tract` braucht beide
Census-Quellen, `crime_offense` zusätzlich `tract`, und ohne `tiger_place`
bekäme `dim_tract` keine Stadtzuordnung — was nicht scheitern würde, sondern
eine Rate ohne Nenner lieferte. **Abgeleitet wird nur, wenn jede Quelle da
ist, und die erste gescheiterte Ableitungsstufe bricht die Kette ab**, denn
jede weitere baute sonst auf einem halben Stand. Die Quellen selbst hängen
nicht voneinander ab: Scheitert eine, laden die anderen fertig, und die
gescheiterte wird nach 30 und nach weiteren 60 Minuten noch einmal versucht
(`--nachfassen`, im Volllauf auf `srv01` ebenso). Seit dem 12.11.2026 — am
9.11. hatte ein Socrata-Aussetzer das Wochenrelease gekostet.

Der Lauf schreibt `data/pipeline_run.json`: welche Stufen liefen, auf welchen
Bronze-Läufen das Ergebnis ruht, wie alt jede Quelle ist, was von SeaweedFS
geholt wurde, ob ein Release entstand — und einen Fingerabdruck über die
Eingaben. Zwei Läufe auf demselben Stand tragen denselben Abdruck.

**Kein Airflow, und das ist begründet.** Bei sechs Quellen und fünf
Batch-Pipelines wäre ein Scheduler Aufwand ohne Erkenntnisgewinn. Was fehlt,
ist nicht die Maschinerie, sondern der Anstoss: Ausserhalb der beiden
Zeitpläne — `datenlauf.yml` in GitHub Actions und `cron` auf `srv01`, beide
montags — startet nichts von selbst.

## A.4 Ablage: drei Betriebsarten, ein Adressraum

Alles Persistierte wird relativ adressiert —
`bronze/city=chicago/ingest_date=…/run_…/part-0001.parquet`. Daraus macht das
Backend `data/…` oder `s3://urban-crime/…`; die Struktur ist in allen
Betriebsarten dieselbe.

| Modus | Lesen | Schreiben | Holt Raw/Bronze | Release |
| --- | --- | --- | --- | --- |
| `local` | `data/` | `data/` | — | nur auf Wunsch, bleibt lokal |
| `hybrid` | lokal zuerst, sonst SeaweedFS | lokal, prüfen, **dann** publizieren | ja, vor jedem Lauf | nach jedem grünen Lauf |
| `s3` | immer SeaweedFS | lokal als Arbeitsraum, publizieren, lokale Kopie entfernen | von Hand | nach jedem grünen Lauf |

Die Zusagen dahinter, jede mit Test:

* **Läufe sind unveränderlich.** Liegt ein Objekt schon anders oben, ist das
  ein Fehler, kein Überschreiben. Verglichen wird Grösse **und** Prüfsumme —
  gleiche Grösse allein galt bis zum 15.9. als identisch, und drei Bytes `NEU`
  waren damit dasselbe wie drei Bytes `ALT`.
* **Publiziert wird zuletzt das Manifest.** Es ist das Zeichen, dass ein Lauf
  ganz oben ist.
* **Kein Rückschritt.** Ein älterer eigener Stand verdrängt keinen neueren.
  Seit dem 17.9. zählt dabei, ob ein Bronze-Lauf **erreichbar** ist, nicht ob
  der Bau ihn benutzt hat — NOAA liefert Vollschnappschüsse, und ein
  abgelöster Lauf ist nicht verloren.
* **Ein Release ist der ganze Stand oder keiner.** Fehlt eine der 17
  Tabellen (elf aus Gold, sechs aus Serving) oder die Karte, entsteht keines
  (`orchestration.release.VOLLSTAENDIG`).

## A.5 Herkunft: jede Zahl hat einen Weg zurück

Jeder Lauf und jede Tabelle trägt ein `manifest.json` mit:

| Feld | Was es beantwortet |
| --- | --- |
| `derived_from` | woraus dieser Stand entstand — bis zu den Bronze-Läufen und den Crosswalks mit SHA-256 |
| `input_fingerprint` | derselbe Eingabestand, derselbe Abdruck |
| `contract_version` | **was** geladen oder gedeutet wird — Zeitfenster, Feldauswahl, Granularität |
| `code_version` | **welcher Commit**, und ob der Arbeitsbaum sauber war |
| `checks` | die Zahlen, die der Bau über sich selbst festgestellt hat |

Der Unterschied zwischen `contract_version` und `code_version` ist die
forensische Hälfte: *„Ab wann wurde anders geladen?"* ist damit eine Abfrage —
der erste Lauf mit der höheren Zahl — und kein Eintrag, den jemand pflegen
muss. Ein Register in [`AENDERUNGEN.md`](intern/AENDERUNGEN.md) sagt, was jede Zahl
bedeutet; ein Test hält Code und Register zusammen.

[`eine-zahl.md`](eine-zahl.md) rollt eine einzelne Zahl — Chicagos 94,4 je
1'000 — über sieben Schichten rückwärts auf, bis zur gzip-Datei.

## A.6 Qualität: 42 Kontrollen, davon 28 mit Abbruch

Die Kontrollen sind in zwei Arten geteilt, und die Unterscheidung ist eine
Entscheidung, keine Eigenschaft der Daten:

| | Was sie tut | Wann sie richtig ist |
| --- | --- | --- |
| **hart** | bricht ab, nichts wird geschrieben | wenn etwas **still** schieflaufen kann: ein doppelter Schlüssel, ein verlorener Fall |
| **weich** | schreibt das Ergebnis in eine Spalte und zählt | wenn etwas **unvollständig** ist: eine fehlende Koordinate, eine unsichere Zuordnung |

Eine harte Kontrolle auf fehlende Koordinaten hiesse, dass Chicagos Jahrgang
gar nicht erst entsteht — im Jahrgang 2024 tragen über 2'000 Delikte keine. Eine weiche macht die
Lücke **abfragbar** statt unsichtbar. Hart wird es erst dort, wo die Lücke die
Zahl unbrauchbar machte: beim **Publish-Gate** in Gold, der einzigen Kontrolle,
die eine Veröffentlichung verhindert.

[`notebooks/35_kontrollen.ipynb`](../notebooks/35_kontrollen.ipynb) führt jede
Kontrolle an einem Fall vor — einmal mit Daten, die sie durchlässt, und einmal
mit Daten, die sie fangen soll.

## A.7 Prüfung: was wo läuft

| Wo | Was | Wann |
| --- | --- | --- |
| **Pull Request** | 3'774 Tests ohne Netz und Schlüssel, Linux mit Python 3.11, `ruff` davor; der Referenz-Wächter unter 3.13; auf `main` zusätzlich Windows mit 3.13 | bei jedem Push |
| **Frischer Klon** | Im Linux-CI-Lauf von PR #376 liefen 3'548 davon — die übrigen 85 werden übersprungen, unter anderem wegen fehlender Daten, Dienste oder ungetrackter Dokumente. 116 Referenzstand-Wächter sind abgewählt | |
| **Datenlauf** | montags: alle sechs Quellen laden, die Strecke bauen, die ganze Suite, acht Notebooks ausführen | wöchentlich |
| **Referenzstand** | 116 Wächter halten dokumentierte Zahlen gegen Parquet | lokal, nicht im Datenlauf |

Der letzte Punkt ist die interessanteste Entscheidung: Die Quellen bewegen
sich. Ein Test, der die dokumentierte Zahl gegen den frischen Stand hält, wäre
im Datenlauf **jede Woche rot**, und ein Alarm, der immer klingelt, ist keiner.
Deshalb misst `orchestration.drift` stattdessen den **Abstand** — und wird rot
erst über einer Toleranz, die das ausdrückt, was auf einer Folie stünde: eine
Rate je 1'000 bewegt sich um ≥ 0,1, eine Zeilenzahl um > 1 %.

## A.8 Was heute wo läuft

```text
Laptop (macOS)                     GitHub Actions                SeaweedFS (S3)
  ├─ die ganze Strecke               ├─ Tests je Pull Request      ├─ raw, bronze
  ├─ data/ als Arbeitskopie          ├─ Datenlauf montags          ├─ silver, gold
  ├─ analyse.duckdb (Sichten)        └─ Code-Referenz als          └─ releases/
  └─ Notebooks                          Artefakt                       + AKTUELL.json
```

Das war der ehrliche Stand bis zum 8.10.2026: **eine Entwicklungsmaschine,
ein CI-Dienst, ein Objektspeicher** — kein Server, kein Dienst, der ständig
läuft, keine Oberfläche ausser Notebooks und der DuckDB-Konsole. Seit dem
8.10.2026 laufen auf `srv01` Dienste (bis zum 1.11.2026 Elasticsearch,
Kibana und Jupyter, seither das eigene Dashboard, die Engineering-Konsole,
Jupyter und die Einstiegsseite), und seit dem 9.10. liegt eine Anmeldung
davor. Die Zahlen dieses Teils
stammen weiter vom Entwicklungsrechner: Der Server zeigt sie, er erzeugt sie
nicht. Wie es dort liegt, sagt Teil B samt Datum je Baustein.

---

# Teil B · Die Ziel-Architektur

**Teil B war ein Plan, und ein Teil davon steht inzwischen.** Bis zum
6.10.2026 stimmte der Satz, der hier stand — „nichts in diesem Teil ist
gebaut". In fünf Tagen sind fünf Bausteine daraus Wirklichkeit geworden, und
damit wäre der Satz eine Lüge mit fünf Ausnahmen. Also steht hier jetzt das
Gegenteil: **Jeder Baustein dieses Teils sagt selbst, ob er gebaut ist, seit
wann, und was ihn belegt.** Was kein Datum trägt, ist Plan.

Gebaut ist, mit Datum und Beleg:

*Die erste, seit dem 28.9.2026:* Ein `docker-compose.yml` für die drei
**Analysedienste** (ClickHouse, Elasticsearch, Kibana) existiert und läuft
lokal, siehe [Werkstattbuch](intern/werkstattbuch.md) 2.6 — wobei ClickHouse seit dem 5.10.2026 nicht mehr
beschickt wird und das Sternschema vollständig in Elasticsearch liegt.

*Die zweite, seit dem 6.10.2026:* Ein `Dockerfile` baut die Strecke selbst zu
einem Abbild, siehe [Werkstattbuch](intern/werkstattbuch.md) 2.7. Damit ist B.2 halb erledigt und nicht mehr
ganz offen. Daneben liegt seit demselben Tag ein `Dockerfile.jupyter`:
dasselbe Abbild plus JupyterLab und die drei **lesenden** Notebooks als
Vorlagen — die Beschreibung des Analysedienstes, nachzulesen in
`storage-architektur.md`, Abschnitt 16. Gebaut ist es, und seit dem 8.10.2026 liegt
es neben dem Strecken-Abbild in `ghcr.io/datenwerft`.

*Die dritte, ebenfalls seit dem 6.10.2026:* Ein `docker-compose.srv01.yml`
**beschreibt** den Serverbetrieb — seit dem 12.10.2026 fünf Dienste, heute sieben, die
gemessenen Speichergrenzen, die Traefik-Regeln, ein lesendes Jupyter und ein
nginx für die Einstiegsseite; nachzulesen in `storage-architektur.md`,
Abschnitt 16.

*Die vierte, seit dem 8.10.2026:* der Stapel **läuft** auf `srv01`.
Elasticsearch, Kibana und Jupyter standen dort als Dienste, am 11.10.2026
alle drei `healthy` und seit zwei bis drei Tagen oben. **Seit dem 1.11.2026
ersetzt das eigene Dashboard Elasticsearch und Kibana** (Flask und DuckDB,
liest das aktive Release, Spitze rund 475 MiB von 640 statt zusammen
2'816 MiB Grenze); lokal bleiben beide, siehe `storage-architektur.md`,
Abschnitt 16. Damals waren beide Abbilder per SHA-256-Digest gepinnt, und die beiden Digests in der `.env` des Stapels
sind **zeichengleich** mit denen, die hier gebaut und gemessen wurden.
Daneben steht ein Zeitplan: montags 04:30 über `cron`, mit `flock` gegen
Überlappung und einem Verteiler, der den zweiten Montag im Monat voll, den
ersten, dritten und vierten als Delta fährt und einen fünften auslässt. Damit
kollidiert der schwerste Lauf auch dann nicht mit dem Restic-Vollrestore am
Monatsersten um 05:00, wenn dieser auf einen Montag fällt. Seit wann der
Zeitplan eingetragen ist, sagt ein Crontab
nicht, und von hier aus ist es nicht feststellbar.

*Die fünfte, seit dem 9.10.2026:* die **Tunnel-Routen und die
Access-Anwendung** über `urbancrime-*`. Sie ist keine Datei im Repository,
sondern eine Einrichtung bei Cloudflare — deshalb steht sie hier und nicht in
einer Liste von Dateinamen, und deshalb trägt sie ihren Beleg in B.3.

**Was davon inzwischen ein Nachweis ist.** Am 11.10.2026 hatte der Zeitplan
**noch nie gefeuert** — `logs/scheduled-pipeline.log` gab es nicht, und bis
zum ersten grünen Lauf galt er als Einrichtung, nicht als Nachweis. Seit dem
ersten Termin am 12.10.2026 feuert er jede Woche, und die Strecke läuft dort
durch: Die Läufe vom 16. und 23.11.2026 endeten mit Exit 0 und publizierten
je ein Release (`2026-11-16T03-35-10Z`, `2026-11-23T03-36-24Z`), nachgelesen
am 25.11.2026 in `logs/scheduled-pipeline.log`. Der Stapellauf hinterlässt
als `--rm`-Lauf weiter keinen Container; der Beleg ist das Protokoll und das
Release, nicht `docker compose ps --all`.

Das Skript, das der Zeitplan aufruft (`docker/srv01-datenlauf.sh`), ist die
vom Server gelesene Fassung und liegt nun zusammen mit dem Crontab unter
Versionskontrolle. Seine Verteilung auf Voll-, Delta- und ausgelassene Läufe
hält ein eigener Wächter fest.

Der Unterschied, auf den dieses Dokument baut, bleibt also bestehen — er
verschob sich erst von „Beschreibung gegen Betrieb" zu **Einrichtung gegen
Nachweis**, und für den Zeitplan ist er seit dem 12.10.2026 eingelöst.

Ansonsten beschreibt dieser Teil, wie die Plattform für LN2 und einen echten
Betrieb aussehen soll, und nennt zu jedem Baustein, was er löst und was er
kostet.

## B.1 Das Bild

```text
                        Internet
                           │
                  ┌────────▼────────┐
                  │   Cloudflare    │  Zugang, Anmeldung, WAF
                  │  Access + WAF   │  kein offener Port am Server
                  └────────┬────────┘
                           │  Tunnel (ausgehend aufgebaut)
   ════════════════════════▼════════════════════════════════════
   Privater Server · Docker Compose
     ├─ homepage        Übersicht aller Dienste, eine Startseite
     ├─ admin-web       eigene Oberfläche: Läufe, Releases, Freigabe
     ├─ elasticsearch   Auswertungsindex, aus Gold gespeist
     ├─ kibana          Exploration, Karten, Volltext
     ├─ grafana         Betriebsüberwachung
     ├─ pipeline        die Strecke als Container, zeitgesteuert
     └─ backup          täglich und wöchentlich
   ════════════════════════╤════════════════════════════════════
                           │
                  ┌────────▼────────┐
                  │   SeaweedFS     │  raw, bronze, silver, gold, releases
                  └─────────────────┘  bleibt die Quelle der Wahrheit
```

*Das Bild ist der Plan vom September 2026.* Gebaut ist es mit zwei
Abweichungen: Elasticsearch und Kibana sind auf `srv01` seit dem 6.11.2026
durch das eigene Dashboard ersetzt (B.4), und Grafana war bis zum 30.11.2026
Teil der Serverüberwachung; seither ist es mit einem eigenen Prometheus ein
Dienst des Stapels (B.5).

## B.2 Betrieb: die Strecke als Container

**Was.** Jede Komponente als Docker-Image, zusammengehalten von einem
Compose-Verbund. Die Pipeline selbst wird ein Container, der zeitgesteuert
läuft, statt eines Skripts, das jemand auf seinem Laptop startet.

**Halb gebaut.** Den Compose-Verbund gibt es für die Analysedienste; sie
starten mit einem Befehl und finden einander über ein eigenes Netz. Und seit
dem 6.10.2026 gibt es das Abbild der Strecke selbst: `python:3.13`, die
Abhängigkeiten gepinnt aus `requirements.lock`, die drei DuckDB-Erweiterungen
zur Bauzeit, `config/` und `AENDERUNGEN.md` als Laufzeit-Assets. Zwei Dinge
mussten dafür erst im Code geradegezogen werden, und beide sind der Grund,
warum ein Abbild mehr ist als eine Datei: Die **Projektwurzel** wurde an zwei
Stellen aus `__file__` geraten, was nur bei der editierbaren Installation im
Projekt stimmt — sie kommt jetzt aus `PROJECT_ROOT` oder wird an ihren
Kennzeichen erkannt, und wo sie fehlt, bricht der Lauf mit einem Satz ab statt
im falschen Verzeichnis zu bauen. Und die **Herkunftsangabe** hing an `.git/`,
das nicht ins Abbild gehört; der Commit kommt deshalb beim Bau als
`--build-arg GIT_COMMIT` herein, sonst sagte jedes Manifest aus dem Container
„welcher Code das erzeugt hat: unbekannt".

Vom selben Tag stammt die **Beschreibung** des Serverbetriebs
(`docker-compose.srv01.yml`): der Stapellauf ohne Port und ohne
`unless-stopped`, Kibana mit den vollständigen Traefik-Labels, Elasticsearch
ohne Label und ausserhalb des Routing-Netzes, ein lesendes Jupyter — und je
Dienst eine Speichergrenze, die auf der Maschine **gemessen** wurde, nicht
geschätzt. Die vorher veranschlagten 5'632 MiB lagen 1'307 MiB über dem
Verfügbaren; das ist der Grund, warum die Reihenfolge *erst messen, dann
begrenzen* hier eine eigene Anforderung ist.

**Was davon steht.** Die Beschreibung ist seit dem 8.10.2026 angewandt,
damals mit drei Diensten auf `srv01`; heute sind es sieben (`dashboard`,
`start`, `jupyter`, `admin`, `worker`, der Stapellauf `pipeline` und `kibana`,
das auf `srv01` nur noch den Tunnel zur Vorführung in Google Cloud hält).
Die Abbilder liegen per Digest gepinnt in der Registry, die Tunnel-Routen
und die Access-Anwendung sind seit dem 9.10. von aussen gemessen (B.3), die
Route für `urbancrime-start` seit dem 14.10.2026. Der Zeitplan (montags
04:30, `flock`, Voll-/Delta-Verteiler) feuert seit dem 12.10.2026 und baut
die Releases, die das Dashboard liest (Einleitung zu Teil B).

**Was es löst.** Heute läuft die Strecke auf genau einer Maschine, und ihre
Abhängigkeiten sind ein `requirements.lock` plus die Hoffnung, dass der
richtige Python-Interpreter im `PATH` steht. Ein Image macht daraus eine
Zusicherung — und ist zugleich die Voraussetzung für alles Weitere in diesem
Teil.

**Was es kostet.** Die Ingestion braucht Schlüssel (`CENSUS_API_KEY`,
`SOCRATA_APP_TOKEN`, S3) — im Container kommen sie aus dem Secret-Mechanismus
der Umgebung, nicht aus einer eingebackenen `.env`. Das ist der Punkt, an dem
ein Container-Aufbau am ehesten leise falsch wird.

**Entschieden:** JupyterLab gehört mit in den Verbund, als lesender Dienst
auf `srv01` seit dem 8.10.2026 (`Dockerfile.jupyter`); die ladenden
Notebooks bleiben Entwicklungswerkzeug.

## B.3 Zugang und Sicherheit: kein offener Port

**Was.** Der Server ist aus dem Internet **nicht direkt erreichbar**. Ein
Cloudflare-Tunnel wird vom Server aus nach aussen aufgebaut; eingehend ist
nichts offen. Die Anmeldung übernimmt Cloudflare Access — wer die Dienste
sieht, entscheidet eine Richtlinie dort, nicht ein Passwort im Container.

**Eingerichtet, und zwar gemessen.** Am 9.10.2026 von aussen geprüft:
`urbancrime-kibana.datenwerft.ch` und `urbancrime-jupyter.datenwerft.ch`
antworten beide mit **302** auf das Anmeldetor von Cloudflare Access, und
beide Umleitungen tragen **dieselbe** Anwendungskennung — eine Anwendung über
`urbancrime-*`, nicht eine je Dienst. Ein zufällig gewählter Name derselben
Form löst gar nicht auf; es gibt also keinen Platzhalter, über den ein
künftiger Name ungeschützt durchkäme. Was die Messung **nicht** zeigt: ob
hinter dem Tor etwas antwortet. Access fängt die Anfrage vor dem Ursprung ab,
und eine 302 belegt Cloudflare, DNS und die Anwendung — keinen laufenden
Dienst. Der Wortlaut der Messung steht in
[`intern/AENDERUNGEN.md`](intern/AENDERUNGEN.md) zum 9.10.2026.

**Was es löst.** Bis zum 8.10.2026 gab es nichts zu schützen. Seither stehen
Dienste auf `srv01` — heute Dashboard, Konsole, Jupyter und Einstiegsseite —,
und jeder offene Port wäre eine Angriffsfläche — und die drei Dienste bringen je ein eigenes, schwaches
Benutzerkonzept mit. Ein Tunnel plus ein zentrales Zugangstor ersetzt drei
halbe Lösungen durch eine ganze.

**Was es kostet.** Eine Abhängigkeit von einem Anbieter, und die Anmeldung
funktioniert nur, solange Cloudflare erreichbar ist. Am 17.9.2026 hat das
Projekt genau erlebt, wie sich so etwas anfühlt: `s3.datenwerft.ch` war von
einem Hochschulnetz aus stundenlang nicht erreichbar, weil ein Gerät auf dem
Weg den Hostnamen im TLS-Handshake mitlas und die Verbindung zurücksetzte —
nachgewiesen dadurch, dass dieselbe IP mit einem anderen Hostnamen im
ClientHello sofort antwortete. Ein Tunnel verschiebt diese Abhängigkeit, er
beseitigt sie nicht.

**Entschieden am 9.10.2026:** Der Zugang für die Prüfenden der Semesterarbeit
läuft über Cloudflare — dieselbe Anwendung über `urbancrime-*` wie für jeden
anderen Dienst, kein zweiter Weg daneben. Die eigene, zeitlich befristete
Policy für die Prüfenden ist **zurückgestellt mit Grund**: Jetzt angelegt,
wäre ihre Frist zum Prüfungstermin abgelaufen.

**Eine Anmeldung für alle Dienste.** Seit dem 27.11.2026 nimmt auch Jupyter
die Anmeldung bei Access und verlangt kein eigenes Token mehr
(`serving.jupyter_zugang`). Wer bei Access angemeldet ist, öffnet Dashboard,
Startseite und Jupyter ohne weitere Abfrage. Das Token gilt nur noch für den
Weg ohne Access. Für die Prüfenden heisst das: Sie bekommen mit der Policy
**einen** Zugang und kein Geheimnis vom Server.

## B.4 Auswertung: Elasticsearch — und der Widerspruch, der aufzulösen ist

**Der Widerspruch, offen benannt.** [`ausblick.md`](ausblick.md) Abschnitt 5
hat OpenSearch geprüft und verworfen: *„die falsche Form, nicht die falsche
Grösse — unsere Fragen sind Aggregationen über ein Sternschema, und das ist
SQLs Heimat."* Diese Bewertung war richtig **für die Frage, die dort gestellt
wurde**: Ersetzt es DuckDB als Abfrageschicht? Nein.

**Die Frage ist jetzt eine andere.** Elasticsearch kommt nicht als Ersatz für
den Stern, sondern als **Serving-Index neben ihm** — und dafür sprechen drei
Dinge, die DuckDB nicht leistet:

1. **Kibana ist eine fertige Oberfläche.** Zeitreihen, Karten, Facetten,
   Filter — ohne dass wir ein Dashboard bauen. Für die Tract-Umrisse
   (`tracts.geojson`, 1'066 Flächen) und die Koordinaten je Tat ist die
   Kartendarstellung sofort da.
2. **Volltext über die Beschreibungen.** Das ist keine hypothetische
   Anforderung: Gemessen tragen **23,3 % der Chicagoer Zeilen** eine
   Beschreibung, die für sich genommen mehrdeutig ist — `SIMPLE` steht
   31'565-mal und meint einmal Körperverletzung, einmal Bedrohung. Die
   Mapping-Prüfung ist genau die Aufgabe, für die Volltext und Facetten
   gebaut sind.
3. **Mehrere gleichzeitige Nutzer.** Eine DuckDB-Datei ist für einen Leser
   gedacht; ein Index ist ein Dienst.

**Die Bedingung, unter der das trägt.** Elasticsearch ist ein **abgeleiteter
Index, kein Bestand** — gespeist aus allen Gold-Tabellen, jederzeit neu
aufzubauen, versehen mit der Release-Kennung, aus der er stammt. Die Quelle der
Wahrheit bleibt Parquet. Ohne diese Regel entstünde genau das, was das Projekt
an drei Stellen verhindert: eine zweite Wahrheit mit eigenem Alter.

**Warum alle sechs und nicht nur die mit Text und Ort.** Bis zum 5.10.2026
lagen drei Tabellen hier und zwei in ClickHouse, nach der Regel *nur was Text
oder Ort trägt*. Seit ClickHouse nicht mehr geladen wird, ist das keine
Arbeitsteilung mehr, sondern eine Lücke: `dim_tract_acs` lag in keinem der
beiden Speicher, und damit fehlte der **Nenner** jeder Rate. `fact_offense`
trägt mit `population_vintage` nur den Zeiger darauf. Dass die Liste der
Indizes `gold_pipeline.TABELLEN` erschöpft, ist seither zugesichert und von
einem Test gehalten — eine siebte Gold-Tabelle fällt nicht mehr still daneben.
Bis zum 11.10.2026 stand hier: *„Der Preis: Elasticsearch kennt keinen Join."*
Das stimmt seit 8.19 nicht mehr. ES|QL hat `LOOKUP JOIN`, und die Rate je
1'000 Einwohner wird seither in **einer** Abfrage gerechnet, im Dashboard
selbst und nicht in einer vorberechneten Tabelle — zeichengleich mit den
Abgabedokumenten. Der Preis ist ein anderer und kleiner: Der Nennerindex muss
mit `index.mode: lookup` angelegt sein, sonst lehnt Elasticsearch den Verbund
ab. Wer rechnen will, was nicht im Dashboard steht, nimmt weiter die
DuckDB-Sichten.

**Was es kostet.** Ein Index verdoppelt die Daten und altert, sobald ein neues
Release entsteht — es braucht also einen Neuaufbau je Release und eine sichtbare
Angabe, welchen Stand der Index zeigt. Dazu Speicher: Elasticsearch braucht
für 1,85 Mio Dokumente mit Geo- und Textfeldern erfahrungsgemäss ein Mehrfaches
der 87,3 MB Parquet.

**Entschieden am 1.11.2026:** Die Aggregationen kommen nicht aus
Elasticsearch. Das eigene Dashboard (`serving.dashboard`) liest das aktive
Release mit DuckDB — seit dem 24.11.2026 Zählungen und Raten aus Gold,
auf den Tag genau, die Raten nach der Regel von `gold_pipeline.raten_je_stadt`;
bis dahin kamen die Zählungen aus `comparison_month` —, und auf `srv01`
ersetzt es Elasticsearch und Kibana. Der Anlass war der Speicher: Neben
Kibana blieben dort 37 MiB frei. Lokal bleibt Elasticsearch für Volltext,
Umkreissuche und Exploration.

## B.5 Oberflächen: Homepage, Admin, Grafana

**Gebaut, mit Datum.** Alle drei stehen, unter anderem Namen als im Plan:
Die **Einstiegsseite** (`start`, nginx, Route seit dem 14.10.2026) ist die
homepage. Die **Engineering-Konsole** (`platform_admin`, seit dem 30.10.2026,
auf `srv01` als `admin` und `worker`) ist admin-web. Und **Grafana** hing von
Oktober bis zum 30.11.2026 an der Überwachung des Servers, mit dem Brett
`docker/grafana-brett/urbancrime.json` und neun Alarmregeln
(`docker/prometheus-regeln/urbancrime.yaml`). Weil dieser Grafana nur ein
Admin-Konto kennt, laufen seither ein eigenes Prometheus (`metriken`) und ein
eigener Grafana im Stapel, unter `urbancrime-grafana.datenwerft.ch` mit der
Anmeldung aus Cloudflare Access. Gemeldet wird weiter über den
Telegram-Empfänger des Servers (`storage-architektur.md`, „Der Betriebsblick").
Der Plan darunter bleibt als Begründung stehen.

**homepage** — eine Startseite, die alle Dienste mit Status auflistet. Klein,
aber sie beantwortet die Frage, die bei einem Verbund aus sechs Containern
zuerst kommt: *Was läuft hier eigentlich, und wo?*

**admin-web** — die eigene Oberfläche, und der einzige Teil, der wirklich
gebaut werden muss. Was sie können soll:

| | |
| --- | --- |
| Läufe | welcher Lauf wann, mit welchem Ergebnis, auf welchen Quellen |
| Releases | welche es gibt, welches `AKTUELL` ist, Prüfsummen |
| Freigabe | ein Release zum aktuellen machen — der Handgriff, der heute ein Befehl ist |
| Drift | wie weit der dokumentierte Stand vom gebauten entfernt ist |
| Qualität | `partition_quality` je Stadt und Monat |

Das meiste davon liest nur Manifeste — die Daten dafür liegen bereits vor, in
`pipeline_run.json`, `release.json` und den Tabellen-Manifesten. Das ist der
Grund, warum diese Oberfläche überschaubar ist: Sie zeigt, was die Strecke
ohnehin aufschreibt.

**grafana** — Betriebsüberwachung: läuft der Lauf, wie lange dauert er, wie
alt ist die jüngste Quelle, wie viel liegt in welcher Schicht. Bis Oktober
2026 gab es dafür **keine Alarmierung ausser einem roten CI-Lauf**; das war
die grösste offene Lücke im Betrieb, und die neun Alarmregeln schliessen sie.

**Was es kostet.** Drei Oberflächen sind drei Dinge, die gepflegt werden
wollen — und zwei davon (homepage, Grafana) zeigen nur, was ohnehin
aufgeschrieben wird. Der Nutzen liegt fast ganz bei `admin-web`; die anderen
beiden sind billig, weil sie nichts Eigenes wissen müssen. Wer hier anfängt,
sollte mit `admin-web` anfangen.

## B.6 Sicherung: täglich und wöchentlich

**Gebaut im Oktober 2026.** Gesichert wird nur, was sich nicht nachrechnen
lässt — gepinnte Läufe, gepinnte Releases und das aktuelle Release, damals
382 MiB in 114 Objekten. `orchestration.sicherungssatz` holt sie in das
eigene Volume `urbancrime_sicherung`, und die nächtliche Sicherung von
`srv01` nimmt es mit (`storage-architektur.md`, Abschnitt 6a). Die Rohdaten
fehlten darin bis zum 4.12.2026, drei Census-Läufe bis zum 5.12., die
fortgeschriebene Quellbewegung (`silver/source_change`) und der Zeiger auf das
aktuelle Release bis zum 6.12.; seither sind es 1'329,9 MiB in 1'507 Objekten.

**Offen:** eine Rückspielung als Übung. Ohne sie ist die Sicherung eine
Einrichtung, die noch nichts zurückgebracht hat.

**Was.** Tägliche Sicherung des veränderlichen Teils (Elasticsearch-Indizes,
Grafana- und Admin-Zustand, Konfiguration), wöchentlich ein vollständiger
Stand einschliesslich der Releases.

**Was es löst.** SeaweedFS hält die Daten, aber niemand hat bisher geprüft, was
bei einem Verlust dort passiert. Ein Backup ist erst eines, wenn eine
Rückspielung gelungen ist — das gehört als Übung dazu, nicht als Zeile in einem
Konzept.

**Was hier hilft:** Raw und Bronze sind **unveränderlich**, und jedes Release
trägt SHA-256 je Datei. Eine Rückspielung ist damit nachprüfbar und nicht nur
hoffentlich vollständig.

**Was es kostet.** Platz und eine Regel. Ein Release sind rund 190 MB, eines der Konsole
mit Silver rund 360 MB; ohne
Aufräumregel wächst das linear. Die Regel ist entschieden, am 4.10.2026
([`datenhistorie.md`](intern/datenhistorie.md) 5.5): Es bleiben die gepinnten Releases
und die letzten acht; gelöscht wird nur auf Zuruf mit
`orchestration.aufraeumen`. Eine Sicherung ohne Löschregel wäre nur ein
Aufschub.

## B.7 Cloud: vorbereitet, nicht umgezogen

**Was.** Das Projekt wird so gebaut, dass es sich nach Google Cloud ausrollen
lässt, ohne die Strecke anzufassen. Der PoC läuft weiter auf dem privaten
Server.

**Was dafür schon getan ist** — und das ist der Punkt, der im
Leistungsnachweis zählt:

* **Ein Adressraum für alles Persistierte.** `bronze/city=chicago/…` heisst
  lokal `data/…` und auf S3 `s3://urban-crime/…`. Auf GCS wäre es `gs://…` —
  ein Backend mehr, kein Umbau.
* **Kein Pfad im Code.** Die Pipelines fragen die Ablage nach einem Lesepfad;
  ob der lokal oder entfernt ist, entscheidet die Konfiguration.
* **Läufe sind unveränderlich, Ableitungen wegwerfbar.** Ein Umzug kopiert
  `raw/` und `bronze/` und baut den Rest neu.

**Was noch fehlt:** ein zweites Backend für GCS, die Ingestion als Job statt
als Prozess, und eine Antwort auf die Kostenfrage.

## B.8 Skalierung der Ingestion — die eigentliche technische Frage

Die Ingestion ist der Teil, der bei mehr Städten zuerst bricht, und es ist
**nicht** die Datenmenge, die ihn brechen lässt:

| Achse | heute | was passiert bei zehn Städten |
| --- | --- | --- |
| Zeilen | 1'922'278 | rund 9,4 Mio — DuckDB rechnet das weiterhin interaktiv |
| Laufzeit Ingestion | Detroit 7 s im Delta, 100 s beim ersten vollen Lauf | linear, aber **seriell**: zehn Städte nacheinander |
| Code je Quelle | zwei Pipelines mit je eigener Logik | zehn Pipelines, zehnmal derselbe Fehler |

Zwei Umbauten stehen deshalb an, und sie sind unterschiedlich dringend:

**1. Ein Quellprofil statt zweier Sonderwege.** Heute trägt
`build_crime_offense` Chicago und Detroit in zwei getrennten CTEs. Eine dritte
Stadt bedeutet einen dritten. Ein Profil je Quelle — Feldnamen, Zeitzone,
Crosswalk, Granularität — macht daraus Konfiguration. Das ist der **einzige
echte Blocker** für eine dritte Stadt.

**2. Parallele Ingestion.** Die sechs Ingestion-Stufen laufen heute
nacheinander, obwohl keine von der anderen abhängt. Sie sind fast
ausschliesslich Wartezeit an fremden APIs. In der Cloud wären sie
naheliegenderweise einzelne Jobs; schon lokal brächte Nebenläufigkeit den
grössten Teil der Laufzeit zurück.

**Was dabei nicht verhandelbar ist.** Auch parallel bleibt jeder Lauf
unveränderlich und schreibt sein eigenes Verzeichnis; die Reihenfolge zwischen
den **Gruppen** bleibt streng. Parallel heisst innerhalb der Ingestion, nicht
über die Schichten hinweg.

**Was es kostet.** Das Quellprofil ist ein Umbau an der Stelle, die heute am
besten geprüft ist — `build_crime_offense` trägt die Zeitachse, die
NIBRS-Zuordnung und das Fallebene. Er lohnt sich erst mit der dritten Stadt,
und er will in kleinen Schritten gemacht werden, jeder mit grüner Suite.
Nebenläufigkeit ist billiger, bringt aber nur Laufzeit — kein einziges neues
Ergebnis.

---

## Was dieser Text nicht behauptet

Teil B ist ein Plan, und Pläne altern. Zwei Dinge sind ausdrücklich noch nicht
entschieden:

1. ~~**Ob Elasticsearch die Aggregationen übernimmt**~~ — entschieden am
   1.11.2026: nein, das eigene Dashboard rechnet sie aus dem Release (B.4).
2. ~~**Wann der Referenzstand nachgezogen wird.**~~ — entschieden am
   12.11.2026: nachgezogen, sobald die Drift die Toleranz überschreitet (E-1).
   Gepinnt sind der Stand vom 10.11.2026 und seit dem 3.12.2026 der
   Abgabestand vom 26.11.2026 (A.1); die Drift davor ist in
   [`datenhistorie.md`](intern/datenhistorie.md) 8 festgehalten.

Ein dritter Punkt stand bis zum 9.10.2026 hier: **wie die Prüfenden Zugang
bekommen**, wenn alles hinter Cloudflare Access liegt. Er ist entschieden —
über Access, dieselbe Anwendung über `urbancrime-*` wie für jeden anderen
Dienst, nachgemessen in B.3. Was daran noch fehlt, ist die eigene, zeitlich
befristete Policy für die Prüfenden; sie ist **zurückgestellt mit Grund** und
nicht offen, denn jetzt angelegt wäre ihre Frist zum Prüfungstermin
abgelaufen.

---

**Zu den Zahlen.** Teil A nennt den **Referenzstand** — den
Abgabestand vom 26.11.2026 über die Jahrgänge 2021–2026 (Release
`2026-11-26T05-27-08Z`, gepinnt am 3.12.2026), auf
den sich alle Abgabedokumente beziehen und den 116 Wächter mit dem Marker
`referenzstand` gegen die Parquet-Dateien halten. Wie weit ein frischer Lauf
davon abweicht, weist `orchestration.drift` je Grösse aus; die Zahlen der
Abgabe werden nachgezogen, wenn die Drift eine Toleranz überschreitet, nicht
bei jeder Bewegung der Quellen. Die Speichergrössen in A.1 sind **gemessen**
und werden von `tests/test_platzbedarf_dokumente.py` gegen eine frische
Messung gehalten; nachzuziehen sind sie mit
`python tools/build_platzbedarf.py`.

Teil B nennt keine Zahl, die nicht aus Teil A oder aus einem protokollierten
Lauf stammt.
