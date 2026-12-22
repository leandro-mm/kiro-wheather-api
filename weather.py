#!/usr/bin/env python3
"""
weather.py - Temperatura atual, chance de chuva e alertas meteorológicos
            para um CEP brasileiro.

Uso:
    python weather.py 01310-100
    python weather.py 01310100
"""

import sys
import json
import urllib.request
import urllib.error
import urllib.parse
from datetime import datetime, timezone


def fetch_json(url):
    try:
        with urllib.request.urlopen(url, timeout=10) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        print(f"Erro HTTP ao acessar {url}: {e.code} {e.reason}")
        sys.exit(1)
    except urllib.error.URLError as e:
        print(f"Erro de conexão: {e.reason}")
        sys.exit(1)


def lookup_cep(cep):
    """Converte CEP em cidade e UF via ViaCEP."""
    cep_digits = cep.replace("-", "").strip()
    if len(cep_digits) != 8 or not cep_digits.isdigit():
        print(f"CEP inválido: '{cep}'. Use o formato 12345-678 ou 12345678.")
        sys.exit(1)

    url = f"https://viacep.com.br/ws/{cep_digits}/json/"
    data = fetch_json(url)

    if "erro" in data:
        print(f"CEP {cep} não encontrado.")
        sys.exit(1)

    cidade = data.get("localidade", "")
    uf = data.get("uf", "")
    return cidade, uf


def geocode(cidade, uf):
    """Converte cidade/UF em latitude e longitude via Open-Meteo Geocoding."""
    query = urllib.parse.quote(f"{cidade}, {uf}, Brasil")
    url = (
        f"https://geocoding-api.open-meteo.com/v1/search"
        f"?name={query}&count=1&language=pt&format=json"
    )
    data = fetch_json(url)

    results = data.get("results")
    if not results:
        print(f"Não foi possível geocodificar '{cidade}, {uf}'.")
        sys.exit(1)

    lat = results[0]["latitude"]
    lon = results[0]["longitude"]
    return lat, lon


def get_weather(lat, lon):
    """Busca temperatura atual e precipitação via Open-Meteo Weather."""
    url = (
        f"https://api.open-meteo.com/v1/forecast"
        f"?latitude={lat}&longitude={lon}"
        f"&current=temperature_2m,precipitation_probability"
        f"&timezone=America%2FSao_Paulo"
    )
    data = fetch_json(url)

    current = data.get("current", {})
    temp = current.get("temperature_2m")
    rain_chance = current.get("precipitation_probability")

    if temp is None or rain_chance is None:
        print("Dados meteorológicos indisponíveis para esta localização.")
        sys.exit(1)

    return temp, rain_chance


def normalize(text):
    """Remove acentos e converte para minúsculas para comparação robusta."""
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


def get_alerts(cidade, uf):
    """
    Busca alertas ativos do INMET e filtra os que afetam a cidade informada.
    Retorna lista de dicts com descrição, severidade e período.
    """
    url = "https://apiprevmet3.inmet.gov.br/avisos/ativos"
    try:
        data = fetch_json(url)
    except SystemExit:
        # Alertas são informativos; se a API falhar, continua sem eles.
        return []

    cidade_norm = normalize(cidade)
    uf_upper = uf.upper()
    matched = []

    # A resposta tem as chaves "hoje" e "futuro"
    for period_key in ("hoje", "futuro"):
        for alert in data.get(period_key, []):
            municipios_raw = alert.get("municipios", "")
            # Cada entrada tem o formato "Nome - UF (código_ibge)"
            for entry in municipios_raw.split(","):
                entry = entry.strip()
                # Extrai a parte antes do código IBGE
                if " (" in entry:
                    location = entry[: entry.index(" (")]
                else:
                    location = entry

                # Formato: "Nome Do Município - UF"
                if " - " in location:
                    parts = location.split(" - ")
                    mun_name = parts[0].strip()
                    mun_uf = parts[-1].strip().upper()
                else:
                    mun_name = location.strip()
                    mun_uf = ""

                if normalize(mun_name) == cidade_norm and mun_uf == uf_upper:
                    matched.append({
                        "descricao": alert.get("descricao") or alert.get("titulo") or "Alerta meteorológico",
                        "severidade": alert.get("nivel_severidade") or alert.get("nivel") or "",
                        "data_inicio": alert.get("data_inicio", ""),
                        "hora_inicio": alert.get("hora_inicio", ""),
                        "data_fim": alert.get("data_fim", ""),
                        "hora_fim": alert.get("hora_fim", ""),
                        "instrucoes": alert.get("instrucoes") or "",
                    })
                    break  # Já encontrou esta cidade neste alerta; vai para o próximo

    return matched


def format_date(iso_date, hora):
    """Formata data ISO + hora string para exibição legível."""
    if not iso_date:
        return ""
    try:
        dt = datetime.fromisoformat(iso_date.replace("Z", "+00:00"))
        date_str = dt.strftime("%d/%m/%Y")
    except ValueError:
        date_str = iso_date[:10]
    return f"{date_str} {hora}".strip()


def main():
    if len(sys.argv) != 2:
        print("Uso: python weather.py <CEP>")
        print("Exemplo: python weather.py 01310-100")
        sys.exit(1)

    cep = sys.argv[1]

    cidade, uf = lookup_cep(cep)
    lat, lon = geocode(cidade, uf)
    temp, rain_chance = get_weather(lat, lon)
    alerts = get_alerts(cidade, uf)

    print(f"Localização    : {cidade}, {uf} (CEP {cep})")
    print(f"Temperatura    : {temp} °C")
    print(f"Chance de chuva: {rain_chance}%")

    if alerts:
        print(f"\nAlertas do INMET ({len(alerts)} ativo(s)):")
        for i, alert in enumerate(alerts, start=1):
            print(f"\n  [{i}] {alert['descricao']}")
            if alert["severidade"]:
                print(f"      Severidade : {alert['severidade']}")
            inicio = format_date(alert["data_inicio"], alert["hora_inicio"])
            fim = format_date(alert["data_fim"], alert["hora_fim"])
            if inicio:
                print(f"      Início     : {inicio}")
            if fim:
                print(f"      Fim        : {fim}")
            if alert["instrucoes"]:
                print(f"      Instruções : {alert['instrucoes']}")
    else:
        print("\nNenhum alerta meteorológico ativo para esta localização.")


if __name__ == "__main__":
    main()
