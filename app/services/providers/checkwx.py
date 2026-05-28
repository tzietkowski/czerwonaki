"""Dostawca danych pogodowych z platformy CheckWX (depesze METAR).

Moduł zawiera implementację dostawcy `CheckWXProvider`, który łączy się
z API platformy, pobiera aktualne raporty METAR i parsowuje je
na ustandaryzowany schemat danych w naszej aplikacji.
"""

import os

import httpx
from dotenv import load_dotenv
from fastapi import HTTPException

from app.schemas.weather import RawWeatherData
from app.services.providers.base import WeatherProvider

load_dotenv()


class CheckWXProvider(WeatherProvider):
    """Dostawca pobierający odszyfrowane depesze METAR z platformy CheckWX.

    Attributes:
        API_KEY (str | None): Klucz API ładowany ze zmiennej środowiskowej.
        BASE_URL (str): Bazowy adres URL API CheckWX dla depesz METAR.
    """

    API_KEY = os.getenv("CHECKWX_API_KEY")
    BASE_URL = "https://api.checkwx.com/metar/"

    @property
    def provider_name(self) -> str:
        """Zwraca czytelną nazwę tego dostawcy.

        Returns:
            str: Nazwa dostawcy ('CheckWX-METAR').
        """
        return "CheckWX-METAR"

    async def get_weather(self, station: str) -> RawWeatherData:
        """Pobiera i parsuje surowe dane pogodowe dla podanej stacji ICAO.

        Zapytuje API CheckWX podając kod ICAO (np. EPPO) w nagłówku autoryzacji.
        Bezpiecznie przetwarza odpowiedź JSON, ekstrahując interesujące nas wartości
        lotnicze, uodparniając kod na ewentualne braki w kluczach danych.

        Args:
            station (str): Kod ICAO stacji lotniczej (np. 'EPPO').

        Returns:
            RawWeatherData: Surowe, sprowadzone do jednego modelu dane o pogodzie.

        Raises:
            HTTPException: Rzucane w przypadku problemu z siecią (500)
                lub brakiem depeszy dla stacji (404).
        """
        station_upper = station.upper()

        headers = {"X-API-Key": self.API_KEY} if self.API_KEY else {}

        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.BASE_URL}{station_upper}/decoded", headers=headers
            )

            if response.status_code != 200:
                raise HTTPException(
                    status_code=500, detail="Błąd połączenia z CheckWX."
                )

            data = response.json()

            if not data.get("data"):
                raise HTTPException(
                    status_code=404,
                    detail=f"Brak danych METAR dla stacji: {station_upper}",
                )

            weather_data = data["data"][0]

            wind_speed_kts = weather_data.get("wind", {}).get("speed_kts", 0)
            wind_speed_ms = round(wind_speed_kts * 0.51444, 2)

            conditions_list = weather_data.get("conditions", [])
            conditions_text = (
                ", ".join([c.get("text", "") for c in conditions_list])
                if conditions_list
                else "No significant weather"
            )

            baro = weather_data.get("barometer")
            pressure_qnh_hpa = baro.get("hpa") if isinstance(baro, dict) else baro

            dew = weather_data.get("dewpoint")
            dewpoint_c = dew.get("celsius") if isinstance(dew, dict) else dew

            hum = weather_data.get("humidity")
            humidity_percent = hum.get("percent") if isinstance(hum, dict) else hum

            vis = weather_data.get("visibility")
            visibility_meters = (
                vis.get("meters_float") if isinstance(vis, dict) else vis
            )

            return RawWeatherData(
                station_name=weather_data.get("station", {}).get("name", station_upper),
                wind_speed_ms=wind_speed_ms,
                wind_direction_deg=weather_data.get("wind", {}).get("degrees", 0),
                temperature_c=weather_data.get("temperature", {}).get("celsius", 0),
                pressure_qnh_hpa=pressure_qnh_hpa,
                dewpoint_c=dewpoint_c,
                humidity_percent=humidity_percent,
                visibility_meters=visibility_meters,
                conditions_text=conditions_text,
            )
