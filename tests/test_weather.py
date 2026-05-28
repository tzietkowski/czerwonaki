"""Moduł z testami automatycznymi dla serwisu warunków pogodowych.

Wykorzystuje pytest i httpx do asynchronicznego testowania integracji,
a także zawiera zaślepkę dostawcy (Mock), ułatwiającą powtarzalne testowanie.
"""

import pytest  # type: ignore
from httpx import ASGITransport, AsyncClient

from app.api.weather import get_weather_provider
from app.main import app
from app.schemas.weather import RawWeatherData
from app.services.providers.base import WeatherProvider


class MockProviderIdeal(WeatherProvider):
    """Zastępczy, niezawodny dostawca do testowania logiki ewaluacji lotniczej.

    Klasa MockProviderIdeal zachowuje się jak zwykły WeatherProvider, ale zawsze
    zwraca idealne statyczne warunki atmosferyczne do lotów.
    """

    @property
    def provider_name(self) -> str:
        """Zwraca identyfikator fałszywego dostawcy.

        Returns:
            str: Ciąg znaków 'Test-Mock-Provider'.
        """
        return "Test-Mock-Provider"

    async def get_weather(self, station: str) -> RawWeatherData:
        """Sztucznie generuje idealne dane pogodowe.

        Args:
            station (str): Nazwa żądanej stacji.

        Returns:
            RawWeatherData: Utworzone statyczne dane pogodowe symulujące
                idealny dla paralotni łagodny południowy wiatr i optymalną temperaturę.
        """
        return RawWeatherData(
            station_name="leszno_test",
            wind_speed_ms=2.0,
            wind_direction_deg=180,
            temperature_c=15.0,
        )


def override_get_weather_provider() -> MockProviderIdeal:
    """Wstrzykuje instancję symulowanego dostawcy zamiast prawdziwej fabryki.

    Returns:
        MockProviderIdeal: Instancja fałszywego dostawcy z idealnymi warunkami.
    """
    return MockProviderIdeal()


@pytest.mark.asyncio  # type: ignore
async def test_weather_conditions_flyable() -> None:
    """Testuje poprawną odpowiedź serwisu w sytuacji idealnych warunków.

    Używa mechanizmu `dependency_overrides` we frameworku FastAPI, by na czas
    testu zasymulować odpowiedź zewnętrznego API pogodowego.
    Sprawdza kluczowe pola odpowiedzi HTTP dotyczące statusu lotu i
    przeliczonych wartości (np. km/h, kierunki kardynalne).
    """
    app.dependency_overrides[get_weather_provider] = override_get_weather_provider

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as client:
        response = await client.get(
            "/weather/conditions?station=leszno&provider_name=imgw"
        )

    app.dependency_overrides.clear()

    assert response.status_code == 200

    data = response.json()

    assert data["provider"] == "Test-Mock-Provider"
    assert data["is_flyable"] is True
    assert data["wind_speed_kmh"] == 7.2
    assert data["wind_direction_cardinal"] == "S"
    assert data["reason"] == "Warunki idealne!"


@pytest.mark.asyncio  # type: ignore
async def test_invalid_provider_returns_400() -> None:
    """Testuje autentyczne żądanie do API w przypadku nieznanego dostawcy.

    Funkcja weryfikuje zachowanie prawdziwej fabryki wstrzykiwanej do kontrolera.
    Spodziewany jest kod błędu 400 (Bad Request) na skutek braku zarejestrowanego
    dostawcy ('kosmos').
    """
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as client:
        response = await client.get(
            "/weather/conditions?station=leszno&provider_name=kosmos"
        )

    assert response.status_code == 400
    assert "Nieznany dostawca" in response.json()["detail"]
