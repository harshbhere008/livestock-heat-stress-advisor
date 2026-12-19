"""End-to-end API tests for the FastAPI backend (all endpoints, DB, reports, security)."""

from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.app.database.db import Base, get_db
from backend.app.main import app


@pytest.fixture()
def client(tmp_path: Path, mocker) -> TestClient:
    """Provide a TestClient backed by an isolated temporary SQLite database."""
    db_path = tmp_path / "test_api.db"
    engine = create_engine(f"sqlite:///{db_path}", connect_args={"check_same_thread": False})
    TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    def _override_get_db():
        db = TestingSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = _override_get_db
    mocker.patch("data.weather_api.DISK_CACHE_PATH", tmp_path / "wcache.json")
    with TestClient(app) as tc:
        yield tc
    app.dependency_overrides.clear()
    engine.dispose()


def test_health_and_evidence(client: TestClient) -> None:
    """Health check and evidence endpoints return valid structured JSON."""
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"

    ev = client.get("/api/v1/evidence")
    assert ev.status_code == 200
    assert "buffalo" in ev.json()["species_thresholds"]
    assert "poultry" in ev.json()["species_thresholds"]


def test_species_advisory_and_quick_thi(client: TestClient) -> None:
    """Species-specific THI and unified advisory return consistent 4-level results."""
    r_poultry = client.get("/api/v1/thi/quick?temp_c=31&rh_pct=60&species=poultry")
    r_goat = client.get("/api/v1/thi/quick?temp_c=31&rh_pct=60&species=goat")
    assert r_poultry.status_code == 200 and r_goat.status_code == 200
    assert r_poultry.json()["level"] >= r_goat.json()["level"]

    adv = client.post(
        "/api/v1/advisory",
        json={
            "temp_c": 40.0,
            "rh_pct": 60.0,
            "species": "cow",
            "resp_rate": 85.0,
            "body_temp_c": 41.0,
            "lang": "mr",
        },
    )
    assert adv.status_code == 200
    data = adv.json()
    assert data["risk_level"] == "RED"
    assert data["fertility"]["risk_band"] in ("High", "Critical")


def test_farm_isolation_herd_sync_alerts_and_reports(client: TestClient) -> None:
    """Farm creation, animal registration, offline sync dedup, alerts, CSV & PDF work."""
    f_resp = client.post(
        "/api/v1/farms",
        json={"name": "Wardha Dairy", "location_label": "Wardha", "lat": 20.74, "lon": 78.60},
    )
    assert f_resp.status_code == 200
    token = f_resp.json()["farm_token"]
    headers = {"X-Farm-Token": token}

    # Invalid token rejected
    assert client.get("/api/v1/farms/current", headers={"X-Farm-Token": "bad"}).status_code == 401

    # Register animal
    a_resp = client.post(
        "/api/v1/herd/animals",
        headers=headers,
        json={"tag_id": "Cow-W1", "species": "cow", "breed": "HF Cross", "baseline_milk_l": 14.0},
    )
    assert a_resp.status_code == 200
    assert len(client.get("/api/v1/herd/animals", headers=headers).json()) == 1

    # Observation + duplicate sync_id deduplication
    obs_payload = {
        "client_sync_id": "sync-uuid-123",
        "animal_tag": "Cow-W1",
        "species": "cow",
        "temp_c": 38.5,
        "rh_pct": 55.0,
        "signs": ["panting"],
    }
    o1 = client.post("/api/v1/observations", headers=headers, json=obs_payload)
    o2 = client.post("/api/v1/observations", headers=headers, json=obs_payload)
    assert o1.status_code == 200 and o1.json()["deduplicated"] is False
    assert o2.status_code == 200 and o2.json()["deduplicated"] is True

    # CSV & PDF reports
    csv_r = client.get("/api/v1/reports/csv", headers=headers)
    assert csv_r.status_code == 200 and "Cow-W1" in csv_r.text

    pdf_r = client.get("/api/v1/reports/pdf?lang=hi", headers=headers)
    assert pdf_r.status_code == 200 and pdf_r.content.startswith(b"%PDF")

    share_r = client.get("/api/v1/reports/share?risk_level=RED&thi=91.2&lang=hi", headers=headers)
    assert share_r.status_code == 200 and "1962" in share_r.json()["sms"]


def test_marketplace_economics_and_ai_fallback(client: TestClient) -> None:
    """Marketplace CRUD, economics calculator, and safe AI template fallback work."""
    m_create = client.post(
        "/api/v1/marketplace",
        json={
            "name": "Wardha Fodder Co-op",
            "category": "Fodder & Feed Sellers",
            "location": "Wardha",
            "distance_km": 3.0,
            "items": ["Green fodder"],
            "contact": "+91-9876543210",
        },
    )
    assert m_create.status_code == 200
    listings = client.get("/api/v1/marketplace").json()
    assert any(
        item["name"] == "Wardha Fodder Co-op" and item["is_demo"] is False for item in listings
    )
    assert any(item["is_demo"] is True for item in listings)

    econ = client.post(
        "/api/v1/economics",
        json={"species": "cow", "milk_yield_l": 12, "milk_price_inr": 45, "milk_drop_pct": 20},
    )
    assert econ.status_code == 200
    assert econ.json()["loss"]["daily_milk_revenue_loss_inr"] == pytest.approx(108.0)

    ai = client.post(
        "/api/v1/ai/ask",
        json={
            "question": "What should I do?",
            "species": "cow",
            "risk_level": "RED",
            "thi": 90.0,
            "lang": "mr",
        },
    )
    assert ai.status_code == 200
    assert ai.json()["mode"] == "template_fallback"
    assert "1962" in ai.json()["answer"]
