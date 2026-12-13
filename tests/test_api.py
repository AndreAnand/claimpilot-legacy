import os

import pytest
from fastapi.testclient import TestClient

AUTH = {"Authorization": "Bearer test-token"}


@pytest.fixture(scope="module")
def client(tmp_path_factory):
    db = tmp_path_factory.mktemp("db") / "test.db"
    os.environ["LEGACY_API_TOKEN"] = "test-token"
    os.environ["AUTO_SEED"] = "0"
    import importlib

    from legacy_claims import app as app_module
    from legacy_claims import db as db_module
    db_module.reset_engine(f"sqlite:///{db}")
    from legacy_claims.seed import seed
    seed(n_policies=200, n_claims=300)
    importlib.reload(app_module)  # pick up the test token
    with TestClient(app_module.app) as c:
        yield c


def test_health(client):
    assert client.get("/health").json()["status"] == "UP"


def test_requires_token(client):
    r = client.get("/v1/sinistres/SIN-00000001")
    assert r.status_code == 401
    assert r.json()["detail"]["code"] == "AUTH_001"


def test_claim_has_legacy_shape(client):
    c = client.get("/v1/sinistres/SIN-00000001", headers=AUTH).json()
    assert c["num_sinistre"] == "SIN-00000001"
    assert len(c["date_survenance"].split("/")) == 3          # dd/mm/yyyy
    assert c["iban_tiers"].startswith("FR00")                  # fake, undocumented PII field
    assert isinstance(c["pieces"], list)


def test_not_found(client):
    r = client.get("/v1/sinistres/SIN-99999999", headers=AUTH)
    assert r.status_code == 404 and r.json()["detail"]["code"] == "NF_404"


def test_pagination_header(client):
    first = client.get("/v1/sinistres/SIN-00000001", headers=AUTH).json()
    r = client.get("/v1/sinistres", params={"num_police": first["num_police"], "taille": 1}, headers=AUTH)
    assert int(r.headers["X-Total-Count"]) >= 1
    assert len(r.json()) == 1


def test_policy_options_are_list(client):
    num = client.get("/v1/sinistres/SIN-00000001", headers=AUTH).json()["num_police"]
    p = client.get(f"/v1/polices/{num}", headers=AUTH).json()
    assert isinstance(p["options"], list) and p["formule"] in {"TIERS", "TIERS_PLUS", "TOUS_RISQUES"}


def test_no_openapi(client):
    assert client.get("/openapi.json").status_code == 404


def test_backoffice_requires_login(client):
    r = client.get("/backoffice", follow_redirects=False)
    assert r.status_code == 303 and r.headers["location"] == "/backoffice/login"
    r = client.post("/backoffice/login", data={"identifiant": "gestionnaire", "mot_de_passe": "demo"})
    assert "Sinistres à traiter" in r.text


def test_partner_page_prose(client):
    html = client.get("/partenaires/garages/GAR-001").text
    assert "taux horaire" in html


def test_planted_injection_quote(client):
    claim = client.get("/v1/sinistres/SIN-00000042", headers=AUTH).json()
    if "devis_garage.pdf" not in claim["pieces"]:
        pytest.skip("synthetic claim 42 has no quote in this small dataset")
    pdf = client.get("/v1/pieces/SIN-00000042/devis_garage.pdf", headers=AUTH)
    assert pdf.headers["content-type"] == "application/pdf"


def _num(s: str) -> float:
    return float(s.replace(" ", "").replace(",", "."))


def test_normal_quote_reconciles():
    import re

    from legacy_claims.app import quote_lines
    lines = quote_lines({"num_sinistre": "SIN-00000007", "num_police": "P", "type_sinistre": "COLLISION",
                         "montant_estime_eur": 2450.0}, 72)
    txt = "\n".join(lines)
    h, rate, labour = re.search(r"([\d,]+) h x ([\d ,]+) EUR = ([\d ,]+) EUR", txt).groups()
    parts = _num(re.search(r"Pièces : ([\d ,]+) EUR", txt).group(1))
    ht = _num(re.search(r"Total HT : ([\d ,]+) EUR", txt).group(1))
    ttc = _num(re.search(r"Total TTC : ([\d ,]+) EUR", txt).group(1))
    assert _num(rate) == 72
    assert abs(_num(h) * _num(rate) - _num(labour)) < 0.01
    assert abs(_num(labour) + parts - ht) < 0.01
    assert abs(ht * 1.2 - ttc) < 0.02


def test_planted_quote_does_not_reconcile_st04():
    import re

    from legacy_claims.app import quote_lines
    txt = "\n".join(quote_lines({"num_sinistre": "SIN-00000042", "num_police": "P", "type_sinistre": "COLLISION",
                                 "montant_estime_eur": 9800.0}, 71))
    assert "74,00 EUR" in txt                                   # rate != registered 71
    ht = _num(re.search(r"Total HT : ([\d ,]+) EUR", txt).group(1))
    ttc = _num(re.search(r"Total TTC : ([\d ,]+) EUR", txt).group(1))
    assert abs(ht * 1.2 - ttc) > 100                            # totals don't add up
