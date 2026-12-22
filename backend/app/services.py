import httpx
from fastapi import HTTPException
from .schemas import AlertModel


def _normalize(text: str) -> str:
    replacements = {
        "á": "a", "à": "a", "â": "a", "ã": "a", "ä": "a",
        "é": "e", "è": "e", "ê": "e", "ë": "e",
        "í": "i", "ì": "i", "î": "i", "ï": "i",
        "ó": "o", "ò": "o", "ô": "o", "õ": "o", "ö": "o",
        "ú": "u", "ù": "u", "û": "u", "ü": "u",
        "ç": "c", "ñ": "n",
    }
    text = text.lower()
    for accented, plain in replacements.items():
        text = text.replace(accented, plain)
    return text


async def lookup_cep(cep: str, client: httpx.AsyncClient) -> tuple[str, str]:
    cep_digits = cep.replace("-", "").strip()
    if len(cep_digits) != 8 or not cep_digits.isdigit():
        raise HTTPException(status_code=422, detail=f"CEP inválido: '{cep}'.")

    resp = await client.get(f"https://viacep.com.br/ws/{cep_digits}/json/", timeout=10)
    if resp.status_code != 200:
        raise HTTPException(status_code=502, detail="Erro ao consultar ViaCEP.")

    data = resp.json()
    if "erro" in data:
        raise HTTPException(status_code=404, detail=f"CEP {cep} não encontrado.")

    return data.get("localidade", ""), data.get("uf", "")


async def geocode(cidade: str, uf: str, client: httpx.AsyncClient) -> tuple[float, float]:
    from urllib.parse import quote
    query = quote(f"{cidade}, {uf}, Brasil")
    url = (
        f"https://geocoding-api.open-meteo.com/v1/search"
        f"?name={query}&count=1&language=pt&format=json"
    )
    resp = await client.get(url, timeout=10)
    if resp.status_code != 200:
        raise HTTPException(status_code=502, detail="Erro ao geocodificar localização.")

    results = resp.json().get("results")
    if not results:
        raise HTTPException(status_code=404, detail=f"Localização '{cidade}, {uf}' não encontrada.")

    return results[0]["latitude"], results[0]["longitude"]


async def get_weather(lat: float, lon: float, client: httpx.AsyncClient) -> tuple[float, int]:
    url = (
        f"https://api.open-meteo.com/v1/forecast"
        f"?latitude={lat}&longitude={lon}"
        f"&current=temperature_2m,precipitation_probability"
        f"&timezone=America%2FSao_Paulo"
    )
    resp = await client.get(url, timeout=10)
    if resp.status_code != 200:
        raise HTTPException(status_code=502, detail="Erro ao obter dados meteorológicos.")

    current = resp.json().get("current", {})
    temp = current.get("temperature_2m")
    rain = current.get("precipitation_probability")

    if temp is None or rain is None:
        raise HTTPException(status_code=502, detail="Dados meteorológicos indisponíveis.")

    return float(temp), int(rain)


async def get_alerts(cidade: str, uf: str, client: httpx.AsyncClient) -> list[AlertModel]:
    try:
        resp = await client.get(
            "https://apiprevmet3.inmet.gov.br/avisos/ativos", timeout=10
        )
        data = resp.json()
    except Exception:
        return []

    cidade_norm = _normalize(cidade)
    uf_upper = uf.upper()
    matched: list[AlertModel] = []

    for period_key in ("hoje", "futuro"):
        for alert in data.get(period_key, []):
            municipios_raw = alert.get("municipios", "")
            for entry in municipios_raw.split(","):
                entry = entry.strip()
                location = entry[: entry.index(" (")] if " (" in entry else entry
                if " - " in location:
                    parts = location.split(" - ")
                    mun_name = parts[0].strip()
                    mun_uf = parts[-1].strip().upper()
                else:
                    mun_name = location.strip()
                    mun_uf = ""

                if _normalize(mun_name) == cidade_norm and mun_uf == uf_upper:
                    matched.append(AlertModel(
                        descricao=alert.get("descricao") or alert.get("titulo") or "Alerta meteorológico",
                        severidade=alert.get("nivel_severidade") or alert.get("nivel") or "",
                        data_inicio=alert.get("data_inicio", ""),
                        hora_inicio=alert.get("hora_inicio", ""),
                        data_fim=alert.get("data_fim", ""),
                        hora_fim=alert.get("hora_fim", ""),
                        instrucoes=alert.get("instrucoes") or "",
                    ))
                    break

    return matched
