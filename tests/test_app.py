import socket

import numpy as np
import pytest

from app.app import create_app
from src.features import extract_features


class FakeModel:
    def predict_proba(self, rows):
        return np.array([[0.1, 0.9]])


@pytest.fixture
def client():
    bundle = {"model": FakeModel(), "high": 0.8, "medium": 0.5,
              "features": list(extract_features("http://example.com"))}
    return create_app(bundle).test_client()


def test_scan(client):
    response = client.post("/api/scan", json={"url": "http://192.0.2.1/login"})
    assert response.status_code == 200
    assert response.get_json()["risk_level"] == "High"
    assert response.get_json()["warnings"]


@pytest.mark.parametrize("body", [{}, {"url": 5}, {"url": "nonsense"}, []])
def test_bad_request(client, body):
    assert client.post("/api/scan", json=body).status_code == 400


def test_page_loads(client):
    assert client.get("/").status_code == 200


def test_scan_uses_no_network(client, monkeypatch):
    def blocked(*args, **kwargs):
        raise AssertionError("the scan tried to use the network")

    monkeypatch.setattr(socket.socket, "connect", blocked)
    monkeypatch.setattr(socket, "getaddrinfo", blocked)
    assert client.post("/api/scan", json={"url": "http://example.com"}).status_code == 200


def test_history_stores_only_hostname_and_can_be_cleared(tmp_path):
    bundle = {"model": FakeModel(), "high": 0.8, "medium": 0.5,
              "features": list(extract_features("http://example.com"))}
    client = create_app(bundle, history_path=tmp_path / "history.db").test_client()
    client.post("/api/scan", json={"url": "http://user:pw@example.com/reset?token=secret123"})
    scans = client.get("/api/history").get_json()["scans"]
    assert [s["host"] for s in scans] == ["example.com"]
    assert b"secret123" not in (tmp_path / "history.db").read_bytes()
    assert client.delete("/api/history").status_code == 204
    assert client.get("/api/history").get_json()["scans"] == []


def test_unknown_host_header_is_rejected(client):
    response = client.get("/", headers={"Host": "attacker.example"})
    assert response.status_code == 400
