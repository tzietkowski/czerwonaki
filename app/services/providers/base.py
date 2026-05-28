"""Abstrakcje dla dostawców danych pogodowych.

Zawiera klasę bazową `WeatherProvider`, którą powinni implementować
konkretni providerzy (np. IMGWProvider).
"""

from abc import ABC, abstractmethod

from app.schemas.weather import RawWeatherData


class WeatherProvider(ABC):
    """Abstrakcyjna klasa bazowa dla każdego dostawcy pogody.

    Implementacje powinny udostępniać nazwę dostawcy i metodę pobierania
    surowych danych pogodowych.
    """

    @property
    @abstractmethod
    def provider_name(self) -> str:
        """Nazwa dostawcy danych.

        Returns:
            str: Czytelna nazwa dostawcy (np. 'IMGW-PIB').
        """

        pass

    @abstractmethod
    async def get_weather(self, station: str) -> RawWeatherData:
        """Pobiera surowe dane pogodowe dla podanej stacji.

        Args:
            station (str): Nazwa lub identyfikator stacji.

        Returns:
            RawWeatherData: Obiekt z surowymi danymi pogodowymi.
        """

        pass
