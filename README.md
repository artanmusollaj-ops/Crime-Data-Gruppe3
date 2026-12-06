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

**Voraussetzungen:** Python 3.11 oder neuer, Git. Für die Dienste aus
Abschnitt 4 zusätzlich Docker mit Compose (Docker Desktop oder Docker Engine)
und mindestens **6 GB Arbeitsspeicher für Docker**, wenn alle Dienste laufen:
Elasticsearch, Kibana, ClickHouse, Prometheus und Grafana belegen zusammen rund
3,2 GiB, der Worker der Engineering-Konsole während eines Laufs bis 1,25 GiB
dazu (4 · Speicher). Alle Docker-Dienste sind optional. Das Projekt
nicht in einen Sync-Ordner legen (`~/Documents`, OneDrive, iCloud Drive);
Sync-Dienste beschädigen die virtuelle Umgebung und `.git/`.

```bash
git clone https://github.com/artanmusollaj-ops/Crime-Data-Gruppe3.git
cd Crime-Data-Gruppe3
```

### 2.1 Umgebung anlegen

Mit Python 3.13 oder 3.11, den beiden Fassungen, die die CI prüft:

```bash
python3.13 -m venv .venv
source .venv/bin/activate
which python
python --version
python -m pip install -r requirements.txt
```

`which python` muss auf `…/.venv/bin/python` zeigen.

Die Befehlsblöcke in diesem README tragen keine Kommentare: Die zsh, auf macOS
die Vorgabe, nimmt ein `#` in einer interaktiven Sitzung sonst als Argument
(`setopt interactivecomments` schaltet das um).

`requirements.txt` installiert das Projekt editierbar. Wer **exakt** den Stand
will, mit dem CI unter Python 3.13 läuft:

```bash
python -m pip install -r requirements.lock && python -m pip install -e . --no-deps
```

**Mit Anaconda oder Miniconda** zeigt `python` meist auf Conda; der Prompt
trägt dann `(base)`. Eine Umgebung, die mit diesem Interpreter angelegt wird,
erbt dessen Fassung, etwa Python 3.14, die die CI nicht prüft, und die
Zertifikate unten wirken auf sie nicht. Deshalb den Interpreter ausschreiben,
auf macOS mit Python von python.org:

```bash
conda deactivate
/Library/Frameworks/Python.framework/Versions/3.13/bin/python3.13 -m venv .venv
```

`conda deactivate` ist optional; es nimmt `(base)` aus dem Weg.

Eine schon angelegte Umgebung mit der falschen Fassung löschen
(`rm -rf .venv`) und neu anlegen. Einzelheiten im
[Werkstattbuch 1.1](docs/intern/werkstattbuch.md#11-umgebung-anlegen).

**Nur macOS:** Python von python.org bringt keine Zertifikate mit, und die
Detroit-Pipeline scheitert dann mit `CERTIFICATE_VERIFY_FAILED`. Einmal je
Rechner:

```bash
open "/Applications/Python 3.13/Install Certificates.command"
```

### 2.2 Schlüssel hinterlegen

Die Vorlage **kopieren**, nicht umbenennen, und darin den Census-Schlüssel
eintragen:

```bash
cp .env.example .env
```

`.env.example` gehört zum Repository; vier Tests lesen sie und schlagen fehl,
wenn sie fehlt. Die `.env` ist über `.gitignore` ausgeschlossen. Die Vorlage
steht auf `STORAGE_BACKEND=local`, leere Zeilen gelten als nicht gesetzt.
Lokal braucht es nur zwei Werte:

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

Der Standardlauf wählt 3'661 Tests aus. Erwartet wird **grün** ohne
Netzzugriff und ohne Schlüssel; die Tests arbeiten mit kleinen Fixtures und
simulierten Quellen.

Die Summenzeile nennt daneben **116 abgewählte**. Das sind die Wächter mit dem
Marker `referenzstand`, die die Zahlen der Abgabedokumente gegen die gebauten
Daten halten. Ohne gebaute Daten sagen sie nichts; nach einem Silver- oder
Gold-Neubau laufen sie mit:

| Befehl | Was läuft |
| --- | --- |
| `python -m pytest` | alles ausser dem Referenzstand |
| `python -m pytest -m referenzstand` | genau diese Wächter |
| `python -m pytest -m ""` | beides zusammen, alle 3'777 |

Die Wächter halten die Zahlen des gepinnten Abgabestands. Wer die Strecke neu
aus den Quellen aufbaut, lädt neuere Daten, und dann weichen Zählungen und
Raten erwartbar ab: Ein Aufbau am 3.12.2026 ergab 1'927'319 Taten in
`gold/fact_offense` statt 1'900'131. Damit ist aber nicht jeder rote Wächter
erklärt. Jede Abweichung ist einzeln einzuordnen: als neuer Datenstand oder
als verletzte Eigenschaft, etwa in Struktur oder Zuordnung. Die Referenzwerte
werden dafür nicht angepasst. Gegen den Abgabestand selbst prüft ein Nachbau
aus dem Archiv (2.4).

### 2.4 Den Abgabestand aus dem Archiv nachbauen

Der Abgabestand liegt am Release
[`ln2-abgabe`](https://github.com/artanmusollaj-ops/Crime-Data-Gruppe3/releases/tag/ln2-abgabe):
der Tag mit dem Code und das Archiv `ln2-abgabe-daten.tar` (1,4 GB). Das Archiv
enthält alles, was sich nicht nachrechnen lässt: die gepinnten Läufe mit Raw
und Bronze, die fortgeschriebene Quellbewegung (`silver/source_change`), die
gepinnten Releases mit dem Abgabe-Release `2026-11-26T05-27-08Z` und den Zeiger
darauf. Silver, Gold und Serving entstehen daraus neu, ohne Quellen, Schlüssel
oder Objektspeicher. Das Archiv kommt neben das Repository, nicht hinein:

```bash
git checkout ln2-abgabe
mkdir -p ../ln2-abgabe
curl -L -o ../ln2-abgabe/ln2-abgabe-daten.tar https://github.com/artanmusollaj-ops/Crime-Data-Gruppe3/releases/download/ln2-abgabe/ln2-abgabe-daten.tar
curl -L -o ../ln2-abgabe/SHA256SUMS.txt https://github.com/artanmusollaj-ops/Crime-Data-Gruppe3/releases/download/ln2-abgabe/SHA256SUMS.txt
(cd ../ln2-abgabe && shasum -a 256 -c SHA256SUMS.txt)
tar -xf ../ln2-abgabe/ln2-abgabe-daten.tar -C data
STORAGE_BACKEND=local python -m orchestration.run_all --ohne-ingestion --jahre 2021-2026
python -m pytest -m referenzstand
```

Der Nachbau dauert rund zwei Minuten. Danach hat Silver denselben
Fingerabdruck wie das Abgabe-Release, Gold dieselben 1'900'131 Taten, und die
116 Referenzwächter sind grün. Sieben davon brauchen Elasticsearch und Kibana
mit dem geladenen Release und überspringen sich ohne sie; mit
`docker compose --profile analyse up -d` (Abschnitt 4) laufen auch sie.

---

## 3 · Bedienen

### 3.1 Die ganze Strecke

Der ganze Stand, mit Release:

```bash
python -m orchestration.run_all --jahre 2021-2026 --release
```

| Variante | Wofür |
| --- | --- |
| `python -m orchestration.run_all --jahre 2024 --release` | ein Jahrgang, für einen ersten Versuch |
| `python -m orchestration.run_all --ohne-ingestion --release` | nur neu ableiten |
| `python -m orchestration.run_all --trocken` | nur zeigen, was liefe |

**`--jahre` gehört dazu.** Ohne die Angabe baut der Lauf nur den Jahrgang 2024;
der Studienzeitraum ist 2021–2026, und die Notebooks 36 und 38 rechnen mit
allen sechs Jahrgängen. `--jahre` nimmt `2024`, `2021-2026` oder `2021,2023`.

**`--release` gehört lokal ebenfalls dazu.** Im Modus `local` bildet der Lauf
sonst kein Release, und Dashboard, Elasticsearch und Kibana lesen das aktive
Release. Nachholen geht mit `python -m orchestration.release erstellen`.

Der Gesamtlauf kennt die Reihenfolge, bricht bei der ersten gescheiterten
Stufe ab und schreibt `data/pipeline_run.json`. Gemessen am 2.12.2026 in einem
frischen Klon: ein Jahrgang 6½ Minuten, das meiste davon Wartezeit an den
APIs. Die Daten wandern nie über Git.

### 3.2 Einzelne Stufen

Jede Schicht liest die darunter; die Reihenfolge ist deshalb nicht beliebig.
Zuerst die Ingestion, also raw und bronze:

```bash
python -m chicago_pipeline.download_chicago
python -m detroit_pipeline.extract_detroit --mode delta --years 2024
python -m census_pipeline.download_tiger --auslieferung tract
python -m census_pipeline.download_tiger --auslieferung place
python -m census_pipeline.download_acs
python -m weather_pipeline.download_noaa
python -m gebiete_pipeline.download_gebiete
```

Dann Silver; `build_tract` zuerst, weil `build_crime_offense` ihn braucht, und
`build_source_change` hält die Quellbewegung zwischen Vollabzügen fest:

```bash
python -m silver_pipeline.build_tract
python -m silver_pipeline.build_place
python -m silver_pipeline.build_weather_day
python -m silver_pipeline.build_police_area
python -m silver_pipeline.build_community_area
python -m silver_pipeline.build_crime_offense
python -m silver_pipeline.build_source_change
```

Dann Gold und Serving:

```bash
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

Die Kommandozeile `duckdb` kommt nicht mit `requirements.txt` (macOS:
`brew install duckdb`). Ohne sie geht dieselbe Abfrage in Python, mit
`duckdb.connect("data/serving/analyse.duckdb", read_only=True)`.

Die Rate je 1'000 Einwohner für den Jahrgang 2024, als Stern-Join:

```sql
WITH einwohner AS (
    SELECT t.city, sum(a.population) AS n
    FROM dim_tract t
    JOIN dim_tract_acs a ON a.geoid = t.geoid AND a.vintage = 2024
    WHERE t.city IS NOT NULL
    GROUP BY 1
)
SELECT t.city,
       count(*) FILTER (f.counts_case) AS faelle,
       any_value(e.n)                  AS einwohner,
       round(count(*) FILTER (f.counts_case) * 1000.0 / any_value(e.n), 1) AS je_1000
FROM fact_offense f
JOIN dim_tract t ON t.geoid = f.tract_geoid
JOIN einwohner e ON e.city  = t.city
WHERE t.city IS NOT NULL AND year(f.date) = 2024
GROUP BY 1 ORDER BY je_1000 DESC;
```

Sie ergibt genau die Fälle, Einwohner und Raten der Tabelle oben; ein Test
führt sie gegen den gebauten Bestand aus. Drei Dinge daran sind nicht frei:

- **`WHERE t.city IS NOT NULL` nie vergessen.** `dim_tract` enthält auch die
  Tracts ausserhalb der Stadtgrenzen; ohne den Filter zählen Vorstädte mit.
- **Die Einwohner stehen in `dim_tract_acs`**, je Tract und ACS-Vintage, nicht
  in `dim_tract`. Für ein Jahr gilt das Vintage, das `fact_offense` in
  `population_vintage` nennt; für 2024 ist es 2024, für 2025 und 2026 ebenfalls.
- **`counts_case`** zählt Fälle, die Fallebene der Abgabe. Ohne den Filter
  zählt die Abfrage jedes Delikt, also die Tatebene (94,5 und 134,2).

Die Rate aller Jahre rechnet `gold_pipeline.raten_je_stadt`. Was jede Spalte
bedeutet, steht im [Feldkatalog](docs/feldkatalog.md).

### 3.4 Dashboard und Notebooks

```bash
python -m serving.dashboard --data-root data
```

Danach <http://127.0.0.1:8050> öffnen; `--port 8051` wählt einen anderen
Port. Läuft die Engineering-Konsole lokal (Abschnitt 4.2), zeigt »Datenqualität«
die Spalte »Aktion« mit dem Absprung in den Vorschlagseditor nur, wenn das
Dashboard die Adresse der Konsole kennt:

```bash
DASHBOARD_KONSOLE_URL=http://127.0.0.1:18765 python -m serving.dashboard --data-root data
```

Ohne die Variable fehlt die Spalte, ohne Fehlermeldung. `python -m serving.build_einstieg` erzeugt die Einstiegsseite
`docs/einstieg.html`. Das Dashboard liest das aktive Release (Abschnitt 3.1, `--release`) und lädt
seinen Bestand beim ersten Aufruf, rund 20 Sekunden.

Die Notebooks unter `notebooks/` laufen in jedem Jupyter mit dem Kernel der
Umgebung (`ipykernel` ist mit installiert, JupyterLab selbst nicht), im
Container aus Abschnitt 4.3 oder auf `srv01` als Dienst. Sie erklären die Quellen einzeln
(01, 11, 21, 22, 32), prüfen die Datenqualität je Stadt (03, 13) und belegen
die Befunde (34 bis 38). Ausgeführt, mit allen Ausgaben, liegen alle sechzehn
unter [`docs/nachweise/`](docs/nachweise/README.md), als Notebook und als HTML.
Die Notebooks zu den Quellen fragen diese live ab; ihre Ausgaben zeigen den
Stand der Quelle am Tag des Nachweises.

### 3.5 Ablage und Releases

| Modus | Lesen | Schreiben |
| --- | --- | --- |
| `local` (Vorgabe) | `data/` | `data/` |
| `hybrid` | lokal, wenn die Datei da ist, sonst SeaweedFS | lokal, nach der Prüfung publiziert |
| `s3` | immer SeaweedFS | lokal als Arbeitsraum, publiziert, lokale Kopie entfernt |

| Befehl | Was es tut |
| --- | --- |
| `python -m orchestration.release liste` | jedes Release, lokal und oben |
| `python -m orchestration.release erstellen` | ein Release aus Gold und Serving bilden |
| `python -m orchestration.release holen --nur-datenbank` | die `analyse.duckdb` des aktuellen holen (braucht SeaweedFS) |
| `python -m orchestration.release holen --einsetzen` | das ganze Release an die festen Pfade setzen (braucht SeaweedFS) |

Im Modus `hybrid` oder `s3` bildet jeder grüne Gesamtlauf ein Release. **Auf
`srv01` verwaltet seit dem 28.11.2026 die Engineering-Konsole den gemeinsamen
Eimer.** Probebauten auf dem eigenen Rechner deshalb nur mit
`STORAGE_BACKEND=local`; ein lokaler Lauf gegen den Eimer veröffentlichte an
der Konsole vorbei.

### 3.6 Aufräumen und einen Stand festhalten

| Befehl | Was es tut |
| --- | --- |
| `python -m orchestration.aufraeumen` | zeigt je Quelle, was bleibt und warum |
| `python -m orchestration.aufraeumen --loeschen` | löscht die entbehrlichen Läufe |
| `python -m orchestration.aufraeumen --pinnen LN1` | hält einen Stand dauerhaft fest |

Ohne `--loeschen` geschieht nichts. Ein gepinnter Stand steht in
`config/referenzstand.csv` und überlebt jedes Aufräumen.

---

## 4 · Lokal mit Docker

Alle Docker-Dienste stehen in `docker-compose.yml` und starten mit einem
Aufruf. Wer den Abgabestand aus dem Archiv nachgebaut hat (2.4), legt **vorher**
auch den Bestand der Engineering-Konsole aus demselben Archiv an; die Konsole
übernimmt ihren Bestand nur beim ersten Start (4.2):

```bash
mkdir data-konsole && tar -xf ../ln2-abgabe/ln2-abgabe-daten.tar -C data-konsole
```

Dann:

```bash
export GIT_COMMIT=$(git rev-parse HEAD)
docker compose --profile alles up -d --build
docker compose wait laden
```

Das baut beim ersten Mal das Abbild der Strecke (rund anderthalb Minuten) und
startet danach die Analysedienste, den Betriebsblick und die
Engineering-Konsole mit ihrem Worker. Zwei Einmalläufe laden dabei das aktive
Release nach Elasticsearch, Kibana und ClickHouse (`laden`) und schreiben den
Betriebsstand für Grafana (`betriebsstand`). `GIT_COMMIT` landet in den
Manifesten; im Abbild gibt es kein `.git/`, aus dem die Strecke ihn sonst
liest.

`up -d` kehrt zurück, sobald alles läuft; `wait laden` wartet, bis das Laden
fertig ist, und endet mit dessen Exit-Code. **Nicht `--wait` verwenden:**
Compose wertet dort jeden beendeten Einmallauf als Fehler, auch einen
erfolgreichen, und wartet nicht auf `laden`.

Gebraucht wird ein Release unter `data/releases`: aus dem Archiv (2.4), aus
Abschnitt 3.1 oder aus der Strecke im Container (4.3). Fehlt es, endet `laden` mit einem
Fehler. Steht das Release schon in Elasticsearch, prüft `laden` die Indizes
nur nach; jeder weitere Start lädt also nicht von vorn.

| Dienst | Adresse |
| --- | --- |
| Kibana | <http://localhost:15601> |
| Elasticsearch | <http://localhost:19200> |
| ClickHouse, Abfragen im Browser | <http://localhost:18123/play> |
| ClickHouse, HTTP-Schnittstelle für Programme | <http://localhost:18123> |
| Grafana, mit dem Brett „Urban Crime · Betriebsblick“ | <http://localhost:13000> |
| Prometheus | <http://localhost:19090> |
| Engineering-Konsole | Link mit Token aus `docker compose logs konsole` |

Alle Ports hängen an `127.0.0.1`; keiner der Dienste verlangt lokal eine
Anmeldung. Anhalten und wieder starten:

```bash
docker compose --profile alles stop
docker compose --profile alles up -d
```

`down` statt `stop` entfernt die Container; die Daten in den benannten Volumes
bleiben, und die Analysedienste lassen sich jederzeit aus dem Release neu
laden. Ein blosses `docker compose up -d` ohne Profil startet nichts, und für
das Dashboard (`python -m serving.dashboard`) braucht es keinen dieser Dienste.

**Speicher.** Elasticsearch, Kibana, ClickHouse, Prometheus und Grafana belegen
zusammen rund 3,2 GiB. Der Worker braucht in Ruhe kaum etwas, während eines
Laufs aber bis 1,25 GiB. Docker sollte deshalb mindestens 6 GB bekommen;
Elasticsearch wird als Erstes beendet, wenn der Platz nicht reicht.

### 4.1 Nur einen Teil starten

Statt `alles` ein einzelnes Profil:

| Profil | Dienste |
| --- | --- |
| `analyse` | ClickHouse, Elasticsearch, Kibana, dazu `laden` |
| `betrieb` | Prometheus, Grafana, dazu `start` und `betriebsstand` |
| `konsole` | Engineering-Konsole, `worker` und die Einrichtung `konsole-init` |
| `strecke` | die Pipeline als Einmallauf (4.3), nicht Teil von `alles` |

Profile lassen sich verbinden, etwa
`docker compose --profile analyse --profile konsole up -d`. Nach einem
neuen Release die Analysedienste neu laden, den Betriebsstand neu schreiben:

```bash
docker compose run --rm laden
docker compose run --rm betriebsstand
```

**ClickHouse abfragen.** Die nackte Adresse antwortet nur mit „Ok.“; sie ist
die Schnittstelle für Programme, keine Webseite. Abfragen im Browser gehen über
`/play`: Abfrage eingeben, mit Ctrl+Enter ausführen, etwa

```sql
SELECT reporting_city, count() AS taten
FROM fact_offense
GROUP BY reporting_city
```

Auf der Kommandozeile öffnet sich der Client im Container:

```bash
docker compose exec clickhouse clickhouse-client
```

`laden` legt die Tabellen unter dem Namen des Release an und darüber Sichten
mit den gewohnten Namen (`fact_offense`, `dim_tract`, …); abgefragt werden die
Sichten.

### 4.2 Die Engineering-Konsole

Die Konsole im Container arbeitet auf ihrem eigenen Bestand in `data-konsole/`,
nicht auf `data/`: Sie sperrt direkte Schreiber in ihrem Verzeichnis, und der
gewohnte Arbeitsbestand bliebe sonst blockiert. `konsole-init` richtet ihn beim
ersten Start ein (Zeitraum 2021–2026) und lässt ihn bei jedem weiteren
unverändert. Kibana und ClickHouse zeigen dagegen das Release aus `data/`.

Lokal läuft die Konsole **ohne GitHub** (`ADMIN_RELEASE_MODE=separate`):
Freigegebene Mapping-Korrekturen bleiben in ihrer Kontrolldatenbank und als
Konfigurationsstand in `data-konsole/`; ins Repository schreibt sie nichts.
Auf `srv01` stellt sie dagegen jede Freigabe als Pull Request in das
Repository aus `ADMIN_GITHUB_REPOSITORY`, über die GitHub-API und mit dem
Token des Workers.

Ohne Docker, auf Port 8765:

```bash
export ADMIN_RELEASE_MODE=separate ADMIN_OBJECT_STORE=local STORAGE_BACKEND=local
python -m platform_admin init  --project-root . --data-root data-konsole --operator Bootstrap
python -m platform_admin enable-managed --project-root . --data-root data-konsole --operator Bootstrap
python -m platform_admin serve --project-root . --data-root data-konsole --operator Engineer --port 8765
```

Der Worker läuft dann in einem zweiten Terminal mit denselben Variablen:
`python -m platform_admin worker --project-root . --data-root data-konsole --operator Worker`.

Beide Wege nicht gleichzeitig auf demselben `data-konsole/` betreiben. Die
Konsole speichert Archiv- und Kandidatenpfade absolut, im Container unter
`/app/data-konsole/`. Rechnet der Worker im Container einen Antrag, den man in
der Konsole ohne Docker öffnet, meldet der Reiter »Nachweise« „Ungueltiger
Archivpfad", obwohl der Nachweis vollständig ist. Vorher
`docker compose stop konsole worker`, oder der Konsole ohne Docker einen
eigenen Bestand geben, etwa `--data-root data-konsole-lokal`.

**Review mit einer zweiten Sitzung.** Lokal gibt es keine Anmeldung: Die
Konsole hat alle Rollen, und wer handelt, sagt nur der Name hinter
`--operator`. Die Vier-Augen-Regel verbietet die Freigabe unter dem Namen,
der den Antrag gestellt hat. Zum Freigeben startet man deshalb eine zweite
Konsole auf demselben Bestand, unter anderem Namen und Port. Im Container,
nicht auf dem Rechner, aus dem eben genannten Grund:

```bash
docker compose --profile konsole run --rm --no-deps -p 127.0.0.1:18766:18766 konsole \
  python -m platform_admin serve --project-root /app --data-root /app/data-konsole \
  --operator Reviewer --port 18766 --bind 0.0.0.0
```

Sie druckt ihren eigenen Link mit Token. Darin den Antrag aus der
Review-Inbox prüfen und freigeben, danach mit Ctrl-C beenden. Ohne Docker
dasselbe mit `serve … --operator Reviewer --port 8766` in einem dritten
Terminal. Der Operatorname ist eine Testidentität: Lokal spielt eine Person
beide Rollen, auf `srv01` setzt Cloudflare Access die Identität.

Der erste Ladelauf aus dem Netz steht in
[`docs/intern/ENGINEERING_KONSOLE.md`](docs/intern/ENGINEERING_KONSOLE.md),
Abschnitt 4.

**Bestand aus dem Abgabearchiv.** Ein frischer `data-konsole/` ist leer, und
ein Mapping-Antrag scheitert dann mit „Keine lokalen Bronze-Daten für den
Kandidatenaufbau vorhanden". Statt eines Gesamtimports aus dem Netz lässt sich
der Bestand aus dem Archiv einrichten (2.4). Das Archiv bringt den Zeiger auf
das Abgabe-Release mit, und die Konsole übernimmt es beim ersten Start als
Vergleichsbasis. Wurde sie schon einmal gestartet, etwa mit `alles up` vor dem
Entpacken, hat sie einen leeren Bestand ohne Vergleichsbasis übernommen; dann
diesen zuerst beiseitelegen:

```bash
docker compose stop konsole worker
mv data-konsole data-konsole.alt
mkdir data-konsole && tar -xf ../ln2-abgabe/ln2-abgabe-daten.tar -C data-konsole
docker compose --profile konsole up -d
docker compose logs konsole-init
```

Die letzte Zeile von `konsole-init` nennt
`"baseline_release_id": "2026-11-26T05-27-08Z"`. Ein Bestand ohne Zeiger
bekommt ihn mit `KONSOLE_BASISRELEASE=<Kennung>` (ohne Docker:
`enable-managed … --basis-release <Kennung>`). Am 6.12.2026 so geprüft:
Chicago `0860` von 23C auf 23H ergab im Worker-Container 62'861 geänderte
Datensätze, genau so viele trägt der Code im Abgabe-Release.

### 4.3 Die Strecke und Jupyter im Container

Die ganze Strecke, Jahrgänge 2021–2026 mit Release:

```bash
docker compose run --rm strecke
```

Sie läuft wie Abschnitt 3.1, aber mit Python 3.13 und den gepinnten Paketen
des Abbilds, also genau so wie auf dem Server, und schreibt nach `data/`. Aus
der `.env` liest sie nur `CENSUS_API_KEY` und `SOCRATA_APP_TOKEN`, und sie
arbeitet immer lokal, auch wenn die `.env` auf SeaweedFS zeigt. Ein Befehl nach
`strecke` ersetzt den Lauf, etwa `docker compose run --rm strecke python -m storage`,
um die Ablage zu prüfen.

DuckDB rechnet dabei mit denselben Grenzen wie die Pipeline auf `srv01`
(896 MB, zwei Threads, Auslagerung nach `data/duckdb-tmp`). Ohne sie nahm
DuckDB den Speicher der ganzen Docker-VM, auch den Teil, den Elasticsearch,
Kibana und ClickHouse daneben belegen, und `silver · crime_offense` starb
mit `-9`.

JupyterLab mit den Notebooks 34, 35, 37 und 38 als Vorlagen braucht ein
eigenes Abbild auf dem der Strecke:

```bash
docker build -f Dockerfile.jupyter -t urban-crime-jupyter --build-arg BASIS=urban-crime:lokal .
docker run --rm -p 127.0.0.1:8888:8888 \
  -v "$PWD/data:/app/data:ro" -v urbancrime-jupyter-arbeit:/app/arbeit \
  -e DATA_LOCK_ROOT=/tmp/datensperren -e JUPYTER_TOKEN=lokal \
  urban-crime-jupyter jupyter lab --ip=0.0.0.0 --port=8888 --no-browser \
  --ServerApp.root_dir=/app/arbeit
```

Danach unter <http://127.0.0.1:8888/lab?token=lokal>. `data/` hängt im
Jupyter-Container nur lesend; `DATA_LOCK_ROOT` legt die Sperrdatei der
Analysesitzung deshalb daneben.

`docker-compose.srv01.yml` beschreibt den Stapel auf dem Server. Er setzt
Traefik, Cloudflare Access und den Monitoring-Stapel von `srv01` voraus und
läuft deshalb nicht lokal; lokal gilt `docker-compose.yml`.

---

## 5 · In Google Cloud ausrollen

Derselbe Stapel läuft auf einer VM in Google Cloud: dasselbe Abbild, eine
andere `.env`, sonst nichts. Cloud Storage dient über seine S3-Schnittstelle
als Ablage. Aufbau, Start, Stopp und Abbau liegen in `docker/gcp-*.sh`, der
Stapel in `docker-compose.gcp.yml`. Jedes Skript nimmt `--trocken` und zeigt
dann nur, was es täte, ohne Netz und ohne Konto.

**Voraussetzungen**

- ein Google-Cloud-Projekt mit aktiver Abrechnung und die
  [`gcloud` CLI](https://cloud.google.com/sdk/docs/install), angemeldet mit
  `gcloud auth login`;
- das Strecken-Abbild in einer Registry, die die VM erreicht, für `linux/amd64`.
  Das Abbild des Projekts liegt privat unter `ghcr.io/datenwerft`; wer ein
  eigenes Projekt aufsetzt, baut und schiebt es selbst:
  `docker buildx build --platform linux/amd64 -t <registry>/urban-crime:<marke> --push .`
  und notiert den Digest (`@sha256:…`);
- ein Census-Schlüssel (Abschnitt 2.2).

**Ablauf**

Die Projekt-ID setzen (Vorgabe `urbancrime`, Region `europe-west6`, Zürich),
zuerst trocken ansehen, was angelegt würde, dann aufbauen: Eimer,
HMAC-Schlüssel, Netz, VM (danach gestoppt), Abendstopp und Budget.

```bash
export GCP_PROJEKT=<projekt-id>
docker/gcp-aufbauen.sh --trocken
docker/gcp-aufbauen.sh
```

`gcp-aufbauen.sh` legt nichts doppelt an und schreibt den HMAC-Schlüssel nach
`~/.config/urbancrime-probe/hmac.env` (Modus 600, nie ins Repository). Daraus
und aus [`.env.gcp.example`](.env.gcp.example) entsteht die `.env` der VM, am
besten als `~/.config/urbancrime-probe/vm.env`: Endpunkt, Eimer und Schlüssel
aus `hmac.env`, `PIPELINE_IMAGE` mit Digest, `CENSUS_API_KEY`.

Die VM starten und ihre `.env` hinüberbringen:

```bash
docker/gcp-starten.sh --env ~/.config/urbancrime-probe/vm.env
```

Das Skript nennt am Ende die Befehle für die VM: einmal `docker login` bei der
Registry, `docker compose -f docker-compose.gcp.yml up -d --wait`, den Bau
(`… run --rm pipeline python -m orchestration.run_all --jahre 2021-2026`) und
das Laden von Elasticsearch und Kibana. Das Dashboard hängt auf der VM nur an
`127.0.0.1`; erreichbar ist es über einen IAP-Tunnel:

```bash
gcloud compute ssh urbancrime-probe --project "$GCP_PROJEKT" --zone europe-west6-a \
  --tunnel-through-iap -- -L 8050:127.0.0.1:8050 -L 5601:127.0.0.1:5601 -N
```

Danach liegen das Dashboard unter <http://127.0.0.1:8050> und Kibana unter
<http://127.0.0.1:5601>.

**Kosten und Ende.** Eine e2-standard-2 kostet rund 0,09 $ je Stunde, solange
sie läuft; im Stopp zahlen nur Disk und Eimer, rund 3,60 $ im Monat. Die VM
stoppt jeden Abend um 20:00 Zürcher Zeit von selbst, und ein Budget meldet bei
25, 50 und 75 % von 50 CHF (`GCP_BUDGET_BETRAG`).

| Befehl | Was es tut |
| --- | --- |
| `docker/gcp-stoppen.sh` | anhalten, nichts löschen |
| `docker/gcp-abbauen.sh --bestaetige "$GCP_PROJEKT"` | alles entfernen, auch den Eimer; **nicht umkehrbar** |

Wie die Probe am 15.11.2026 dasselbe Release wie `srv01` gebaut hat und wie
Kibana von dort aus über `srv01` erreichbar ist, steht in
[`docs/storage-architektur.md`](docs/storage-architektur.md) Abschnitt 17.

---

## 6 · Wenn etwas klemmt

| Symptom | Ursache und Abhilfe |
| --- | --- |
| `ModuleNotFoundError: No module named 'chicago_pipeline'` | Die editierbare Installation greift nicht. Zuerst `which python` prüfen: Läuft ein anderer Interpreter als der der Umgebung, oder wurde `.venv` neu angelegt ohne `python -m pip install -r requirements.txt`, fehlt die Installation schlicht. Notlösung: `export PYTHONPATH=src/crime`. Die Tests brauchen das nicht, `pyproject.toml` setzt `pythonpath` für pytest ohnehin. |
| Prompt zeigt `(.venv)`, `which python` zeigt auf Conda | Die Umgebung wurde verschoben oder mit dem Conda-Python angelegt; ihr `PATH`-Eintrag geht ins Leere. `.venv` löschen und neu anlegen. `conda deactivate` behebt es nicht. |
| Unerwartete Paketversionen, etwa ein älteres `pyarrow` | Es läuft der Conda-Interpreter statt der Umgebung. Prüfen mit `which python` und `python -c "import pyarrow; print(pyarrow.__version__)"`. |
| `FileNotFoundError: … .env.example` in vier Tests, dazu ein toter Verweis auf `../.env.example` | Die Vorlage wurde umbenannt statt kopiert. `git restore .env.example` holt sie zurück; die `.env` bleibt. |
| Fehlermeldungen nennen `anaconda3/lib/python3.x` | Die Umgebung ist aus dem Conda-Python entstanden (Abschnitt 2.1). Mit dem Interpreter von python.org neu anlegen. |
| `CERTIFICATE_VERIFY_FAILED` bei Detroit | Abschnitt 2.1, „Nur macOS“. Alternativ nur für die Sitzung: `export SSL_CERT_FILE=$(python -c "import certifi; print(certifi.where())")`. |
| `CENSUS_API_KEY fehlt` | Abschnitt 2.2. Der Schlüssel ist kostenlos und wird sofort per Mail zugestellt. |
| Census antwortet mit „Missing Key" trotz Schlüssel | Der Schlüssel steht in `.env`, aber das Programm läuft aus einem anderen Verzeichnis. `.env` wird ab dem **aktuellen** Verzeichnis gesucht — aus dem Projekt-Root starten. |
| `Kein erfolgreicher Detroit-Bronze-Lauf` beim Silver-Bau | Bronze fehlt oder kein Lauf trägt `status: SUCCESS`. Erst die Ingestion aus 3.2. |
| `Nur NDJSON-Bestände aus der Zeit vor dem Zeitzonen-Fix` | Alte Detroit-Daten. Ihr Jahresfenster war in UTC gezogen statt in Detroiter Ortszeit und enthält Fälle aus dem falschen Jahr. Neu laden: `python -m detroit_pipeline.extract_detroit --mode full --years 2024`. |
| `Kein aktives Release (releases/AKTUELL.json)` beim Dashboard oder einem Lader | Der lokale Lauf hat kein Release gebildet. `python -m orchestration.release erstellen`, künftig `run_all … --release` (Abschnitt 3.1). |
| ClickHouse endet beim ersten Start mit `chown: … Read-only file system` | Ein älteres `docker-compose.yml` ohne `CLICKHOUSE_DO_NOT_CHOWN`. Aktuellen Stand holen und `docker compose --profile analyse up -d` neu. |
| Elasticsearch ist plötzlich weg (`Exited (137)`) | Docker hat zu wenig Speicher; Docker Desktop auf mindestens 6 GB stellen (Abschnitt 2). |
| `Address already in use` beim Dashboard | Port 8050 ist belegt: `--port 8051`. |
| `Kein Release, es fehlt: serving/dataset=…` | Die Serving-Tabellen sind nicht gebaut. Ein Release ist der ganze Stand oder keiner: `python -m orchestration.run_all --ohne-ingestion`. |
| `Verwalteter Datenbestand: Aktion über die Engineering-Konsole …` | Der Bestand wird von der Konsole verwaltet; direkte Schreiber sind gesperrt. Einen Lauf über die Konsole einreihen, nicht von Hand bauen. |
| SeaweedFS antwortet nicht, oder ein Upload scheitert | `python -m storage` zeigt Modus, Endpoint, DNS und Verbindung, ohne Schlüssel zu drucken. Die übrigen Fälle stehen in [`docs/storage-architektur.md`](docs/storage-architektur.md) 14. |
| DuckDB meldet, die Datei sei gesperrt | Eine andere Sitzung hält `analyse.duckdb` schreibend offen. Mit `-readonly` beziehungsweise `read_only=True` können beliebig viele Leser gleichzeitig zugreifen. |
| Dateien mit „ 2" im Namen, wechselnde Rechte | Ein Sync-Dienst greift in den Ordner. Konfliktkopien entfernen — auch die ohne Endung, etwa `METADATA 2` (`find .venv \( -name "* [0-9]" -o -name "* [0-9].*" \) -delete`) —, neu installieren, und das Projekt aus dem Sync-Ordner nehmen. |

---

## 7 · Tests

```bash
ruff check src tests tools
python -m pytest
```

`ruff` zuerst: Es findet ungenutzte Importe und undefinierte Namen in Sekunden.

**3'777 Tests**, alle ohne Netzzugriff und ohne Schlüssel. Sie prüfen die
Pipelines mit kleinen Fixtures und simulierten Quellen, die Ablage mit einem
S3 im Speicher, die Reproduzierbarkeit der Crosswalks aus den amtlichen PDFs
und die Zahlen der Abgabedokumente gegen die gebauten Daten.

GitHub Actions führt die Suite auf jedem Pull Request unter Linux mit Python
3.11 aus, auf `main` zusätzlich unter Windows mit 3.13. Im Linux-CI-Lauf von PR #376
wurden **3'548 der 3'633 Tests** des Standardlaufs ausgeführt. 85 wurden
übersprungen, unter anderem wegen fehlender Daten, Dienste oder Dokumente. Montags fährt der Workflow `datenlauf.yml` die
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
