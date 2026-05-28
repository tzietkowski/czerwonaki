"""Dostawca danych pogodowych z API IMGW-PIB.

Zaimplementowana klasa pobiera dane SYNOP z publicznego API IMGW.
"""

import httpx
from fastapi import HTTPException

from app.schemas.weather import RawWeatherData
from app.services.providers.base import WeatherProvider


class IMGWProvider(WeatherProvider):
    """Provider korzystający z publicznego API IMGW.

    Attributes:
        IMGW_URL (str): Bazowy URL API IMGW dla stacji SYNOP.
    """

    IMGW_URL = "https://danepubliczne.imgw.pl/api/data/synop/station/"

    STATION_MAPPING = {"potasze": "poznan", "czerwonak": "poznan"}

    @property
    def provider_name(self) -> str:
        """Zwraca nazwę dostawcy danych.

        Returns:
            str: Nazwa dostawcy (np. 'IMGW-PIB').
        """

        return "IMGW-PIB"

    async def get_weather(self, station: str) -> RawWeatherData:
        """Pobiera surowe dane pogodowe dla podanej stacji.

        Args:
            station (str): Nazwa stacji do pobrania (identyfikator API).

        Returns:
            RawWeatherData: Surowe, zmapowane dane pogodowe.

        Raises:
            HTTPException: Gdy stacja nie zostanie odnaleziona (404).
        """

        station_cleaned = station.lower()
        imgw_station = self.STATION_MAPPING.get(station_cleaned, station_cleaned)

        async with httpx.AsyncClient() as client:
            response = await client.get(f"{self.IMGW_URL}{imgw_station}")

            if response.status_code != 200:
                raise HTTPException(
                    status_code=404, detail=f"Nie znaleziono stacji: {station} w IMGW."
                )

            data = response.json()

            return RawWeatherData(
                station_name=data.get("stacja", station),
                wind_speed_ms=float(data.get("predkosc_wiatru", 0)),
                wind_direction_deg=int(data.get("kierunek_wiatru", 0)),
                temperature_c=float(data.get("temperatura", 0)),
            )
