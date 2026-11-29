# Desafio Técnico — Desenvolvedor(a) FullStack Júnior (Foco em Backend · Python / AI)

> 🇺🇸 English version: [README.en-us.md](README.en-us.md)

## Objetivo

Você vai construir um **gerenciador de tarefas com assistente de IA**: cada usuário faz login, gerencia as próprias tarefas por uma interface React, pode pedir a um agente de IA, em linguagem natural, que cadastre tarefas por ele, e pode pedir à IA que **avalie uma tarefa e monte um plano para executá-la**.

O foco do desafio é o **backend**. Queremos avaliar sua capacidade de construir uma API limpa, validada e bem organizada, além de integrar um agente de IA a um fluxo real do produto. O frontend é mais simples e serve para mostrar que você sabe consumir a sua própria API.

Não esperamos um sistema perfeito. Preferimos **código simples, legível e bem explicado** a muitas funcionalidades pela metade. Se não conseguir terminar algo, conte no README o que faltou e como você faria.

## Stack Tecnológica

| Camada | Tecnologias |
|---|---|
| Linguagem | Python 3.11+ (`async`/`await` e type hints) |
| Framework Web | FastAPI (rotas assíncronas, `Depends`, Swagger automático) |
| Validação | Pydantic v2 |
| IA | PydanticAI (agente + tool calling) |
| Banco de Dados | PostgreSQL + SQLAlchemy 2.0 (assíncrono) + Alembic |
| Frontend | React + TypeScript (Vite). **Next.js também é aceito** |
| Infra | Docker e Docker Compose |
| Padrões | PEP8 (ruff), código e logs em inglês, commits padronizados |

## Questionário Técnico

Responda com suas palavras, de forma curta e direta. Não existe resposta única certa: queremos entender o seu raciocínio.

### 1. Async no FastAPI

Qual a diferença entre declarar uma rota com `async def` e com `def` no FastAPI? Em que situação usar `async def` pode **piorar** a performance?

**Resposta:** async def permite executar operações assíncronas, sem bloquear o servidor enquanto aguarda tarefas como consultas ao banco ou chamadas de APIs. Já def é executada de forma síncrona, em uma thread separada pelo FastAPI. Usar async def pode piorar a performance quando executamos operações bloqueantes dentro dela, pois isso impede o processamento de outras requisições.

### 2. Fluxo do agente

Descreva, passo a passo, o que acontece desde o momento em que o usuário envia a mensagem no chat até a tarefa ser salva no banco. Onde entra a validação do Pydantic nesse fluxo?

**Resposta:** O usuário envia uma mensagem pelo frontend, que chega ao endpoint /v1/chat. O endpoint autentica o usuário, cria as dependências AgentDeps e chama agent.run(), passando a mensagem e o contexto. O agente interpreta a solicitação e, quando necessário, utiliza a tool create_task_tool para criar a tarefa. Os dados são validados pelo Pydantic por meio do schema TaskCreate, antes de serem salvos no banco. Por fim, o endpoint retorna a resposta ao frontend por meio de ChatResponse.

### 3. Contexto do assistente

Quais informações você enviou à LLM no assistente de tarefas e o que decidiu deixar de fora? Como essa escolha afeta a qualidade da resposta, o custo (tokens) e a privacidade do usuário?

**Resposta:** Enviei à LLM os dados da tarefa, como título, descrição, prioridade, status e tarefas relacionadas do mesmo usuário. Evitei enviar informações pessoais ou dados desnecessários. Isso ajuda a manter a resposta relevante, reduzir o consumo de tokens e preservar a privacidade do usuário.

### 4. Segurança com IA

Por que o `user_id` usado pela tool deve vir do contexto da requisição (`ctx.deps`) e não de um parâmetro preenchido pela LLM? O que poderia dar errado no segundo caso?

**Resposta:** O user_id deve vir de ctx.deps porque ele é obtido da autenticação do usuário. A LLM não deve controlar essa informação. Se ela pudesse preencher o user_id, poderia tentar criar ou acessar tarefas em nome de outro usuário, comprometendo o isolamento e a segurança dos dados.

### 5. Próximos passos

Se você tivesse mais uma semana, o que melhoraria ou adicionaria no projeto? Por quê?

**Resposta:** Se tivesse mais uma semana, implementaria notificações e lembretes de tarefas próximas do prazo, além de um painel com indicadores de produtividade, mostrando tarefas concluídas, pendentes e atrasadas. Isso ajudaria os usuários a acompanhar melhor suas atividades e prioridades.

## Como Executar

### Pré-requisitos

- Docker e Docker Compose
- (Opcional) Python 3.11+ e Node.js 20+ para rodar fora do Docker

### Com Docker Compose (recomendado)

```bash
cp .env.example .env
docker compose up --build
```

## Dados de demonstração (Seed)

O projeto disponibiliza um script para popular o banco de dados com usuários e tarefas de exemplo.

Para executar o seed:

```bash
docker compose exec api python -m seed.seed_data
```

### Credenciais de acesso

**Usuário 1**
- E-mail: ana@example.com
- Senha: password123

**Usuário 2**
- E-mail: bruno@example.com
- Senha: password123

Cada usuário possui três tarefas de demonstração, com diferentes status e prioridades.

O script é idempotente: pode ser executado várias vezes sem duplicar usuários ou tarefas.

> Estas credenciais são destinadas exclusivamente ao ambiente de desenvolvimento e demonstração.



| Serviço | URL |
|---|---|
| API | http://localhost:8000 |
| Swagger UI | http://localhost:8000/docs |
| ReDoc | http://localhost:8000/redoc |
| Frontend | http://localhost:5173 |
| PostgreSQL | `localhost:5433` (mude com `POSTGRES_HOST_PORT` se a porta estiver ocupada) |

Comandos úteis com os containers rodando:

```bash
docker compose exec api alembic revision --autogenerate -m "create users and tasks tables"
docker compose exec api alembic upgrade head
docker compose exec api python -m seed.seed_data
docker compose exec api pytest -v
docker compose exec api ruff check .
```

### Localmente (sem Docker para a API)

```bash
# Suba apenas o banco
docker compose up db -d

# No .env, aponte para a porta exposta:
# DATABASE_URL=postgresql+asyncpg://app:app@localhost:5433/desafio

python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt -r requirements-dev.txt

alembic upgrade head
python -m seed.seed_data
uvicorn app.main:app --reload
```

Frontend:

```bash
cd frontend
cp .env.example .env
npm install
npm run dev
```

## Estrutura do Projeto

```
app/
├── main.py                         # Entrypoint FastAPI, CORS, logging e ciclo de vida
├── config.py                       # Configurações com pydantic-settings
├── api/
│   ├── deps.py                     # Dependências: banco de dados e autenticação
│   └── v1/
│       ├── router.py               # Agregador de rotas
│       └── endpoints/
│           ├── auth.py             # Autenticação e gerenciamento de usuários
│           ├── tasks.py            # CRUD de tarefas e avaliação com IA
│           └── chat.py             # Endpoint de conversação com o agente
├── core/
│   ├── database.py                 # AsyncEngine e session factory
│   ├── security.py                 # JWT e hash de senhas
│   ├── logging.py                  # Logging estruturado
│   └── redis.py                    # Gerenciamento da conexão Redis
├── models/                         # Modelos SQLAlchemy: User e Task
├── schemas/                        # Schemas Pydantic para validação e respostas
├── repositories/                   # Acesso e persistência de dados
├── services/
│   ├── audit_service.py            # Registro de eventos de auditoria
│   ├── task_service.py             # Regras de negócio das tarefas
│   ├── task_cache_service.py       # Cache Redis das listagens de tarefas
│   └── task_assistant_service.py   # Avaliação de tarefas com IA e cache Redis
└── agent/
    ├── task_assistant.py           # Assistente de avaliação de tarefas
    ├── tools.py                    # Ferramentas disponíveis para o agente
    └── ...                         # Agente de chat, dependências e prompts

frontend/
└── src/
    ├── api/                        # Comunicação com a API (auth, tasks e chat)
    ├── pages/                      # Páginas de Login e Tarefas
    ├── components/
    │   ├── TaskForm                # Formulário de tarefas
    │   ├── TaskList                # Listagem de tarefas
    │   ├── ChatPanel               # Interface de conversação com IA
    │   └── TaskAssistantPanel      # Painel de avaliação de tarefas
    └── types.ts                    # Tipos TypeScript correspondentes aos schemas

tests/
├── conftest.py                     # Fixtures e configuração dos testes
├── test_audit.py                   # Testes de auditoria
├── test_task_cache.py              # Testes do cache de tarefas
├── test_task_assistant_cache.py    # Testes do cache das avaliações com IA
└── ...                             # Demais testes automatizados

seed/                               # Dados iniciais para desenvolvimento

docker-compose.yml                  # Orquestração dos serviços
requirements.txt                    # Dependências do backend
requirements-dev.txt                # Dependências de desenvolvimento                       
```
