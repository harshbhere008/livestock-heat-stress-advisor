"""End-to-end UI tests using Streamlit AppTest."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest
import requests
from streamlit.testing.v1 import AppTest

from advisory.messages import get_advice
from config.settings import APP_TIMEZONE
from data.weather_api import clear_weather_cache

APP_PATH = str(Path(__file__).resolve().parent.parent / "app.py")


@pytest.fixture(autouse=True)
def _clear_cache_and_db(tmp_path: Path, mocker) -> None:
    """Clear weather cache and isolate SQLite observation DB per UI test."""
    clear_weather_cache()
    test_db = tmp_path / "ui_test_obs.db"
    mocker.patch("ui.history.OBSERVATIONS_DB_PATH", test_db)
    mocker.patch("data.observation_log.OBSERVATIONS_DB_PATH", test_db)
    mocker.patch("data.weather_api.DISK_CACHE_PATH", tmp_path / "weather_cache.json")


def _make_hourly_payload(temps: list[float], rhs: list[float]) -> dict:
    """Build an Open-Meteo JSON payload anchored around the current Asia/Kolkata hour."""
    now = pd.Timestamp.now(tz=APP_TIMEZONE).floor("h")
    times = [(now + pd.Timedelta(hours=i)).strftime("%Y-%m-%dT%H:%M") for i in range(len(temps))]
    return {
        "hourly": {
            "time": times,
            "temperature_2m": temps,
            "relative_humidity_2m": rhs,
        }
    }


def _mock_api_success(mocker, temps: list[float], rhs: list[float]) -> None:
    """Mock requests.get to return a valid Open-Meteo response."""
    mock_resp = mocker.Mock()
    mock_resp.raise_for_status.return_value = None
    mock_resp.json.return_value = _make_hourly_payload(temps, rhs)
    mocker.patch("data.weather_api.requests.get", return_value=mock_resp)


def _run_manual_scenario(
    mocker,
    temp_c: float,
    rh: float,
    resp: int,
    body_temp: float,
    feed_drop: int,
    milk_drop: int,
) -> AppTest:
    """Run AppTest in manual weather mode with the given inputs."""
    _mock_api_success(mocker, [30.0, 31.0], [50.0, 50.0])
    at = AppTest.from_file(APP_PATH, default_timeout=10)
    at.run()

    at.sidebar.checkbox(key="detailed_mode_toggle").check().run()
    at.sidebar.checkbox(key="manual_weather").check().run()
    at.sidebar.number_input(key="manual_temp").set_value(temp_c)
    at.sidebar.number_input(key="manual_rh").set_value(rh)
    at.number_input(key="resp_rate").set_value(resp)
    at.number_input(key="body_temp").set_value(body_temp)
    at.number_input(key="feed_drop").set_value(feed_drop)
    at.number_input(key="milk_drop").set_value(milk_drop)
    at.run()
    return at


def _markdown_text(at: AppTest) -> str:
    """Combine all markdown element values into one searchable string."""
    return "\n".join(md.value for md in at.markdown)


def test_first_load_success_no_exceptions(mocker) -> None:
    """App loads cleanly with mocked weather API and no uncaught exceptions."""
    _mock_api_success(mocker, [28.0, 32.0, 35.0], [50.0, 45.0, 40.0])
    at = AppTest.from_file(APP_PATH, default_timeout=10).run()
    assert not at.exception
    assert len(at.metric) >= 10


def test_api_failure_shows_fallback_warning_and_renders(mocker) -> None:
    """API failure shows fallback warning and still renders the full dashboard."""
    mocker.patch(
        "data.weather_api.requests.get",
        side_effect=requests.ConnectionError("network down"),
    )
    at = AppTest.from_file(APP_PATH, default_timeout=10).run()
    assert not at.exception
    assert any("offline sample data" in w.value.lower() for w in at.warning)
    assert len(at.metric) >= 10


@pytest.mark.parametrize(
    ("temp_c", "rh", "resp", "body_temp", "feed", "milk", "expected_risk", "expected_score"),
    [
        (28.0, 50.0, 30, 38.5, 0, 0, "GREEN", 1),
        (35.0, 60.0, 55, 39.5, 0, 0, "YELLOW", 4),
        (40.0, 60.0, 85, 41.0, 0, 0, "RED", 9),
    ],
)
def test_manual_scenarios_a_b_c(
    mocker,
    temp_c: float,
    rh: float,
    resp: int,
    body_temp: float,
    feed: int,
    milk: int,
    expected_risk: str,
    expected_score: int,
) -> None:
    """Scenarios A (GREEN), B (YELLOW), and C (RED) produce expected risk and score."""
    at = _run_manual_scenario(mocker, temp_c, rh, resp, body_temp, feed, milk)
    assert not at.exception
    md_text = _markdown_text(at)
    assert f"({expected_risk})" in md_text
    assert f"Score: {expected_score}" in md_text


def test_manual_scenario_d_feed_and_milk_drops(mocker) -> None:
    """Scenario D: feed drop 30% and milk drop 25% update score and warning signs."""
    at = _run_manual_scenario(
        mocker,
        temp_c=30.0,
        rh=50.0,
        resp=30,
        body_temp=38.5,
        feed_drop=30,
        milk_drop=25,
    )
    assert not at.exception
    md_text = _markdown_text(at)
    # THI level 2 + feed(2) + milk(2) = 6 -> ORANGE
    assert "(ORANGE)" in md_text
    assert "Score: 6" in md_text
    assert "Feed intake drop (30%)" in md_text
    assert "Milk yield drop (25%)" in md_text


def test_language_switch_to_marathi(mocker) -> None:
    """Switching sidebar language to Marathi updates the advice text."""
    _mock_api_success(mocker, [26.0, 26.0], [50.0, 50.0])
    at = AppTest.from_file(APP_PATH, default_timeout=10).run()

    en_advice = get_advice("GREEN", "en")
    mr_advice = get_advice("GREEN", "mr")
    assert any(en_advice in info.value for info in at.info)

    at.sidebar.selectbox(key="language_select").select("mr").run()
    assert not at.exception
    assert any(mr_advice in info.value for info in at.info)


def test_save_reading_adds_history_rows(mocker) -> None:
    """Clicking 'Save this reading' once adds 1 row, twice adds 2 rows."""
    _mock_api_success(mocker, [28.0, 29.0], [50.0, 50.0])
    at = AppTest.from_file(APP_PATH, default_timeout=10).run()

    at.button(key="save_reading_btn").click().run()
    assert len(at.session_state["history"]) == 1
    assert len(at.dataframe[0].value) == 1

    at.button(key="save_reading_btn").click().run()
    assert len(at.session_state["history"]) == 2
    assert len(at.dataframe[0].value) == 2


def test_early_warning_appears_only_when_peak_exceeds_current_and_is_moderate(mocker) -> None:
    """Early warning appears when normal current hour is followed by moderate+ peak."""
    # Current hour: 22 C, 50% (Normal, level 0); Next hour: 38 C, 50% (Moderate, level 2)
    _mock_api_success(mocker, [22.0, 38.0], [50.0, 50.0])
    at = AppTest.from_file(APP_PATH, default_timeout=10).run()
    assert not at.exception
    assert any("early warning" in w.value.lower() for w in at.warning)

    clear_weather_cache()
    # Both hours Normal: 22 C, 50% -> 24 C, 50%
    _mock_api_success(mocker, [22.0, 24.0], [50.0, 50.0])
    at_no_warn = AppTest.from_file(APP_PATH, default_timeout=10).run()
    assert not at_no_warn.exception
    assert not any("early warning" in w.value.lower() for w in at_no_warn.warning)


def test_water_shelter_and_signs_feed_into_risk_score(mocker) -> None:
    """Water access, shelter quality, and behavioral signs transparently increase risk score."""
    _mock_api_success(mocker, [28.0, 28.0], [50.0, 50.0])  # THI=75.69 -> level 1
    at = AppTest.from_file(APP_PATH, default_timeout=10).run()

    at.sidebar.checkbox(key="detailed_mode_toggle").check().run()
    at.selectbox(key="species_select").select("buffalo").run()
    at.selectbox(key="water_access_select").select("none").run()  # +2
    at.selectbox(key="shelter_select").select("partial").run()  # +1
    at.checkbox(key="sign_panting").check().run()  # +1

    md_text = _markdown_text(at)
    # THI level 1 + water(2) + shelter(1) + panting(1) = 5 (ORANGE)
    assert "(ORANGE)" in md_text
    assert "Score: 5" in md_text
    assert "Water access: none (+2)" in md_text
    assert "Shelter: partial (+1)" in md_text
    assert "Observed sign: panting (+1)" in md_text


def test_demo_scenarios_and_esp32_simulator_in_ui(mocker) -> None:
    """Quick-select Demo Scenarios C and D (ESP32 simulator) render without error."""
    _mock_api_success(mocker, [28.0, 28.0], [50.0, 50.0])
    at = AppTest.from_file(APP_PATH, default_timeout=10).run()

    at.sidebar.selectbox(key="demo_scenario_select").select(
        "Scenario C: Severe Heat Emergency + Fertility Alert (40°C, 60% RH)"
    ).run()
    assert not at.exception
    assert "(RED)" in _markdown_text(at)
    assert any("1962" in err.value for err in at.error)

    at.sidebar.selectbox(key="demo_scenario_select").select(
        "Scenario D: ESP32 Heatwave Simulator"
    ).run()
    assert not at.exception
    assert any("ESP32 Connected" in s.value for s in at.sidebar.success)


def test_easy_mode_default_picture_cards_and_voice_keywords(mocker) -> None:
    """Easy Mode is default and tapping picture cards updates the unified risk verdict."""
    from ui.easy_mode import build_printable_poster_html
    from ui.voice import extract_signs_from_transcript

    _mock_api_success(mocker, [28.0, 28.0], [50.0, 50.0])  # THI=75.69 -> level 1
    at = AppTest.from_file(APP_PATH, default_timeout=10).run()
    assert not at.exception

    # Tap panting (+1), water none (+2), shade none (+2) -> total 6 (ORANGE)
    at.button(key="easy_card_panting").click().run()
    at.button(key="easy_water_none").click().run()
    at.button(key="easy_shade_none").click().run()
    assert "(ORANGE)" in _markdown_text(at)
    assert "Score: 6" in _markdown_text(at)

    # Voice keyword extraction
    signs = extract_signs_from_transcript("gai kam khaat aahe, dhap hotey")
    assert "panting" in signs
    assert "reduced feed" in signs

    # Printable poster HTML
    poster = build_printable_poster_html("mr").decode("utf-8")
    assert "1962" in poster
    assert "GREEN" in poster and "RED" in poster
