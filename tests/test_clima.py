"""
Testes automatizados para o endpoint GET /api/v1/clima/{nome_cidade}
"""
import pytest
from fastapi.testclient import TestClient
from src.main import app

client = TestClient(app)


def test_clima_cidade_valida_fortaleza():
    """Deve retornar HTTP 200 com dados climaticos para Fortaleza."""
    response = client.get("/api/v1/clima/Fortaleza")
    assert response.status_code == 200
    data = response.json()
    assert "nome" in data
    assert "estado" in data
    assert "clima" in data
    assert "temperatura_min" in data["clima"]
    assert "temperatura_max" in data["clima"]
    assert "condicao" in data["clima"]
    assert "consultado_em" in data


def test_clima_cidade_nao_encontrada():
    """Deve retornar HTTP 404 para cidade inexistente."""
    response = client.get("/api/v1/clima/CidadeQueNaoExisteXXXYYY")
    assert response.status_code == 404
    data = response.json()
    detail = data.get("detail", data)
    assert detail["erro"] is True
    assert detail["codigo"] == "CIDADE_NAO_ENCONTRADA"


def test_clima_nome_invalido_muito_curto():
    """Deve retornar HTTP 400 para nome com menos de 2 caracteres."""
    response = client.get("/api/v1/clima/X")
    assert response.status_code == 400
    data = response.json()
    detail = data.get("detail", data)
    assert detail["erro"] is True
    assert detail["codigo"] == "NOME_INVALIDO"


def test_clima_cidade_sao_paulo():
    """Deve retornar HTTP 200 para Sao Paulo com dados validos."""
    response = client.get("/api/v1/clima/Sao Paulo")
    assert response.status_code == 200
    data = response.json()
    assert "clima" in data
