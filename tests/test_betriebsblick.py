"""Haelt den eigenen Betriebsblick zusammen: Prometheus und Grafana (30.11.2026).

Bis zum 30.11.2026 hingen Regeln, Scrape und Brett am geteilten
Monitoring-Stapel von srv01, dessen Grafana nur ein Admin-Konto kennt. Seither
laufen ``metriken`` (Prometheus) und ``grafana`` im Stapel des Vorhabens, auf
srv01 wie lokal im Profil ``betrieb``.

Jede Verbindung zwischen den Teilen ist ein Name, der an zwei Stellen steht,
und jede bricht lautlos: Ein falscher Jobname macht die Regel stumm, die das
Schweigen melden soll; eine falsche uid laesst jedes Panel leer; ein falscher
Pfad laesst Grafana ohne Brett starten. Keiner dieser Fehler ergibt eine
Meldung. Deshalb stehen sie hier.

Was hier **nicht** geprueft wird: dass Grafana das JWT von Cloudflare Access
wirklich annimmt. Das geht nur mit einer echten Anmeldung und ist am
Einsatztag von aussen zu belegen.
"""

from __future__ import annotations

import json
import re
from pathlib import Path, PurePosixPath

import pytest
import yaml

from tests.test_srv01_compose import lade, mount_info

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRV01 = PROJECT_ROOT / "docker-compose.srv01.yml"
LOKAL = PROJECT_ROOT / "docker-compose.yml"
KONFIG = PROJECT_ROOT / "docker" / "prometheus"
REGELN = PROJECT_ROOT / "docker" / "prometheus-regeln" / "urbancrime.yaml"
BRETT = PROJECT_ROOT / "docker" / "grafana-brett" / "urbancrime.json"
PROVISIONING = PROJECT_ROOT / "docker" / "grafana" / "provisioning"


@pytest.fixture(scope="module", params=["srv01", "lokal"])
def fassung(request) -> tuple[str, dict]:
    pfad = SRV01 if request.param == "srv01" else LOKAL
    return request.param, lade(pfad.read_text(encoding="utf-8"))["services"]


def prometheus_konfig(name: str) -> dict:
    return yaml.safe_load((KONFIG / f"{name}.yaml").read_text(encoding="utf-8"))


def einhaengung(dienst: dict, ziel: str) -> str:
    """Die Quelle, die ``dienst`` unter ``ziel`` einhaengt."""
    for eintrag in dienst.get("volumes") or []:
        quelle, wohin, _ = mount_info(eintrag)
        if wohin.rstrip("/") == ziel.rstrip("/"):
            return quelle
    raise AssertionError(f"nichts eingehaengt unter {ziel}: {dienst.get('volumes')}")


def befehl(dienst: dict) -> list[str]:
    roh = dienst.get("command") or []
    return roh if isinstance(roh, list) else [roh]


# --------------------------------------------------------------------------
# Prometheus: dieselben Regeln, derselbe Job, die richtige Datei
# --------------------------------------------------------------------------


def test_metriken_liest_die_konfiguration_seiner_fassung(fassung):
    name, dienste = fassung
    metriken = dienste["metriken"]
    datei = next((a.split("=", 1)[1] for a in befehl(metriken)
                  if a.startswith("--config.file=")), None)
    assert datei, f"{name}: metriken nennt keine --config.file"
    ordner = PurePosixPath(datei).parent.as_posix()
    quelle = einhaengung(metriken, ordner)
    assert quelle == "./docker/prometheus", (
        f"{name}: {ordner} kommt aus {quelle}, nicht aus docker/prometheus - und "
        "als Ordner, nicht als Datei (git pull ersetzt Dateien, ein "
        "Datei-Bind-Mount saehe die alte Fassung)")
    assert PurePosixPath(datei).name == f"{name}.yaml", (
        f"{name}: liest {datei} - die Konfiguration der anderen Fassung")
    assert (KONFIG / f"{name}.yaml").is_file()


def test_die_regeln_liegen_dort_wo_der_glob_sucht(fassung):
    name, dienste = fassung
    konfig = prometheus_konfig(name)
    globs = konfig.get("rule_files") or []
    assert globs == ["/etc/prometheus/rules/*.yaml"], globs
    quelle = einhaengung(dienste["metriken"], "/etc/prometheus/rules")
    assert quelle == "./docker/prometheus-regeln", quelle
    assert REGELN.is_file()


def test_der_jobname_der_regel_ist_der_des_scrapes(fassung):
    """``MetrikenUnerreichbar`` fragt ``up{job="..."}``.

    Heisst der Scrape anders, ist genau die Regel stumm, die das Schweigen
    aller anderen melden soll - und zwar ohne Fehlermeldung.
    """
    name, dienste = fassung
    regeln = yaml.safe_load(REGELN.read_text(encoding="utf-8"))
    gefragt = {m for g in regeln["groups"] for r in g["rules"]
               for m in re.findall(r'up\{job="([^"]+)"\}', r["expr"])}
    assert gefragt == {"urbancrime"}, gefragt
    jobs = {j["job_name"]: j for j in prometheus_konfig(name)["scrape_configs"]}
    assert "urbancrime" in jobs, f"{name}: kein Job urbancrime, sondern {sorted(jobs)}"
    ziele = [z for s in jobs["urbancrime"]["static_configs"] for z in s["targets"]]
    assert ziele == ["start:80"], ziele
    assert "start" in dienste, f"{name}: das Ziel start ist kein Dienst"
    gemeinsam = set(dienste["start"].get("networks") or ["default"]) & set(
        dienste["metriken"].get("networks") or ["default"])
    assert gemeinsam, f"{name}: start und metriken teilen kein Netz"


def test_nur_auf_srv01_wird_gemeldet():
    """Lokal meldet niemand an Telegram - und es gibt dort keinen Alertmanager."""
    srv01 = prometheus_konfig("srv01")
    ziele = [z for a in srv01["alerting"]["alertmanagers"]
             for s in a["static_configs"] for z in s["targets"]]
    assert ziele == ["alertmanager:9093"], ziele
    assert "alerting" not in prometheus_konfig("lokal")
    dienste = lade(SRV01.read_text(encoding="utf-8"))["services"]
    assert "monitoring" in dienste["metriken"]["networks"], (
        "metriken liegt nicht im Netz monitoring - der Alertmanager ist dann "
        "unerreichbar, und kein Alarm kommt an")


# --------------------------------------------------------------------------
# Grafana: Datenquelle, Brett und Startseite
# --------------------------------------------------------------------------


def test_die_datenquelle_ist_die_der_panels():
    quellen = yaml.safe_load(
        (PROVISIONING / "datasources" / "urbancrime.yaml").read_text(encoding="utf-8"))
    (quelle,) = quellen["datasources"]
    brett = json.loads(BRETT.read_text(encoding="utf-8"))
    uids = set()

    def sammle(knoten):
        if isinstance(knoten, dict):
            ds = knoten.get("datasource")
            if isinstance(ds, dict) and "uid" in ds:
                uids.add(ds["uid"])
            for wert in knoten.values():
                sammle(wert)
        elif isinstance(knoten, list):
            for wert in knoten:
                sammle(wert)

    sammle(brett)
    assert uids == {quelle["uid"]}, (
        f"die Panels fragen {sorted(uids)}, die Datenquelle heisst "
        f"{quelle['uid']!r} - jedes Panel bliebe leer")
    assert quelle["url"] == "http://metriken:9090", quelle["url"]


def test_grafana_haengt_das_brett_dort_ein_wo_der_anbieter_sucht(fassung):
    _, dienste = fassung
    grafana = dienste["grafana"]
    anbieter = yaml.safe_load(
        (PROVISIONING / "dashboards" / "urbancrime.yaml").read_text(encoding="utf-8"))
    (eintrag,) = anbieter["providers"]
    pfad = eintrag["options"]["path"]
    assert einhaengung(grafana, pfad) == "./docker/grafana-brett"
    assert einhaengung(grafana, "/etc/grafana/provisioning") == "./docker/grafana/provisioning"
    heim = grafana["environment"]["GF_DASHBOARDS_DEFAULT_HOME_DASHBOARD_PATH"]
    assert PurePosixPath(heim).parent.as_posix() == pfad
    assert (BRETT.parent / PurePosixPath(heim).name).is_file(), heim


def test_grafana_kann_metriken_erreichen(fassung):
    name, dienste = fassung
    gemeinsam = set(dienste["grafana"].get("networks") or ["default"]) & set(
        dienste["metriken"].get("networks") or ["default"])
    assert gemeinsam, f"{name}: grafana und metriken teilen kein Netz"


# --------------------------------------------------------------------------
# Die Anmeldung auf srv01: nur ueber Cloudflare Access
# --------------------------------------------------------------------------


@pytest.fixture(scope="module")
def grafana_srv01() -> dict:
    return lade(SRV01.read_text(encoding="utf-8"))["services"]["grafana"]["environment"]


def test_auf_srv01_meldet_nur_access_an(grafana_srv01):
    """Ein zweites Passwort neben Access waere ein zweiter Weg hinein."""
    umgebung = grafana_srv01
    assert umgebung["GF_AUTH_JWT_ENABLED"] == "true"
    assert umgebung["GF_AUTH_JWT_HEADER_NAME"] == "Cf-Access-Jwt-Assertion"
    assert umgebung["GF_AUTH_DISABLE_LOGIN_FORM"] == "true"
    assert umgebung["GF_AUTH_BASIC_ENABLED"] == "false"
    assert umgebung["GF_AUTH_ANONYMOUS_ENABLED"] == "false"
    assert umgebung["GF_USERS_ALLOW_SIGN_UP"] == "false"


def test_das_jwt_wird_gegen_die_access_anwendung_geprueft(grafana_srv01):
    """Dieselbe Anwendung wie bei Jupyter und der Konsole: Aussteller und aud.

    Ohne ``aud`` naehme Grafana das JWT **jeder** Access-Anwendung desselben
    Kontos an - auch das einer, die ganz andere Personen hereinlaesst.
    """
    umgebung = grafana_srv01
    assert umgebung["GF_AUTH_JWT_JWK_SET_URL"].startswith("${CF_ACCESS_ISSUER")
    assert umgebung["GF_AUTH_JWT_JWK_SET_URL"].endswith("/cdn-cgi/access/certs")
    erwartet = umgebung["GF_AUTH_JWT_EXPECT_CLAIMS"]
    assert '"aud": "${CF_ACCESS_AUD' in erwartet, erwartet
    assert '"iss": "${CF_ACCESS_ISSUER}"' in erwartet, erwartet


def test_admin_ist_nur_wer_in_der_env_steht(grafana_srv01):
    """Jede Person ist Betrachterin; die Adresse des Admins steht nicht hier."""
    pfad = grafana_srv01["GF_AUTH_JWT_ROLE_ATTRIBUTE_PATH"]
    assert "${GRAFANA_ADMIN_EMAIL" in pfad and pfad.endswith("'Viewer'"), pfad
    assert "@" not in pfad, "eine E-Mail-Adresse gehoert in die .env, nicht ins Repository"


def test_lokal_haengen_die_ports_an_127_0_0_1():
    dienste = lade(LOKAL.read_text(encoding="utf-8"))["services"]
    for name in ("metriken", "grafana"):
        ports = dienste[name].get("ports") or []
        assert ports and all(str(p).startswith("127.0.0.1:") for p in ports), (
            f"{name}: {ports} - ohne Anmeldung gehoert nichts ins Netz")
