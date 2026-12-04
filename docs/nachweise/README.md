# Nachweise — ausgeführte Notebooks

Erzeugt von `tools/build_nachweise.py` — nie von Hand ändern.

Die Notebooks unter `notebooks/` liegen ohne Ausgaben im Repository. Hier
liegen sie **ausgeführt**: je Lauf ein Ordner mit dem ausgeführten
Notebook (`.ipynb`, GitHub zeigt es mit allen Ausgaben an) und einer
HTML-Datei je Notebook, lesbar ohne Python und ohne Daten, dazu
`nachweis.json` mit Commit, Umgebung, Laufzeit und Datenstand.
`tests/test_nachweise.py` hält den jüngsten Nachweis gegen die Notebooks:
Ändert sich der Code eines Notebooks, ist der Nachweis veraltet und der
Test rot.

Seit dem 3.12.2026 umfasst ein Nachweis alle sechzehn Notebooks. Die
Notebooks zu den Quellen und zur Ingestion (01, 02, 11, 12, 21, 22, 32)
fragen die Quelle live ab und zeigen deren Stand am Tag des Laufs, nicht
den Abgabestand; `nachweis.json` vermerkt das je Notebook unter `bezug`.

Ein Nachweis ist kein Erzeugnis: Laufzeiten wiederholen sich nie byteweise.
Er belegt, dass dieser Code an diesem Tag auf diesem Datenstand gelaufen
ist und dies ausgegeben hat.

| Lauf | Commit | Datenstand (Silver) | Release passt | Notebooks |
| --- | --- | --- | --- | --- |
| 2026-12-04_8febd7e | `8febd7e` | `6c54608789ef` | ja, `2026-11-26T05-27-08Z` | [01](2026-12-04_8febd7e/01_chicago_source.ipynb), [02](2026-12-04_8febd7e/02_chicago_bronze_ingestion.ipynb), [03](2026-12-04_8febd7e/03_chicago_data_quality.ipynb), [11](2026-12-04_8febd7e/11_detroit_source.ipynb), [12](2026-12-04_8febd7e/12_detroit_bronze_ingestion.ipynb), [13](2026-12-04_8febd7e/13_detroit_data_quality.ipynb), [21](2026-12-04_8febd7e/21_census_source.ipynb), [22](2026-12-04_8febd7e/22_weather_source.ipynb), [31](2026-12-04_8febd7e/31_storage_evaluation.ipynb), [32](2026-12-04_8febd7e/32_nibrs_source.ipynb), [33](2026-12-04_8febd7e/33_serving_evaluation.ipynb), [34](2026-12-04_8febd7e/34_gold_sternschema.ipynb), [35](2026-12-04_8febd7e/35_kontrollen.ipynb), [36](2026-12-04_8febd7e/36_hypothesen.ipynb), [37](2026-12-04_8febd7e/37_quellbewegung.ipynb), [38](2026-12-04_8febd7e/38_deliktschwere.ipynb) |
| 2026-12-04_d970014 | `d970014` | `6c54608789ef` | ja, `2026-11-26T05-27-08Z` | [01](2026-12-04_d970014/01_chicago_source.ipynb), [02](2026-12-04_d970014/02_chicago_bronze_ingestion.ipynb), [03](2026-12-04_d970014/03_chicago_data_quality.ipynb), [11](2026-12-04_d970014/11_detroit_source.ipynb), [12](2026-12-04_d970014/12_detroit_bronze_ingestion.ipynb), [13](2026-12-04_d970014/13_detroit_data_quality.ipynb), [21](2026-12-04_d970014/21_census_source.ipynb), [22](2026-12-04_d970014/22_weather_source.ipynb), [31](2026-12-04_d970014/31_storage_evaluation.ipynb), [32](2026-12-04_d970014/32_nibrs_source.ipynb), [33](2026-12-04_d970014/33_serving_evaluation.ipynb), [34](2026-12-04_d970014/34_gold_sternschema.ipynb), [35](2026-12-04_d970014/35_kontrollen.ipynb), [36](2026-12-04_d970014/36_hypothesen.ipynb), [37](2026-12-04_d970014/37_quellbewegung.ipynb), [38](2026-12-04_d970014/38_deliktschwere.ipynb) |
| 2026-12-03_80f21c0 | `80f21c0` | `6c54608789ef` | ja, `2026-11-26T05-27-08Z` | [01](2026-12-03_80f21c0/01_chicago_source.ipynb), [02](2026-12-03_80f21c0/02_chicago_bronze_ingestion.ipynb), [03](2026-12-03_80f21c0/03_chicago_data_quality.ipynb), [11](2026-12-03_80f21c0/11_detroit_source.ipynb), [12](2026-12-03_80f21c0/12_detroit_bronze_ingestion.ipynb), [13](2026-12-03_80f21c0/13_detroit_data_quality.ipynb), [21](2026-12-03_80f21c0/21_census_source.ipynb), [22](2026-12-03_80f21c0/22_weather_source.ipynb), [31](2026-12-03_80f21c0/31_storage_evaluation.ipynb), [32](2026-12-03_80f21c0/32_nibrs_source.ipynb), [33](2026-12-03_80f21c0/33_serving_evaluation.ipynb), [34](2026-12-03_80f21c0/34_gold_sternschema.ipynb), [35](2026-12-03_80f21c0/35_kontrollen.ipynb), [36](2026-12-03_80f21c0/36_hypothesen.ipynb), [37](2026-12-03_80f21c0/37_quellbewegung.ipynb), [38](2026-12-03_80f21c0/38_deliktschwere.ipynb) |
| 2026-12-03_4bceb6e | `4bceb6e` | `6c54608789ef` | ja, `2026-11-26T05-27-08Z` | [31](2026-12-03_4bceb6e/31_storage_evaluation.html), [33](2026-12-03_4bceb6e/33_serving_evaluation.html), [34](2026-12-03_4bceb6e/34_gold_sternschema.html), [35](2026-12-03_4bceb6e/35_kontrollen.html), [36](2026-12-03_4bceb6e/36_hypothesen.html), [37](2026-12-03_4bceb6e/37_quellbewegung.html), [38](2026-12-03_4bceb6e/38_deliktschwere.html) |
| 2026-12-02_c206a80 | `c206a80` | `6c54608789ef` | ja, `2026-11-26T05-27-08Z` | [31](2026-12-02_c206a80/31_storage_evaluation.html), [33](2026-12-02_c206a80/33_serving_evaluation.html), [34](2026-12-02_c206a80/34_gold_sternschema.html), [35](2026-12-02_c206a80/35_kontrollen.html), [36](2026-12-02_c206a80/36_hypothesen.html), [37](2026-12-02_c206a80/37_quellbewegung.html), [38](2026-12-02_c206a80/38_deliktschwere.html) |
| 2026-11-30_94fe8cf | `94fe8cf` | `6c54608789ef` | ja, `2026-11-26T05-27-08Z` | [31](2026-11-30_94fe8cf/31_storage_evaluation.html), [33](2026-11-30_94fe8cf/33_serving_evaluation.html), [34](2026-11-30_94fe8cf/34_gold_sternschema.html), [35](2026-11-30_94fe8cf/35_kontrollen.html), [36](2026-11-30_94fe8cf/36_hypothesen.html), [37](2026-11-30_94fe8cf/37_quellbewegung.html), [38](2026-11-30_94fe8cf/38_deliktschwere.html) |
| 2026-11-26_64122b1 | `64122b1` | `6c54608789ef` | ja, `2026-11-26T05-27-08Z` | [31](2026-11-26_64122b1/31_storage_evaluation.html), [33](2026-11-26_64122b1/33_serving_evaluation.html), [34](2026-11-26_64122b1/34_gold_sternschema.html), [35](2026-11-26_64122b1/35_kontrollen.html), [36](2026-11-26_64122b1/36_hypothesen.html), [37](2026-11-26_64122b1/37_quellbewegung.html) |
| 2026-11-14_1a77e8b | `1a77e8b` | `b90a1fe43e37` | ja, `2026-11-10T13-47-23Z` | [31](2026-11-14_1a77e8b/31_storage_evaluation.html), [33](2026-11-14_1a77e8b/33_serving_evaluation.html), [34](2026-11-14_1a77e8b/34_gold_sternschema.html), [35](2026-11-14_1a77e8b/35_kontrollen.html), [36](2026-11-14_1a77e8b/36_hypothesen.html), [37](2026-11-14_1a77e8b/37_quellbewegung.html) |
| 2026-11-12_6eae64d | `6eae64d` | `b90a1fe43e37` | ja, `2026-11-10T13-47-23Z` | [31](2026-11-12_6eae64d/31_storage_evaluation.html), [33](2026-11-12_6eae64d/33_serving_evaluation.html), [34](2026-11-12_6eae64d/34_gold_sternschema.html), [35](2026-11-12_6eae64d/35_kontrollen.html), [36](2026-11-12_6eae64d/36_hypothesen.html), [37](2026-11-12_6eae64d/37_quellbewegung.html) |
| 2026-11-07_6a36360 | `6a36360` | `cac64863d0b9` | ja, `2026-11-07T13-12-32Z` | [31](2026-11-07_6a36360/31_storage_evaluation.html), [33](2026-11-07_6a36360/33_serving_evaluation.html), [34](2026-11-07_6a36360/34_gold_sternschema.html), [35](2026-11-07_6a36360/35_kontrollen.html), [36](2026-11-07_6a36360/36_hypothesen.html), [37](2026-11-07_6a36360/37_quellbewegung.html) |
