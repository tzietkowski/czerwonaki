from pydantic import BaseModel


class WeatherData(BaseModel):
    """Struktura danych pogodowych zwracanych przez API."""

    temp_celsius: float
    wind_speed: float


class WeatherResponse(BaseModel):
    """Model odpowiedzi pogodowej."""

    location: str
    data: WeatherData
