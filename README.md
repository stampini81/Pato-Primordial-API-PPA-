# Pato Primordial — API & Frontend

Este repositório contém uma API em FastAPI (Python) e um frontend em React + Vite para o desafio Pato Primordial. O objetivo é um demo local/Docker que permita ingerir registros de "patos", gerar planos e visualizar análises.

## Estrutura do repositório

- `app/` — backend FastAPI (código da API, modelos, endpoints)
- `frontend/` — React + Vite app (UI)
- `docker-compose.yml` — orquestração com serviços: db (Postgres), backend, frontend
- `requirements.txt` — dependências Python

## Requisitos

- Docker & Docker Compose (recomendado para demo completa)
- Node.js (para desenvolvimento frontend)
- Python 3.11+ (para rodar backend localmente)

## Quickstart — rodando tudo com Docker (recomendado)

1) Subir a stack (Postgres + backend + frontend):

```powershell
# na raiz do projeto
docker compose up --build -d
```

2) Verificar serviços:

```powershell
docker compose ps
docker compose logs backend --tail 200
docker compose logs frontend --tail 200
```

3) Acessos:

- Frontend (nginx): http://localhost:3000
- Backend (FastAPI / Swagger): http://localhost:8000/docs

> Observação: o `frontend` é um build estático servido por nginx (porta 3000). Se estiver desenvolvendo localmente com Vite, use os comandos na seção abaixo.

## Rodar localmente (sem Docker)

Backend (Python):

```powershell
# criar/ativar virtualenv
python -m venv .venv
& .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# DB local (SQLite) - variável para teste rápido
$env:DATABASE_URL = 'sqlite:///./data/patos.db'

# iniciar backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Se quiser usar Postgres local/contêiner, ajuste `DATABASE_URL` para a string do Postgres, por exemplo:

```powershell
$env:DATABASE_URL = 'postgresql+psycopg://patos:patos@localhost:5432/patos'
```

Frontend (desenvolvimento):

```powershell
cd frontend
npm install
npm run dev
# Acesse: http://localhost:5173
```

Frontend (build + preview estático):

```powershell
cd frontend
npm run build
npx serve -s dist -l 5173
# Acesse: http://localhost:5173
```

Se for empacotar para produção via Docker (nginx), rode:

```powershell
# na raiz
docker compose build frontend
docker compose up -d frontend
```

## Variáveis de ambiente importantes

- `DATABASE_URL` — string de conexão do SQLAlchemy (ex.: `sqlite:///./data/patos.db` ou `postgresql+psycopg://user:pass@host:5432/dbname`)
- `VITE_API_URL` — (opcional, durante build do frontend) URL da API (ex.: `http://localhost:8000`)
- `VITE_API_TOKEN` — token usado pelo frontend para chamadas autenticadas (padrão dev: `devtoken123`)

Exemplo (PowerShell) ao construir frontend apontando para backend local:

```powershell
cd frontend
$env:VITE_API_URL = 'http://localhost:8000'
$env:VITE_API_TOKEN = 'devtoken123'
npm run build
```

## API — endpoints principais

Base URL: http://localhost:8000

- GET /pato?limit=20
  - Lista patos (paginado pelo parâmetro `limit`)
  - Response: array de objetos Pato

- GET /pato/{id}
  - Retorna um pato por id
  - Response: objeto Pato

- POST /ingest
  - Ingesta um novo registro
  - Body (exemplo):

```json
{
  "id": "pato-0001",
  "peso_g": 12500,
  "altura_cm": 125.0,
  "cidade": "São Paulo",
  "pais": "BR",
  "descricao": "Pato primordial..."
}
```

- POST /pato/{id}/plan
  - Gera um plano de captura simulado para o pato
  - Response: objeto com campos de custo, risco e passos

- GET /analytics/summary
  - Retorna um resumo analítico (total, por país, top prioridades, média mutações, etc.)

Observação: endpoints que modificam/lerem dados podem requerer um token; o frontend já injeta `Authorization: Bearer <token>` quando `VITE_API_TOKEN` está presente.

### Exemplos com PowerShell (Invoke-RestMethod)

Listar patos:

```powershell
Invoke-RestMethod -Uri 'http://localhost:8000/pato?limit=20' -Headers @{ Authorization = 'Bearer devtoken123' }
```

Ingerir um pato:

```powershell
$body = @{
  id = 'pato-0001'; peso_g = 12500; altura_cm = 125; cidade = 'São Paulo'; pais = 'BR'; descricao = 'teste'
} | ConvertTo-Json
Invoke-RestMethod -Uri 'http://localhost:8000/ingest' -Method POST -Body $body -Headers @{ 'Content-Type' = 'application/json'; Authorization = 'Bearer devtoken123' }
```

Gerar plano (exemplo):

```powershell
Invoke-RestMethod -Uri 'http://localhost:8000/pato/pato-0001/plan' -Method POST -Headers @{ Authorization = 'Bearer devtoken123' }
```

## Observações sobre assets estáticos (imagem de fundo)

- O frontend carrega `inovador.png` a partir de `frontend/public/inovador.png`. Durante o build, Vite copia assets para `dist/img/`.
- Se usar o container nginx, certifique-se de reconstruir a imagem do frontend (`docker compose build frontend`) para que a versão atualizada de `dist` seja copiada para a imagem.

## Troubleshooting comum

- 404 em assets no nginx: geralmente significa que o container não foi rebuildado depois do `npm run build`. Rode `docker compose build frontend && docker compose up -d frontend`.
- Erro de DB ao rodar backend local: verifique `DATABASE_URL` e se o serviço Postgres (container) está rodando; para testes rápidos use SQLite (`sqlite:///./data/patos.db`).
- Erro de dependência psycopg: instale `psycopg2-binary` em venv se usar Postgres local sem container.

## Git — adicionar e subir

Após confirmar que os arquivos estejam corretos, você pode commitar e subir:

```powershell
git add .
git commit -m "Add README and .gitignore; prepare project for submission"
git push origin main
```

## Contribuições e próximos passos

- Implementar salvamento de planos, UI de drone/simulação, testes automáticos e documentação adicional.
- Caso queira, posso gerar um `Makefile`/scripts de auxílio para rodar localmente e empacotar a imagem final.

---

Se quiser, eu ajusto o README com comandos específicos do seu ambiente Windows (ex.: caminhos absolutos) ou adiciono um `run-dev.ps1` para automatizar os passos.

# Pato Primordial API & Frontend

Sistema completo para catalogar, analisar e planejar a captura dos Patos Primordiais (DSIN CODER CHALLENGE).

## Tecnologias Utilizadas
- **Backend:** Python 3.10+, FastAPI, SQLAlchemy, Alembic, Pydantic, structlog, Docker, Postgres
- **Frontend:** React, Docker, consumo da API via fetch/axios
- **Outros:** YAML para pesos dinâmicos, autenticação por token, dataset sintético, documentação Swagger

## Estrutura do Projeto
- `app/` — Backend FastAPI
- `frontend/` — Frontend React
- `docker-compose.yml` — Orquestração dos containers (backend, frontend, db)
- `img/primordial.png` — Imagem destaque para o frontend
- `.env` — Variáveis de ambiente (DATABASE_URL, API_TOKENS, etc)

## Como Executar
1. Instale Docker e Docker Compose
2. Configure `.env` conforme exemplo
3. Execute:
   ```
   docker compose up --build
   ```
4. Acesse:
   - Backend: http://localhost:8000
   - Documentação Swagger: http://localhost:8000/docs
   - Frontend: http://localhost:3000

## Principais Funcionalidades
### Backend
- Ingestão de dados dos drones (unidades flexíveis: m/cm/ft, g/kg/lb, m/cm/yd)
- Conversão automática de unidades
- Catalogação completa dos Patos Primordiais (localização, status, mutações, superpoderes)
- Estatísticas de risco, custo e valor científico
- Planejamento tático para captura
- Autenticação por token nos endpoints sensíveis
- Logs estruturados (JSON)
- Dataset sintético para testes

### Frontend
- Visual steampunk inspirado na saga Primordial Duck
- Listagem, cadastro e análise dos Patos Primordiais
- Consulta de estatísticas e plano de captura
- Upload e exibição da imagem primordial.png
- Interface responsiva e intuitiva

## Endpoints Principais (Backend)
- `POST /ingest` — Recebe JSON do drone e grava/atualiza o pato
- `GET /pato/{id}` — Retorna registro normalizado e métricas
- `GET /pato?sort=prioridade&limit=20` — Lista priorizados (filtros: status, país)
- `POST /pato/{id}/plan` — Devolve plano tático
- `GET /analytics/summary` — Estatísticas agregadas

## Exemplo de JSON (POST /ingest)
```json
{
  "drone_serial": "DR-2025-0001",
  "drone_brand": "AeroScan",
  "drone_manufacturer": "AeroWorks Inc.",
  "drone_country": "US",
  "pato": {
    "id": "PATO-00001",
    "altura": {"value": 2.1, "unit": "m"},
    "peso": {"value": 1200, "unit": "g"},
    "local": {
      "city": "Manaus",
      "country": "BR",
      "latitude": -3.10194,
      "longitude": -60.025,
      "precision": {"value": 5, "unit": "m"}
    },
    "status": "transe",
    "batimentos_bpm": 95,
    "mutacoes": 23,
    "superpoder": {
      "nome": "Tempestade Elétrica",
      "descricao": "descargas",
      "classificacao": "bélico"
    }
  },
  "timestamp": "2025-10-25T18:12:00Z"
}
```

## Autenticação
- Envie o token via header: `Authorization: Bearer <token>`
- Configure os tokens válidos em `.env` (API_TOKENS)

## Observações do Desafio
- Não é obrigatório front-end, mas o projeto inclui interface React para facilitar testes e visualização.
- O backend pode ser testado via Swagger UI ou scripts/curl.
- O frontend consome a API e exibe dados, estatísticas e imagens dos Patos Primordiais.

---
**Equipe:**
- Dev: Leandro da Silva Stampini
- Documentação: Leandro da Silva Stampini
- Torcida: Leandro da Silva Stampini

**Tecnologias:** Python, FastAPI, React, Docker, Postgres, Alembic, Pydantic, structlog, YAML

**Imagem:** `img/primordial.png`

**Desafio:** DSIN CODER — O Enigma dos Patos Primordiais
