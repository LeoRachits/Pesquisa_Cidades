"""
Servico de integracao com Brasil API - CPTEC
Busca cidade por nome retornando nome e estado (UF)
"""
import httpx

BRASIL_API_BASE = "https://brasilapi.com.br/api"


async def buscar_cidade(nome: str) -> dict | None:
    """
    Busca cidade pelo nome via CPTEC.
    Retorna dict com nome e estado ou None se nao encontrada.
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
        cidade = data[0] if isinstance(data, list) else data
        return {
            "id": cidade.get("id"),
            "nome": cidade.get("nome", nome),
            "estado": cidade.get("estado", "N/A"),
        }
