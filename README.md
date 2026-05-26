# ParaWeather

Prosta aplikacja FastAPI do pobierania danych pogodowych.

## Struktura projektu

- `app/`
  - `api/routes/weather.py` - trasa API pogodowego
  - `core/config.py` - konfiguracja aplikacji
  - `schemas/weather.py` - modele Pydantic dla odpowiedzi API
  - `services/imgw_service.py` - klient HTTP do serwisu pogodowego
  - `utils/` - miejsce na narzędzia i pomocnicze funkcje
  - `main.py` - punkt wejścia aplikacji
- `tests/test_health.py` - przykładowy test health check

## Uruchamianie

1. Zainstaluj zależności:

```bash
pip install -r requirements.txt
```

2. Uruchom aplikację:

```bash
uvicorn app.main:app --reload
```

3. Otwórz w przeglądarce:

```
http://127.0.0.1:8000/
```

## Testy

```bash
pytest
```
