from fastapi import FastAPI

from app.api.routes.weather import router

app = FastAPI(title="ParaWeather")
app.include_router(router)


@app.get("/", tags=["health"])
def health() -> dict[str, str]:
    """Sprawdzanie stanu aplikacji."""
    return {"status": "ok"}
