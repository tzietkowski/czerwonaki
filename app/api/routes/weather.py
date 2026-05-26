from fastapi import APIRouter, Depends, HTTPException

from app.core.config import Settings, get_settings
from app.schemas.weather import WeatherResponse
from app.services.imgw_service import IMGWService

router = APIRouter(prefix="/weather", tags=["weather"])

settings_dependency = Depends(get_settings)


@router.get("", response_model=WeatherResponse)
async def get_weather(
    lat: float,
    lon: float,
    settings: Settings = settings_dependency,
) -> WeatherResponse:
    """Pobiera dane pogodowe dla wskazanych współrzędnych."""
    service = IMGWService(base_url=str(settings.weather_api_url))
    try:
        return await service.fetch_weather(lat=lat, lon=lon)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
