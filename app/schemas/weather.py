"""Schematy danych używane w API i serwisach.

Zawiera modele Pydantic do reprezentacji surowych danych pogodowych
i odpowiedzi ocen warunków lotu.
"""

from pydantic import BaseModel


class ParamotorConditionsResponse(BaseModel):
    """Reprezentuje pełną odpowiedź zwracaną do klienta z oceną warunków.

    Zawiera dane meteorologiczne i ostateczną ewaluację dotyczącą przydatności
    warunków do odbywania lotów paralotniowych/motoparalotniowych.

    Attributes:
        station (str): Nazwa stacji pogodowej lub miejscowości.
        provider (str): Nazwa źródła danych (np. 'IMGW-PIB').
        wind_speed_ms (float): Prędkość wiatru w metrach na sekundę.
        wind_speed_kmh (float): Prędkość wiatru w kilometrach na godzinę.
        wind_direction_deg (int): Kierunek wiatru w stopniach (0-360).
        wind_direction_cardinal (str): Skrócony kierunek geograficzny wiatru.
        temperature_c (float): Temperatura powietrza w stopniach Celsjusza.
        pressure_qnh_hpa (float | None): Ciśnienie na poziomie morza w hPa (QNH).
        dewpoint_c (float | None): Temperatura punktu rosy w stopniach Celsjusza.
        humidity_percent (int | None): Wilgotność względna w procentach.
        visibility_meters (int | None): Widzialność w metrach.
        conditions_text (str | None): Opisowy stan pogody zjawisk meteo.
        is_flyable (bool): Status mówiący, czy lot jest bezpieczny w tych warunkach.
        reason (str | None): Przyczyna podanej oceny statusu lotu.
    """

    station: str
    provider: str
    wind_speed_ms: float
    wind_speed_kmh: float
    wind_direction_deg: int
    wind_direction_cardinal: str
    temperature_c: float

    pressure_qnh_hpa: float | None = None
    dewpoint_c: float | None = None
    humidity_percent: int | None = None
    visibility_meters: int | None = None
    conditions_text: str | None = None

    is_flyable: bool
    reason: str | None = None


class RawWeatherData(BaseModel):
    """Model surowych danych pogodowych pobieranych od dowolnego dostawcy.

    Ustandaryzowany format wymiany informacji pomiędzy dostawcą `WeatherProvider`
    a serwisem `WeatherService`.

    Attributes:
        station_name (str): Oczyszczona lub oficjalna nazwa stacji/miejscowości.
        wind_speed_ms (float): Prędkość wiatru w metrach na sekundę.
        wind_direction_deg (int): Kierunek wiatru w stopniach.
        temperature_c (float): Temperatura w stopniach Celsjusza.
        pressure_qnh_hpa (float | None): Ciśnienie na poziomie morza (QNH) w hPa.
        dewpoint_c (float | None): Temperatura punktu rosy.
        humidity_percent (int | None): Wilgotność względna w procentach.
        visibility_meters (int | None): Widzialność w metrach.
        conditions_text (str | None): Zjawiska pogodowe opisowo.
    """

    station_name: str
    wind_speed_ms: float
    wind_direction_deg: int
    temperature_c: float

    pressure_qnh_hpa: float | None = None
    dewpoint_c: float | None = None
    humidity_percent: int | None = None
    visibility_meters: int | None = None
    conditions_text: str | None = None
