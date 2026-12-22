<<<<<<< HEAD
# Weather CEP 🌤️

Consulta temperatura atual, chance de chuva e alertas meteorológicos do INMET para qualquer CEP brasileiro. Disponível como script de linha de comando, API REST e aplicação web.

> **Este projeto foi gerado inteiramente via prompt utilizando o [Kiro](https://kiro.dev)**, o assistente de IA da AWS para desenvolvimento de software — sem escrever uma linha de código manualmente.

---

## O que o projeto faz

Dado um CEP brasileiro, o sistema:

1. Consulta o **ViaCEP** para obter cidade e estado
2. Consulta a **Open-Meteo Geocoding API** para converter cidade em coordenadas geográficas
3. Consulta a **Open-Meteo Weather API** para obter temperatura atual e chance de chuva
4. Consulta a **API pública do INMET** (`apiprevmet3.inmet.gov.br/avisos/ativos`) para listar alertas meteorológicos ativos na cidade (chuvas intensas, vendavais, ondas de calor, etc.)

Todas as APIs utilizadas são **gratuitas e não exigem cadastro ou chave de acesso**.

---

## Estrutura do projeto

```
.
├── weather.py                  # Script standalone de linha de comando
├── docker-compose.yml          # Orquestração dos dois serviços
│
├── backend/                    # API REST (FastAPI + Python)
│   ├── Dockerfile
│   ├── requirements.txt
│   └── app/
│       ├── main.py             # Inicialização do FastAPI e CORS
│       ├── router.py           # Endpoints da API
│       ├── services.py         # Lógica de negócio (ViaCEP, geocode, INMET)
│       └── schemas.py          # Modelos Pydantic (request/response)
│
└── frontend/                   # Aplicação web (Angular 22 + Angular Material)
    ├── Dockerfile              # Build multi-stage: Node → nginx
    ├── nginx.conf              # Serve o Angular e faz proxy para /api/
    ├── angular.json
    ├── package.json
    ├── tsconfig.json
    └── src/
        ├── index.html
        ├── main.ts
        ├── styles.scss         # Estilos globais e classes de alerta coloridas
        └── app/
            ├── app.component.ts/html/scss   # Componente principal
            ├── app.config.ts
            ├── app.routes.ts
            ├── models/
            │   └── weather.model.ts         # Interfaces TypeScript
            └── services/
                └── weather.service.ts       # Comunicação com a API
```

---

## Tecnologias utilizadas

| Camada | Tecnologia |
|--------|-----------|
| Script CLI | Python 3 (stdlib apenas, sem dependências externas) |
| Backend | Python 3.12, FastAPI, Uvicorn, httpx |
| Frontend | Angular 22, Angular Material, TypeScript |
| Servidor web | nginx 1.27 (serve o frontend e faz proxy para o backend) |
| Containerização | Docker, Docker Compose |

---

## APIs externas

| API | Uso | Autenticação |
|-----|-----|-------------|
| [ViaCEP](https://viacep.com.br) | CEP → cidade/UF | Nenhuma |
| [Open-Meteo Geocoding](https://open-meteo.com/en/docs/geocoding-api) | Cidade → lat/lon | Nenhuma |
| [Open-Meteo Weather](https://open-meteo.com) | Temperatura e chance de chuva | Nenhuma |
| [INMET Alertas](https://apiprevmet3.inmet.gov.br/avisos/ativos) | Alertas meteorológicos ativos | Nenhuma |

---

## Como executar

### Opção 1 — Script de linha de comando

Requer apenas Python 3 instalado. Não precisa instalar nenhuma dependência.

```bash
python weather.py 01310-100
```

Saída esperada:

```
Localização    : São Paulo, SP (CEP 01310-100)
Temperatura    : 27.1 °C
Chance de chuva: 40%

Alertas do INMET (1 ativo(s)):

  [1] Chuvas intensas
      Severidade : Laranja
      Início     : 22/12/2026 09:00
      Fim        : 22/12/2026 23:59
      Instruções : Não se abrigue debaixo de árvores.
```

---

### Opção 2 — Docker Compose (recomendado)

Sobe o backend e o frontend com um único comando.

**Pré-requisitos:** Docker e Docker Compose instalados.

```bash
docker compose up --build
```

| Serviço | URL |
|---------|-----|
| Aplicação web | http://localhost:4200 |
| API REST | http://localhost:8000 |
| Documentação interativa (Swagger) | http://localhost:8000/docs |

Para parar:

```bash
docker compose down
```

---

### Opção 3 — Execução local (sem Docker)

#### Backend

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

A API ficará disponível em `http://localhost:8000`.

#### Frontend

Requer Node.js 20+ e Angular CLI 22.

```bash
npm install -g @angular/cli@22

cd frontend
npm install
ng serve
```

A aplicação ficará disponível em `http://localhost:4200`.

> Em execução local, o frontend chama `/api/...` como URL relativa. Para que isso funcione sem o nginx (que faz o proxy no Docker), altere `apiBase` em `frontend/src/app/services/weather.service.ts` para `http://localhost:8000/api` durante o desenvolvimento local.

---

## Endpoint da API

```
GET /api/weather/{cep}
```

**Exemplo de resposta:**

```json
{
  "cep": "01310-100",
  "cidade": "São Paulo",
  "uf": "SP",
  "temperatura": 27.1,
  "chance_chuva": 40,
  "alertas": [
    {
      "descricao": "Chuvas intensas",
      "severidade": "Laranja",
      "data_inicio": "2026-12-22T00:00:00.000Z",
      "hora_inicio": "09:00",
      "data_fim": "2026-12-22T00:00:00.000Z",
      "hora_fim": "23:59",
      "instrucoes": "Não se abrigue debaixo de árvores."
    }
  ]
}
```

---

## Interface web

A aplicação exibe temperatura, chance de chuva e alertas com cores indicando a severidade:

| Cor | Severidade |
|-----|-----------|
| 🟢 Verde | Fraco / sem classificação |
| 🟡 Amarelo | Moderado |
| 🟠 Laranja | Severo |
| 🔴 Vermelho | Extremo |

---

## Arquitetura Docker

```
Navegador
    │
    ▼
nginx:80 (frontend)
    ├── /           → arquivos estáticos do Angular
    └── /api/       → proxy reverso → backend:8000 (FastAPI)
```

O nginx resolve o nome `backend` pela rede interna do Docker Compose, sem expor o endereço do container ao navegador.

---

## Feito com Kiro

Este projeto foi criado do zero via conversação com o **[Kiro](https://kiro.dev)**, assistente de IA da AWS voltado para desenvolvimento de software. Desde a escolha das APIs até a geração de todos os arquivos de código, configuração Docker e este README, tudo foi produzido através de prompts em linguagem natural — sem edição manual de código.
=======
# kiro-wheather-api
Projeto criado utilizando IDE Kiro que emprega tecnologia de IA para desenvolvimento de software
>>>>>>> origin/main
