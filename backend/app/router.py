import httpx
from fastapi import APIRouter
from .schemas import WeatherResponse
from . import services

router = APIRouter(prefix="/api", tags=["weather"])


@router.get("/weather/{cep}", response_model=WeatherResponse)
async def get_weather_by_cep(cep: str):
    async with httpx.AsyncClient() as client:
        cidade, uf = await services.lookup_cep(cep, client)
        lat, lon = await services.geocode(cidade, uf, client)
        temp, rain_chance = await services.get_weather(lat, lon, client)
        alertas = await services.get_alerts(cidade, uf, client)

    return WeatherResponse(
        cep=cep,
        cidade=cidade,
        uf=uf,
        temperatura=temp,
        chance_chuva=rain_chance,
        alertas=alertas,
    )
