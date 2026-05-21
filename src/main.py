"""
Pesquisa Cidades API
API REST de agregacao de dados climaticos e geograficos de cidades brasileiras.

Endpoints:
    GET /api/v1/health               - Health check
    GET /api/v1/clima/{nome_cidade}  - Dados climaticos de uma cidade
    GET /api/v1/cidades/{sigla_uf}   - Lista de cidades por estado
"""
from datetime import datetime, timezone
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
import httpx

from src.services.cptec import buscar_cidade, buscar_clima_cptec
from src.services.ibge import listar_municipios_por_uf
from src.services.meteo import buscar_clima

# ------------------------------------------------------------------------------
# Configuracao da aplicacao
# ------------------------------------------------------------------------------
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


# ------------------------------------------------------------------------------
# Endpoint 3: Health Check
# ------------------------------------------------------------------------------
@app.get("/api/v1/health", tags=["Health"])
async def health_check():
    """Verifica se a API esta operacional."""
    return {
        "status": "healthy",
        "versao": "1.0.0",
        "timestamp": timestamp_agora(),
    }


# ------------------------------------------------------------------------------
# Endpoint 1: Dados climaticos de uma cidade
# ------------------------------------------------------------------------------
@app.get("/api/v1/clima/{nome_cidade}", tags=["Clima"])
async def get_clima_cidade(nome_cidade: str):
    """
    Retorna informacoes geograficas e climaticas de uma cidade brasileira.
    O nome pode ser parcial. Coordenadas sao obtidas dinamicamente via CPTEC.
    """
    # Validacao de entrada
    nome_limpo = nome_cidade.strip()
    if len(nome_limpo) < 2:
        raise HTTPException(
            status_code=400,
            detail={
                "erro": True,
                "codigo": "NOME_INVALIDO",
                "mensagem": "O nome da cidade deve conter pelo menos 2 caracteres",
                "nome_informado": nome_cidade,
            },
        )

    # Busca cidade no CPTEC
    try:
        cidade = await buscar_cidade(nome_limpo)
    except httpx.HTTPError:
        raise HTTPException(
            status_code=503,
            detail={
                "erro": True,
                "codigo": "SERVICO_EXTERNO_INDISPONIVEL",
                "mensagem": "Nao foi possivel obter dados do servico externo. Tente novamente em alguns instantes",
                "servico": "CPTEC",
            },
        )

    if not cidade:
        raise HTTPException(
            status_code=404,
            detail={
                "erro": True,
                "codigo": "CIDADE_NAO_ENCONTRADA",
                "mensagem": "Nenhuma cidade encontrada com o nome informado",
                "nome_informado": nome_cidade,
            },
        )

    # Busca dados climaticos via Open-Meteo (coordenadas dinamicas do CPTEC)
    latitude = cidade.get("latitude")
    longitude = cidade.get("longitude")
    clima = None

    if latitude and longitude:
        try:
            clima = await buscar_clima(float(latitude), float(longitude))
        except httpx.HTTPError:
            pass  # Degradado: retorna sem dados de clima detalhados

    # Fallback: tenta clima via CPTEC diretamente
    if not clima:
        cidade_id = cidade.get("id")
        if cidade_id:
            try:
                cptec_clima = await buscar_clima_cptec(cidade_id)
                if cptec_clima and cptec_clima.get("clima"):
                    primeiro = cptec_clima["clima"][0]
                    clima = {
                        "temperatura_min": primeiro.get("temp_min"),
                        "temperatura_max": primeiro.get("temp_max"),
                        "condicao": primeiro.get("resumo", "N/A"),
                    }
            except httpx.HTTPError:
                pass

    if not clima:
        raise HTTPException(
            status_code=503,
            detail={
                "erro": True,
                "codigo": "SERVICO_EXTERNO_INDISPONIVEL",
                "mensagem": "Nao foi possivel obter dados climaticos. Tente novamente em alguns instantes",
                "servico": "Open-Meteo",
            },
        )

    return {
        "nome": cidade.get("nome", nome_limpo),
        "estado": cidade.get("estado", "N/A"),
        "clima": {
            "temperatura_min": clima["temperatura_min"],
            "temperatura_max": clima["temperatura_max"],
            "condicao": clima["condicao"],
            "unidades": {"temperatura": "degC"},
        },
        "consultado_em": timestamp_agora(),
    }


# ------------------------------------------------------------------------------
# Endpoint 2: Listagem de cidades por estado
# ------------------------------------------------------------------------------
@app.get("/api/v1/cidades/{sigla_uf}", tags=["Cidades"])
async def get_cidades_por_uf(
    sigla_uf: str,
    limite: int = Query(default=10, ge=1, le=100, description="Quantidade maxima de cidades (1-100)"),
):
    """
    Retorna lista de municipios de um estado brasileiro pela sigla UF.
    """
    # Validacao da sigla UF
    sigla_limpa = sigla_uf.strip()
    if len(sigla_limpa) != 2 or not sigla_limpa.isalpha():
        raise HTTPException(
            status_code=400,
            detail={
                "erro": True,
                "codigo": "SIGLA_UF_INVALIDA",
                "mensagem": "A sigla do estado deve conter exatamente 2 letras",
                "sigla_uf_informada": sigla_uf,
            },
        )

    # Busca municipios via Brasil API (IBGE)
    try:
        municipios = await listar_municipios_por_uf(sigla_limpa)
    except httpx.HTTPError:
        raise HTTPException(
            status_code=503,
            detail={
                "erro": True,
                "codigo": "SERVICO_EXTERNO_INDISPONIVEL",
                "mensagem": "Nao foi possivel obter dados do servico externo. Tente novamente em alguns instantes",
                "servico": "IBGE",
            },
        )

    if not municipios:
        raise HTTPException(
            status_code=404,
            detail={
                "erro": True,
                "codigo": "UF_NAO_ENCONTRADA",
                "mensagem": "Estado com a sigla informada nao foi encontrado",
                "sigla_uf_informada": sigla_uf,
            },
        )

    cidades_limitadas = municipios[:limite]

    return {
        "uf": sigla_limpa.upper(),
        "quantidade_retornada": len(cidades_limitadas),
        "cidades": cidades_limitadas,
        "consultado_em": timestamp_agora(),
    }
