# Pesquisa Cidades API

API REST de agregacao de dados climaticos e geograficos de cidades brasileiras.

## Descricao

Esta API integra multiplas APIs publicas para fornecer informacoes combinadas sobre cidades brasileiras, incluindo dados geograficos (IBGE) e climaticos (CPTEC / Open-Meteo).

## Tecnologias

- **Python 3.10+**
- **FastAPI** - framework web
- **Uvicorn** - servidor ASGI
- **httpx** - cliente HTTP assincrono
- **pytest** - testes automatizados

## Pre-requisitos

- Python 3.10 ou superior instalado
- pip atualizado

## Instalacao e Execucao

`ash
# 1. Clone o repositorio
git clone https://github.com/LeoRachits/Pesquisa_Cidades.git
cd Pesquisa_Cidades

# 2. Crie e ative o ambiente virtual
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate

# 3. Instale as dependencias
pip install -r requirements.txt

# 4. Inicie o servidor
uvicorn src.main:app --host 0.0.0.0 --port 3000 --reload
``.

A API estara disponivel em: http://localhost:3000

Documentacao automatica Swagger: http://localhost:3000/docs

## Endpoints

### Health Check
``.
GET /api/v1/health
``.

### Dados climaticos de uma cidade
``.
GET /api/v1/clima/{nome_cidade}
``.
Exemplo: GET /api/v1/clima/Fortaleza

### Listagem de cidades por estado
``.
GET /api/v1/cidades/{sigla_uf}?limite=10
``.
Exemplo: GET /api/v1/cidades/CE?limite=5

## Executar Testes

`ash
pytest tests/ -v
``.

## Cidades para Teste

| Cidade | UF |
|---|---|
| Fortaleza | CE |
| Sao Paulo | SP |
| Rio de Janeiro | RJ |
| Brasilia | DF |
| Salvador | BA |
| Belo Horizonte | MG |
| Curitiba | PR |
| Manaus | AM |

## APIs Externas Utilizadas

| API | Uso |
|---|---|
| [Brasil API - CPTEC](https://brasilapi.com.br/docs#tag/CPTEC) | Busca de cidade por nome |
| [Brasil API - IBGE](https://brasilapi.com.br/docs#tag/IBGE) | Listagem de municipios por estado |
| [Open-Meteo](https://open-meteo.com/en/docs) | Geocoding e dados climaticos por coordenada |

## Estrutura do Repositorio

``.
/
+-- README.md
+-- INTEGRANTES.md
+-- requirements.txt
+-- src/
|   +-- main.py
|   +-- services/
|       +-- cptec.py
|       +-- ibge.py
|       +-- meteo.py
+-- tests/
|   +-- test_clima.py
|   +-- test_cidades.py
+-- docs/
    +-- postman_collection.json
``.

## Integrantes

| Nome Completo | Matricula | Papel |
|---|---|---|
| Sidney de Jesus Felix de Freitas | 2323783 | Desenvolvedor Backend |
| Leandro Goncalves Nascimento | 2326350 | Desenvolvedor Backend |