"""
Servico de integracao com Open-Meteo
Responsavel por buscar temperatura min/max via coordenadas geograficas
"""
import httpx

OPEN_METEO_BASE = "https://api.open-meteo.com/v1"

# Mapeamento de codigo WMO para descricao em portugues
WMO_DESCRICAO = {
    0: "Ceu limpo",
    1: "Principalmente limpo",
    2: "Parcialmente nublado",
    3: "Nublado",
    45: "Neblina",
    48: "Neblina com gelo",
    51: "Garoa fraca",
    53: "Garoa moderada",
    55: "Garoa intensa",
    61: "Chuva fraca",
    63: "Chuva moderada",
    65: "Chuva intensa",
    71: "Neve fraca",
    73: "Neve moderada",
    75: "Neve intensa",
    80: "Pancadas de chuva fracas",
    81: "Pancadas de chuva moderadas",
    82: "Pancadas de chuva fortes",
    95: "Tempestade",
    96: "Tempestade com granizo fraco",
    99: "Tempestade com granizo intenso",
}


async def buscar_clima(latitude: float, longitude: float) -> dict | None:
    """
    Busca temperatura minima, maxima e condicao climatica via Open-Meteo.
    Requer latitude e longitude da cidade.
    Retorna dict com temperatura_min, temperatura_max e condicao.
    """
    url = (
        f"{OPEN_METEO_BASE}/forecast"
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
        temp_max_list = daily.get("temperature_2m_max", [None])
        temp_min_list = daily.get("temperature_2m_min", [None])
        wmo_list = daily.get("weathercode", [0])

        temp_max = temp_max_list[0] if temp_max_list else None
        temp_min = temp_min_list[0] if temp_min_list else None
        wmo = wmo_list[0] if wmo_list else 0

        condicao = WMO_DESCRICAO.get(wmo, "Condicao desconhecida")

        return {
            "temperatura_min": temp_min,
            "temperatura_max": temp_max,
            "condicao": condicao,
        }
