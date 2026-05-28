"""Router API i endpointy dotyczące warunków pogodowych.

Moduł zawiera definicję routera FastAPI i punktów końcowych (endpoints)
związanych z pogodą, oraz mechanizmy wstrzykiwania zależności (Dependency Injection).
"""

from fastapi import APIRouter, Depends, HTTPException, Query

from app.schemas.weather import ParamotorConditionsResponse
from app.services.providers.base import WeatherProvider
from app.services.providers.checkwx import CheckWXProvider
from app.services.providers.imgw import IMGWProvider
from app.services.providers.owm import OpenWeatherMapProvider
from app.services.weather_service import WeatherService

router = APIRouter(
    prefix="/weather",
    tags=["weather"],
)


def get_weather_provider(
    provider_name: str = Query("imgw", description="Wybierz źródło: imgw, metar, owm")
) -> WeatherProvider:
    """Wybiera dostawcę danych pogodowych na podstawie zapytania.

    Funkcja działa jako fabryka, decydując o wyborze konkretnej instancji
    dostawcy na podstawie parametru z URL.

    Args:
        provider_name (str): Oczekiwana nazwa dostawcy ('imgw', 'metar', 'owm').
            Domyślnie 'imgw'.

    Returns:
        WeatherProvider: Odpowiednia instancja dostawcy danych.

    Raises:
        HTTPException: Rzuca błąd 400 z komunikatem, jeśli dostawca nie istnieje.
    """
    providers = {
        "imgw": IMGWProvider(),
        "metar": CheckWXProvider(),
        "owm": OpenWeatherMapProvider(),
    }

    selected_provider = providers.get(provider_name.lower())

    if not selected_provider:
        raise HTTPException(
            status_code=400,
            detail=f"Nieznany dostawca: {provider_name}. Dostępni: imgw, metar, owm",
        )

    return selected_provider


def get_weather_service(
    provider: WeatherProvider = Depends(get_weather_provider),  # noqa: B008
) -> WeatherService:
    """Wstrzykuje wybranego dostawcę do głównego serwisu pogodowego.

    Args:
        provider (WeatherProvider): Wybrany dostawca danych, wstrzyknięty
            przez FastAPI na podstawie metody `get_weather_provider`.

    Returns:
        WeatherService: Utworzona instancja głównego serwisu pogodowego.
    """
    return WeatherService(provider=provider)


@router.get("/conditions", response_model=ParamotorConditionsResponse)
async def weather_conditions(
    station: str = Query(..., description="Nazwa miejscowości lub kod ICAO"),
    weather_service: WeatherService = Depends(get_weather_service),  # noqa: B008
) -> ParamotorConditionsResponse:
    """Pobiera aktualne warunki dla lotów paralotniowych.

    Wysyła zapytanie poprzez serwis pogodowy, by uzyskać, przeliczyć i ocenić
    warunki dla zadanej miejscowości/stacji.

    Args:
        station (str): Nazwa miejscowości lub kod ICAO.
        weather_service (WeatherService): Serwis z wstrzykniętą instancją
            dostawcy pogody.

    Returns:
        ParamotorConditionsResponse: Ocena warunków przydatności do lotu z danymi.
    """
    return await weather_service.get_paramotor_conditions(station)
