from pydantic import BaseModel
from typing import Optional


class AlertModel(BaseModel):
    descricao: str
    severidade: str
    data_inicio: str
    hora_inicio: str
    data_fim: str
    hora_fim: str
    instrucoes: str


class WeatherResponse(BaseModel):
    cep: str
    cidade: str
    uf: str
    temperatura: float
    chance_chuva: int
    alertas: list[AlertModel]
