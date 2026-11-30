"""Der Betriebsblick als Text, den eine Maschine liest.

    python -m serving.betriebsstand                      # nach /app/startseite/metrics
    python -m serving.betriebsstand --ziel /tmp/metrics   # woandershin
    python -m serving.betriebsstand --zeigen              # nur ausgeben

**Warum es das braucht (FR-30, und FR-17 zur Haelfte).** Am 17.10.2026 war zu
sehen, was fehlt: Der woechentliche Lauf auf ``srv01`` ist am 12. und am
15.10. gescheitert, und gewusst hat es niemand - bis jemand von Hand ein Log
geschickt hat. Danach meldete ``serving.pruefe_stand`` wochenlang eine
fehlende Tabelle, und niemand hat den Bericht gelesen. **Der Betrieb hatte
keine Stimme.**

Gemessen wird dafuer **nichts Neues**: ``data/pipeline_run.json`` traegt schon
Status, Dauer, jede Stufe mit ihrem Exitcode, die Quellenfrische, die
Zeilenzahlen und das Release. Es fehlte nicht die Messung, sondern die
Sichtbarkeit. Dieses Modul rendert, was dasteht, im Textformat von Prometheus.

**Was ein fehlender Lauf heissen muss.** Liegt kein Protokoll, ist die Antwort
nicht "alles in Ordnung" und auch nicht "nichts" - sondern ``lauf_bekannt 0``.
Eine Datei, die bei einem fehlenden Lauf schweigt, sieht aus wie eine, die
Erfolg meldet; das ist die teuerste Art, falsch zu sein. Mit der Null kann
``absent()`` auf der anderen Seite alarmieren, und ein Mensch sieht es auch.

**Wer die Datei liest.** Es schreibt eine Datei; dass jemand sie liest, ist
Sache des Stapels. Seit dem 30.11.2026 ist das ein eigenes Prometheus
(Dienst ``metriken``, ``docker/prometheus/``), das sie vom Dienst ``start``
holt, die Regeln aus ``docker/prometheus-regeln/`` auswertet und Alarme an den
Alertmanager des Servers (Telegram) schickt. Daneben zeigt ein eigener
Grafana das Brett aus ``docker/grafana-brett/``. Lokal laufen beide im Profil
``betrieb`` von ``docker-compose.yml``; die Datei schreibt dann::

    python -m serving.betriebsstand --ziel data/betriebsstand/metrics

Bis dahin hingen Scrape, Regeln und Brett am geteilten Monitoring-Stapel des
Servers. Am 17.10.2026 war dort noch kein Scrape eingetragen, und dieses
Modul erfuellte FR-30 nur zur Haelfte; die Geschichte steht in
``docs/storage-architektur.md``, Abschnitt "Der Betriebsblick".
"""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from storage import for_root

#: Das Protokoll, das ``orchestration.run_all`` am Ende schreibt.
PROTOKOLL = "pipeline_run.json"

#: Der Driftbericht, falls einer liegt. FR-30 nennt ihn ausdruecklich - *wo
#: die Drift steht* - und ``orchestration.drift`` schreibt ihn mit ``--json``.
DRIFT = "drift.json"

#: Wohin im Abbild geschrieben wird. Derselbe Datentraeger, den der Dienst
#: ``start`` schreibgeschuetzt ausliefert (FR-31) - der eine Ort, an dem
#: dieses Vorhaben schon etwas veroeffentlicht.
VORGABE_ZIEL = Path("/app/startseite/metrics")

#: Vorsilbe aller Messwerte. Ein Name ohne sie waere im Prometheus eines
#: geteilten Servers nicht zuzuordnen.
VORSILBE = "urbancrime"


def _zeit(wert: Any) -> float | None:
    """ISO-8601 in Unixsekunden - oder ``None``, wenn es keine Zeit ist."""
    if not wert:
        return None
    try:
        text = str(wert).replace("Z", "+00:00")
        zeitpunkt = datetime.fromisoformat(text)
    except (TypeError, ValueError):
        return None
    if zeitpunkt.tzinfo is None:
        zeitpunkt = zeitpunkt.replace(tzinfo=timezone.utc)
    return zeitpunkt.timestamp()


def _zeile(metrik: str, wert: float | int, **marken: str) -> str:
    """Eine Messzeile. Marken werden gesetzt, nicht formatiert geraten.

    Der erste Parameter heisst ``metrik`` und nicht ``name``: Eine der Marken
    heisst ``name`` (die Stufe), und ``_zeile("stufe_exit", 0, name="gold")``
    traf damit zweimal dasselbe Argument.
    """
    if marken:
        inhalt = ",".join(f'{k}="{_entwerte(v)}"'
                          for k, v in sorted(marken.items()))
        return f"{VORSILBE}_{metrik}{{{inhalt}}} {wert}"
    return f"{VORSILBE}_{metrik} {wert}"


def _entwerte(wert: object) -> str:
    """Rueckwaertsschraegstrich und Anfuehrungszeichen maskieren.

    Das Textformat von Prometheus verlangt es, und ein Markenwert kommt hier
    aus den Daten - ein Tabellenname, ein Quellpfad. Ein Anfuehrungszeichen
    darin zerriss die Zeile.
    """
    return str(wert).replace("\\", "\\\\").replace('"', '\\"')


def protokoll_lesen(ablage: Any) -> dict[str, Any] | None:
    """Das Laufprotokoll - oder ``None``, wenn keines liegt.

    Nimmt die **Ablage** und keine Wurzel. Das ist nicht Geschmack: Ein
    ``--data-root`` ohne Vorgabe ist ``None``, und jede Verwendung muss durch
    ``for_root`` gehen, bevor sie weiterreist
    (``tests/storage/test_pipelines_hybrid.py``). Mit der Ablage im Argument
    kann die Frage hier gar nicht mehr auftreten.

    """
    datei = ablage.local_path(PROTOKOLL)
    # Lokal mit Absicht: ``pipeline_run.json`` ist das Protokoll des letzten
    # Laufs auf *dieser* Maschine, keine Schichttabelle. Es wird nie
    # publiziert - oben gibt es keinen Lauf, dessen Protokoll das waere.
    if not datei.is_file():
        return None
    try:
        return json.loads(datei.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


def drift_lesen(ablage: Any) -> dict[str, Any] | None:
    """Der Driftbericht - oder ``None``, wenn keiner liegt.

    Derselbe Weg wie beim Protokoll und aus demselben Grund: Beides ist
    rechnerlokal und wird nie publiziert. Ein fehlender Bericht ist kein
    Fehler - bis zum 18.10.2026 lief ``orchestration.drift`` nur in GitHub
    Actions, auf `srv01` gab es ihn nicht.
    """
    datei = ablage.local_path(DRIFT)
    # Lokal mit Absicht: ``drift.json`` entsteht neben dem Laufprotokoll und
    # gilt fuer *diese* Maschine. Oben liegt kein Lauf, dessen Drift das waere.
    if not datei.is_file():
        return None
    try:
        return json.loads(datei.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


def metriken(protokoll: dict[str, Any] | None,
             jetzt: float | None = None,
             drift: dict[str, Any] | None = None) -> str:
    """Der Betriebsblick im Textformat von Prometheus.

    Die Reihenfolge ist fest und die Hilfetexte stehen dabei: Eine
    Metrikdatei ist eine Schnittstelle, und eine Schnittstelle, deren Felder
    sich je Lauf anders ordnen, ist keine.

    ``jetzt`` bleibt als Parameter stehen, wirkt aber seit dem 30.11.2026
    nicht mehr: Die Datei traegt nur noch Zeitpunkte, kein Alter. Ein Alter,
    das beim Schreiben gerechnet wird, bleibt stehen, solange niemand
    schreibt - also genau dann, wenn ein Lauf ausfaellt.
    """
    del jetzt  # seit 30.11.2026 ohne Wirkung, siehe unten bei lauf_ende_sekunden
    aus: list[str] = [
        "# HELP " + VORSILBE + "_lauf_bekannt Ob ein Laufprotokoll vorliegt.",
        "# TYPE " + VORSILBE + "_lauf_bekannt gauge",
    ]
    if protokoll is None:
        # **Die Null ist die Aussage.** Schweigen saehe aus wie Erfolg.
        aus.append(_zeile("lauf_bekannt", 0))
        return "\n".join(aus) + "\n"
    aus.append(_zeile("lauf_bekannt", 1))

    gruen = str(protokoll.get("status", "")).lower() == "complete"
    aus += [
        "# HELP " + VORSILBE + "_lauf_erfolgreich 1 wenn der letzte Lauf gruen war.",
        "# TYPE " + VORSILBE + "_lauf_erfolgreich gauge",
        _zeile("lauf_erfolgreich", 1 if gruen else 0),
    ]

    ende = _zeit(protokoll.get("finished_at_utc"))
    beginn = _zeit(protokoll.get("started_at_utc"))
    if ende is not None:
        aus += [
            "# HELP " + VORSILBE + "_lauf_ende_sekunden Unixzeit des Laufendes.",
            "# TYPE " + VORSILBE + "_lauf_ende_sekunden gauge",
            _zeile("lauf_ende_sekunden", round(ende, 3)),
        ]
        # **Kein Alter, nur der Zeitpunkt (30.11.2026).** Bis dahin stand hier
        # auch ``lauf_alter_sekunden = jetzt - ende``. Die Datei wird aber nur
        # nach einem Lauf geschrieben und liegt dann still: Das Alter blieb
        # auf dem Wert vom Schreiben stehen, meist fast null. Faellt der Lauf
        # aus, schreibt niemand die Datei neu - und genau dann haette das
        # Alter wachsen muessen. Die Regel StandVeraltet konnte so nie
        # feuern. Das Alter rechnet jetzt Prometheus bei jeder Abfrage aus:
        # ``time() - urbancrime_lauf_ende_sekunden``.
    if beginn is not None and ende is not None:
        aus += [
            "# HELP " + VORSILBE + "_lauf_dauer_sekunden Dauer des letzten Laufs.",
            "# TYPE " + VORSILBE + "_lauf_dauer_sekunden gauge",
            _zeile("lauf_dauer_sekunden", round(ende - beginn, 3)),
        ]

    stufen = protokoll.get("stages") or []
    if stufen:
        aus += [
            "# HELP " + VORSILBE + "_stufe_exit Exitcode je Stufe; 0 ist gruen.",
            "# TYPE " + VORSILBE + "_stufe_exit gauge",
        ]
        aus += [
            _zeile("stufe_exit", int(s.get("exit", -1)),
                   gruppe=str(s.get("gruppe", "")), name=str(s.get("name", "")))
            for s in stufen
        ]
        aus += [
            "# HELP " + VORSILBE + "_stufe_sekunden Dauer je Stufe.",
            "# TYPE " + VORSILBE + "_stufe_sekunden gauge",
        ]
        aus += [
            _zeile("stufe_sekunden", float(s.get("sekunden", 0)),
                   gruppe=str(s.get("gruppe", "")), name=str(s.get("name", "")))
            for s in stufen
        ]

    # Wie beim Lauf: der Zeitpunkt des juengsten Laufs je Quelle, nicht sein
    # Alter. Das Alter rechnet Prometheus bei der Abfrage aus
    # (``time() - urbancrime_quelle_stand_sekunden``), sonst bliebe es auf
    # dem Wert vom Schreiben der Datei stehen.
    frische = protokoll.get("source_freshness") or {}
    if frische:
        aus += [
            "# HELP " + VORSILBE + "_quelle_stand_sekunden Unixzeit des juengsten Laufs je Quelle.",
            "# TYPE " + VORSILBE + "_quelle_stand_sekunden gauge",
        ]
        for quelle in sorted(frische):
            wann = _zeit(frische[quelle])
            if wann is not None:
                aus.append(_zeile("quelle_stand_sekunden", round(wann, 3),
                                  quelle=quelle))

    zeilen = protokoll.get("output_rows") or {}
    if zeilen:
        aus += [
            "# HELP " + VORSILBE + "_tabelle_zeilen Zeilen je gebauter Tabelle.",
            "# TYPE " + VORSILBE + "_tabelle_zeilen gauge",
        ]
        aus += [_zeile("tabelle_zeilen", int(zeilen[t]), tabelle=t)
                for t in sorted(zeilen)]

    freigabe = protokoll.get("release") or {}
    if freigabe.get("release_id"):
        aus += [
            "# HELP " + VORSILBE + "_release_dateien Dateien im letzten Release.",
            "# TYPE " + VORSILBE + "_release_dateien gauge",
            _zeile("release_dateien", int(freigabe.get("files") or 0)),
            "# HELP " + VORSILBE + "_release_bytes Groesse des letzten Releases.",
            "# TYPE " + VORSILBE + "_release_bytes gauge",
            _zeile("release_bytes", int(freigabe.get("bytes") or 0)),
            "# HELP " + VORSILBE + "_release_publiziert 1 wenn es hochgebracht wurde.",
            "# TYPE " + VORSILBE + "_release_publiziert gauge",
            _zeile("release_publiziert", 1 if freigabe.get("published") else 0),
        ]
    else:
        # Auch das ist eine Aussage: Die Strecke lief, ein Release entstand
        # nicht. Am 17.10.2026 dreimal der Fall - zweimal am Kontingent des
        # Buckets, einmal an einem Serverfehler beim Upload.
        aus += [
            "# HELP " + VORSILBE + "_release_dateien Dateien im letzten Release.",
            "# TYPE " + VORSILBE + "_release_dateien gauge",
            _zeile("release_dateien", 0),
        ]

    aus += _drift_zeilen(drift)
    return "\n".join(aus) + "\n"


def _drift_zeilen(drift: dict[str, Any] | None) -> list[str]:
    """Wie weit die dokumentierten Zahlen vom gebauten Stand weg sind.

    **Warum das hierher gehoert.** FR-30 nennt vier Dinge, die der Blick
    zeigen soll, und eines davon ist *wo die Drift steht*. Sie wurde
    gerechnet (``orchestration.drift``) und nur in die Zusammenfassung eines
    GitHub-Laufs geschrieben - also dorthin, wo sie nach einer Woche niemand
    mehr ansieht.

    **Keine Alarmregel darueber.** Die Quellen bewegen sich woechentlich;
    eine Drift ueber der Toleranz ist eine Aufgabe fuer die Dokumente und
    kein Vorfall im Betrieb. ``orchestration.drift`` sagt es selbst: *ein
    Alarm, der immer klingelt, ist keiner.* Gezeigt wird sie, geweckt wird
    niemand.
    """
    aus = [
        "# HELP " + VORSILBE + "_drift_bekannt Ob ein Driftbericht vorliegt.",
        "# TYPE " + VORSILBE + "_drift_bekannt gauge",
    ]
    if not drift:
        # Dieselbe Null wie bei ``lauf_bekannt``: Schweigen saehe aus, als
        # waere die Drift null, und das ist etwas anderes als "nicht gemessen".
        aus.append(_zeile("drift_bekannt", 0))
        return aus
    aus.append(_zeile("drift_bekannt", 1))
    aus += [
        "# HELP " + VORSILBE + "_drift_innerhalb_toleranz "
        "1 wenn jede Groesse innerhalb der Toleranz liegt.",
        "# TYPE " + VORSILBE + "_drift_innerhalb_toleranz gauge",
        _zeile("drift_innerhalb_toleranz",
               1 if drift.get("within_tolerance") else 0),
    ]
    masse = drift.get("measures") or {}
    # **Eine Groesse ohne Messung kommt gar nicht vor.** ``drift`` schreibt
    # dort ``None`` ("nicht gebaut"), und jede Zahl waere eine Auskunft, die
    # sie nicht verdient - auch die 0 bei ``drift_ueberschritten``, denn die
    # hiesse "reisst die Toleranz nicht". Ein Test hat genau das gefunden.
    masse = {g: m for g, m in masse.items() if (m or {}).get("drift") is not None}
    if not masse:
        return aus
    for name, hilfe in (
        ("drift", "Abweichung der dokumentierten Zahl vom gebauten Stand."),
        ("drift_prozent", "Dieselbe Abweichung in Prozent."),
        ("drift_ueberschritten", "1 wenn diese Groesse die Toleranz reisst."),
    ):
        aus += ["# HELP " + VORSILBE + f"_{name} {hilfe}",
                "# TYPE " + VORSILBE + f"_{name} gauge"]
        for groesse in sorted(masse):
            m = masse[groesse] or {}
            wert = {"drift": m.get("drift"),
                    "drift_prozent": m.get("drift_percent"),
                    "drift_ueberschritten": 1 if m.get("exceeded") else 0}[name]
            if wert is None:
                continue
            aus.append(_zeile(name, round(float(wert), 4), groesse=groesse))
    return aus


def kommandozeile() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="python -m serving.betriebsstand", description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--ziel", type=Path, default=VORGABE_ZIEL,
                   help=f"wohin geschrieben wird (Vorgabe: {VORGABE_ZIEL})")
    p.add_argument("--data-root", type=Path, default=None,
                   help="Wurzel der Schichten (Vorgabe: LOCAL_DATA_ROOT)")
    p.add_argument("--zeigen", action="store_true",
                   help="nur ausgeben, nichts schreiben")
    return p


def main(argv: list[str] | None = None) -> int:
    args = kommandozeile().parse_args(argv)
    ablage = for_root(args.data_root)
    protokoll = protokoll_lesen(ablage)
    text = metriken(protokoll, drift=drift_lesen(ablage))
    if args.zeigen:
        print(text, end="")
        return 0
    args.ziel.parent.mkdir(parents=True, exist_ok=True)
    args.ziel.write_text(text, encoding="utf-8")
    zahl = len([z for z in text.splitlines() if not z.startswith("#")])
    print(f"{args.ziel}: {zahl} Messwerte"
          + ("" if protokoll else " - kein Laufprotokoll, lauf_bekannt 0"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
