# Crime-Data-Gruppe3

[![Tests](https://github.com/artanmusollaj-ops/Crime-Data-Gruppe3/actions/workflows/tests.yml/badge.svg)](https://github.com/artanmusollaj-ops/Crime-Data-Gruppe3/actions/workflows/tests.yml)

Vergleich der Kriminalitätsdaten von **Chicago und Detroit für die Jahrgänge 2021–2026** —
eine Semesterarbeit im CAS Data Engineering.

Die Frage klingt einfach und ist es nicht: *Wo passiert was, wie oft, im
Verhältnis zu wie vielen Menschen?* Beide Städte veröffentlichen ihre Falldaten
offen, aber sie tun es unvergleichbar. Chicago liefert eine Zeile je Delikt und
codiert nach **IUCR**, Detroit eine Zeile je **Anklage** und codiert nach
**MICR**. Chicagos Zeitstempel ist Ortszeit ohne Zonenangabe, Detroits ist UTC.
Und keine der beiden Quellen sagt, zu welcher Stadt ein Gebiet gehört — ohne
Stadtgrenze gibt es keinen Nenner und damit keine Rate je Einwohner.

Dieses Repository baut die Strecke, die aus zwei unvergleichbaren Quellen eine
vergleichbare Tabelle macht, und die Dienste, mit denen man sie liest.

**Der Stand in Zahlen** — was gerade in den Schichten liegt:

| | |
| --- | ---: |
| Jahrgänge | **2021–2026**, 2026 als Teiljahr |
| `silver/crime_offense` | 1'922'278 Zeilen (Detroit: eine Anklage) |
| `gold/fact_offense` | 1'900'131 Zeilen (eine Tat) |

Und die Raten, **für den Jahrgang 2024** — eine Rate braucht einen Zeitraum,
der Bestand trägt sechs:

| | |
| --- | ---: |
| Chicago | 256'317 Fälle · 2'713'800 Einwohner · **94,4** je 1'000 |
| Detroit | 79'619 Fälle · 638'635 Einwohner · **124,7** je 1'000 |
| Tatebene (`fact_offense`) | Chicago 256'347 · Detroit 85'701 Taten; je 1'000: Chicago **94,5** · Detroit **134,2** |

Vorn steht die **Fallebene**: je Vorfall das schwerste Delikt, nach derselben
Regel für beide Städte (`counts_case`). Die Tatebene zählt jedes Delikt.

---

## 1 · Wie es funktioniert

```text
        Chicago ─┐
        Detroit ─┤
  Census TIGER ──┼──▶  raw ─▶ bronze ─▶ silver ─▶ gold ─▶ serving ─▶ releases
    Census ACS ──┤       │       │         │        │        │           │
     NOAA GHCN ──┤    Beweis  geparst   gedeutet  Stern   Abfragen   freigegeben
       Gebiete ──┘
```

Sechs Quellen: die Falldaten beider Städte, Census-Geometrien (TIGER) und
Einwohner (ACS), das Wetter je Stadt (NOAA) und die Polizeibezirke und
Stadtteile beider Städte (*Gebiete*).

| Schicht | Was sie ist |
| --- | --- |
| **raw** | die Antwort der Quelle, Byte für Byte, mit SHA-256. Nicht rekonstruierbar |
| **bronze** | daraus abgeleitetes Parquet mit gepinntem Schema. Deutet nichts |
| **silver** | die erste deutende Schicht: Typen, Einheiten, Zeitzonen, NIBRS, Raum |
| **gold** | Sternschema mit einer Faktentabelle je Tat, acht Dimensionen und zwei Brücken |
| **serving** | DuckDB-Sichten über die Schichten, dazu fünf aus Gold abgeleitete Vergleichstabellen und die Quellbewegung |
| **releases** | ein freigegebener Gesamtstand unter einer Kennung, unveränderlich, mit Prüfsummen |

- **Ingestion.** Jeder Abruf ist ein unveränderlicher Lauf, zuerst raw, dann
  bronze, unter derselben `run_id`. Nichts wird überschrieben. Nach dem ersten
  Vollabzug laden Chicago und Detroit nur noch, was sich seit dem letzten Lauf
  geändert hat.
- **Silver** übersetzt drei Dinge auf einmal: die Deliktcodes beider Städte
  auf die bundesweite Liste **NIBRS** (über die Crosswalks in `config/`),
  die Zeit auf UTC und Ortszeit, und jeden Fall auf einen Census Tract.
  Nichts wird weggeworfen: Unverortete oder nicht zugeordnete Fälle sind
  gekennzeichnet und bleiben zählbar.
- **Gold** ist ein Sternschema mit einer Zeile je **Tat**. Detroit liefert je
  Vorfall mehrere Anklagen; wer Zeilen zählt, zählt Detroit zu hoch.
- **Serving** leitet daraus Vergleichstabellen je Tag, Woche, Monat und Tract
  ab und eine DuckDB-Datei mit Sichten über alle Schichten.
- **Ein Release** fasst den ganzen Stand unter einer Kennung zusammen. Der Zeiger
  `releases/AKTUELL.json` sagt, welches gilt. Alle Leser lösen darüber auf.
- **Die Ablage** ist entweder lokal (`data/`) oder der gemeinsame Eimer auf
  SeaweedFS (S3). Die Befehle sind in beiden Fällen dieselben.

**Im Betrieb** läuft der ganze Stapel auf dem Server `srv01` in Docker. Jeden
Montag um 04:30 reiht der Zeitplan einen Lauf in die **Engineering-Konsole**
ein. Sie lädt die Quellen, baut einen Kandidaten, lässt ihn vom Qualitätstor
prüfen und setzt ihn als neues Release ein. Gelesen wird über vier Dienste
hinter einer Anmeldung (Cloudflare Access):

| Dienst | wofür |
| --- | --- |
| Einstiegsseite | was im aktuellen Release liegt, mit Kennzahlen und den Wegen zu den übrigen Diensten |
| Dashboard | acht Bretter von »Überblick« bis »Quellbewegung«, aus dem aktiven Release |
| Jupyter | die Notebooks auf dem Datenstand des aktiven Release |
| Engineering-Konsole | Mapping-Korrekturen mit Review, Läufe, Freigaben |

Wie der Aufbau zusammenhängt, steht in
[`docs/architektur.md`](docs/architektur.md), der Betrieb auf `srv01` in
[`docs/storage-architektur.md`](docs/storage-architektur.md) Abschnitt 16.

---

## 2 · Installieren

**Voraussetzungen:** Python 3.11 oder neuer, Git. Das Projekt nicht in einen
Sync-Ordner legen (`~/Documents`, OneDrive, iCloud Drive); Sync-Dienste
beschädigen die virtuelle Umgebung und `.git/`.

### 2.1 Umgebung anlegen

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

`requirements.txt` installiert das Projekt editierbar. Wer **exakt** den Stand
will, mit dem CI unter Python 3.13 läuft:

```bash
python -m pip install -r requirements.lock && python -m pip install -e . --no-deps
```

Mit Anaconda oder Miniconda auf dem Rechner zeigt `python` oft auf Conda. Dann
den Interpreter beim Anlegen ausschreiben und danach mit `which python`
prüfen; Einzelheiten im
[Werkstattbuch 1.1](docs/intern/werkstattbuch.md#11-umgebung-anlegen).

**Nur macOS:** Python von python.org bringt keine Zertifikate mit, und die
Detroit-Pipeline scheitert dann mit `CERTIFICATE_VERIFY_FAILED`. Einmal je
Rechner:

```bash
open "/Applications/Python 3.13/Install Certificates.command"
```

### 2.2 Schlüssel hinterlegen

Eine Datei `.env` im Projekt-Root, nach dem Muster von `.env.example`. Sie ist
über `.gitignore` ausgeschlossen. Lokal genügen zwei Zeilen:

```text
CENSUS_API_KEY=dein_schluessel     # Pflicht für die ACS-Daten
SOCRATA_APP_TOKEN=dein_token       # optional, für Chicago
```

Den Census-Schlüssel gibt es kostenlos unter
<https://api.census.gov/data/key_signup.html>. Ohne ihn antwortet die API mit
einer HTML-Seite „Missing Key“ statt mit einem Fehler; die Pipeline erkennt
das und bricht ab.

Ohne `STORAGE_BACKEND` arbeitet alles lokal in `data/`. Wer den gemeinsamen
Bestand auf SeaweedFS nutzen will, ergänzt:

```text
STORAGE_BACKEND=hybrid             # lokal zuerst, SeaweedFS als Rückfall
S3_ENDPOINT=s3.datenwerft.ch
S3_ACCESS_KEY=dein_schluessel
S3_SECRET_KEY=dein_geheimnis
```

`python -m storage` prüft danach Modus, Endpoint und Verbindung, ohne die
Schlüssel zu drucken.

### 2.3 Einrichtung prüfen

```bash
python -m pytest
```

Der Standardlauf wählt 3'542 Tests aus. Erwartet wird **grün** ohne
Netzzugriff und ohne Schlüssel; die Tests arbeiten mit kleinen Fixtures und
simulierten Quellen.

Die Summenzeile nennt daneben **112 abgewählte**. Das sind die Wächter mit dem
Marker `referenzstand`, die die Zahlen der Abgabedokumente gegen die gebauten
Daten halten. Ohne gebaute Daten sagen sie nichts; nach einem Silver- oder
Gold-Neubau laufen sie mit:

```bash
python -m pytest                     # alles ausser dem Referenzstand
python -m pytest -m referenzstand    # genau diese Wächter
python -m pytest -m ""               # beides zusammen, alle 3'654
```

---

## 3 · Bedienen

### 3.1 Die ganze Strecke

```bash
python -m orchestration.run_all                  # alles, inklusive Ingestion
python -m orchestration.run_all --ohne-ingestion # nur neu ableiten
python -m orchestration.run_all --trocken        # nur zeigen, was liefe
python -m orchestration.run_all --jahre 2021-2026 --bis silver   # mehrere Jahrgänge
```

Der Gesamtlauf kennt die Reihenfolge, bricht bei der ersten gescheiterten
Stufe ab und schreibt `data/pipeline_run.json`. `--jahre` nimmt `2024`,
`2021-2026` oder `2021,2023`. Von einem leeren `data/` aus dauert der erste
Lauf rund zehn Minuten, das meiste davon Wartezeit an den APIs. Die Daten
wandern nie über Git.

### 3.2 Einzelne Stufen

Jede Schicht liest die darunter; die Reihenfolge ist deshalb nicht beliebig.

```bash
# Ingestion: raw und bronze
python -m chicago_pipeline.download_chicago
python -m detroit_pipeline.extract_detroit --mode delta --years 2024
python -m census_pipeline.download_tiger --auslieferung tract
python -m census_pipeline.download_tiger --auslieferung place
python -m census_pipeline.download_acs
python -m weather_pipeline.download_noaa
python -m gebiete_pipeline.download_gebiete

# Silver
python -m silver_pipeline.build_tract          # zuerst: crime_offense braucht ihn
python -m silver_pipeline.build_place
python -m silver_pipeline.build_weather_day
python -m silver_pipeline.build_police_area
python -m silver_pipeline.build_community_area
python -m silver_pipeline.build_crime_offense
python -m silver_pipeline.build_source_change  # die Quellbewegung zwischen Vollabzügen

# Gold und Serving
python -m gold_pipeline.build_gold
python -m serving.build_comparison
python -m serving.build_analysis_db
python -m serving.export_geojson
```

Jedes Modul nimmt `--data-root` und zeigt seine Optionen mit `--help`. Für
einen kleinen Versuch ohne Spuren im echten `data/`:
`python -m chicago_pipeline.download_chicago --data-root /tmp/chicago-test --max-records 5`.

Eine Mapping-Korrektur gehört nie in die Crosswalks
(`config/iucr_nibrs_mapping.csv`, `config/micr_nibrs_mapping.csv`, beide
erzeugt), sondern als Zeile in `config/mapping_overrides.csv`, im Betrieb über
die Engineering-Konsole.

### 3.3 Abfragen

```bash
duckdb -readonly data/serving/analyse.duckdb
```

Die Rate je 1'000 Einwohner, als Stern-Join:

```sql
WITH einwohner AS (
    SELECT city, sum(population) AS n
    FROM dim_tract WHERE city IS NOT NULL GROUP BY 1
)
SELECT t.city, count(*) AS delikte, any_value(e.n) AS einwohner,
       round(count(*) * 1000.0 / any_value(e.n), 1) AS je_1000
FROM fact_offense f
JOIN dim_tract t ON t.geoid = f.tract_geoid
JOIN einwohner e ON e.city  = t.city
WHERE t.city IS NOT NULL
GROUP BY 1 ORDER BY je_1000 DESC;
```

**`WHERE t.city IS NOT NULL` nie vergessen.** `dim_tract` enthält auch die
Tracts ausserhalb der Stadtgrenzen; ohne den Filter zählen Vorstädte mit.
Diese Abfrage zählt alle Delikte, also die Tatebene. Die Rate der Tabelle oben
(Fallebene) rechnet `gold_pipeline.raten_je_stadt`. Was jede Spalte bedeutet,
steht im [Feldkatalog](docs/feldkatalog.md).

### 3.4 Dashboard und Notebooks

```bash
python -m serving.dashboard --data-root data    # http://127.0.0.1:8050
python -m serving.build_einstieg                # erzeugt docs/einstieg.html
```

Die Notebooks unter `notebooks/` laufen in jedem Jupyter mit dem Kernel der
Umgebung (`ipykernel` ist mit installiert, JupyterLab selbst nicht); auf
`srv01` steht Jupyter als Dienst bereit. Sie erklären die Quellen einzeln
(01, 11, 21, 22, 32), prüfen die Datenqualität je Stadt (03, 13) und belegen
die Befunde (34 bis 37). Ausgeführt, mit allen Ausgaben, liegen sie unter
[`docs/nachweise/`](docs/nachweise/README.md).

### 3.5 Ablage und Releases

| Modus | Lesen | Schreiben |
| --- | --- | --- |
| `local` (Vorgabe) | `data/` | `data/` |
| `hybrid` | lokal, wenn die Datei da ist, sonst SeaweedFS | lokal, nach der Prüfung publiziert |
| `s3` | immer SeaweedFS | lokal als Arbeitsraum, publiziert, lokale Kopie entfernt |

```bash
python -m orchestration.release liste           # jedes Release, lokal und oben
python -m orchestration.release holen --nur-datenbank   # die analyse.duckdb des aktuellen
python -m orchestration.release holen --einsetzen      # das ganze Release an die festen Pfade
```

Im Modus `hybrid` oder `s3` bildet jeder grüne Gesamtlauf ein Release. **Auf
`srv01` verwaltet seit dem 28.11.2026 die Engineering-Konsole den gemeinsamen
Eimer.** Probebauten auf dem eigenen Rechner deshalb nur mit
`STORAGE_BACKEND=local`; ein lokaler Lauf gegen den Eimer veröffentlichte an
der Konsole vorbei.

### 3.6 Aufräumen und einen Stand festhalten

```bash
python -m orchestration.aufraeumen             # zeigt je Quelle, was bleibt und warum
python -m orchestration.aufraeumen --loeschen  # löscht die entbehrlichen Läufe
python -m orchestration.aufraeumen --pinnen LN1  # hält einen Stand dauerhaft fest
```

Ohne `--loeschen` geschieht nichts. Ein gepinnter Stand steht in
`config/referenzstand.csv` und überlebt jedes Aufräumen.

### 3.7 Im Container

```bash
docker build -t urban-crime --build-arg GIT_COMMIT=$(git rev-parse HEAD) .
docker run --rm -v "$PWD/data:/app/data" --env-file .env urban-crime
```

Lokal startet `docker compose up -d` daneben Elasticsearch und Kibana.
`docker-compose.srv01.yml` beschreibt den Stapel auf dem Server.

---

## 4 · Wenn etwas klemmt

| Symptom | Ursache und Abhilfe |
| --- | --- |
| `ModuleNotFoundError: No module named 'chicago_pipeline'` | Die editierbare Installation greift nicht. Zuerst `which python` prüfen: Läuft ein anderer Interpreter als der der Umgebung, oder wurde `.venv` neu angelegt ohne `python -m pip install -r requirements.txt`, fehlt die Installation schlicht. Notlösung: `export PYTHONPATH=src/crime`. Die Tests brauchen das nicht, `pyproject.toml` setzt `pythonpath` für pytest ohnehin. |
| Prompt zeigt `(.venv)`, `which python` zeigt auf Conda | Die Umgebung wurde verschoben oder mit dem Conda-Python angelegt; ihr `PATH`-Eintrag geht ins Leere. `.venv` löschen und neu anlegen. `conda deactivate` behebt es nicht. |
| Unerwartete Paketversionen, etwa ein älteres `pyarrow` | Es läuft der Conda-Interpreter statt der Umgebung. Prüfen mit `which python` und `python -c "import pyarrow; print(pyarrow.__version__)"`. |
| `CERTIFICATE_VERIFY_FAILED` bei Detroit | Abschnitt 2.1, „Nur macOS“. Alternativ nur für die Sitzung: `export SSL_CERT_FILE=$(python -c "import certifi; print(certifi.where())")`. |
| `CENSUS_API_KEY fehlt` | Abschnitt 2.2. Der Schlüssel ist kostenlos und wird sofort per Mail zugestellt. |
| Census antwortet mit „Missing Key" trotz Schlüssel | Der Schlüssel steht in `.env`, aber das Programm läuft aus einem anderen Verzeichnis. `.env` wird ab dem **aktuellen** Verzeichnis gesucht — aus dem Projekt-Root starten. |
| `Kein erfolgreicher Detroit-Bronze-Lauf` beim Silver-Bau | Bronze fehlt oder kein Lauf trägt `status: SUCCESS`. Erst die Ingestion aus 3.2. |
| `Nur NDJSON-Bestände aus der Zeit vor dem Zeitzonen-Fix` | Alte Detroit-Daten. Ihr Jahresfenster war in UTC gezogen statt in Detroiter Ortszeit und enthält Fälle aus dem falschen Jahr. Neu laden: `python -m detroit_pipeline.extract_detroit --mode full --years 2024`. |
| `Kein Release, es fehlt: serving/dataset=…` | Die Serving-Tabellen sind nicht gebaut. Ein Release ist der ganze Stand oder keiner: `python -m orchestration.run_all --ohne-ingestion`. |
| `Verwalteter Datenbestand: Aktion über die Engineering-Konsole …` | Der Bestand wird von der Konsole verwaltet; direkte Schreiber sind gesperrt. Einen Lauf über die Konsole einreihen, nicht von Hand bauen. |
| SeaweedFS antwortet nicht, oder ein Upload scheitert | `python -m storage` zeigt Modus, Endpoint, DNS und Verbindung, ohne Schlüssel zu drucken. Die übrigen Fälle stehen in [`docs/storage-architektur.md`](docs/storage-architektur.md) 14. |
| DuckDB meldet, die Datei sei gesperrt | Eine andere Sitzung hält `analyse.duckdb` schreibend offen. Mit `-readonly` beziehungsweise `read_only=True` können beliebig viele Leser gleichzeitig zugreifen. |
| Dateien mit „ 2" im Namen, wechselnde Rechte | Ein Sync-Dienst greift in den Ordner. Konfliktkopien entfernen — auch die ohne Endung, etwa `METADATA 2` (`find .venv \( -name "* [0-9]" -o -name "* [0-9].*" \) -delete`) —, neu installieren, und das Projekt aus dem Sync-Ordner nehmen. |

---

## 5 · Tests

```bash
ruff check src tests tools   # zuerst: ungenutzte Importe, undefinierte Namen
python -m pytest
```

**3'654 Tests**, alle ohne Netzzugriff und ohne Schlüssel. Sie prüfen die
Pipelines mit kleinen Fixtures und simulierten Quellen, die Ablage mit einem
S3 im Speicher, die Reproduzierbarkeit der Crosswalks aus den amtlichen PDFs
und die Zahlen der Abgabedokumente gegen die gebauten Daten.

GitHub Actions führt die Suite auf jedem Pull Request unter Linux mit Python
3.11 aus, auf `main` zusätzlich unter Windows mit 3.13. Im Linux-CI-Lauf
werden hochgerechnet **3'455 der 3'542 Tests** des Standardlaufs ausgeführt
(am PR-Lauf zu bestätigen, nicht gemessen); der Rest braucht gebaute Daten,
die nicht versioniert sind. Montags fährt der Workflow `datenlauf.yml` die
ganze Strecke mit echten Daten und führt die Notebooks aus, die Zahlen
belegen.

---

## Mehr

| Was | Wo |
| --- | --- |
| **Welches Dokument für wen** — Abgabe, intern, erzeugt | [`docs/README.md`](docs/README.md) |
| Warum es so gebaut ist, Messungen, Fallen und jede Einzelheit zur Bedienung | [`docs/intern/werkstattbuch.md`](docs/intern/werkstattbuch.md) |
| Konzept, Methode, Befunde | [`docs/ln2_konzept.md`](docs/ln2_konzept.md) |
| Ist- und Ziel-Architektur, auch als [A4-Seite](docs/architektur-einseiter.html) | [`docs/architektur-ist-und-ziel.md`](docs/architektur-ist-und-ziel.md) |
| Woher eine Zahl kommt, Stufe für Stufe | [`docs/eine-zahl.md`](docs/eine-zahl.md) |
| Vier Arten zu zählen, und was sich nicht addiert | [`docs/zaehlperspektiven.md`](docs/zaehlperspektiven.md) |
| Die Ablage: Modi, Publizieren, Holen, Releases, Betrieb | [`docs/storage-architektur.md`](docs/storage-architektur.md) |
| Die Engineering-Konsole bedienen und betreiben | [`docs/intern/ENGINEERING_KONSOLE.md`](docs/intern/ENGINEERING_KONSOLE.md) |
| Jedes Modul, jede Funktion | [`docs/referenz/`](docs/referenz/index.html) |
| Was sich wann geändert hat und warum | [`docs/intern/AENDERUNGEN.md`](docs/intern/AENDERUNGEN.md) |
