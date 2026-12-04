"""
Weather icons: picks a WMO weather code and gets its ASCII art from the
Weather Icon microservice. No input() or printing.
"""
from wear.clients.icon_client import get_icon

# forecast summary, WMO code, reversed from the Weather Forecast service's table
SUMMARY_CODES = {
    "Clear": 0, "Mostly clear": 1, "Partly cloudy": 2, "Overcast": 3,
    "Fog": 45, "Freezing fog": 48,
    "Light drizzle": 51, "Drizzle": 53, "Heavy drizzle": 55, "Freezing drizzle": 56,
    "Light rain": 61, "Rain": 63, "Heavy rain": 65, "Freezing rain": 66,
    "Light snow": 71, "Snow": 73, "Heavy snow": 75, "Snow grains": 77,
    "Rain showers": 80, "Heavy rain showers": 82,
    "Snow showers": 85, "Heavy snow showers": 86,
    "Thunderstorms": 95, "Thunderstorms with hail": 96,
}

# manual conditions -> WMO code, windy has no WMO code so it gets no icon
CONDITION_CODES = {"clear": 0, "rain": 63, "snow": 73}

# windy isn't a WMO code, manual art for windy
WINDY_ART = [line.ljust(13) for line in [
    "    .--.",
    " .-(    ).",
    "(___.__)__)",
    "  ~~~~~~>",
    " ~~~~~~~~>",
]]

def weather_code(condition, forecast=None):
    """Return the WMO code for the weather, or None if there isn't one."""
    # forecast summary is more exact than the condition, use it first
    if forecast:
        code = forecast.get("weather_code")
        if code is None:
            code = SUMMARY_CODES.get(forecast["summary"])
        if code is not None:
            return code
    # manual entry, or a summary with no code
    return CONDITION_CODES.get(condition)

def outfit_icon(condition, forecast=None):
    """Return the icon lines for the outfit screen, or [] when the icon
    service is down. Windy uses the local wind art, but only when the
    service is up, so every condition shows an icon or none do."""
    code = weather_code(condition, forecast)
    # ask the service, windy has no code so send 0 just to check it's up
    icon, error = get_icon(code if code is not None else 0)
    if error:
        return []
    # windy has no WMO code, use the local wind icon
    if code is None:
        return WINDY_ART if condition == "windy" else []
    return icon["art"]