# 🚀 FlowTask AI

**Gerenciamento inteligente de tarefas com Inteligência Artificial.**

O FlowTask AI é uma aplicação Full Stack que combina gerenciamento de tarefas e agentes de Inteligência Artificial para ajudar usuários a organizar suas atividades, definir prioridades e transformar objetivos em planos de execução.

A proposta é ir além de um gerenciador de tarefas tradicional: o usuário pode interagir com um assistente de IA utilizando linguagem natural para cadastrar tarefas, analisar atividades e receber sugestões de como executá-las.

## ✨ Funcionalidades

- **Autenticação de usuários:** cadastro, login e gerenciamento de sessões com JWT.
- **Gerenciamento de tarefas:** criação, edição, listagem e exclusão de tarefas.
- **Assistente de IA:** interação por linguagem natural para solicitar o cadastro de tarefas.
- **Criação inteligente:** o agente interpreta solicitações e utiliza ferramentas para cadastrar tarefas automaticamente.
- **Análise de tarefas com IA:** avaliação das atividades com sugestões e planos de execução.
- **Priorização:** organização das atividades considerando prioridade e status.
- **Isolamento de dados:** cada usuário acessa somente suas próprias tarefas.
- **Cache inteligente:** utilização do Redis para otimizar consultas e avaliações.
- **Auditoria:** registro de eventos relevantes da aplicação.

## 🤖 Inteligência Artificial

O principal diferencial do FlowTask AI é a integração de agentes inteligentes ao fluxo de gerenciamento de tarefas.

O assistente utiliza o **PydanticAI** para interpretar solicitações em linguagem natural e executar ferramentas específicas de acordo com a necessidade do usuário.

Exemplos de utilização:

**1. Criação de tarefas por linguagem natural**

O usuário pode solicitar:

> "Crie uma tarefa para estudar Python amanhã, com prioridade alta."

O agente interpreta a solicitação, identifica as informações necessárias e utiliza uma ferramenta para cadastrar a tarefa.

**2. Análise inteligente de tarefas**

O usuário pode solicitar uma análise de determinada atividade. O agente considera as informações disponíveis e apresenta sugestões e um plano de execução para ajudar na conclusão da tarefa.

## 🛠️ Tecnologias utilizadas

| Categoria | Tecnologias |
|---|---|
| Backend | Python 3.11+, FastAPI |
| Inteligência Artificial | PydanticAI, LLM e Tool Calling |
| Validação | Pydantic v2 |
| Banco de dados | PostgreSQL |
| ORM | SQLAlchemy 2.0 (Async) |
| Migrações | Alembic |
| Cache | Redis |
| Frontend | React, TypeScript e Vite |
| Autenticação | JWT |
| Testes | Pytest |
| Qualidade de código | Ruff |
| Infraestrutura | Docker e Docker Compose |

## 🏗️ Arquitetura

O projeto utiliza uma arquitetura organizada em camadas, separando responsabilidades para facilitar a manutenção e evolução da aplicação.

- **API:** gerenciamento dos endpoints e requisições.
- **Services:** implementação das regras de negócio.
- **Repositories:** comunicação com o banco de dados.
- **Models:** representação das entidades.
- **Schemas:** validação e estruturação dos dados.
- **Agent:** implementação dos agentes de IA, ferramentas e prompts.
- **Frontend:** interface de interação com o usuário e comunicação com a API.

## 🚀 Como executar o projeto

### Pré-requisitos

- Docker
- Docker Compose

### 1. Clone o repositório

```bash
git clone https://github.com/uandersoncosta/flowtask-ai.git

cd flowtask-ai
```

### 2. Configure as variáveis de ambiente

```bash
cp .env.example .env
```

Configure as variáveis necessárias no arquivo `.env`, incluindo as informações de conexão com o banco de dados e o provedor de IA.

### 3. Execute a aplicação

```bash
docker compose up --build
```

### 4. Acesse os serviços

| Serviço | Endereço |
|---|---|
| Frontend | http://localhost:5173 |
| API | http://localhost:8000 |
| Swagger | http://localhost:8000/docs |
| ReDoc | http://localhost:8000/redoc |

### 5. Popule o banco de dados

Em outro terminal, execute:

```bash
docker compose exec api python -m seed.seed_data
```

O projeto disponibiliza usuários e tarefas de demonstração para facilitar a exploração das funcionalidades.

## 🧪 Testes

Para executar os testes automatizados:

```bash
docker compose exec api pytest -v
```

Para verificar a qualidade do código:

```bash
docker compose exec api ruff check .
```

## 🎯 Objetivo do projeto

O FlowTask AI foi desenvolvido para explorar a aplicação prática de agentes de Inteligência Artificial em sistemas reais, trabalhando conceitos como:

- Desenvolvimento de APIs assíncronas com FastAPI.
- Construção e integração de agentes de IA.
- Function Calling e execução de ferramentas.
- Validação de dados com Pydantic.
- Persistência de dados com SQLAlchemy.
- Autenticação e segurança com JWT.
- Cache com Redis.
- Testes automatizados.
- Containerização e execução com Docker.

O projeto representa minha evolução no desenvolvimento Backend com Python e minha experiência prática na construção de soluções que integram Inteligência Artificial a aplicações Full Stack.

## 👨‍💻 Desenvolvedor

**Uanderson Costa**

- GitHub: [@uandersoncosta](https://github.com/uandersoncosta)
- LinkedIn: [Uanderson Costa](https://www.linkedin.com/in/uandersoncosta/)

---

⭐ Se gostou do projeto, deixe uma estrela no repositório!
