# Testbericht zum lokalen On-Prem-Betrieb

- **Testdatum** 3. Dezember 2026, Zeitzone Europe/Zurich
- **Testobjekt** Crime-Data-Gruppe3 unter Windows und Docker Desktop
- **Prüfgrundlage** [Projekt-README](../../README.md) und [Windows-Installationsanleitung der Engineering-Konsole](../intern/ENGINEERING_KONSOLE.md#4-lokale-tests-unter-windows-chronologische-einrichtung)

Verweise auf Protokolle und erzeugte Dateien unter `data/` führen in die lokale UAT-Installation. Diese Dateien sind nur dort verfügbar.

## Ergebnis

Der lokale Datenpfad 2021–2026 wurde von echten Quelldaten bis zum aktiven Release `2026-12-03T18-41-04Z` und zur Datenkonsistenz in den Lesediensten verifiziert. Der unabhängige Konsolen-Batch auf einem lokalen Docker-Volume erzeugte ebenfalls ein aktives, vom Qualitätstor freigegebenes Release. Die Installation aus dem Windows-ZIP war mit den dokumentierten Wiederanläufen und den unten beschriebenen Anpassungen erfolgreich. Die Referenztests gegen die historischen Abgabedokumente und Teile des Standardtests waren rot.

## Prüfumfang für den lokalen Betrieb, srv01 und Google Cloud

| Umgebung | Was wurde geprüft? | Ergebnis |
| --- | --- | --- |
| On-Prem mit lokalem Speicher | Echter Quellenimport für Chicago und Detroit, Ableitung bis Gold, Aktivierung und Lesen über das DuckDB-Dashboard. Host, Streckencontainer und Konsolen-Worker meldeten `STORAGE_BACKEND=local`. | Mit den unten dokumentierten Wiederanläufen erfolgreich. Das aktive Release enthält 1 927 319 Gold-Taten für 2021–2026. [Lokale Compose-Konfiguration](../../docker-compose.yml#L77) |
| Server `srv01` mit SeaweedFS (S3) | Die README dokumentiert den Docker-Betrieb auf `srv01`. Die geprüfte Compose-Datei setzt `STORAGE_BACKEND=s3` und übernimmt `S3_ENDPOINT` und `S3_BUCKET`. | Die Konfiguration stimmt mit Remote-`main` überein. Der Aufruf von `pruefe_stand --betrieb server` erfolgte im UAT gegen das lokale Dashboard. Der laufende Server und sein SeaweedFS-Bestand lagen ausserhalb dieses Tests. [README](../../README.md#L80) · [Server-Konfiguration](../../docker-compose.srv01.yml#L97) |
| Google-Cloud-VM mit Cloud Storage | Abschnitt 5 der README beschreibt Docker Compose auf einer VM und die Anbindung von Google Cloud Storage über dessen S3-Schnittstelle. Die GCP-Konfiguration verwendet dafür das vorhandene Backend `s3`. | Die Konfiguration stimmt mit Remote-`main` überein. Einen Lauf auf der VM mit Schreiben, Aktivieren und Lesen eines Release im Cloud-Bucket umfasste dieser lokale UAT nicht. [README, Abschnitt 5](../../README.md#L560) · [GCP-Konfiguration](../../docker-compose.gcp.yml#L82) |

**Änderungen am gemeinsamen Anwendungscode.** Für den lokalen Lauf waren zwei Korrekturen erforderlich. Der Detroit-Client verarbeitet komprimierte und abgebrochene HTTP-Antworten und präzisiert die Anzahl- und ID-Abfragen. Das betrifft den Quellenabruf vor dem Speichern und gilt damit für beide Speicherarten. Der Generator der Einstiegsseite verarbeitet fehlende Git-Metadaten, wie sie im getesteten ZIP auftraten. Die dritte geänderte Datei enthält Regressionstests für den Detroit-Client. Alle drei Änderungen lagen beim Abgleich nur lokal vor. [Detroit-Client](../../src/crime/detroit_pipeline/detroit_arcgis.py) · [Regressionstests](../../tests/detroit_pipeline/test_detroit_arcgis.py) · [Generator der Einstiegsseite](../../src/crime/serving/build_einstieg.py)

**Anpassungen im Testbetrieb.** Für TIGER löste das Linux-Dateisystem des Containers das beim Umbenennen beobachtete Problem auf dem Windows-Bind-Mount. Für den vorhandenen Mapping-Absprung benötigte das Dashboard die lokale Konsolenadresse in `DASHBOARD_KONSOLE_URL`. Beide Befunde liessen sich über die Betriebsumgebung lösen. Der Abschnitt zum Mehrjahreslauf dokumentiert die Übernahme der geprüften TIGER-Dateien.

## Ziel und Abnahmekriterien

Geprüft wird die Installation aus einem leeren Datenordner bis zum aktiven Release für 2021–2026. Dazu gehören der echte Quellenimport, Raw, Bronze, Silver, Gold, Serving, die Release-Aktivierung und die Abfrage des Release über die Lesedienste. Der separate Datenbestand der Engineering-Konsole wird über Initialisierung, Quellbatch, Kandidat, Qualitätstor und Freigabe geprüft.

Die Quelle wird über das Netz abgerufen. Arbeitsdaten und Releases liegen lokal unter `data/` beziehungsweise `data-konsole/`. Die Testdienste sind über Loopback erreichbar.

## Testumgebung

| Merkmal | Beobachtung |
| --- | --- |
| Projektstand | Entpacktes ZIP mit vorhandenem Git 2.55.0. Der Projektordner enthält kein `.git`, daher konnte `git rev-parse HEAD` keinen Manifestwert liefern. |
| Python | CPython 3.13.15 in `.venv`. `requirements.txt` und `.[admin,dev]` wurden mit `uv pip` installiert. `uv pip check` meldete 82 kompatible Pakete. |
| Docker | Docker Desktop mit Linux-Engine, rund 15,4 GiB zugewiesener Arbeitsspeicher. Das Streckenabbild verwendet `requirements.lock`. |
| Daten und Schlüssel | Der Ausgangsbestand enthielt vier `.gitkeep`-Dateien und kein aktives Release. Der Census-Schlüssel wurde während des Tests ergänzt. Der optionale Socrata-Token war bei der Batch-Vorprüfung leer. |
| Konsole | `config/platform_admin_settings.json` war anhand des SHA-256 identisch mit der Vorlage für 2021–2026. Der eigene Konsolenbestand wurde initialisiert und als verwaltet markiert. |

## Installations- und Funktionsprüfungen

| Prüfschritt | Ergebnis | Nachweis |
| --- | --- | --- |
| Python, Pakete und Lint | Bestanden | Interpreter 3.13.15 aus `.venv`, Paketprüfung und `ruff check src tests tools` erfolgreich. |
| Speicherprüfung | Bestanden | `python -m storage` bestätigte `local` auf dem Host sowie im Streckencontainer und Konsolen-Worker. |
| Trockenlauf | Bestanden | 44 geplante Stufen für 2021–2026, mit ACS-Vintages von 2021 bis 2024. |
| Chicago-Einzelimport | Bestanden | Fünf echte Datensätze in isoliertes Raw und Bronze geschrieben. Der native Mehrjahreslauf schrieb später 210 048 Datensätze für Chicago 2021. |
| Census ACS | Bestanden | Die Fehlermeldung bei leerem Schlüssel wurde beobachtet. Der erneute Einzelimport für 2024 war mit dem eingetragenen Schlüssel erfolgreich. [Protokoll](../../data/uat-census.log) |
| Docker-Abbilder und Start | Bestanden | Strecken- und JupyterLab-Abbild gebaut. Compose mit Profil `alles` gestartet, gestoppt und erneut gestartet. |
| Analysedienste und Monitoring | Startprüfung bestanden | Elasticsearch, Kibana, ClickHouse, Prometheus und Grafana lieferten HTTP 200. Der Betriebsstand-Job endete mit Code 0. |
| JupyterLab | Startprüfung bestanden | API-Status HTTP 200. Docker meldete `/app/data` als schreibgeschützt und `/app/arbeit` als beschreibbar. |
| Engineering-Konsole | Startprüfung bestanden | Native Sitzungen für Engineer und Reviewer auf 8765 und 8766 lieferten HTTP 200. Docker-Konsole auf 18765 meldete HTTP 200 und ihre Initialisierung endete mit Code 0. |
| Review und Freigabe mit Testdaten | Bestanden | 31 Tests für lokale Freigaben, Rollen, Batch und Integration. Ein separat wiederholter synthetischer Release-Workflow-Test bestand unter einem kurzen temporären Pfad. |
| Verhalten vor erstem Release | Erwartete Fehlermeldung | Dashboard-Dateninitialisierung und `laden` meldeten fehlendes `releases/AKTUELL.json`. Die ClickHouse-Abfrage meldete die noch nicht vorhandene Sicht `fact_offense`. |

## Beobachtete Abweichungen

### Datensperre im nativen Windows-Lauf

Chicago 2021 wurde erfolgreich geschrieben. Ab Chicago 2022 meldeten die Kindprozesse `PermissionError: [Errno 13] Permission denied` bei `msvcrt.locking`, gefolgt von `Datenbestand belegt`. In demselben Zeitraum wurde der Compose-Lader gegen den eingebundenen Datenordner getestet. Die genaue Sperrursache wurde nicht isoliert reproduziert. Der native Prozess wurde während seiner Wartezeit vor dem nächsten Versuch beendet. Der dokumentierte Docker-Streckenlauf setzte anschliessend auf demselben lokalen Datenordner mit einem erfolgreichen Chicago-Delta für 2021 fort. [Windows-Strecke](../../data/uat-strecke.log) · [Docker-Strecke](../../data/uat-strecke-docker.log)

### Windows-Pfadlänge im Testlauf

Ein synthetischer Release-Workflow-Test scheiterte unter dem üblichen pytest-Temp-Pfad mit `WinError 3`. Unter kurzem `--basetemp` bestand derselbe Test. Windows meldete `LongPathsEnabled=0`. Die Suite wurde mit kurzem Temp-Pfad wiederholt. Ein zusätzlicher Lauf verwendete das Streckenabbild mit den gepinnten Paketen. [Windows-Tests](../../data/uat-pytest.log) · [Docker-Tests](../../data/uat-pytest-docker.log)

### Antwortkompression der Detroit-Quelle

Zwei native Versuche für 2024 scheiterten bei der ersten Anzahlabfrage in ArcGIS. Bei identischem Jahresfilter lieferten in der gezielten Gegenprobe sowohl GET als auch POST mit `Accept-Encoding: identity` nach rund 56 Sekunden denselben ArcGIS-Fehlercode 400. POST mit `Accept-Encoding: gzip` lieferte in rund 0,6 Sekunden 88 719 Datensätze als Anzahl. Der Layer meldete UTC und die erwarteten Felder. [Erster Detroit-Versuch](../../data/uat-detroit.log) · [Natives Wiederholen](../../data/uat-detroit-retry.log) · [ArcGIS-Dokumentation zur Query-Operation](https://developers.arcgis.com/rest/services-reference/enterprise/query-feature-service-layer/)

Als Korrektur fordert der Detroit-Client gzip an und entpackt entsprechend gekennzeichnete Antworten, bevor er die JSON-Bytes aufzeichnet und parst. Filter und UTC-Jahresgrenzen wurden bei der Änderung beibehalten. Der Regressionstest prüft den Anfrage-Header, die Antwortauswertung und die Bytes, die an den Raw-Aufzeichner gehen. Alle 75 Detroit-Tests und Ruff bestanden danach. Das Docker-Abbild wurde lokal neu gebaut. Für die bereits laufenden Tests wurde dieselbe Quelldatei zusätzlich in die zwei laufenden Container übernommen und per SHA-256 verifiziert, damit die schon begonnenen Chicago-Importe weiterlaufen konnten. [Client](../../src/crime/detroit_pipeline/detroit_arcgis.py) · [Regressionstest](../../tests/detroit_pipeline/test_detroit_arcgis.py)

## Ergebnisse des Standardtests

| Lauf | Ergebnis | Einordnung |
| --- | --- | --- |
| Windows mit kurzem Temp-Pfad | 96 Fehlerfälle vom Typ `FAILED` und 13 vom Typ `ERROR` im Kurzprotokoll | Nachgewiesene Umgebungsfälle sind die Wahl von WSL-Bash mit übergebenen Windows-Pfaden, fehlendes Symlink-Recht und fehlende Git-Metadaten. Der Lauf war rot. |
| Gezielte Wiederholung mit Git Bash unter Windows | 113 bestanden, 15 fehlgeschlagen | Auswahl aus den Shell-Tests für den Server und GCP. |
| Docker-Standardtest vor Detroit-Korrektur | 3 498 bestanden, 3 fehlgeschlagen, 91 übersprungen, 116 abgewählt, 26 erfolgreiche Subtests | Der Architekturtest benötigte Schreibzugriff, der pdoc-Test Node.js und der Git-Ignore-Test ein Repository. |
| Docker-Einzelwiederholungen | 2 bestanden | Architekturtest in einer beschreibbaren Kopie und pdoc-Test mit Node.js im temporären Container erfolgreich. |

[Windows-Standardlauf](../../data/uat-pytest.log) · [Git Bash](../../data/uat-pytest-git-bash.log) · [Docker-Standardlauf](../../data/uat-pytest-docker.log) · [Architekturtest](../../data/uat-pytest-docker-write.log) · [pdoc-Test](../../data/uat-pytest-docker-node.log)

## Abgrenzung zum Serverbetrieb

Die Windows-Pfadlänge, der Umgang mit Symlinks, die fehlenden Git-Metadaten der ZIP-Kopie und der beobachtete Sperrkonflikt sind Befunde dieser Testumgebung. Die Antworten der externen Detroit-Quelle hängen vom HTTP-Abruf ab. Ob der ausgerollte Serverstand dasselbe Verhalten aufweist, wurde in diesem UAT nicht untersucht. Die S3-Publikation und der Serverbetrieb sind ausserhalb des lokalen Prüfauftrags.

### Fehlende Git-Kennung beim Bau der Einstiegsseite

Ein gültiges lokales Release aus der ZIP-Kopie hatte `code_version.git_commit = null`. Der HTML-Generator brach beim Kürzen dieses Feldes mit einem `TypeError` ab. Die Anzeige verwendet bei fehlender Kennung jetzt einen Gedankenstrich. Der erneute Aufruf schrieb die 17-KB-Einstiegsseite für das geprüfte Release. [Generator](../../src/crime/serving/build_einstieg.py) · [Erzeugte Einstiegsseite](../../data/uat-quellen/einstieg.html)

## End-to-End-Nachweis mit echten Daten für 2024

Der erfolgreiche Detroit-Import lieferte 88 719 Raw- und Bronze-Datensätze. Mit Chicago 2024 aus dem Mehrjahreslauf sowie den separat importierten ACS-, TIGER-, NOAA- und Gebietsquellen wurde das lokale Release `2026-12-03T17-50-29Z` im isolierten Verzeichnis `data/uat-quellen` erzeugt. Alle zwölf Ableitungsstufen liefen durch. Das Release umfasst 37 Dateien und trägt einen lokalen aktiven Zeiger. [Detroit-Import](../../data/uat-detroit-gzip.log) · [Pipeline und Release](../../data/uat-2024-release.log)

| Kontrolle | Ergebnis |
| --- | --- |
| DuckDB, Sternschema | 259 704 Taten für Chicago und 88 276 für Detroit. |
| README-Sternabfrage, Fallebene | Chicago 256 316 Fälle bei 2 713 800 Einwohnern, 94,4 je 1 000. Detroit 79 695 Fälle bei 638 635 Einwohnern, 124,8 je 1 000. |
| Abweichung vom dokumentierten Referenzstand | Die Live-Abfrage lag gegenüber der README bei Chicago um einen Fall tiefer und bei Detroit um 76 Fälle höher. Das Ergebnis bezieht sich auf den aktuellen Abruf und das hier erzeugte Release. |
| Dashboard | Alle zehn geprüften API-Routen lieferten HTTP 200 und Antwortdaten. Das Dashboard ist auf [localhost:8051](http://127.0.0.1:8051) verfügbar, solange der Testcontainer läuft. |
| Elasticsearch und Kibana | `serving.pruefe_stand` bestätigte 12 gleiche Gold-Dateien, 12 Elasticsearch-Aliase und sieben Kibana-Dashboards für denselben Release. |
| ClickHouse | Der 2024-Lader importierte 347 980 Faktzeilen in einen separaten ClickHouse-Container mit passendem Release-Mount. Die README-Abfrage ergab dieselben beiden Zeilenzahlen wie DuckDB. |
| Jupyter | Notebook 34 wurde aus `/app/arbeit` mit schreibgeschützt eingebundenen Daten vollständig ausgeführt. Der direkte Start aus `/vorlagen` hatte vorher wegen des dort fehlenden Projekt-Roots abgebrochen. |
| Einstiegsseite | HTML-Erzeugung für das lokale Release nach Korrektur der fehlenden Git-Kennung erfolgreich. |

[Standprüfung](../../data/uat-konsistenz-2024.log) · [ClickHouse](../../data/uat-clickhouse-2024.log) · [Jupyter-Protokoll](../../data/uat-notebook-2024-retry.log)

Der initiale ClickHouse-Lader für das isolierte Release verwendete versehentlich den Mount des regulären Docker-Datenstapels. Der reguläre Container konnte die Parquet-Datei des isolierten Release entsprechend nicht sehen. Der separate Testcontainer mit passendem Mount isolierte und bestätigte den Ladepfad. Das Prüfmodul `serving.pruefe_stand` führt ClickHouse laut seiner Ausgabe nicht in der Vergleichsprüfung, deshalb wurde ClickHouse direkt abgefragt.

### Weitere Detroit-Netzwerkbefunde im Mehrjahreslauf

Grosse ArcGIS-Antworten wurden vereinzelt unvollständig geliefert. Der Client wiederholt jetzt unvollständige oder beschädigte Antworten im vorhandenen begrenzten Retry-Mechanismus. Teilantworten werden nicht an den Aufzeichner weitergegeben. Für Anzahl- und ID-Abfragen setzt der Client explizit Standard-SQL und `returnGeometry=false`. Damit lieferten die zuvor fehlerhaften Testabfragen für 2022 und 2023 übereinstimmend 83 845 beziehungsweise 90 608 IDs. Die fachlichen Prädikate blieben identisch. Nach den Änderungen bestanden 111 Tests für Detroit und die Einstiegsseite, zwei wurden übersprungen und zwei abgewählt. Ruff bestand.

### Absprung im Dashboard zur Engineering-Konsole

Im ersten Start des 2024-Dashboards fehlte `DASHBOARD_KONSOLE_URL`. Die vorhandene Implementierung blendet in diesem Fall die Spalte «Aktion» aus. Der Container wurde auf demselben Port mit `DASHBOARD_KONSOLE_URL=http://127.0.0.1:18765` neu gestartet. Die Datenqualitäts-API lieferte danach die lokale Konsolenadresse. Der Beispielcode Chicago IUCR `0760` war vorhanden, und die Konsolen-API bestätigte eine authentifizierte Sitzung mit HTTP 200.

Der vorhandene JavaScript-Test bestätigte beide Städte, führende Nullen, Bestätigungsdialog, Öffnen des vorhandenen Vorschlagseditors mit aktueller Basis und leerem Zielwert sowie den Umgang mit fehlendem Code. Der Link übergibt den Kontext des Analyse-Release und reicht keinen Antrag ein. Der Editor benötigt lokal eine Konsolensitzung im selben Browser-Tab. [JavaScript-Testprotokoll](../../data/uat-mapping-handoff.log)

## End-to-End-Nachweis für 2021–2026

Der erste Docker-Lauf lud alle Chicago-Jahrgänge, Detroit 2024 bis 2026 und die übrigen Quellen mit Ausnahme der TIGER-Geometrien. Die drei fehlenden Detroit-Jahrgänge lagen als abgeschlossene, separat ausgeführte Raw-/Bronze-Snapshots vor. Für 2021 und 2022 wurden die erfolgreichen Snapshots des Konsolenlaufs verwendet, für 2023 der getrennte Wiederholungslauf. Vor der Übernahme wurden die Parquet-Datei und alle aufgezeichneten, dekomprimierten Raw-JSON-Antworten anhand der Manifest-Prüfsummen geprüft. Die Manifeste blieben unverändert und behalten ihre ursprüngliche Herkunft.

Beim TIGER-Import verhinderte der Windows-Docker-Bind-Mount das Umbenennen fertiger Laufordner. Der native Windows-Wiederholungsversuch zeigte denselben Fehler für einen Teil der Lieferungen. Im Linux-Dateisystem des Containers liefen alle acht Importschritte erfolgreich durch. Anschliessend wurden die 32 Raw- und Bronze-Manifeste für die acht Auslieferungen und zwei Bundesstaaten inklusive ihrer Dateien verifiziert und in die lokale Ablage übernommen. Eine testweise Änderung am TIGER-Lesepfad behob die Bind-Mount-Störung nicht und wurde zurückgenommen.

Die Zusammenführung verwendete den dokumentierten Modus `--ohne-ingestion --release`. Alle 18 Ableitungsstufen endeten in 156 Sekunden. Release `2026-12-03T18-41-04Z` wurde im regulären Ordner `data/releases` aktiviert. Es umfasst 37 Dateien und 196,1 MB.

| Messgrösse | Beobachteter Mehrjahresstand |
| --- | ---: |
| `silver/crime_offense` | 1 929 290 Zeilen |
| `gold/fact_offense` | 1 927 319 Zeilen |
| Abgedeckte Jahrgänge je Stadt | 2021–2026 |
| Chicago 2024 laut README-Abfrage | 256 315 Fälle, 94,4 je 1 000 |
| Detroit 2024 laut README-Abfrage | 79 695 Fälle, 124,8 je 1 000 |

Das Dashboard auf [localhost:8050](http://127.0.0.1:8050) lieferte bei allen zehn geprüften API-Routen HTTP 200. Die Jupyter-Vorlagen 34, 35, 37 und 38 wurden im Arbeitsverzeichnis mit lesend eingebundenen Daten vollständig ausgeführt. Notebook 35 erzeugte eine Warnung zu fehlenden Zell-IDs in nbformat und wurde trotzdem bis zum Ende ausgeführt.

[Quellenimport und erster Versuch](../../data/uat-strecke-docker.log) · [Detroit 2023](../../data/uat-detroit-2023.log) · [TIGER im Linux-Dateisystem](../../data/uat-tiger-linux-mehrjahr.log) · [Release-Protokoll](../../data/uat-mehrjahr-release.log) · [DuckDB-Nachweis](../../data/uat-mehrjahr-duckdb.log) · [Notebook-Protokoll](../../data/uat-notebooks-mehrjahr.log)

## Konsolen-Batch mit lokalem Docker-Volume

Die zwei ersten Konsolen-Batches endeten mit Fehlern. Der erste scheiterte an einer unterbrochenen ArcGIS-Antwort, der zweite nach erfolgreichem Import der sechs Detroit-Jahrgänge beim TIGER-Schreibschritt auf dem Windows-Bind-Mount. Für die Wiederholung wurde eine SQLite-Sicherung des Kontrollstands mit den vorhandenen Quelldaten in ein separates lokales Docker-Volume übernommen. Die verifizierten TIGER-Snapshots lagen darin bereits bereit. Der dritte Batch beendete den Quellenimport erfolgreich und erzeugte einen Kandidatenauftrag. Die Testkonsole verwendet Port 18767. Der bisherige Mapping-Test bleibt auf Port 18765 erreichbar.

## Mehrjahresstand in den Lesediensten

Der lokale Compose-Lader für 2021–2026 beendete die Schritte für Elasticsearch, Kibana und ClickHouse. Die separate Standprüfung bestätigte 12 unveränderte Gold-Dateien, 12 Elasticsearch-Aliase und sieben Kibana-Dashboards. Die direkte ClickHouse-Abfrage ergab 1 422 724 Taten für Chicago und 504 595 für Detroit. Das entspricht den 1 927 319 Gold-Zeilen im DuckDB-Release. Die Einstiegsseite wurde erzeugt und der Betriebsstand aktualisiert.

Die zweite Standprüfung verwendete `--betrieb server`, mit dem lokalen DuckDB-Dashboard als Ziel. Sie bestätigte Gold und Dashboard für denselben Release. Elasticsearch und Kibana wurden auf `srv01` am 1. November 2026 ausgebaut. Die lokale Compose-Datei und die README führen sie weiterhin im Analyseprofil. Der lokale On-Prem-Nachweis für DuckDB und das Dashboard benötigt diesen Zusatzpfad nicht.

[Compose-Ladeprotokoll](../../data/uat-mehrjahr-laden.log) · [Standprüfung und ClickHouse](../../data/uat-konsistenz-mehrjahr.log) · [Standprüfung über DuckDB-Dashboard](../../data/uat-pfad-ohne-elasticsearch.log) · [Server-Compose](../../docker-compose.srv01.yml#L53)

### Tests gegen den dokumentierten Referenzstand

Der separat ausgeführte pytest-Marker `referenzstand` ergab 45 bestandene, 53 fehlgeschlagene, 18 übersprungene und 3 594 abgewählte Tests. Im Protokoll sind unter anderem Abweichungen bei Tabellenumfängen, Raten und dokumentierten Detroit-Granularitäten belegt. Der Marker vergleicht den neu aufgebauten Bestand mit Zahlen der Abgabedokumente. Beispielsweise nennt die README 1 900 131 Gold-Zeilen, während das frisch gebaute Release 1 927 319 enthält. Eine Aktualisierung des Referenzstands war kein Teil dieses Installations-UAT. [Referenzprotokoll](../../data/uat-referenzstand.log)

## Freigabe und Reviewer-Nachweis

Der dritte Konsolen-Batch `local-initial-003` endete mit `SUCCEEDED`. Der Kandidat wies 1 929 290 Silver-Datensätze, 1 927 319 Gold-Taten und 1 879 143 Gold-Fälle aus. Technik, Datenqualität und Replay wurden als erfolgreich gemeldet. Das Qualitätstor genehmigte den geplanten Quellenlauf als `quality-gate (automatic)`, mit dokumentiertem Grund zu unveränderten Mappings und Einstellungen.

Der Impact-Wechsel endete mit `PUBLISHED`. Der aktive Zeiger verweist auf `approved-eb6b8731c6894d069f4eaa246873c254-dbd8e9ca`. Der Release enthält eine Freigabe mit Zustand `APPROVED`, und der Analysesitzungszeiger `jobs/ANALYSE.json` ist vorhanden. Die zweite lokale Sitzung auf 18768 legte sich als `Reviewer` aus und konnte den publizierten Impact über die API lesen. Eine manuelle Entscheidung war wegen der bereits protokollierten Freigabe durch das Qualitätstor entbehrlich.

Der Job-Datensatz blieb nach dem automatischen Entscheid auf `AWAITING_REVIEW`. Der Impact, der Entscheid und der aktive Release-Zeiger belegen die Publikation eindeutig. Die abweichende Job-Anzeige ist ein beobachteter Statusbefund und wurde im UAT nicht geändert.

## Abschlussbewertung

Der lokale DuckDB- und Dashboard-Pfad und das separate Konsolen-Release sind nachgewiesen. Der optionale lokale Elasticsearch-, Kibana- und ClickHouse-Pfad wurde ebenfalls geprüft. `release aktuell` und `release liste` zeigten den regulären Mehrjahres-Release als aktiv. Der Aufräumbefehl wurde im Vorschau-Modus ausgeführt. Die Tests änderten keine Zuordnungsregeln und der Mapping-Absprung reichte keinen Antrag ein. Der Projektstand wurde lokal geändert. Das Remote-Repository und der ausgerollte Serverstand waren nicht Teil dieser Ausführung.

## Abgleich mit GitHub main

Die ZIP-Datei enthält im Archivkommentar die Commit-ID `eaaf424af63c33f0c38b9f81c93f893d05c13844`. Der geprüfte Remote-Branch `main` zeigte auf `c152479fcee7ce3ab1d21583a83b1f7974a7b301`. GitHub meldet einen zusätzlichen Commit auf `main`, der nur `docs/intern/AENDERUNGEN.md` und `docs/intern/offene-punkte.md` zur Serversicherung aktualisiert. [GitHub-Vergleich](https://github.com/artanmusollaj-ops/Crime-Data-Gruppe3/compare/eaaf424af63c33f0c38b9f81c93f893d05c13844...c152479fcee7ce3ab1d21583a83b1f7974a7b301)

Alle 592 von Git verfolgten Dateien wurden mit der lokalen Kopie verglichen. 587 stimmen inhaltlich überein, einschliesslich drei Dateien mit ausschliesslich abweichenden Windows-Zeilenenden. Die beiden Remote-Dokumentationsänderungen fehlen lokal. Lokal weichen zusätzlich drei versionierte Dateien ab, nämlich der Detroit-Client, sein Regressionstest und der Generator der Einstiegsseite. Die Compose-Dateien und Abhängigkeitsdefinitionen stimmen mit `main` überein. Die beiden laufenden Dashboard-Container und der Konsolen-Testworker stimmen bei allen 121 geprüften Quelldateien mit dem lokalen Quellstand überein.
