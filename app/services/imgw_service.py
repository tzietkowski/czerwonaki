from httpx import AsyncClient

from app.schemas.weather import WeatherData, WeatherResponse


class IMGWService:
    """Obsługa zapytań pogodowych do zewnętrznego serwisu API."""

    def __init__(self, base_url: str) -> None:
        self.base_url = base_url

    async def fetch_weather(self, lat: float, lon: float) -> WeatherResponse:
        """Pobiera bieżącą pogodę dla podanych współrzędnych."""
        async with AsyncClient() as client:
            params: dict[str, str | float | bool] = {
                "latitude": lat,
                "longitude": lon,
                "current_weather": True,
                "timezone": "auto",
            }
            response = await client.get(self.base_url, params=params)
            response.raise_for_status()
            data = response.json()

        current = data.get("current_weather") or {}
        weather_data = WeatherData(
            temp_celsius=current.get("temperature", 0.0),
            wind_speed=current.get("windspeed", 0.0),
        )

        return WeatherResponse(location=f"{lat},{lon}", data=weather_data)
