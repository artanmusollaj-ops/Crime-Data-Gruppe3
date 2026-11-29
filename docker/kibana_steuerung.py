"""Kibana von der Startseite aus: sehen, ob es läuft, und die VM starten.

Kibana läuft seit dem 15.11.2026 nicht mehr auf ``srv01``, sondern auf der
Probe-VM in Google Cloud.

**Warum unter ``docker/`` und nicht unter ``src/``.** FR-44 verlangt, dass
der Unterschied zwischen ``srv01`` und Google Cloud nur in ``.env``, Compose
und den Skripten unter ``docker/`` steht, nie im Code der Strecke
(``tests/test_gcp_stapel.py``). Dieser Dienst ist reine Steuerung der
Google-Cloud-Probe. Er läuft im Abbild der Strecke, weil es Python und PyJWT
mitbringt, und wird wie ``srv01-kibana-tunnel.sh`` eingehängt. Der Dienst ``kibana`` auf ``srv01`` ist nur ein
IAP-Tunnel dorthin (``docker/srv01-kibana-tunnel.sh``). Bis zum 29.11.2026
startete die VM nur, wer ``docker/gcp-starten.sh`` auf dem eigenen Rechner
ausführte. Seither zeigt die Startseite, ob Kibana läuft, und bietet einen
Knopf zum Starten. Beides kommt aus diesem kleinen Dienst; nginx leitet
``/kibana-steuerung/`` der Startseite hierher (``docker/start-nginx.conf``).
Damit liegt er unter derselben Adresse und hinter derselben
Access-Anmeldung wie die Seite.

**Was er kann, und was nicht.**

* ``GET /kibana-steuerung/stand`` liefert den Zustand der VM aus der
  Compute-API, ob Kibana antwortet, und welches Release es zeigt. Das
  Release steht im Namen des Index hinter dem Alias ``fact_offense``
  (``indexname`` in ``serving.load_elasticsearch``); gefragt wird über die
  Konsolen-Schnittstelle von Kibana, weil der Tunnel nur Kibana erreicht.
* ``POST /kibana-steuerung/starten`` startet die VM, aber nur, wenn sie aus
  ist. Kibana kommt dann mit dem zuletzt geladenen Release wieder: Die
  Dienste auf der VM tragen ``restart: unless-stopped``.
* Stoppen kann er nicht. Die VM stoppt jeden Abend um 20:00 von selbst
  (``docker/gcp-aufbauen.sh``, Abendstopp).

**Das Konto.** Er meldet sich mit einem eigenen Dienstkonto an, nicht mit
dem des Tunnels. Das Tunnelkonto darf mit Absicht nur den Tunnel öffnen und
die VM lesen. Das Steuerungskonto trägt eine eigene Rolle mit genau
``compute.instances.get`` und ``compute.instances.start``, gebunden an die
eine VM (``docker/gcp-aufbauen.sh``, ``steuerung_anlegen``). Der Schlüssel
kommt base64-kodiert aus ``GCP_STEUERUNG_SCHLUESSEL`` und wird nie
ausgegeben. Fehlt er, meldet ``/stand`` das, und der Knopf bleibt aus.

**Ein Start ist kein Formular.** ``POST`` verlangt den Kopf
``X-Kibana-Steuerung: starten``. Ein fremdes Formular oder Bild kann ihn
nicht setzen, und ein Skript einer anderen Herkunft scheitert an der
Vorabfrage des Browsers. Wer startet, steht mit seiner Access-Adresse im
Protokoll.

Quellen: Google, "Using OAuth 2.0 for Server to Server Applications"
(https://developers.google.com/identity/protocols/oauth2/service-account#httprest)
für die signierte Anmeldung eines Dienstkontos; Compute Engine API,
"instances.get" und "instances.start"
(https://cloud.google.com/compute/docs/reference/rest/v1/instances);
Kibana, "Console API" (``/api/console/proxy``) und "Get status"
(``/api/status``).
"""

from __future__ import annotations

import argparse
import base64
import json
import logging
import os
import re
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Callable, Mapping

_log = logging.getLogger(__name__)

PFAD = "/kibana-steuerung"
KOPF = "X-Kibana-Steuerung"
TOKEN_ADRESSE = "https://oauth2.googleapis.com/token"
COMPUTE = "https://compute.googleapis.com/compute/v1"
UMFANG = "https://www.googleapis.com/auth/compute"
#: Zustände der Compute-API, in denen ein Start angenommen wird.
AUS = {"TERMINATED", "STOPPED", "SUSPENDED"}
#: Zustände auf dem Weg nach oben.
STARTET = {"PROVISIONING", "STAGING", "REPAIRING"}

#: Ein Aufruf über das Netz, austauschbar für Tests:
#: (methode, adresse, kopfzeilen, körper, zeitlimit) -> (status, körper).
Abruf = Callable[[str, str, Mapping[str, str], bytes | None, float], tuple[int, bytes]]


class SteuerungsFehler(RuntimeError):
    """Die Steuerung kann nicht tun, was verlangt ist; die Meldung sagt warum."""


def netz(methode: str, adresse: str, kopf: Mapping[str, str],
         koerper: bytes | None, zeit: float) -> tuple[int, bytes]:
    """Der echte Abruf, mit urllib. HTTP-Fehler sind Antworten, keine Ausnahmen."""
    anfrage = urllib.request.Request(adresse, data=koerper, method=methode,
                                     headers=dict(kopf))
    try:
        with urllib.request.urlopen(anfrage, timeout=zeit) as antwort:
            return antwort.status, antwort.read()
    except urllib.error.HTTPError as fehler:
        return fehler.code, fehler.read()


def schluessel_aus(umgebung: Mapping[str, str]) -> dict | None:
    """Der JSON-Schlüssel des Steuerungskontos, oder None, wenn keiner gesetzt ist."""
    roh = (umgebung.get("GCP_STEUERUNG_SCHLUESSEL") or "").strip()
    if not roh:
        return None
    try:
        daten = json.loads(base64.b64decode(roh, validate=True))
    except (ValueError, json.JSONDecodeError) as fehler:
        raise SteuerungsFehler(
            "GCP_STEUERUNG_SCHLUESSEL ist kein base64-kodierter JSON-Schlüssel") from fehler
    if not {"client_email", "private_key"} <= set(daten):
        raise SteuerungsFehler("GCP_STEUERUNG_SCHLUESSEL: client_email oder private_key fehlt")
    return daten


class Google:
    """Anmeldung als Dienstkonto und die zwei Aufrufe der Compute-API."""

    def __init__(self, schluessel: dict, projekt: str, zone: str, vm: str,
                 abruf: Abruf = netz, uhr: Callable[[], float] = time.time):
        self.schluessel, self.abruf, self.uhr = schluessel, abruf, uhr
        self.instanz = (f"{COMPUTE}/projects/{projekt}/zones/{zone}"
                        f"/instances/{vm}")
        self._token: tuple[str, float] | None = None
        self._sperre = threading.Lock()

    def token(self) -> str:
        """Ein Zugriffstoken, eine Stunde gültig, fünf Minuten vor Ablauf erneuert."""
        import jwt

        with self._sperre:
            jetzt = self.uhr()
            if self._token and self._token[1] - 300 > jetzt:
                return self._token[0]
            behauptung = jwt.encode(
                {"iss": self.schluessel["client_email"], "scope": UMFANG,
                 "aud": TOKEN_ADRESSE, "iat": int(jetzt), "exp": int(jetzt) + 3600},
                self.schluessel["private_key"], algorithm="RS256",
                headers={"kid": self.schluessel.get("private_key_id", "")})
            koerper = urllib.parse.urlencode({
                "grant_type": "urn:ietf:params:oauth:grant-type:jwt-bearer",
                "assertion": behauptung}).encode()
            status, antwort = self.abruf(
                "POST", TOKEN_ADRESSE,
                {"Content-Type": "application/x-www-form-urlencoded"}, koerper, 15)
            if status != 200:
                raise SteuerungsFehler(f"Anmeldung bei Google abgelehnt (HTTP {status})")
            daten = json.loads(antwort)
            self._token = (daten["access_token"], jetzt + int(daten.get("expires_in", 3600)))
            return self._token[0]

    def _aufruf(self, methode: str, adresse: str) -> dict:
        status, antwort = self.abruf(
            methode, adresse, {"Authorization": f"Bearer {self.token()}"},
            b"" if methode == "POST" else None, 15)
        if status == 403:
            raise SteuerungsFehler(
                "Das Steuerungskonto darf das nicht - Rolle in Google Cloud prüfen")
        if status >= 400:
            raise SteuerungsFehler(f"Compute-API antwortet mit HTTP {status}")
        return json.loads(antwort or b"{}")

    def zustand(self) -> str:
        """``RUNNING``, ``TERMINATED`` und so weiter, wie die API ihn nennt."""
        return self._aufruf("GET", self.instanz).get("status", "UNBEKANNT")

    def starten(self) -> None:
        self._aufruf("POST", f"{self.instanz}/start")


def kibana_stand(kibana_url: str, abruf: Abruf = netz) -> dict[str, Any]:
    """Antwortet Kibana, und welches Release liegt hinter ``fact_offense``?

    ``bereit`` heisst ``/api/status`` meldet ``available``. Vorher nie öffnen:
    Ein früher Aufruf lädt halbe Bundles in den Zwischenspeicher von
    Cloudflare, und Kibana sendet sie als unveränderlich (17.11.2026,
    ``vorfuehrung.md``).
    """
    try:
        status, antwort = abruf("GET", f"{kibana_url}/api/status", {}, None, 5)
    except (OSError, urllib.error.URLError):
        return {"bereit": False, "index": None}
    if status != 200:
        return {"bereit": False, "index": None}
    try:
        stufe = json.loads(antwort)["status"]["overall"]["level"]
    except (ValueError, KeyError, TypeError):
        stufe = None
    if stufe != "available":
        return {"bereit": False, "index": None}
    index = None
    try:
        status, antwort = abruf(
            "POST", f"{kibana_url}/api/console/proxy?path=_alias%2Ffact_offense&method=GET",
            {"kbn-xsrf": "kibana-steuerung"}, b"", 10)
        if status == 200:
            namen = sorted(json.loads(antwort))
            index = namen[-1] if namen else None
    except (OSError, urllib.error.URLError, ValueError):
        index = None
    return {"bereit": True, "index": index}


def release_im_index(index: str | None) -> str | None:
    """``fact_offense-20261126t052708z`` -> ``20261126t052708z``, die verdichtete Kennung.

    Zurückrechnen lässt sich die Kennung nicht (``indexname`` wirft
    Bindestriche weg). Verglichen wird deshalb verdichtet gegen verdichtet;
    die Startseite verdichtet ihr eigenes Release genauso.
    """
    if not index or not index.startswith("fact_offense-"):
        return None
    return index.removeprefix("fact_offense-")


def verdichte(release_id: str) -> str:
    """Wie ``serving.load_elasticsearch.indexname`` die Kennung in den Namen schreibt."""
    return re.sub(r"[^0-9A-Za-z]", "", release_id).lower()


class Steuerung:
    """Zustand ermitteln und starten - ohne HTTP-Server, damit es prüfbar bleibt."""

    def __init__(self, google: Google | None, kibana_url: str, abruf: Abruf = netz,
                 fehler: str | None = None):
        self.google, self.kibana_url, self.abruf = google, kibana_url, abruf
        self.fehler = fehler

    def stand(self) -> dict[str, Any]:
        if self.google is None:
            return {"vm": None, "phase": "nicht eingerichtet", "kibana": None,
                    "release": None, "starten_moeglich": False,
                    "meldung": self.fehler or "Kein Steuerungskonto eingerichtet "
                    "(GCP_STEUERUNG_SCHLUESSEL fehlt)."}
        try:
            vm = self.google.zustand()
        except SteuerungsFehler as fehler:
            return {"vm": None, "phase": "unbekannt", "kibana": None, "release": None,
                    "starten_moeglich": False, "meldung": str(fehler)}
        kibana = (kibana_stand(self.kibana_url, self.abruf) if vm == "RUNNING"
                  else {"bereit": False, "index": None})
        if vm in AUS:
            phase = "aus"
        elif vm in STARTET or (vm == "RUNNING" and not kibana["bereit"]):
            phase = "startet"
        elif vm == "RUNNING":
            phase = "läuft"
        else:
            phase = "stoppt" if vm in {"STOPPING", "SUSPENDING"} else "unbekannt"
        return {"vm": vm, "phase": phase, "kibana": kibana["bereit"],
                "release": release_im_index(kibana["index"]),
                "starten_moeglich": vm in AUS, "meldung": None}

    def starten(self, wer: str) -> dict[str, Any]:
        if self.google is None:
            raise SteuerungsFehler(self.fehler or "Kein Steuerungskonto eingerichtet.")
        vm = self.google.zustand()
        if vm not in AUS:
            raise SteuerungsFehler(f"Die VM ist nicht aus ({vm}); nichts zu starten.")
        _log.warning("Kibana-VM gestartet von %s", wer or "unbekannt")
        self.google.starten()
        return {"gestartet": True}


def steuerung_aus(umgebung: Mapping[str, str] | None = None,
                  abruf: Abruf = netz) -> Steuerung:
    umgebung = os.environ if umgebung is None else umgebung
    kibana = (umgebung.get("KIBANA_URL") or "http://kibana:5601").rstrip("/")
    try:
        schluessel = schluessel_aus(umgebung)
    except SteuerungsFehler as fehler:
        return Steuerung(None, kibana, abruf, fehler=str(fehler))
    if schluessel is None:
        return Steuerung(None, kibana, abruf)
    google = Google(schluessel, umgebung.get("GCP_PROJEKT", "urbancrime"),
                    umgebung.get("GCP_ZONE", "europe-west6-a"),
                    umgebung.get("GCP_VM", "urbancrime-probe"), abruf)
    return Steuerung(google, kibana, abruf)


def handler_fuer(steuerung: Steuerung) -> type[BaseHTTPRequestHandler]:
    class Handler(BaseHTTPRequestHandler):
        server_version = "kibana-steuerung"

        def _json(self, status: int, daten: dict) -> None:
            koerper = json.dumps(daten, ensure_ascii=False).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(koerper)))
            self.end_headers()
            self.wfile.write(koerper)

        def do_GET(self) -> None:  # noqa: N802 - Name aus http.server
            if self.path == f"{PFAD}/stand":
                self._json(200, steuerung.stand())
            elif self.path == "/healthz":
                self._json(200, {"status": "ok"})
            else:
                self._json(404, {"fehler": "unbekannt"})

        def do_POST(self) -> None:  # noqa: N802
            if self.path != f"{PFAD}/starten":
                self._json(404, {"fehler": "unbekannt"})
                return
            if self.headers.get(KOPF) != "starten":
                self._json(403, {"fehler": f"Kopf {KOPF} fehlt"})
                return
            wer = self.headers.get("Cf-Access-Authenticated-User-Email", "")
            try:
                self._json(202, steuerung.starten(wer))
            except SteuerungsFehler as fehler:
                self._json(409, {"fehler": str(fehler)})

        def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
            _log.info("%s %s", self.address_string(), format % args)

    return Handler


def main(argv: list[str] | None = None) -> None:
    teile = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    teile.add_argument("--port", type=int, default=8080)
    teile.add_argument("--adresse", default="0.0.0.0")
    args = teile.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    server = ThreadingHTTPServer((args.adresse, args.port), handler_fuer(steuerung_aus()))
    _log.info("kibana-steuerung hört auf %s:%s", args.adresse, args.port)
    server.serve_forever()


if __name__ == "__main__":
    main()
