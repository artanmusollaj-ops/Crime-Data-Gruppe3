# Der Stand je Anforderung

Das PRD (`_bmad-output/initiative-ln2/prd-ln2-serving-betrieb/`) sagt, **was**
gebaut werden soll, und sein Abschnitt 8 in welcher Reihenfolge. Was davon
**steht**, sagte bis zum 17.10.2026 nichts — es war über
`docs/intern/AENDERUNGEN.md` und die Planungsdateien verteilt und musste für
jede Anforderung einzeln rekonstruiert werden. Diese Tabelle ist die Antwort
darauf.

**Jede Zeile nennt ihren Beleg.** Das ist die Bedingung, unter der die Tabelle
etwas wert ist: Eine Statusspalte ohne Beleg ist eine Meinung. Wo nichts
geprüft wurde, steht das — `nicht geprüft` ist eine ehrliche Angabe, `erfüllt`
ohne Beleg wäre keine.

● erfüllt · ◐ teilweise · ○ offen · ▣ zurückgestellt, mit Grund

`tests/test_fr_stand.py` hält die Tabelle gegen das PRD: Jede Anforderung des
PRD steht hier, und hier steht keine, die es nicht gibt.

## Welle 1 · Mehrjährigkeit und DuckDB-Grenzen (Christian)

| | Anforderung | Stand | Beleg |
| --- | --- | :-: | --- |
| FR-34 | `run_all` nimmt einen Jahresbereich | ● | `--jahre 2021-2026`, Wächter in `tests/orchestration/test_run_all.py` |
| FR-35 | Census je Vintage | ● | `silver/tract` und `silver/place` liegen je Vintage, vier ACS-Vintages |
| FR-36 | 2024er Nenner ab 2025 | ● | `gold_pipeline.RATENJAHR`, E12 |
| FR-37 | Unvollständiges Jahr gekennzeichnet | ● | 2026 als Teiljahr; den Zeitraum der Daten nennt die Startseite aus dem aktiven Release (`serving.build_einstieg`) |
| FR-38 | NIBRS über sechs Jahrgänge | ● | beide Städte 100 % zugeordnet, `tests/config/test_micr_nibrs_mapping.py` |
| FR-39 | Abdeckung je Jahr ausgewiesen | ● | `docs/feldkatalog.md`, erzeugt |
| FR-40 | Speicherbedarf geschätzt | ● | `docs/intern/platzbedarf.md`, erzeugt, mit Zweitlauf-Wächter |
| FR-61 | `memory_limit` und `threads` gesetzt | ● | `docker-compose.srv01.yml`; am 17.10.2026 auf die gemessene Zahl zurückgenommen, nachdem das Heben die falsche Ursache war |

## Welle 2 · Forschungsfragen und Hypothesen (Artan)

| | Anforderung | Stand | Beleg |
| --- | --- | :-: | --- |
| FR-53 | Artans Fassung im Repository | ● | `docs/forschungsfragen.md`, erzeugt aus dem abgegebenen LN1-PDF |
| FR-54 | Kein Dokument mit zwei Hypothesenmengen | ● | am 22.11.2026 durchgesehen: Ein Satz im Konzept ordnete H2 die Bedeutung des Vorschlags zu und ist korrigiert. `leistungsnachweise.md` kennzeichnet seinen Vorschlag vom 8.9.2026 jetzt an allen drei Stellen. `tests/test_eine_hypothesenmenge.py` |
| FR-55 | Forschungsfragen im PRD-Sinn definiert | ● | sechs Teilfragen F1–F6, Wortlaut in `docs/forschungsfragen.md` |

## Welle 3 · Abbild, Einbau, Zugang (Christian)

| | Anforderung | Stand | Beleg |
| --- | --- | :-: | --- |
| FR-1 | `Dockerfile` baut das Abbild | ● | `Dockerfile`, `CMD ["python", "-m", "orchestration.run_all"]` |
| FR-2 | `.dockerignore` schliesst `.env`, `.venv/`, `data/` | ● | drei Einträge geprüft |
| FR-3 | Abbild nicht auf `srv01`, per Digest gepinnt | ● | `.github/workflows/abbilder.yml`, Digest in der `.env` des Stapels; E7 weicht im Buchstaben ab (nicht in CI, sondern Entwicklungsrechner → Registry) |
| FR-4 | Projektwurzel nicht aus `__file__` | ● | `LOCAL_DATA_ROOT` in `storage.config`, Vorgabe `data` |
| FR-5 | `config/` im Abbild | ● | `Dockerfile` |
| FR-6 | `spatial`, `icu`, `httpfs` zur Bauzeit | ● | `Dockerfile`, Erweiterungen unter `$HOME/.duckdb` |
| FR-7 | Beschreibbares `$HOME` | ● | `ENV HOME=/home/pipeline`, `chmod 0777` |
| FR-8 | Gleicher Eingabe-Fingerabdruck im Container | ● | am 14.11.2026 gelaufen: `tools/abdruck_host_container.py 2026-11-14T09-09-47Z` baute Gold auf dem Host aus dem Silver des auf `srv01` im Container gebauten Release neu — **7 von 7** Gold-Tabellen mit gleichem `input_fingerprint`, Ausgabe in `AENDERUNGEN.md`. Wächter: `test_ein_zweiter_lauf_liefert_dieselben_bytes` (Abdruck je Tabelle aus zwei Wurzeln, `referenzstand`) und `test_derselbe_stand_traegt_an_jedem_ort_denselben_abdruck` (Standardlauf). Nicht Gegenstand von FR-8 und offen: Die Parquet-**Bytes** sind zwischen Container und Host nicht gleich, der Inhalt ist es bis auf die letzte Gleitkommastelle von `dim_tract.city_area_share` — von Hand geprüft, Eintrag in `AENDERUNGEN.md` |
| FR-9 | Stapellauf, kein Webdienst | ● | `profiles: [stapel]`, `restart: on-failure:2`, kein `ports:` |
| FR-10 | Webdienste hinter dem Tunnel | ● | Traefik-Label je Webdienst |
| FR-11 | Elasticsearch nicht im `proxy`-Netz | ● | nur das Stapelnetz, `tests/test_srv01_compose.py`; seit dem 1.11.2026 steht es in der Serverfassung gar nicht mehr (C-9, `test_srv01_traegt_weder_elasticsearch_noch_kibana`) |
| FR-12 | Tunnel-Route je Hostname | ● | am 11.10.2026 auf `srv01` abgelesen |
| FR-13 | Speicherlimit je Dienst | ● | `mem_limit` je Dienst, Wächter hält sie gegen die Messung vom 6.10.2026 |
| FR-14 | Dienst-URLs über Umgebungsvariablen | ● | `ELASTICSEARCH_URL`, `KIBANA_URL`, seit dem 1.11.2026 `DASHBOARD_URL` |
| FR-21 | Startseite unter dem Muster | ● | `urbancrime-start.datenwerft.ch`, E11 |
| FR-22 | Hostnamen folgen einem Muster | ● | `urbancrime-<dienst>`, Wächter in `tests/test_srv01_compose.py` |
| FR-23 | Eigene Access-Policy für die Prüfenden | ○ | **offen**, bewusst zurückgestellt — die Policy entsteht am 10. oder 11.12.2026 und gilt bis 31.1.2027, weil die Prüfenden allenfalls erst nach dem Kolloquium schauen (`offene-punkte.md`, S-15) |
| FR-24 | Keine Identifikatoren in offener Ansicht | ● | am 17.10.2026 geprüft: `docs/einstieg.html` nennt weder `offense_id` noch `case_number` |
| FR-25 | Zufälliger Hostname wird abgewiesen | ● | am 9. und 11.10.2026 gemessen |

## Welle 4 · Analyseszenarien und Startseite (geteilt)

| | Anforderung | Stand | Beleg |
| --- | --- | :-: | --- |
| FR-26 | Mindestens drei Analyseszenarien | ● | am 17.10.2026 auf `srv01` gezählt: **sieben** Dashboards |
| FR-27 | Jedes Szenario nennt Frage, Nenner, Grenze | ● | seit dem 17.11.2026 **jede** Kachel, Lens, ES\|QL und Karte: `Tafel._pruefe_fr27` lässt keine ohne Frage, Nenner und Ausschluss entstehen, und jeder Ausschluss braucht seinen Beleg (Abfrage, KQL-Filter, Eimer oder Zeitfenster). Wächter `test_jede_kachel_nennt_frage_nenner_und_ausschluesse` und `test_jede_kachel_die_faelle_nennt_zaehlt_faelle`; die drei Fälle-Kacheln filtern `counts_case`, „Anteil je Stadt“ bleibt nach E5 auf der Tatebene, und alle vier werden gegen eine ES\|QL-Gegenrechnung gehalten. Den Vintage-Hinweis für 2025 und 2026 tragen die Ratenkacheln; Lens zeigt keine Rate (`test_eine_lens_kachel_zaehlt_keine_rate`) |
| FR-28 | Index trägt die Release-Kennung | ● | am 17.10.2026 gemessen: acht Aliase auf `…-20261017t…` |
| FR-29 | Dashboards als Code | ● | `serving.build_kibana`, versioniert |
| FR-31 | Startseite zeigt den einen Befund | ● | `docs/einstieg.html`, auf `srv01` vom Dienst `start` ausgeliefert |
| FR-32 | Jede Zahl auf ihr Release zurückführbar | ● | die Seite nennt Release, Vertrag, Codestand und Eingabe-Fingerabdruck |
| FR-33 | Die Seite nennt die Grenzen der Aussage | ● | der Abschnitt „Was diese Zahlen nicht sagen" steht seit dem 18.10.2026 **unmittelbar hinter dem Städtevergleich** und nennt alle drei: Erfassung ist nicht Kriminalität, Tatort nicht Wohnort, ökologischer Fehlschluss. Vier Wächter in `tests/test_einstieg.py` — über die drei Grenzen, über ihr Beisammenstehen, über ihre Stellung und über die Gleichheit mit `ln2_konzept.md` 11 |

## Welle 5 · Anstoss, Alarm, Rückholbarkeit, Betriebsblick (Christian)

| | Anforderung | Stand | Beleg |
| --- | --- | :-: | --- |
| FR-15 | Wöchentlicher Anstoss auf `srv01` | ● | Crontab montags 04:30 mit `flock`, am 11.10.2026 abgelesen |
| FR-16 | Zeitfenster kollidiert nicht | ● | der **gemeldete** Fall ist gelöst und gewacht: `mode_for_day` fährt den Volllauf nur an den Tagen 8–14, also am **zweiten** Montag — ein Monatserster kann nie der Volllauftag sein (`tests/test_srv01_datenlauf.py`). Die Frage daneben ist **am 14.11.2026 gemessen und entschieden**: Die drei Delta-Läufe auf `srv01` (19.10., 26.10., 2.11.) dauerten 4,7 bis 5,1 Minuten bis zur letzten Python-Logzeile (04:34/04:35). Der Restore-Test am Monatsersten beginnt frühestens 05:00 (`RandomizedDelaySec=1h`, zuletzt 05:39). Das Nachfassen bei einer gescheiterten Quelle (30 und 60 min) liefe darüber hinaus. Deshalb fasst der Delta-Lauf am Monatsersten **nicht** nach (`test_am_monatsersten_wird_nicht_nachgefasst`). Das Skript schreibt Beginn und Ende mit Zeitstempel, auch bei Abbruch; der erste so gestempelte Lauf am 16.11.2026 dauerte **ganz 6 min 11 s** (04:30:01 → 04:36:12, Exit 0; 41 Stufen in 306 s, danach Drift und Sicherungssatz). Der erste betroffene Montag ist der 1.2.2027. Gilt für den `cron`-Weg; mit S-10 fährt der Konsolen-Worker den Montag (`AENDERUNGEN.md`, Eintrag vom 14.11.2026) |
| FR-17 | Gescheiterter Lauf erzeugt eine Meldung | ● | **am 18.10.2026 ausgelöst und angekommen.** Die Kette stand schon: Alertmanager mit Telegram-Empfänger, eigenes Ausgangsnetz, Route ohne Matcher — meine Messung vom 17.10. („kein Kanal") war falsch. `docker/prometheus-regeln/urbancrime.yaml` trägt neun Regeln über die Messwerte von FR-30, Prometheus lädt alle neun und wertet sie aus (alle `inactive`). Gegenprobe mit unserem Regelnamen: `amtool alert add alertname=LaufGescheitert` → Telegram, **13 Zustellungen, 0 gescheitert**. Dazu belegt durch zwei echte Alarme desselben Tages, gefeuert und aufgelöst (`BackupMissingOrStale`, `BackupLastRunFailed`) |
| FR-18 | Secrets aus der ignorierten `.env` | ● | `.env` des Stapels, ungetrackt; `.dockerignore` schliesst sie aus |
| FR-19 | — | ▣ | **existiert im PRD nicht.** Die Nummer ist übersprungen; kein Inhalt verloren, aber die Lücke gehört genannt |
| FR-20 | Ein grüner Lauf muss rückholbar sein | ● | **seit dem 14.11.2026 gebaut:** `python -m orchestration.release zuruecknehmen <kennung> --grund "…"` legt `releases/AKTUELL.json` oben (und lokal, wo vorhanden) auf ein früheres, vollständig liegendes Release und vermerkt `zurueckgenommen: {von, grund, am_utc}`; nichts wird gelöscht. `tests/storage/test_release.py` (`test_zuruecknehmen_*`, eine Zeile der I/O-Matrix je Test). Wer, woran, was danach: `docs/storage-architektur.md` 6a „Ein falsches Release zurücknehmen". Bis 14.11.2026 legte `release holen aktuell --einsetzen` nur den lokalen Zeiger um. **Auf srv01 erprobt am 14.11.2026:** zurück um 15:11:44 UTC, das Dashboard folgte nach 18 s; wieder vor um 15:12:12 UTC, das Dashboard folgte nach 59 s; der Analysenachweis blieb (`AENDERUNGEN.md`, Eintrag vom 14.11.2026) |
| FR-30 | Grafana zeigt den Betriebsblick | ● | **am 18.10.2026 eingespielt und mit Daten gemessen.** Brett „Urban Crime · Betriebsblick" (uid `urbancrime-betriebsblick`, Ordner `urbancrime`), 21 Panels, provisioniert aus `docker/grafana-brett/`. Alle vier Dinge der Anforderung liegen in Prometheus: Lauf (`lauf_erfolgreich`, `stufe_exit`), Quellenalter mit beiden Takten, Drift (elf Grössen, `drift_innerhalb_toleranz 0` — `detroit_rate` reisst die Toleranz), Plattenfüllung aus node-exporter. `tests/test_grafana_brett.py` hält jeden Ausdruck gegen einen echten Lauf von `serving.betriebsstand` |

## Welle 6 · Präsentation, Abgabe, Skalierbarkeit

| | Anforderung | Stand | Beleg | Wer |
| --- | --- | :-: | --- | --- |
| FR-48 | Präsentation deckt die Pflichtaspekte | ○ | nicht begonnen | Artan |
| FR-49 | Limitationen als eigener Abschnitt | ○ | nicht begonnen | Artan |
| FR-50 | Eigenständigkeit, Quellen benannt | ◐ | die Regel gilt im Code (`AGENTS.md`); die Abgabedokumente sind nicht durchgesehen | Artan |
| FR-51 | Abgabemechanik geregelt | ○ | E3 steht auf „vorläufig ja" (Repository bleibt geschlossen) | Artan |
| FR-52 | Datenabgabe passt in die Grenze | ◐ | `platzbedarf.md` gibt die Zahlen; die Grenze selbst ist nicht entschieden | Artan |
| FR-56 | Fundstelle je Pflichtbestandteil P1–P6 | ◐ | 5 von 6 mit Fundstelle in [`pflichtbestandteile.md`](pflichtbestandteile.md) (23.11.2026), P2 davon teilweise. **P1 fehlt**, solange FR-58 offen ist. `tests/test_pflichtbestandteile.py` hält Anker, Stand und diese Zeile | Artan |
| FR-57 | Finaler Lebenszyklus, sechs Phasen | ◐ | `ln2_konzept.md` Kapitel 5 ordnet sie zu; „final" ist er nicht | Artan |
| FR-58 | LN1-Feedback eingearbeitet | ○ | die Rückmeldung kam am 3.11.2026 (Note 5.75); eingearbeitet ist sie noch nicht; ein Vorschlag je Kritikpunkt liegt in [`textvorschlag-fr-58.md`](textvorschlag-fr-58.md) | Artan |
| FR-59 | Skalierbarkeit argumentiert | ● | `docs/ausblick.md` Abschnitt 3, Stufe 3: Die Parquet-Dateien mit Hive-Partitionen kämen mit, das SQL aus `spatial` und `icu` nicht. Die Funktionen sind seit dem 21.11.2026 einzeln genannt statt mit einer veralteten Zählung | Christian |
| FR-60 | Die drei gemessenen Bremsen benannt | ● | `ausblick.md` Abschnitt 3, je mit Beleg (21.11.2026): Vollneubau mit dem Nachweis zu Notebook 36 vom 14.11.2026, räumlicher Join mit dem Kommentar in `build_crime_offense.py`, Speicher mit dem Abbruch auf `srv01` vom 16.10.2026 und den Grenzen seit dem 3.10.2026. `tests/test_ausblick.py` hält die Grenzen | Christian |

## Welle 7 · Die Nähte für eine dritte Stadt (Christian)

| | Anforderung | Stand | Beleg |
| --- | --- | :-: | --- |
| FR-41 | Nähte benannt und dokumentiert | ● | `dritte-stadt.md` Abschnitt 3, „Die vier Nähte": `STUDIENSTAEDTE`, der Eintrag in `config/quellen.toml`, der Crosswalk nach NIBRS, `build_source_change.QUELLEN`, je mit der Stelle im Code (21.11.2026) |
| FR-42 | Die vier Asymmetrien als Muster beschrieben | ● | `dritte-stadt.md` Abschnitt 3b: Lademodus, Zeitschlüssel, Bronze-Form, Identitätsschlüssel. Je Zeile Chicago, Detroit, die eine Stelle, an der der Unterschied aufgefangen wird, und die Frage an eine dritte Stadt (21.11.2026) |
| FR-43 | Jede „genau zwei Städte"-Stelle benannt | ● | am 21.11.2026 durchgesehen. Zehn Stellen behandeln eine dritte Stadt still falsch; sie sind im Code mit „FR-43" kommentiert und in `dritte-stadt.md` Abschnitt 3a aufgelistet. Zwei sind behoben: `STAEDTE` im Dashboard leitet sich seit dem 22.11.2026 aus `STUDIENSTAEDTE` ab, und bei den Kibana-Karten versprachen Kommentar und Anleitung einen Abbruch, der nie anschlagen konnte (`tests/serving/test_build_kibana.py`) |

## Welle 8 · Die Vorführung am 12.12.2026 (beide)

| | Anforderung | Stand | Beleg |
| --- | --- | :-: | --- |
| FR-62 | Vorführung unter fünf Minuten, ohne Eingabe | ○ | nicht begonnen |
| FR-63 | Rückfallweg ohne Internet | ○ | nicht begonnen |
| FR-64 | Rückfallweg einmal geprobt | ○ | nicht begonnen |
| FR-65 | Beide können den eigenen Teil allein vorführen | ○ | nicht begonnen |

## Welle 9 · Google Cloud (Christian) — fällt zuerst

Abschnitt 8 des PRD: *„Fällt zuerst. Beantwortet keine Frage, die das LN2
stellt."*

| | Anforderung | Stand | Beleg |
| --- | --- | :-: | --- |
| FR-44 | Umgebungswechsel ist Konfiguration | ● | Google-Cloud-Probe am 15.11.2026: dasselbe Abbild wie auf `srv01`, nur die `.env` anders (`S3_ENDPOINT`, Eimer, HMAC-Schlüssel, zwei `AWS_*_CHECKSUM`-Zeilen); unter `src/` nichts für Cloud Storage. `tests/test_gcp_stapel.py` hält `src/` frei von `gcp`, `gcs`, `google` |
| FR-45 | S3-Client nimmt Endpunkt, Region, Stil aus der Konfiguration | ● | `storage.config.Config`, `storage.duckdb.secret_sql`, `storage.parquet._ablage` |
| FR-46 | Nichts im Abbild setzt `srv01` voraus | ● | `tests/test_abbild_ohne_srv01.py` durchsucht die Zeichenketten in `src/crime` und `docker/jupyter_server_config.py` und die Anweisungen beider Dockerfiles nach `srv01`, `datenwerft`, `/srv/` und `urbancrime-`; `S3_ENDPOINT` ohne Vorgabe, die Serverwerte der Startseite aus `EINSTIEG_ADRESSMUSTER`, `STAPEL_COMPOSE`, `STAPEL_DATENLAUF` (14.11.2026) |
| FR-47 | Portierung einmal trocken belegt | ● | `docker-compose.gcp.yml`, `docker/gcp-*.sh`; `tools/vergleiche_releases.py` am 15.11.2026: 13 von 13 Tabellen mit gleichem Abdruck wie das srv01-Release `2026-11-14T09-09-47Z`, 12 byteweise gleich (`source_movement` braucht mehrere Läufe je Quelle, kopiert war einer). Elasticsearch, Kibana und `pruefe_stand` grün; zwei Befunde mit Test gelöst (`AENDERUNGEN.md`, 15.11.2026) |

## Was die Zahlen sagen

| Stand | Anzahl |
| --- | ---: |
| ● erfüllt | 51 |
| ◐ teilweise | 4 |
| ○ offen | 9 |
| ▣ zurückgestellt | 1 |
| **zusammen** | **65** |

Wer die **neun** offenen trägt — jede genau einmal, und keine, die nicht
offen ist:

| wem | wie viele | welche |
| --- | ---: | --- |
| **Artan** | 4 | FR-48, FR-49, FR-51, FR-58 |
| **Welle 8**, die Vorführung | 4 | FR-62, FR-63, FR-64, FR-65 |
| bewusst zurückgestellt | 1 | FR-23 |

An FR-56 trägt Artan einen Anteil; es steht teilweise und zählt deshalb hier
nicht mit. `tests/test_fr_stand.py` hält diese Aufteilung gegen die
Statusspalte — die vorige Fassung nannte fünf für Artan und drei für
Christian, zählte dabei ein teilweise erfülltes mit, führte FR-30 noch als
Vorhaben und liess FR-23 und FR-43 ganz aus. Vier Fehler in zwei Sätzen,
weil sie niemand nachgezählt hat.

**Zwei Zeichen widersprechen der Legende**, und beide bewusst stehen
gelassen, weil die Zuordnung eine Entscheidung ist und keine Schreibarbeit:
FR-23 ist nach eigenem Beleg „bewusst zurückgestellt" und trägt dennoch ○,
FR-19 trägt ▣ für etwas, das im PRD gar nicht existiert — zurückgestellt ist
es nicht, es gibt es nicht. Wer eines davon dreht, zieht die Summentabelle
mit.

**FR-17 und FR-30 gehörten zusammen, und der Betrieb hat jetzt eine Stimme.**
Der Anlass bleibt wahr: Der Lauf auf `srv01` ist am 12. und 15.10.2026
gescheitert, und gewusst hat es niemand; danach meldete `pruefe_stand`
wochenlang eine fehlende Tabelle, und niemand hat es gelesen.

Seit dem 17.10.2026 hat er eine: `serving.betriebsstand` schreibt den Zustand
hin, wo ein Werkzeug ihn abholen kann, und zwar **auch nach einem Abbruch**.
Seit dem 18.10.2026 steht auch, was aus dem Zustand eine Meldung macht —
acht bewachte Alarmregeln liegen im Repository — und der Kanal, den ich am
17.10. als fehlend gemeldet hatte, **stand bereits**: ein fertiger
Telegram-Empfänger im Alertmanager, Route ohne Matcher. Die Entscheidung,
die ich Christian abverlangt habe, war keine.

**Am 18.10.2026 scharfgeschaltet und gemessen.** Die drei Zeilen im
Monitoring-Stapel sind gesetzt, Prometheus scrapet `job=urbancrime` mit
`health=up`, lädt alle neun Regeln und wertet sie aus. Die Gegenprobe mit
unserem Regelnamen ging als Telegram-Nachricht hinaus — 13 Zustellungen, 0
gescheitert. **FR-17 steht damit auf ●**, und zwar belegt und nicht
beschrieben.

Zwei Dinge hat das Scharfschalten gelehrt, und beide stehen in den
Einträgen vom 18.10.: Der Endpunkt muss seinen **Typ** nennen (Prometheus 3
rät nicht mehr), und die Quellen haben **zwei Takte** — eine Schwelle für
alle sechs hätte im Normalbetrieb Alarm geschlagen. (Am 30.11.2026
nachgebessert: Die Zensus-Jahrgänge werden nie neu geladen, auch ihre
35 Tage feuerten ab dem 8.11. im Normalbetrieb; seither meldet die Regel nur
ihr Fehlen. Und das Alter rechnet Prometheus, nicht die Datei.)

**Und FR-30 steht seit demselben Abend auf ●**: Das Brett ist eingespielt,
und alle vier Dinge der Anforderung kommen mit Daten an — auch die Drift, die
auf `srv01` vorher nie gemessen wurde und beim ersten Mal gleich etwas fand.

Übrig bleiben damit neun offene — vier bei Artan, vier in Welle 8 und das
bewusst zurückgestellte FR-23. FR-43 ist seit dem 21.11.2026 erfüllt.
