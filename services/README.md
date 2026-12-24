# What To Wear Services

Five small HTTP microservices used by [What To Wear](../README.md), a terminal app that suggests an outfit for the weather. Each one is its own Flask program and doesn't depend on the others.

| Service          | Folder      | Port | What it does                                       |
|------------------|-------------|------|----------------------------------------------------|
| Weather Forecast | `forecast/` | 5001 | Daily high, low and summary for a location         |
| Weather Icon     | `icon/`     | 5003 | ASCII art for a WMO weather code                   |
| Unit Conversion  | `units/`    | 5005 | Temperature, length, weight and speed conversions  |
| Station Lookup   | `stations/` | 5006 | Name, state and coordinates for a US station ID    |
| ZIP Code Lookup  | `zipcodes/` | 5007 | Town, state and coordinates for a US ZIP code      |

## Running

From the top folder of this repo:

```
pip install -r requirements.txt
cd services/forecast
python app.py
```

Do the same in `icon`, `units`, `stations` and `zipcodes`, each in its own terminal. Set the `PORT` environment variable to use another port (`UNIT_PORT` for Unit Conversion). They only accept requests from the same computer. What To Wear's `run_all.py` can start them all for you.

`python app.py` uses Flask's development server. On a real server, use one like Waitress: `waitress-serve --listen=127.0.0.1:5001 app:app`

## Requests

### `GET /forecast`

| Parameter    | Required | Value                                    |
|--------------|----------|------------------------------------------|
| `lat`, `lon` | yes      | Coordinates                              |
| `days`       | no       | 1 to 7, default 3                        |
| `units`      | no       | `imperial` (default) or `metric`         |

`/forecast?lat=44.27&lon=-121.17&days=1`

```json
{
  "lat": 44.27, "lon": -121.17, "units": "imperial",
  "daily": [
    {"date": "2026-12-24", "high": 48, "low": 34, "precip_chance": 44, "weather_code": 3, "summary": "Overcast"}
  ]
}
```

`high`, `low` and `precip_chance` can be `null`. Forecasts are kept for 15 minutes. Errors look like `{"code": "BAD_REQUEST", "error": "lat must be a number"}`.

### `GET /icon`

`/icon?code=63` returns `{"code": 63, "name": "rain", "art": [...]}`. `art` is 5 lines of 13 characters.

### `POST /api/convert`

Send `{"type": "temperature", "value": 7, "from": "C", "to": "F"}` as JSON to get `{"value": 44.6, "unit": "F"}`. Results are rounded to two decimals.

| Type          | Units                            |
|---------------|----------------------------------|
| `temperature` | `C`, `F`, `K`                    |
| `length`      | `m`, `km`, `cm`, `mi`, `ft`, `in` |
| `weight`      | `kg`, `g`, `lb`, `oz`            |
| `speed`       | `m/s`, `km/h`, `mph`             |

Errors look like `{"code": "UNKNOWN_UNIT", "error": "..."}`. `GET /health` returns `{"status": "ok"}`.

### `GET /stations/<id>`

`/stations/KRDM` returns `id`, `name`, `state`, `latitude` and `longitude`. `state` is `null` for the few stations with no county.

### `GET /zipcodes/<zip>`

`/zipcodes/97756` returns `zip`, `name`, `state`, `latitude` and `longitude`.

Icon, station and ZIP code errors look like `{"code": "NOT_FOUND", "message": "..."}`.

## Tests

From the top folder of this repo:

```
python -m pytest
```

## Data sources

- Forecasts: [Weather data by Open-Meteo.com](https://open-meteo.com/), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). High and low temperatures are rounded. The free API is for non-commercial use.
- Stations: [National Weather Service API](https://www.weather.gov/documentation/services-web-api)
- ZIP codes: [Zippopotam.us](https://zippopotam.us/)
