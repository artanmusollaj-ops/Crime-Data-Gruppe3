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
                return 200, json.dumps({"status": self.vm}).encode()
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
                                 "release": None, "starten_moeglich": True, "meldung": None}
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
    assert '"/kibana-steuerung/starten"' in html and '"X-Kibana-Steuerung": "starten"' in html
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
