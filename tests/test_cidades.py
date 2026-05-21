"""
Testes automatizados para os endpoints:
    GET /api/v1/cidades/{sigla_uf}
    GET /api/v1/health
"""
import pytest
from fastapi.testclient import TestClient
from src.main import app

client = TestClient(app)


def test_health_check():
    """Deve retornar HTTP 200 com status healthy."""
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["versao"] == "1.0.0"
    assert "timestamp" in data


def test_cidades_ceara():
    """Deve retornar lista de cidades do Ceara com HTTP 200."""
    response = client.get("/api/v1/cidades/CE")
    assert response.status_code == 200
    data = response.json()
    assert data["uf"] == "CE"
    assert "cidades" in data
    assert len(data["cidades"]) > 0
    assert "quantidade_retornada" in data


def test_cidades_limite_query_param():
    """Deve respeitar o parametro limite na listagem."""
    response = client.get("/api/v1/cidades/CE?limite=3")
    assert response.status_code == 200
    data = response.json()
    assert data["quantidade_retornada"] <= 3
    assert len(data["cidades"]) <= 3


def test_cidades_sigla_uf_invalida():
    """Deve retornar HTTP 400 para sigla com mais de 2 caracteres."""
    response = client.get("/api/v1/cidades/ceara")
    assert response.status_code == 400
    data = response.json()
    detail = data.get("detail", data)
    assert detail["erro"] is True
    assert detail["codigo"] == "SIGLA_UF_INVALIDA"


def test_cidades_uf_nao_encontrada():
    """Deve retornar HTTP 404 para sigla de estado inexistente."""
    response = client.get("/api/v1/cidades/XX")
    assert response.status_code == 404
    data = response.json()
    detail = data.get("detail", data)
    assert detail["erro"] is True
    assert detail["codigo"] == "UF_NAO_ENCONTRADA"
