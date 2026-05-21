"""
Servico de integracao com Open-Meteo
Geocoding pelo nome da cidade + dados de temperatura
"""
import httpx

GEOCODING_BASE = "https://geocoding-api.open-meteo.com/v1"
FORECAST_BASE = "https://api.open-meteo.com/v1"

WMO_DESCRICAO = {
    0: "Ceu limpo", 1: "Principalmente limpo", 2: "Parcialmente nublado",
    3: "Nublado", 45: "Neblina", 48: "Neblina com gelo",
    51: "Garoa fraca", 53: "Garoa moderada", 55: "Garoa intensa",
    61: "Chuva fraca", 63: "Chuva moderada", 65: "Chuva intensa",
    80: "Pancadas fracas", 81: "Pancadas moderadas", 82: "Pancadas fortes",
    95: "Tempestade", 96: "Tempestade com granizo", 99: "Tempestade intensa",
}


async def buscar_coordenadas(nome_cidade: str) -> dict | None:
    """
    Busca latitude e longitude de uma cidade brasileira via Open-Meteo Geocoding.
    """
    url = (
        f"{GEOCODING_BASE}/search"
        f"?name={nome_cidade}&count=1&language=pt&countryCode=BR"
    )
    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.get(url)
        if response.status_code != 200:
            return None
        data = response.json()
        results = data.get("results")
        if not results:
            return None
        r = results[0]
        return {
            "latitude": r["latitude"],
            "longitude": r["longitude"],
            "nome": r.get("name", nome_cidade),
            "estado": r.get("admin1", "N/A"),
        }


async def buscar_clima(latitude: float, longitude: float) -> dict | None:
    """
    Busca temperatura minima, maxima e condicao via Open-Meteo Forecast.
    """
    url = (
        f"{FORECAST_BASE}/forecast"
        f"?latitude={latitude}&longitude={longitude}"
        f"&daily=temperature_2m_max,temperature_2m_min,weathercode"
        f"&timezone=America%2FSao_Paulo&forecast_days=1"
    )
    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.get(url)
        if response.status_code != 200:
            return None
        data = response.json()
        daily = data.get("daily", {})
        temp_max = (daily.get("temperature_2m_max") or [None])[0]
        temp_min = (daily.get("temperature_2m_min") or [None])[0]
        wmo = (daily.get("weathercode") or [0])[0]
        return {
            "temperatura_min": temp_min,
            "temperatura_max": temp_max,
            "condicao": WMO_DESCRICAO.get(wmo, "Condicao desconhecida"),
        }
