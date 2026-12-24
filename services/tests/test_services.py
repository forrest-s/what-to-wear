"""Tests for all five services. No real weather requests are sent."""
import importlib.util
from pathlib import Path

import pytest
import requests

ROOT = Path(__file__).resolve().parent.parent

def load(folder):
    """Import <folder>/app.py under its own name, since all five are app.py."""
    spec = importlib.util.spec_from_file_location(f"{folder}_app", ROOT / folder / "app.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

forecast, icon = load("forecast"), load("icon")
stations, units = load("stations"), load("units")
zipcodes = load("zipcodes")

class Reply:
    def __init__(self, body, status_code=200):
        self.body, self.status_code = body, status_code

    def json(self):
        return self.body

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(str(self.status_code))

@pytest.fixture
def upstream(monkeypatch):
    """Stand in for the weather sources. Set .reply, read .calls."""
    class Upstream:
        reply, calls = None, 0

        def get(self, *args, **kwargs):
            self.calls += 1
            if isinstance(self.reply, Exception):
                raise self.reply
            return self.reply

    fake = Upstream()
    monkeypatch.setattr(requests, "get", fake.get)
    forecast.cache.clear()
    stations.find_station.cache_clear()
    zipcodes.find_zip.cache_clear()
    return fake

DAILY = {"daily": {
    "time": ["2026-01-01"], "weather_code": [61], "temperature_2m_max": [47.7],
    "temperature_2m_min": [None], "precipitation_probability_max": [44]}}

def get_forecast(query="lat=44.27&lon=-121.17&days=1"):
    return forecast.app.test_client().get(f"/forecast?{query}")

def test_forecast_day(upstream):
    upstream.reply = Reply(DAILY)
    assert get_forecast().json["daily"] == [{
        "date": "2026-01-01", "high": 48, "low": None, "precip_chance": 44,
        "weather_code": 61, "summary": "Light rain"}]

def test_forecast_is_cached_until_it_expires(upstream, monkeypatch):
    upstream.reply = Reply(DAILY)
    get_forecast()
    get_forecast()
    assert upstream.calls == 1
    monkeypatch.setattr(forecast, "CACHE_SECONDS", 0)
    get_forecast()
    assert upstream.calls == 2

@pytest.mark.parametrize("query", [
    "", "lat=44", "lat=nan&lon=0", "lat=91&lon=0", "lat=x&lon=0",
    "lat=0&lon=0&days=0", "lat=0&lon=0&days=99", "lat=0&lon=0&units=kelvin"])
def test_forecast_bad_input(upstream, query):
    response = get_forecast(query)
    assert response.status_code == 400
    assert response.json["code"] and response.json["error"]
    assert upstream.calls == 0

@pytest.mark.parametrize("reply", [
    requests.ConnectionError("down"), Reply({}, 500), Reply({"unexpected": 1})])
def test_forecast_source_down(upstream, reply):
    upstream.reply = reply
    response = get_forecast()
    assert response.status_code == 502
    assert response.json["error"]
    # a failure isn't cached
    upstream.reply = Reply(DAILY)
    assert get_forecast().status_code == 200

def get_station(station_id):
    return stations.app.test_client().get(f"/stations/{station_id}")

def test_station_found_and_remembered(upstream):
    upstream.reply = Reply({"geometry": {"coordinates": [-121.14, 44.26]},
                            "properties": {
        "name": "Roberts Field",
        "county": "https://api.weather.gov/zones/county/ORC017"}})
    expected = {"id": "KRDM", "name": "Roberts Field", "state": "OR",
                "latitude": 44.26, "longitude": -121.14}
    assert get_station("krdm").json == expected
    assert get_station("KRDM").json == expected
    assert upstream.calls == 1

@pytest.mark.parametrize("extra", [{}, {"county": None}, {"county": "odd"}])
def test_station_without_a_county_has_no_state(upstream, extra):
    upstream.reply = Reply({"geometry": {"coordinates": [-66, 18]},
                            "properties": {"name": "San Juan", **extra}})
    response = get_station("TJSJ")
    assert response.status_code == 200
    assert response.json["state"] is None

def test_station_not_found(upstream):
    upstream.reply = Reply({}, 404)
    response = get_station("ZZZZ")
    assert response.status_code == 404
    assert "ZZZZ" in response.json["message"]

@pytest.mark.parametrize("station_id", ["abc", "abcde", "a%3Fbc", "k..m"])
def test_station_bad_id_is_never_sent(upstream, station_id):
    assert get_station(station_id).status_code == 400
    assert upstream.calls == 0

def test_station_source_down(upstream):
    upstream.reply = requests.Timeout("slow")
    assert get_station("KRDM").status_code == 502

def test_every_forecast_code_has_an_icon():
    client = icon.app.test_client()
    for code in forecast.SUMMARIES:
        response = client.get(f"/icon?code={code}")
        assert response.status_code == 200
        art = response.json["art"]
        assert len(art) == 5
        assert {len(line) for line in art} == {icon.WIDTH}

@pytest.mark.parametrize("query,status", [("", 400), ("code=x", 400), ("code=4", 404)])
def test_icon_bad_code(query, status):
    response = icon.app.test_client().get(f"/icon?{query}")
    assert response.status_code == status
    assert response.json["message"]

def post_convert(body):
    return units.app.test_client().post("/api/convert", json=body)

@pytest.mark.parametrize("kind,value,start,end,expected", [
    ("temperature", 7, "C", "F", 44.6), ("temperature", 32, "f", "c", 0),
    ("temperature", 0, "C", "K", 273.15), ("length", 1, "mi", "km", 1.61),
    ("weight", 1, "lb", "oz", 16), ("speed", 36, "km/h", "m/s", 10)])
def test_convert(kind, value, start, end, expected):
    response = post_convert({"type": kind, "value": value, "from": start, "to": end})
    assert response.status_code == 200
    assert response.json["value"] == pytest.approx(expected)

@pytest.mark.parametrize("change,code", [
    ({"type": "volume"}, "UNKNOWN_TYPE"), ({"value": "7"}, "INVALID_VALUE"),
    ({"value": True}, "INVALID_VALUE"), ({"to": "X"}, "UNKNOWN_UNIT")])
def test_convert_bad_input(change, code):
    response = post_convert({"type": "temperature", "value": 7, "from": "C", "to": "F", **change})
    assert response.status_code == 400
    assert response.json["code"] == code

def test_convert_bad_body():
    assert post_convert([1]).json["code"] == "INVALID_JSON"
    assert post_convert({"type": "length"}).json["code"] == "MISSING_PARAMETER"

PLACE = {"places": [{"place name": "Allston", "state abbreviation": "MA",
                     "latitude": "42.3535", "longitude": "-71.1329"}]}

def get_zip(zip_code):
    return zipcodes.app.test_client().get(f"/zipcodes/{zip_code}")

def test_zip_found_and_remembered(upstream):
    upstream.reply = Reply(PLACE)
    # the leading zero has to survive
    expected = {"zip": "02134", "name": "Allston", "state": "MA",
                "latitude": 42.3535, "longitude": -71.1329}
    assert get_zip("02134").json == expected
    assert get_zip("02134").json == expected
    assert upstream.calls == 1

def test_zip_not_found(upstream):
    upstream.reply = Reply({}, 404)
    response = get_zip("00000")
    assert response.status_code == 404
    assert "00000" in response.json["message"]

@pytest.mark.parametrize("zip_code", ["9775", "977567", "9775a", "97756-1234", "٩٧٧٥٦"])
def test_zip_bad_code_is_never_sent(upstream, zip_code):
    assert get_zip(zip_code).status_code == 400
    assert upstream.calls == 0

@pytest.mark.parametrize("reply", [
    requests.Timeout("slow"), Reply({}, 500), Reply({}), Reply({"places": []})])
def test_zip_source_down(upstream, reply):
    upstream.reply = reply
    assert get_zip("97756").status_code == 502
