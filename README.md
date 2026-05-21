# Pesquisa Cidades API

API REST de agregaÃ§Ã£o de dados climÃ¡ticos e geogrÃ¡ficos de cidades brasileiras.

## DescriÃ§Ã£o

Esta API integra mÃºltiplas APIs pÃºblicas para fornecer informaÃ§Ãµes combinadas sobre cidades brasileiras, incluindo dados geogrÃ¡ficos (IBGE) e climÃ¡ticos (CPTEC / Open-Meteo).

## Tecnologias

- **Python 3.10+**
- **FastAPI** â€” framework web
- **Uvicorn** â€” servidor ASGI
- **httpx** â€” cliente HTTP assÃ­ncrono
- **pytest** â€” testes automatizados

## PrÃ©-requisitos

- Python 3.10 ou superior instalado
- pip atualizado

## InstalaÃ§Ã£o e ExecuÃ§Ã£o

```bash
# 1. Clone o repositÃ³rio
git clone https://github.com/LeoRachits/Pesquisa_Cidades.git
cd Pesquisa_Cidades

# 2. Crie e ative o ambiente virtual
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate

# 3. Instale as dependÃªncias
pip install -r requirements.txt

# 4. Inicie o servidor
uvicorn src.main:app --host 0.0.0.0 --port 3000 --reload
```

A API estarÃ¡ disponÃ­vel em: `http://localhost:3000`

DocumentaÃ§Ã£o automÃ¡tica Swagger: `http://localhost:3000/docs`

## Endpoints

### Health Check
```
GET /api/v1/health
```

### Dados climÃ¡ticos de uma cidade
```
GET /api/v1/clima/{nome_cidade}
```
Exemplo: `GET /api/v1/clima/Fortaleza`

### Listagem de cidades por estado
```
GET /api/v1/cidades/{sigla_uf}?limite=10
```
Exemplo: `GET /api/v1/cidades/CE?limite=5`

## Executar Testes

```bash
pytest tests/ -v
```

## APIs Externas Utilizadas

| API | Uso |
|---|---|
| [Brasil API - CPTEC](https://brasilapi.com.br/docs#tag/CPTEC) | Busca de cidade por nome e dados climÃ¡ticos |
| [Brasil API - IBGE](https://brasilapi.com.br/docs#tag/IBGE) | Listagem de municÃ­pios por estado |
| [Open-Meteo](https://open-meteo.com/en/docs) | Dados climÃ¡ticos detalhados por coordenada |

## Integrantes

| Nome Completo | MatrÃ­cula | Papel |
|---|---|---|
| Sidney de Jesus Felix de Freitas | 2323783 | Desenvolvedor Backend |
| Leandro GonÃ§alves Nascimento | 2326350 | Desenvolvedor Backend |
