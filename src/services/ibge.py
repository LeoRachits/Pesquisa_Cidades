"""
Servico de integracao com Brasil API - IBGE
Responsavel por listar municipios por estado (UF)
"""
import httpx

BRASIL_API_BASE = "https://brasilapi.com.br/api"


async def listar_municipios_por_uf(sigla_uf: str) -> list[dict]:
    """
    Busca lista de municipios de um estado via Brasil API (IBGE).
    Retorna lista de dicts com chave 'nome'.
    Lanca httpx.HTTPError em caso de falha na API externa.
    """
    url = f"{BRASIL_API_BASE}/ibge/municipios/v1/{sigla_uf.upper()}?providers=dados-abertos-br,gov,wikipedia"
    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.get(url)
        if response.status_code == 404:
            return []
        response.raise_for_status()
        data = response.json()
        return [{"nome": city["nome"]} for city in data]
