"""Logika biznesowa serwisu pogodowego.

Moduł zawiera `WeatherService`, który przekształca surowe dane pogodowe
na odpowiedź przydatną dla paralotniarzy/paramotorów.
"""

from app.schemas.weather import ParamotorConditionsResponse
from app.services.providers.base import WeatherProvider


class WeatherService:
    """Serwis przetwarzający dane pogodowe z dostawcy.

    Attributes:
        provider (WeatherProvider): Implementacja źródła danych pogodowych.
    """

    def __init__(self, provider: WeatherProvider):
        """Inicjalizuje serwis z konkretnym dostawcą danych.

        Args:
            provider (WeatherProvider): Dostawca danych pogodowych.
        """
        self.provider = provider

    def _get_cardinal_direction(self, degrees: int) -> str:
        """Konwertuje kąt w stopniach na kierunek kardynalny.

        Args:
            degrees (int): Kierunek w stopniach (0-359).

        Returns:
            str: Skrót kierunku kardynalnego (np. 'N', 'SE').
        """
        directions = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]
        index = round(degrees / 45) % 8
        return directions[index]

    async def get_paramotor_conditions(
        self, station: str
    ) -> ParamotorConditionsResponse:
        """Pobiera i ocenia warunki lotu dla danej stacji.

        Pobiera surowe dane z `provider`, przelicza jednostki i
        ocenia, czy warunki są odpowiednie do lotu paramotorem.

        Args:
            station (str): Nazwa stacji pogodowej.

        Returns:
            ParamotorConditionsResponse: Znormalizowana odpowiedź z oceną.
        """
        raw_data = await self.provider.get_weather(station)

        wind_speed_kmh = round(raw_data.wind_speed_ms * 3.6, 1)
        wind_dir_cardinal = self._get_cardinal_direction(raw_data.wind_direction_deg)

        is_flyable = True
        reason = "Warunki idealne!"

        if raw_data.wind_speed_ms > 4.0:
            is_flyable = False
            reason = "Zbyt silny wiatr. Ryzyko przewiania."
        elif raw_data.temperature_c < -5.0:
            is_flyable = False
            reason = "Zbyt niska temperatura, ryzyko oblodzenia."

        return ParamotorConditionsResponse(
            station=raw_data.station_name,
            provider=self.provider.provider_name,
            wind_speed_ms=raw_data.wind_speed_ms,
            wind_speed_kmh=wind_speed_kmh,
            wind_direction_deg=raw_data.wind_direction_deg,
            wind_direction_cardinal=wind_dir_cardinal,
            temperature_c=raw_data.temperature_c,
            pressure_qnh_hpa=raw_data.pressure_qnh_hpa,
            dewpoint_c=raw_data.dewpoint_c,
            humidity_percent=raw_data.humidity_percent,
            visibility_meters=raw_data.visibility_meters,
            conditions_text=raw_data.conditions_text,
            is_flyable=is_flyable,
            reason=reason,
        )
