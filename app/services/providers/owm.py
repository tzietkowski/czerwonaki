"""Dostawca danych pogodowych z OpenWeatherMap.

Moduł odpowiada za implementację komunikacji z API OWM
w celu pozyskiwania bieżących danych z wielu lokalizacji na świecie.
"""

import os

import httpx
from fastapi import HTTPException

from app.schemas.weather import RawWeatherData
from app.services.providers.base import WeatherProvider


class OpenWeatherMapProvider(WeatherProvider):
    """Provider korzystający z publicznego API OpenWeatherMap.

    Attributes:
        API_KEY (str | None): Klucz do OWM wczytywany ze zmiennych środowiskowych.
        BASE_URL (str): Główny punkt końcowy API OWM dla zapytań o bieżącą pogodę.
    """

    API_KEY = os.getenv("OWM_API_KEY")
    BASE_URL = "https://api.openweathermap.org/data/2.5/weather"

    @property
    def provider_name(self) -> str:
        """Zwraca czytelną nazwę tego dostawcy.

        Returns:
            str: Nazwa dostawcy ('OpenWeatherMap').
        """
        return "OpenWeatherMap"

    async def get_weather(self, station: str) -> RawWeatherData:
        """Pobiera aktualne warunki z OpenWeatherMap.

        Wysyła zapytanie o miejscowość, prosząc o użycie metrycznych
        jednostek miar w odpowiedzi z API. Parsuje otrzymany JSON i
        uzupełnia model `RawWeatherData`.

        Args:
            station (str): Nazwa poszukiwanej miejscowości lub stacji.

        Returns:
            RawWeatherData: Wynikowe, ustandaryzowane dane o pogodzie.

        Raises:
            HTTPException: Rzucane z kodem 401 przy problemach z kluczem, 404
                gdy miejscowość nie istnieje lub 500 przy innych błędach po stronie API.
        """
        params = {
            "q": station,
            "appid": self.API_KEY,
            "units": "metric",
        }

        async with httpx.AsyncClient() as client:
            response = await client.get(self.BASE_URL, params=params)

            if response.status_code == 401:
                raise HTTPException(
                    status_code=401,
                    detail=(
                        "Klucz OWM jest nieaktywny (poczekaj do 2h) "
                        "lub nieprawidłowy."
                    ),
                )
            elif response.status_code == 404:
                raise HTTPException(
                    status_code=404, detail=f"OWM nie znalazło miejscowości: {station}"
                )
            elif response.status_code != 200:
                print(f"Błąd OWM: {response.text}")
                raise HTTPException(
                    status_code=500, detail="Inny błąd połączenia z OpenWeatherMap."
                )
            data = response.json()

            return RawWeatherData(
                station_name=data.get("name", station),
                wind_speed_ms=float(data.get("wind", {}).get("speed", 0)),
                wind_direction_deg=int(data.get("wind", {}).get("deg", 0)),
                temperature_c=float(data.get("main", {}).get("temp", 0)),
            )
