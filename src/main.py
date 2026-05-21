"""
Pesquisa Cidades API - v1.0.0
API REST de agregacao de dados climaticos e geograficos de cidades brasileiras.
"""
from datetime import datetime, timezone
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
import httpx

from src.services.cptec import buscar_cidade
from src.services.ibge import listar_municipios_por_uf
from src.services.meteo import buscar_coordenadas, buscar_clima

app = FastAPI(
    title="Pesquisa Cidades API",
    description="API de agregacao de dados climaticos e geograficos de cidades brasileiras.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def timestamp_agora() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


@app.get("/api/v1/health", tags=["Health"])
async def health_check():
    return {"status": "healthy", "versao": "1.0.0", "timestamp": timestamp_agora()}


@app.get("/api/v1/clima/{nome_cidade}", tags=["Clima"])
async def get_clima_cidade(nome_cidade: str):
    nome_limpo = nome_cidade.strip()
    if len(nome_limpo) < 2:
        raise HTTPException(status_code=400, detail={
            "erro": True, "codigo": "NOME_INVALIDO",
            "mensagem": "O nome da cidade deve conter pelo menos 2 caracteres",
            "nome_informado": nome_cidade,
        })

    # Busca cidade no CPTEC (nome + estado)
    try:
        cidade = await buscar_cidade(nome_limpo)
    except httpx.HTTPError:
        raise HTTPException(status_code=503, detail={
            "erro": True, "codigo": "SERVICO_EXTERNO_INDISPONIVEL",
            "mensagem": "Nao foi possivel obter dados do servico externo. Tente novamente em alguns instantes",
            "servico": "CPTEC",
        })

    if not cidade:
        raise HTTPException(status_code=404, detail={
            "erro": True, "codigo": "CIDADE_NAO_ENCONTRADA",
            "mensagem": "Nenhuma cidade encontrada com o nome informado",
            "nome_informado": nome_cidade,
        })

    # Busca coordenadas via Open-Meteo Geocoding
    try:
        geo = await buscar_coordenadas(nome_limpo)
    except httpx.HTTPError:
        geo = None

    if not geo:
        raise HTTPException(status_code=503, detail={
            "erro": True, "codigo": "SERVICO_EXTERNO_INDISPONIVEL",
            "mensagem": "Nao foi possivel obter coordenadas da cidade. Tente novamente em alguns instantes",
            "servico": "Open-Meteo Geocoding",
        })

    # Busca dados climaticos via Open-Meteo Forecast
    try:
        clima = await buscar_clima(geo["latitude"], geo["longitude"])
    except httpx.HTTPError:
        clima = None

    if not clima:
        raise HTTPException(status_code=503, detail={
            "erro": True, "codigo": "SERVICO_EXTERNO_INDISPONIVEL",
            "mensagem": "Nao foi possivel obter dados climaticos. Tente novamente em alguns instantes",
            "servico": "Open-Meteo",
        })

    return {
        "nome": cidade.get("nome", nome_limpo),
        "estado": cidade.get("estado", geo.get("estado", "N/A")),
        "clima": {
            "temperatura_min": clima["temperatura_min"],
            "temperatura_max": clima["temperatura_max"],
            "condicao": clima["condicao"],
            "unidades": {"temperatura": "degC"},
        },
        "consultado_em": timestamp_agora(),
    }


@app.get("/api/v1/cidades/{sigla_uf}", tags=["Cidades"])
async def get_cidades_por_uf(
    sigla_uf: str,
    limite: int = Query(default=10, ge=1, le=100),
):
    sigla_limpa = sigla_uf.strip()
    if len(sigla_limpa) != 2 or not sigla_limpa.isalpha():
        raise HTTPException(status_code=400, detail={
            "erro": True, "codigo": "SIGLA_UF_INVALIDA",
            "mensagem": "A sigla do estado deve conter exatamente 2 letras",
            "sigla_uf_informada": sigla_uf,
        })

    try:
        municipios = await listar_municipios_por_uf(sigla_limpa)
    except httpx.HTTPError:
        raise HTTPException(status_code=503, detail={
            "erro": True, "codigo": "SERVICO_EXTERNO_INDISPONIVEL",
            "mensagem": "Nao foi possivel obter dados do servico externo. Tente novamente em alguns instantes",
            "servico": "IBGE",
        })

    if not municipios:
        raise HTTPException(status_code=404, detail={
            "erro": True, "codigo": "UF_NAO_ENCONTRADA",
            "mensagem": "Estado com a sigla informada nao foi encontrado",
            "sigla_uf_informada": sigla_uf,
        })

    cidades_limitadas = municipios[:limite]
    return {
        "uf": sigla_limpa.upper(),
        "quantidade_retornada": len(cidades_limitadas),
        "cidades": cidades_limitadas,
        "consultado_em": timestamp_agora(),
    }
