"""Moduł punktu wejścia aplikacji FastAPI.

Definiuje instancję `app` i rejestruje routery API.
"""

from fastapi import FastAPI

from app.api.weather import router as weather_router

app = FastAPI()


@app.get("/")
async def root() -> dict[str, str]:
    """Zwraca podstawową odpowiedź zdrowotną aplikacji.

    Returns:
        dict[str, str]: Słownik z kluczem `message` opisującym status aplikacji.
    """

    return {"message": "Czerwonaki API"}


app.include_router(weather_router)
