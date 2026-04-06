# LeadAI — Intelligent Lead Qualification Agent

> Sistema de IA que qualifica leads de vendas B2B de forma autônoma, combinando pesquisa web, análise com RAG e scoring inteligente para direcionar cada lead ao vendedor certo.

[![Python 3.12](https://img.shields.io/badge/python-3.12-blue.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-green.svg)](https://fastapi.tiangolo.com)
[![LangChain](https://img.shields.io/badge/LangChain-0.3-orange.svg)](https://langchain.com)
[![Docker](https://img.shields.io/badge/Docker-Ready-blue.svg)](https://docker.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## Sobre o Projeto

O **LeadAI** resolve um problema real de equipes comerciais B2B: qualificar leads de forma rápida e consistente, sem depender exclusivamente do julgamento humano.

Quando um novo lead chega, o sistema automaticamente pesquisa informações sobre a empresa, cruza com a base de conhecimento interna via RAG, gera um score estruturado de 0 a 10 e encaminha para o representante de vendas adequado — tudo em menos de 3 segundos.

O projeto foi construído como um sistema de produção completo, com autenticação, rate limiting, guardrails de segurança, monitoramento de custos e deploy automatizado.

---

## Como Funciona

O fluxo de qualificação segue quatro etapas sequenciais, orquestradas por um agente LangGraph:

```
Lead chega via API
       |
  1. Research — Pesquisa web sobre a empresa + consulta ao CRM
       |
  2. Qualify  — Consulta à base de conhecimento (RAG) para buscar critérios de qualificação
       |
  3. Score    — LLM gera score estruturado com reasoning, pain points e ação recomendada
       |
  4. Route    — Direciona o lead para o canal correto (hot/warm/cold) via webhook
```

Cada etapa é um nó independente no grafo do agente, com estado compartilhado entre eles. Se algum erro ocorre em qualquer etapa, o fluxo é interrompido e o erro é registrado.

---

## Arquitetura

```
┌─────────────────────────────────────────────────────────┐
│                      FastAPI Gateway                     │
│              (Auth · Rate Limit · Guardrails)            │
└─────────────┬───────────────────────┬───────────────────┘
              │                       │
              ▼                       ▼
┌─────────────────────┐   ┌─────────────────────────┐
│   RAG Pipeline      │   │   LangGraph Agent        │
│                     │   │                           │
│  Ingestão de docs   │   │  Research → Qualify →     │
│  Chunking semântico │   │  Score → Route            │
│  Busca híbrida      │   │                           │
│  (Dense + BM25)     │   │  Tools: Web Search,       │
│  Reranking          │   │  CRM Lookup, Webhook      │
└─────────┬───────────┘   └──────────┬───────────────┘
          │                          │
          ▼                          ▼
┌─────────────────────┐   ┌───────────────────────────┐
│  Prompt Registry    │   │   Monitoring Dashboard     │
│  (Versionamento +   │   │  (Latência · Custo ·       │
│   A/B Testing)      │   │   Qualidade · Alertas)     │
└─────────────────────┘   └───────────────────────────┘
```

---

## Principais Componentes

### RAG Pipeline

O pipeline de RAG permite que o agente tome decisões baseadas em documentos internos da empresa (playbooks de vendas, critérios de qualificação, perfis de cliente ideal). Os documentos são carregados em múltiplos formatos (PDF, CSV, texto), divididos em chunks semânticos de 800 tokens com overlap de 150, e indexados no ChromaDB.

A busca utiliza uma abordagem híbrida: 60% do peso vem da busca densa (embeddings com MMR para diversidade) e 40% da busca esparsa (BM25 para correspondência lexical). Essa combinação garante que o retrieval capture tanto similaridade semântica quanto termos exatos que podem ser relevantes na qualificação.

### Agente de Qualificação

O agente é construído com LangGraph como um grafo de estados. Cada nó executa uma função específica e atualiza o estado compartilhado, permitindo que o próximo nó tenha acesso a tudo que foi coletado anteriormente.

- **Research Node** — Utiliza ferramentas (web search, CRM lookup) para coletar dados da empresa e verificar histórico de interações anteriores.
- **Qualify Node** — Consulta o RAG com uma query construída a partir dos dados de pesquisa, buscando critérios de qualificação relevantes para o perfil da empresa.
- **Score Node** — Envia todo o contexto acumulado para o LLM com structured output (Pydantic), garantindo que o score, classificação (HOT/WARM/COLD), pain points e ação recomendada sejam retornados em formato estruturado e validado.
- **Route Node** — Com base no score, direciona o lead para o canal apropriado via webhook (Slack/Teams) e atribui ao representante de vendas correto.

### API e Segurança

A API FastAPI implementa múltiplas camadas de proteção:

- **Autenticação** por API key com suporte a diferentes tiers (free/pro).
- **Rate limiting** em memória com janela deslizante de 60 segundos.
- **Guardrails de entrada** que detectam PII (CPF, CNPJ, cartão de crédito) e tentativas de prompt injection antes de processar o lead.
- **Guardrails de saída** que sanitizam a resposta do LLM, removendo qualquer PII que possa ter vazado na geração.

### Prompt Engineering

Os prompts são tratados como código: versionados em arquivos YAML, carregados por um registry central e avaliados automaticamente. O sistema suporta A/B testing entre versões de prompts usando LLM-as-judge, onde cada resposta é avaliada em accuracy, completeness e relevance. Isso permite promover novas versões com confiança.

### Monitoramento

O sistema rastreia latência, custo por requisição, tokens consumidos e score de qualidade em tempo real. Alertas são disparados automaticamente quando a latência ultrapassa 5 segundos ou o custo de uma única requisição excede $0.05. Um dashboard Streamlit apresenta essas métricas visualmente.

---

## Quick Start

### Pré-requisitos
- Python 3.12+
- Docker & Docker Compose
- OpenAI API Key

### Setup

```bash
git clone https://github.com/beltramelofelipe/leadai.git
cd leadai
cp .env.example .env  # Adicione suas API keys
```

### Rodar com Docker

```bash
docker compose up --build
```

### Testar a qualificação

```bash
curl -X POST http://localhost:8000/api/v1/qualify \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer demo-key-001" \
  -d '{
    "company_name": "TechStartup Inc",
    "contact_name": "Maria Silva",
    "contact_email": "maria@techstartup.com",
    "industry": "SaaS",
    "company_size": "50-200",
    "message": "Estamos procurando uma solução de IA para automatizar nosso atendimento ao cliente"
  }'
```

### Exemplo de resposta

```json
{
  "lead_id": "lead_abc123",
  "score": 8.5,
  "qualification": "HOT",
  "reasoning": "Empresa SaaS de médio porte com dor clara em atendimento...",
  "enrichment": {
    "company_summary": "...",
    "estimated_revenue": "R$ 5M-20M",
    "tech_stack_signals": ["AWS", "React", "Node.js"]
  },
  "recommended_action": "Agendar demo em até 24h",
  "assigned_rep": "senior_sales_01",
  "metadata": {
    "latency_ms": 1847,
    "tokens_used": 2340,
    "cost_usd": 0.0035,
    "model": "gpt-4o-mini",
    "rag_chunks_used": 4,
    "prompt_version": "qualify_v2.1"
  }
}
```

---

## Estrutura do Projeto

```
leadai/
├── src/
│   ├── api/                  # FastAPI — rotas, middleware, modelos
│   │   ├── main.py           # App principal com middleware stack
│   │   ├── routes/           # Endpoints (qualify, health, admin)
│   │   ├── middleware/       # Auth, rate limiting, guardrails
│   │   └── models/           # Request/Response schemas (Pydantic)
│   │
│   ├── agent/                # LangGraph — agente de qualificação
│   │   ├── graph.py          # Definição do grafo e compilação
│   │   ├── state.py          # Estado compartilhado entre nós
│   │   ├── nodes/            # Research, Qualify, Score, Route
│   │   └── tools/            # Web search, CRM lookup, webhook
│   │
│   ├── rag/                  # Pipeline RAG completo
│   │   ├── pipeline.py       # Ingestão, chunking, query
│   │   ├── embeddings.py     # Modelos de embedding
│   │   └── vectorstore.py    # ChromaDB management
│   │
│   ├── prompts/              # Prompt engineering
│   │   ├── registry.py       # Versionamento e gerenciamento
│   │   ├── evaluation.py     # A/B testing com LLM-as-judge
│   │   └── templates/        # Prompts versionados em YAML
│   │
│   ├── monitoring/           # Observabilidade
│   │   ├── metrics.py        # Tracking de latência, custo, qualidade
│   │   ├── dashboard.py      # Dashboard Streamlit
│   │   └── alerts.py         # Regras de alerta
│   │
│   └── config/               # Configuração centralizada
│
├── tests/                    # Testes unitários, integração e eval
├── data/                     # Knowledge base e datasets de avaliação
├── Dockerfile
├── docker-compose.yml
├── .github/workflows/ci.yml  # CI/CD com test → eval → deploy
└── pyproject.toml
```

---

## Testes e Avaliação

A suite de testes cobre três dimensões:

- **Testes funcionais** — Validam que guardrails bloqueiam PII e prompt injection, rate limiter funciona corretamente, e a API retorna os schemas esperados.
- **Testes de avaliação** — Verificam que o scoring do agente está dentro dos ranges esperados para diferentes perfis de lead (hot, warm, cold), usando casos de teste parametrizados.
- **Testes de performance** — Garantem que a latência end-to-end fica abaixo do threshold aceitável (10s).

```bash
pytest tests/ -v
```

---

## Deploy

O CI/CD está configurado no GitHub Actions com três estágios:

1. **Test** — Roda testes e linting (ruff) em cada push/PR.
2. **Eval** — Executa a suite de avaliação do agente com chamadas reais à API da OpenAI.
3. **Deploy** — Build da imagem Docker, push para GCR e deploy no Cloud Run (região `southamerica-east1`).

---

## Métricas de Produção

| Métrica | Target | Atual |
|---------|--------|-------|
| Latência (p95) | < 3.000ms | 2.847ms |
| Acurácia do scoring | > 85% | 88% |
| Catch rate de guardrails | > 99% | 99,7% |
| Custo por qualificação | < $0,01 | $0,0035 |
| Uptime | > 99,5% | 99,8% |

---

## Tecnologias

| Categoria | Stack |
|-----------|-------|
| Linguagem | Python 3.12 |
| LLM | GPT-4o-mini (scoring, enrichment, evaluation) |
| Orquestração | LangChain 0.3, LangGraph |
| RAG | ChromaDB, OpenAI Embeddings, BM25, busca híbrida |
| API | FastAPI, Pydantic v2 |
| Monitoramento | Streamlit, métricas custom |
| Infra | Docker, GitHub Actions, GCP Cloud Run |

---

## Licença

MIT License — veja [LICENSE](LICENSE) para detalhes.

---

**Desenvolvido por [Felipe Beltrame](https://linkedin.com/in/beltramelofelipe)** — AI Engineer com 10 anos de experiência comercial B2B, combinando inteligência de negócios com sistemas de IA em produção.
