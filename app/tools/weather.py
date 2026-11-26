
import json
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from langchain.tools import tool
from pydantic import BaseModel, Field, field_validator


class WeatherInput(BaseModel):
    city: str = Field(
        description="Name of the city to get current weather for.",
        min_length=2,
        max_length=100,
    )

    @field_validator("city")
    @classmethod
    def validate_city(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("City name cannot be empty.")

        return value


def make_api_request(url: str) -> dict:
    """
    Send an HTTP GET request and return JSON response.
    """
    request = Request(
        url,
        headers={"User-Agent": "Enterprise-AI-Super-Agent/1.0"},
    )

    with urlopen(request, timeout=15) as response:
        return json.loads(response.read().decode("utf-8"))


def get_weather_description(weather_code: int) -> str:
    """
    Convert WMO weather codes into readable descriptions.
    """
    descriptions = {
        0: "Clear sky",
        1: "Mainly clear",
        2: "Partly cloudy",
        3: "Overcast",
        45: "Fog",
        48: "Depositing rime fog",
        51: "Light drizzle",
        53: "Moderate drizzle",
        55: "Dense drizzle",
        61: "Slight rain",
        63: "Moderate rain",
        65: "Heavy rain",
        71: "Slight snowfall",
        73: "Moderate snowfall",
        75: "Heavy snowfall",
        80: "Slight rain showers",
        81: "Moderate rain showers",
        82: "Violent rain showers",
        95: "Thunderstorm",
        96: "Thunderstorm with slight hail",
        99: "Thunderstorm with heavy hail",
    }

    return descriptions.get(weather_code, "Unknown weather condition")


@tool(args_schema=WeatherInput)
def get_current_weather(city: str) -> str:
    """
    Get current weather information for a city.

    Returns temperature, feels-like temperature, humidity,
    wind speed, precipitation and weather condition.
    """
    try:
        # Step 1: Find city coordinates
        geocoding_params = urlencode(
            {
                "name": city,
                "count": 1,
                "language": "en",
                "format": "json",
            }
        )

        geocoding_url = (
            "https://geocoding-api.open-meteo.com/v1/search?"
            f"{geocoding_params}"
        )

        location_data = make_api_request(geocoding_url)

        locations = location_data.get("results", [])

        if not locations:
            return json.dumps(
                {
                    "error": f"No location found for city: {city}"
                }
            )

        location = locations[0]

        latitude = location["latitude"]
        longitude = location["longitude"]

        # Step 2: Fetch current weather
        weather_params = urlencode(
            {
                "latitude": latitude,
                "longitude": longitude,
                "current": (
                    "temperature_2m,"
                    "relative_humidity_2m,"
                    "apparent_temperature,"
                    "is_day,"
                    "precipitation,"
                    "weather_code,"
                    "wind_speed_10m"
                ),
                "timezone": "auto",
            }
        )

        weather_url = (
            "https://api.open-meteo.com/v1/forecast?"
            f"{weather_params}"
        )

        weather_data = make_api_request(weather_url)

        current = weather_data.get("current")

        if not current:
            return json.dumps(
                {"error": "Current weather data is unavailable."}
            )

        # Step 3: Prepare structured result
        weather_code = current["weather_code"]

        result = {
            "city": location.get("name"),
            "region": location.get("admin1"),
            "country": location.get("country"),
            "timezone": weather_data.get("timezone"),
            "observation_time": current.get("time"),
            "temperature_celsius": current.get("temperature_2m"),
            "feels_like_celsius": current.get("apparent_temperature"),
            "humidity_percent": current.get("relative_humidity_2m"),
            "wind_speed_kmh": current.get("wind_speed_10m"),
            "precipitation_mm": current.get("precipitation"),
            "is_day": current.get("is_day"),
            "weather_code": weather_code,
            "condition": get_weather_description(weather_code),
        }

        return json.dumps(result, indent=2)

    except HTTPError as error:
        return json.dumps(
            {"error": f"Weather API HTTP error: {error.code}"}
        )

    except (URLError, TimeoutError):
        return json.dumps(
            {"error": "Unable to connect to the weather service."}
        )

    except (ValueError, KeyError, json.JSONDecodeError):
        return json.dumps(
            {"error": "Unable to process weather service response."}
        )
