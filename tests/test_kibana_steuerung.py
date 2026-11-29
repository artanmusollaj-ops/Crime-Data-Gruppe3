"""Stand und Startknopf von Kibana auf der Startseite (seit 29.11.2026).

Der Dienst liegt unter ``docker/kibana_steuerung.py`` und nicht unter
``src/`` (FR-44). Geprüft wird er mit einer nachgebildeten Google-API und
einem nachgebildeten Kibana: Die Anmeldung ist echt signiert und wird mit dem
öffentlichen Schlüssel geprüft, gerufen wird aber nie ein echter Dienst.
"""

from __future__ import annotations

import base64
import importlib.util
import json
import re
import threading
import urllib.error
import urllib.parse
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

import jwt
import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

PROJEKT = Path(__file__).resolve().parents[1]
SKRIPT = PROJEKT / "docker" / "kibana_steuerung.py"
INSTANZ = ("https://compute.googleapis.com/compute/v1/projects/urbancrime/zones/"
           "europe-west6-a/instances/urbancrime-probe")


@pytest.fixture(scope="module")
def ks():
    spec = importlib.util.spec_from_file_location("kibana_steuerung", SKRIPT)
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    return modul


@pytest.fixture(scope="module")
def privat():
    return rsa.generate_private_key(public_exponent=65537, key_size=2048)


@pytest.fixture
def umgebung(privat):
    pem = privat.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                               serialization.NoEncryption()).decode()
    schluessel = {"client_email": "steuerung@urbancrime.iam.gserviceaccount.com",
                  "private_key": pem, "private_key_id": "k1"}
    return {"GCP_STEUERUNG_SCHLUESSEL": base64.b64encode(json.dumps(schluessel).encode()).decode(),
            "KIBANA_URL": "http://kibana:5601"}


class Netz:
    """Nachgebildetes Google und Kibana; merkt sich jeden Aufruf."""

    def __init__(self, privat, vm="TERMINATED", kibana="available",
                 index="fact_offense-20261126t052708z", compute_status=200):
        self.oeffentlich = privat.public_key()
        self.vm, self.kibana, self.index = vm, kibana, index
        self.compute_status = compute_status
        self.aufrufe: list[tuple[str, str]] = []
        #: Metadaten der VM und ihr Fingerabdruck; Gastattribute unter urbancrime/.
        self.metadaten = [{"key": "startup-script", "value": "#!/bin/bash"},
                          {"key": "repo-zweig", "value": "main"}]
        self.fingerabdruck = "f1"
        self.gast: dict[str, str] = {}
        self.gast_status = 200

    def __call__(self, methode, adresse, kopf, koerper, zeit):
        self.aufrufe.append((methode, adresse))
        if adresse == "https://oauth2.googleapis.com/token":
            felder = urllib.parse.parse_qs(koerper.decode())
            # Signatur und Zielgruppe prüfen; den Ablauf nicht, weil der Test
            # zum Token-Ablauf mit einer festgestellten Uhr arbeitet.
            angaben = jwt.decode(felder["assertion"][0], self.oeffentlich, algorithms=["RS256"],
                                 audience="https://oauth2.googleapis.com/token",
                                 options={"verify_exp": False, "verify_iat": False})
            assert angaben["scope"] == "https://www.googleapis.com/auth/compute"
            assert angaben["iss"] == "steuerung@urbancrime.iam.gserviceaccount.com"
            return 200, json.dumps({"access_token": "tok", "expires_in": 3600}).encode()
        if adresse.startswith("https://compute.googleapis.com"):
            assert kopf["Authorization"] == "Bearer tok"
            if self.compute_status != 200:
                return self.compute_status, b"{}"
            if adresse == INSTANZ and methode == "GET":
                return 200, json.dumps({"status": self.vm, "metadata": {
                    "fingerprint": self.fingerabdruck, "items": self.metadaten}}).encode()
            if adresse == f"{INSTANZ}/setMetadata" and methode == "POST":
                daten = json.loads(koerper)
                if daten["fingerprint"] != self.fingerabdruck:
                    return 412, b"{}"
                self.metadaten, self.fingerabdruck = daten["items"], self.fingerabdruck + "+"
                return 200, b'{"kind": "compute#operation"}'
            if adresse == f"{INSTANZ}/getGuestAttributes?queryPath=urbancrime%2F":
                if self.gast_status != 200:
                    return self.gast_status, b"{}"
                return 200, json.dumps({"queryPath": "urbancrime/", "queryValue": {"items": [
                    {"namespace": "urbancrime", "key": k, "value": v}
                    for k, v in self.gast.items()]}}).encode()
            if adresse == f"{INSTANZ}/start" and methode == "POST":
                self.vm = "STAGING"
                return 200, b'{"kind": "compute#operation"}'
        if adresse == "http://kibana:5601/api/status":
            if self.kibana is None:
                raise urllib.error.URLError("Verbindung abgelehnt")
            return 200, json.dumps({"status": {"overall": {"level": self.kibana}}}).encode()
        if adresse.startswith("http://kibana:5601/api/console/proxy"):
            assert kopf.get("kbn-xsrf")
            return 200, json.dumps({self.index: {"aliases": {"fact_offense": {}}}}).encode()
        raise AssertionError(f"unerwarteter Aufruf {methode} {adresse}")


def test_ohne_schluessel_ist_nichts_eingerichtet_und_der_knopf_aus(ks):
    stand = ks.steuerung_aus({}).stand()
    assert stand["phase"] == "nicht eingerichtet" and stand["starten_moeglich"] is False
    assert "GCP_STEUERUNG_SCHLUESSEL" in stand["meldung"]


def test_ein_kaputter_schluessel_wird_gemeldet_nicht_ausgegeben(ks):
    stand = ks.steuerung_aus({"GCP_STEUERUNG_SCHLUESSEL": "kein-base64!"}).stand()
    assert stand["phase"] == "nicht eingerichtet"
    assert "kein-base64" not in json.dumps(stand)


def test_eine_ausgeschaltete_vm_laesst_sich_starten(ks, umgebung, privat):
    netz = Netz(privat, vm="TERMINATED")
    steuerung = ks.steuerung_aus(umgebung, netz)
    assert steuerung.stand() == {"vm": "TERMINATED", "phase": "aus", "kibana": False,
                                 "release": None, "starten_moeglich": True,
                                 "ganzer_start_moeglich": False, "auftrag": None,
                                 "meldung": None}
    assert not [a for a in netz.aufrufe if "kibana" in a[1]], "Kibana gefragt, obwohl die VM aus ist"
    assert steuerung.starten("pruefende@example.org") == {"gestartet": True}
    assert ("POST", f"{INSTANZ}/start") in netz.aufrufe
    assert steuerung.stand()["phase"] == "startet"


def test_laeuft_heisst_kibana_meldet_available_und_nennt_sein_release(ks, umgebung, privat):
    steuerung = ks.steuerung_aus(umgebung, Netz(privat, vm="RUNNING"))
    stand = steuerung.stand()
    assert stand["phase"] == "läuft" and stand["kibana"] is True
    assert stand["release"] == "20261126t052708z"
    assert stand["starten_moeglich"] is False


@pytest.mark.parametrize("kibana", ["degraded", "unavailable", None])
def test_eine_laufende_vm_ohne_bereites_kibana_startet_noch(ks, umgebung, privat, kibana):
    stand = ks.steuerung_aus(umgebung, Netz(privat, vm="RUNNING", kibana=kibana)).stand()
    assert stand["phase"] == "startet" and stand["release"] is None


def test_eine_laufende_vm_wird_nicht_noch_einmal_gestartet(ks, umgebung, privat):
    netz = Netz(privat, vm="RUNNING")
    with pytest.raises(ks.SteuerungsFehler, match="nicht aus"):
        ks.steuerung_aus(umgebung, netz).starten("x")
    assert ("POST", f"{INSTANZ}/start") not in netz.aufrufe


def test_fehlende_rechte_werden_benannt(ks, umgebung, privat):
    stand = ks.steuerung_aus(umgebung, Netz(privat, compute_status=403)).stand()
    assert stand["phase"] == "unbekannt" and "Rolle" in stand["meldung"]


def test_das_token_wird_wiederverwendet_bis_kurz_vor_ablauf(ks, umgebung, privat):
    netz = Netz(privat, vm="TERMINATED")
    uhr = [1_000_000.0]
    google = ks.Google(ks.schluessel_aus(umgebung), "urbancrime", "europe-west6-a",
                       "urbancrime-probe", netz, uhr=lambda: uhr[0])
    google.zustand()
    google.zustand()
    assert sum(1 for a in netz.aufrufe if "oauth2" in a[1]) == 1
    uhr[0] += 3600 - 200  # weniger als fuenf Minuten vor Ablauf
    google.zustand()
    assert sum(1 for a in netz.aufrufe if "oauth2" in a[1]) == 2


def test_das_release_wird_so_verdichtet_wie_der_index_es_traegt(ks):
    from serving.load_elasticsearch import indexname
    for kennung in ("2026-11-26T05-27-08Z", "approved-5c2f4174-9c4380c9"):
        assert ks.release_im_index(indexname(kennung)) == \
            indexname(kennung).removeprefix("fact_offense-")
    assert ks.release_im_index("fremder-index") is None


# -- Der ganze Start ---------------------------------------------------------------

UHR = "2026-11-29T18:00:00Z"
RELEASE = "approved-5c2f4174-9c4380c9"


def ganz(ks, umgebung, netz, kopierer=None):
    """Eine Steuerung, deren Hintergrundarbeit sofort und im selben Faden laeuft."""
    steuerung = ks.steuerung_aus(umgebung, netz)
    steuerung.kopierer = kopierer or (lambda aus: (aus("1 Datei"), RELEASE)[1])
    steuerung.im_hintergrund = lambda arbeit: arbeit()
    steuerung.uhr = lambda: UHR
    return steuerung


def metadatum(netz, schluessel):
    return next((e["value"] for e in netz.metadaten if e["key"] == schluessel), None)


def test_ohne_zugang_zum_eimer_bleibt_der_ganze_start_aus(ks, umgebung, privat):
    netz = Netz(privat, vm="TERMINATED")
    steuerung = ks.steuerung_aus(umgebung, netz)
    assert steuerung.stand()["ganzer_start_moeglich"] is False
    with pytest.raises(ks.SteuerungsFehler, match="GCP_PROBE_ABLAGE"):
        steuerung.ganzer_start("x")
    assert not [a for a in netz.aufrufe if a[0] == "POST" and "compute" in a[1]]


def test_ein_kaputter_eimerzugang_wird_gemeldet_nicht_ausgegeben(ks, umgebung):
    stand = ks.steuerung_aus({**umgebung, "GCP_PROBE_ABLAGE": "kein-base64!"}).stand()
    assert stand["phase"] == "nicht eingerichtet" and "GCP_PROBE_ABLAGE" in stand["meldung"]
    assert "kein-base64" not in json.dumps(stand)


def test_der_ganze_start_kopiert_setzt_den_auftrag_und_startet_die_vm(ks, umgebung, privat):
    netz = Netz(privat, vm="TERMINATED")
    steuerung = ganz(ks, umgebung, netz)
    assert steuerung.stand()["ganzer_start_moeglich"] is True
    assert steuerung.ganzer_start("pruefende@example.org") == {"angenommen": True}
    assert metadatum(netz, "kibana-auftrag") == f"{RELEASE} {UHR}"
    # Die anderen Metadaten bleiben - setMetadata ersetzt sonst die ganze Liste.
    assert metadatum(netz, "startup-script") == "#!/bin/bash"
    assert metadatum(netz, "repo-zweig") == "main"
    setzen = netz.aufrufe.index(("POST", f"{INSTANZ}/setMetadata"))
    assert setzen < netz.aufrufe.index(("POST", f"{INSTANZ}/start")), \
        "die VM startete vor dem Auftrag und saehe ihn nicht"
    stand = steuerung.stand()
    assert stand["auftrag"]["phase"] == "übergeben"
    assert stand["auftrag"]["verdichtet"] == "approved5c2f41749c4380c9"
    assert stand["ganzer_start_moeglich"] is False and stand["starten_moeglich"] is False


def test_eine_laufende_vm_bekommt_den_auftrag_ohne_neustart(ks, umgebung, privat):
    netz = Netz(privat, vm="RUNNING")
    ganz(ks, umgebung, netz).ganzer_start("x")
    assert metadatum(netz, "kibana-auftrag") == f"{RELEASE} {UHR}"
    assert ("POST", f"{INSTANZ}/start") not in netz.aufrufe


def test_waehrend_die_vm_stoppt_wird_nichts_angenommen(ks, umgebung, privat):
    netz = Netz(privat, vm="STOPPING")
    steuerung = ganz(ks, umgebung, netz)
    with pytest.raises(ks.SteuerungsFehler, match="gestoppt"):
        steuerung.ganzer_start("x")
    assert metadatum(netz, "kibana-auftrag") is None


def test_ein_zweiter_ganzer_start_waehrend_des_ersten_wird_abgelehnt(ks, umgebung, privat):
    netz = Netz(privat, vm="TERMINATED")
    steuerung = ganz(ks, umgebung, netz)
    steuerung.im_hintergrund = lambda arbeit: None  # der erste kopiert noch
    steuerung.ganzer_start("x")
    assert steuerung.stand()["auftrag"]["phase"] == "kopiert"
    with pytest.raises(ks.SteuerungsFehler, match="läuft schon"):
        steuerung.ganzer_start("x")


def test_ein_gescheitertes_kopieren_steht_auf_der_karte_und_setzt_keinen_auftrag(ks, umgebung, privat):
    def scheitert(aus):
        raise RuntimeError("Release unbekannt")
    netz = Netz(privat, vm="TERMINATED")
    steuerung = ganz(ks, umgebung, netz, kopierer=scheitert)
    steuerung.ganzer_start("x")
    stand = steuerung.stand()
    assert stand["auftrag"]["phase"] == "fehler" and "Release unbekannt" in stand["auftrag"]["meldung"]
    assert metadatum(netz, "kibana-auftrag") is None
    assert ("POST", f"{INSTANZ}/start") not in netz.aufrufe
    assert stand["ganzer_start_moeglich"] is True, "nach einem Fehler muss ein neuer Versuch gehen"


def test_der_fortschritt_kommt_von_der_vm(ks, umgebung, privat):
    netz = Netz(privat, vm="TERMINATED")
    steuerung = ganz(ks, umgebung, netz)
    steuerung.ganzer_start("x")
    netz.vm = "RUNNING"
    # Die VM meldet noch den alten Auftrag: der eigene Stand gilt weiter.
    netz.gast = {"auftrag": f"{RELEASE} 2026-11-28T10:00:00Z", "phase": "fertig"}
    assert steuerung.stand()["auftrag"]["phase"] == "übergeben"
    netz.gast = {"auftrag": f"{RELEASE} {UHR}", "phase": "laedt", "seit": "2026-11-29T18:02:00Z"}
    stand = steuerung.stand()
    assert stand["auftrag"]["phase"] == "lädt" and stand["auftrag"]["seit"] == "2026-11-29T18:02:00Z"
    assert stand["ganzer_start_moeglich"] is False
    netz.gast["phase"] = "fertig"
    stand = steuerung.stand()
    assert stand["auftrag"]["phase"] == "fertig" and stand["ganzer_start_moeglich"] is True
    assert steuerung.auftrag is None, "der eigene Auftrag ist erledigt"


def test_ein_fehler_auf_der_vm_wird_mit_meldung_gezeigt(ks, umgebung, privat):
    netz = Netz(privat, vm="RUNNING")
    netz.gast = {"auftrag": f"{RELEASE} {UHR}", "phase": "fehler",
                 "meldung": "docker pull gescheitert"}
    stand = ks.steuerung_aus(umgebung, netz).stand()
    assert stand["auftrag"]["phase"] == "fehler"
    assert stand["auftrag"]["meldung"] == "docker pull gescheitert"


def test_ohne_recht_auf_die_gastattribute_bleibt_der_stand_lesbar(ks, umgebung, privat):
    netz = Netz(privat, vm="RUNNING")
    netz.gast_status = 403
    stand = ks.steuerung_aus(umgebung, netz).stand()
    assert stand["phase"] == "läuft" and stand["auftrag"] is None


def test_ein_gleichzeitiger_schreiber_der_metadaten_bricht_den_auftrag_ab(ks, umgebung, privat):
    """412 statt eines still verlorenen Metadatums."""
    netz = Netz(privat, vm="TERMINATED")
    google = ks.Google(ks.schluessel_aus(umgebung), "urbancrime", "europe-west6-a",
                       "urbancrime-probe", netz)
    echt = netz.__call__

    def dazwischen(methode, adresse, kopf, koerper, zeit):
        if adresse.endswith("/setMetadata"):
            netz.fingerabdruck = "anders"
        return echt(methode, adresse, kopf, koerper, zeit)
    google.abruf = dazwischen
    with pytest.raises(ks.SteuerungsFehler, match="412"):
        google.metadatum_setzen("kibana-auftrag", "x")


def test_der_kopierer_liest_quelle_und_ziel_aus_der_umgebung(ks, umgebung, monkeypatch, tmp_path):
    """Quelle: die S3-Angaben des Servers. Ziel: die hmac.env der Probe, base64."""
    werkzeuge = tmp_path / "werkzeuge"
    werkzeuge.mkdir()
    (werkzeuge / "kopiere_release.py").write_text(
        "def lies_release(von, was):\n    return {'release_id': 'R1'}\n"
        "def ausfuehren(von, nach, release, aus):\n"
        "    import kibana_test_gesehen as g; g.WERTE.update(von=von, nach=nach, release=release)\n",
        encoding="utf-8")
    (werkzeuge / "vergleiche_releases.py").write_text(
        "import os\n"
        "def ablage(env, seite):\n"
        "    import kibana_test_gesehen as g\n"
        "    g.WERTE['schalter_' + seite] = os.environ.get('AWS_REQUEST_CHECKSUM_CALCULATION')\n"
        "    return (seite, env['S3_BUCKET'], env['S3_ENDPOINT'])\n",
        encoding="utf-8")
    (werkzeuge / "kibana_test_gesehen.py").write_text("WERTE = {}\n", encoding="utf-8")
    hmac = ("S3_ENDPOINT=storage.googleapis.com\nS3_BUCKET=urbancrime-probe-1\nS3_ACCESS_KEY=GOOG\n"
            "AWS_REQUEST_CHECKSUM_CALCULATION=when_required\n")
    monkeypatch.delenv("AWS_REQUEST_CHECKSUM_CALCULATION", raising=False)
    monkeypatch.delenv("AWS_RESPONSE_CHECKSUM_VALIDATION", raising=False)
    env = {**umgebung, "KIBANA_WERKZEUGE": str(werkzeuge),
           "GCP_PROBE_ABLAGE": base64.b64encode(hmac.encode()).decode(),
           "STORAGE_BACKEND": "s3", "S3_ENDPOINT": "s3.example.org", "S3_BUCKET": "urban-crime"}
    monkeypatch.syspath_prepend(str(werkzeuge))
    for name in ("kopiere_release", "vergleiche_releases", "kibana_test_gesehen"):
        monkeypatch.delitem(__import__("sys").modules, name, raising=False)
    kopierer = ks.kopierer_aus(env)
    assert kopierer(print) == "R1"
    import kibana_test_gesehen as g
    assert g.WERTE["von"] == ("Server", "urban-crime", "s3.example.org")
    assert g.WERTE["nach"] == ("Probe", "urbancrime-probe-1", "storage.googleapis.com")
    assert g.WERTE["release"] == "R1"
    # Der Schalter fuer Google Cloud gilt erst fuer das Ziel; mit ihm holte
    # s3transfer aus SeaweedFS in Teilbereichen, und zwei davon wurden
    # abgelehnt (SignatureDoesNotMatch, 29.11.2026).
    assert g.WERTE["schalter_Server"] is None
    assert g.WERTE["schalter_Probe"] == "when_required"


def test_der_ganze_start_ueber_http_verlangt_seinen_eigenen_kopf(dienst):
    basis, _ = dienst
    status, antwort = anfrage(f"{basis}/kibana-steuerung/ganzer-start", "POST",
                              {"X-Kibana-Steuerung": "starten"})
    assert status == 403 and "ganzer-start" in antwort["fehler"]
    status, antwort = anfrage(f"{basis}/kibana-steuerung/ganzer-start", "POST",
                              {"X-Kibana-Steuerung": "ganzer-start"})
    assert status == 409 and "GCP_PROBE_ABLAGE" in antwort["fehler"]


# -- Der HTTP-Dienst ------------------------------------------------------------

@pytest.fixture
def dienst(ks, umgebung, privat):
    netz = Netz(privat, vm="TERMINATED")
    server = ThreadingHTTPServer(("127.0.0.1", 0), ks.handler_fuer(ks.steuerung_aus(umgebung, netz)))
    faden = threading.Thread(target=server.serve_forever, daemon=True)
    faden.start()
    yield f"http://127.0.0.1:{server.server_port}", netz
    server.shutdown()


def anfrage(adresse, methode="GET", kopf=None):
    try:
        with urllib.request.urlopen(urllib.request.Request(
                adresse, method=methode, headers=kopf or {}, data=b"" if methode == "POST" else None),
                timeout=10) as antwort:
            return antwort.status, json.loads(antwort.read())
    except urllib.error.HTTPError as fehler:
        return fehler.code, json.loads(fehler.read())


def test_ein_start_ohne_den_kopf_wird_abgelehnt(dienst):
    """Ein fremdes Formular oder Bild kann den Kopf nicht setzen."""
    basis, netz = dienst
    status, antwort = anfrage(f"{basis}/kibana-steuerung/starten", "POST")
    assert status == 403 and "X-Kibana-Steuerung" in antwort["fehler"]
    assert ("POST", f"{INSTANZ}/start") not in netz.aufrufe


def test_stand_und_start_ueber_http(dienst):
    basis, netz = dienst
    assert anfrage(f"{basis}/kibana-steuerung/stand")[1]["phase"] == "aus"
    status, antwort = anfrage(f"{basis}/kibana-steuerung/starten", "POST",
                              {"X-Kibana-Steuerung": "starten",
                               "Cf-Access-Authenticated-User-Email": "pruefende@example.org"})
    assert status == 202 and antwort == {"gestartet": True}
    status, antwort = anfrage(f"{basis}/kibana-steuerung/starten", "POST",
                              {"X-Kibana-Steuerung": "starten"})
    assert status == 409, "ein zweiter Start lief durch"
    assert netz.aufrufe.count(("POST", f"{INSTANZ}/start")) == 1
    assert anfrage(f"{basis}/unbekannt")[0] == 404


# -- Einbindung: Startseite, nginx, Compose --------------------------------------

def test_die_startseite_fragt_genau_diesen_dienst():
    from serving import build_einstieg as be
    html = be.kibana_steuerung("https://urbancrime-kibana.datenwerft.ch/app/dashboards",
                               "2026-11-26T05-27-08Z")
    assert 'data-release="20261126t052708z"' in html
    assert 'fetch("/kibana-steuerung/stand"' in html
    # Der Pfad ist zugleich der Wert des Kopfs, den der Dienst verlangt.
    assert 'sende("starten"' in html and 'sende("ganzer-start"' in html
    assert '"/kibana-steuerung/" + art' in html and '"X-Kibana-Steuerung": art' in html
    assert 'data-art="ganz"' in html and "zehn Minuten" in html
    # Der Verweis ist bereit, erst wenn Kibana "läuft" (Cloudflare-Cache, 17.11.2026).
    assert 'aria-disabled="true"' in html
    assert "plakette gut" not in html, "ein eingefrorener Dienstzustand auf der Seite"


def test_nginx_leitet_den_pfad_an_die_steuerung():
    conf = (PROJEKT / "docker" / "start-nginx.conf").read_text(encoding="utf-8")
    block = re.search(r"location /kibana-steuerung/ \{(.*?)\}", conf, re.S).group(1)
    assert "set $steuerung http://kibana-steuerung:8080;" in block
    assert "resolver 127.0.0.11" in block, "ohne resolver startet nginx nicht, wenn die Steuerung fehlt"


def test_compose_haengt_das_skript_ein_und_gibt_nur_den_steuerungsschluessel():
    import yaml
    dienst = yaml.safe_load((PROJEKT / "docker-compose.srv01.yml").read_text(
        encoding="utf-8"))["services"]["kibana-steuerung"]
    assert dienst["command"][:2] == ["python", "/usr/local/bin/kibana_steuerung.py"]
    assert "./docker/kibana_steuerung.py:/usr/local/bin/kibana_steuerung.py:ro" in dienst["volumes"]
    umgebung = dienst["environment"]
    assert umgebung["GCP_STEUERUNG_SCHLUESSEL"] is None, "der Schluessel kommt aus der .env"
    assert "GCP_TUNNEL_SCHLUESSEL" not in umgebung
    assert dienst["read_only"] is True and dienst["cap_drop"] == ["ALL"]
