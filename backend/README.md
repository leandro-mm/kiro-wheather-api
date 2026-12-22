# Weather CEP — Backend (FastAPI)

## Requisitos
- Python 3.11+

## Instalação

```bash
cd backend
pip install -r requirements.txt
```

## Executar

```bash
uvicorn app.main:app --reload
```

A API ficará disponível em `http://localhost:8000`.

## Endpoints

| Método | Rota | Descrição |
|--------|------|-----------|
| GET | `/api/weather/{cep}` | Retorna temperatura, chance de chuva e alertas INMET |
| GET | `/health` | Health check |
| GET | `/docs` | Swagger UI (documentação interativa) |

## Exemplo

```
GET http://localhost:8000/api/weather/01310-100
```

```json
{
  "cep": "01310-100",
  "cidade": "São Paulo",
  "uf": "SP",
  "temperatura": 27.1,
  "chance_chuva": 40,
  "alertas": []
}
```
