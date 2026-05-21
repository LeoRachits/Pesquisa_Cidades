"""
Servico de integracao com Brasil API - CPTEC
Responsavel por buscar cidade por nome e obter dados climaticos
"""
import httpx

BRASIL_API_BASE = "https://brasilapi.com.br/api"


async def buscar_cidade(nome: str) -> dict | None:
    """
    Busca cidade pelo nome via CPTEC.
    Retorna dict com id, nome, estado, latitude, longitude
    ou None se nao encontrada.
    """
    url = f"{BRASIL_API_BASE}/cptec/v1/cidade/{nome}"
    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.get(url)
        if response.status_code == 404:
            return None
        response.raise_for_status()
        data = response.json()
        if not data:
            return None
        # API retorna lista; pega o primeiro resultado
        cidade = data[0] if isinstance(data, list) else data
        return cidade


async def buscar_clima_cptec(cidade_id: int) -> dict | None:
    """
    Busca previsao do tempo para os proximos dias pelo ID da cidade no CPTEC.
    Retorna dict com dados do clima ou None em caso de falha.
    """
    url = f"{BRASIL_API_BASE}/cptec/v1/clima/previsao/{cidade_id}"
    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.get(url)
        if response.status_code != 200:
            return None
        data = response.json()
        return data
