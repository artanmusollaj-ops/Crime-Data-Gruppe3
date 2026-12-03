# Nachweise — ausgeführte Notebooks

Erzeugt von `tools/build_nachweise.py` — nie von Hand ändern.

Die Notebooks unter `notebooks/` liegen ohne Ausgaben im Repository. Hier
liegen sie **ausgeführt**: je Lauf ein Ordner mit einer HTML-Datei je
Notebook, lesbar ohne Python und ohne Daten, und `nachweis.json` mit
Commit, Umgebung, Laufzeit und Datenstand. `tests/test_nachweise.py` hält
den jüngsten Nachweis gegen die Notebooks: Ändert sich der Code eines
Notebooks, ist der Nachweis veraltet und der Test rot.

Ein Nachweis ist kein Erzeugnis: Laufzeiten wiederholen sich nie byteweise.
Er belegt, dass dieser Code an diesem Tag auf diesem Datenstand gelaufen
ist und dies ausgegeben hat.

| Lauf | Commit | Datenstand (Silver) | Release passt | Notebooks |
| --- | --- | --- | --- | --- |
| 2026-12-03_4bceb6e | `4bceb6e` | `6c54608789ef` | ja, `2026-11-26T05-27-08Z` | [31](2026-12-03_4bceb6e/31_storage_evaluation.html), [33](2026-12-03_4bceb6e/33_serving_evaluation.html), [34](2026-12-03_4bceb6e/34_gold_sternschema.html), [35](2026-12-03_4bceb6e/35_kontrollen.html), [36](2026-12-03_4bceb6e/36_hypothesen.html), [37](2026-12-03_4bceb6e/37_quellbewegung.html), [38](2026-12-03_4bceb6e/38_deliktschwere.html) |
| 2026-12-02_c206a80 | `c206a80` | `6c54608789ef` | ja, `2026-11-26T05-27-08Z` | [31](2026-12-02_c206a80/31_storage_evaluation.html), [33](2026-12-02_c206a80/33_serving_evaluation.html), [34](2026-12-02_c206a80/34_gold_sternschema.html), [35](2026-12-02_c206a80/35_kontrollen.html), [36](2026-12-02_c206a80/36_hypothesen.html), [37](2026-12-02_c206a80/37_quellbewegung.html), [38](2026-12-02_c206a80/38_deliktschwere.html) |
| 2026-11-30_94fe8cf | `94fe8cf` | `6c54608789ef` | ja, `2026-11-26T05-27-08Z` | [31](2026-11-30_94fe8cf/31_storage_evaluation.html), [33](2026-11-30_94fe8cf/33_serving_evaluation.html), [34](2026-11-30_94fe8cf/34_gold_sternschema.html), [35](2026-11-30_94fe8cf/35_kontrollen.html), [36](2026-11-30_94fe8cf/36_hypothesen.html), [37](2026-11-30_94fe8cf/37_quellbewegung.html), [38](2026-11-30_94fe8cf/38_deliktschwere.html) |
| 2026-11-26_64122b1 | `64122b1` | `6c54608789ef` | ja, `2026-11-26T05-27-08Z` | [31](2026-11-26_64122b1/31_storage_evaluation.html), [33](2026-11-26_64122b1/33_serving_evaluation.html), [34](2026-11-26_64122b1/34_gold_sternschema.html), [35](2026-11-26_64122b1/35_kontrollen.html), [36](2026-11-26_64122b1/36_hypothesen.html), [37](2026-11-26_64122b1/37_quellbewegung.html) |
| 2026-11-14_1a77e8b | `1a77e8b` | `b90a1fe43e37` | ja, `2026-11-10T13-47-23Z` | [31](2026-11-14_1a77e8b/31_storage_evaluation.html), [33](2026-11-14_1a77e8b/33_serving_evaluation.html), [34](2026-11-14_1a77e8b/34_gold_sternschema.html), [35](2026-11-14_1a77e8b/35_kontrollen.html), [36](2026-11-14_1a77e8b/36_hypothesen.html), [37](2026-11-14_1a77e8b/37_quellbewegung.html) |
| 2026-11-12_6eae64d | `6eae64d` | `b90a1fe43e37` | ja, `2026-11-10T13-47-23Z` | [31](2026-11-12_6eae64d/31_storage_evaluation.html), [33](2026-11-12_6eae64d/33_serving_evaluation.html), [34](2026-11-12_6eae64d/34_gold_sternschema.html), [35](2026-11-12_6eae64d/35_kontrollen.html), [36](2026-11-12_6eae64d/36_hypothesen.html), [37](2026-11-12_6eae64d/37_quellbewegung.html) |
| 2026-11-07_6a36360 | `6a36360` | `cac64863d0b9` | ja, `2026-11-07T13-12-32Z` | [31](2026-11-07_6a36360/31_storage_evaluation.html), [33](2026-11-07_6a36360/33_serving_evaluation.html), [34](2026-11-07_6a36360/34_gold_sternschema.html), [35](2026-11-07_6a36360/35_kontrollen.html), [36](2026-11-07_6a36360/36_hypothesen.html), [37](2026-11-07_6a36360/37_quellbewegung.html) |
