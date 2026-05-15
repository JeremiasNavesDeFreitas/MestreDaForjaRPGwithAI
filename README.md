<div align="center">

```
███╗   ███╗███████╗███████╗████████╗██████╗ ███████╗
████╗ ████║██╔════╝██╔════╝╚══██╔══╝██╔══██╗██╔════╝
██╔████╔██║█████╗  ███████╗   ██║   ██████╔╝█████╗  
██║╚██╔╝██║██╔══╝  ╚════██║   ██║   ██╔══██╗██╔══╝  
██║ ╚═╝ ██║███████╗███████║   ██║   ██║  ██║███████╗
╚═╝     ╚═╝╚══════╝╚══════╝   ╚═╝   ╚═╝  ╚═╝╚══════╝

██████╗  █████╗     ███████╗ ██████╗ ██████╗      ██╗ █████╗ 
██╔══██╗██╔══██╗    ██╔════╝██╔═══██╗██╔══██╗     ██║██╔══██╗
██║  ██║███████║    █████╗  ██║   ██║██████╔╝     ██║███████║
██║  ██║██╔══██║    ██╔══╝  ██║   ██║██╔══██╗██   ██║██╔══██║
██████╔╝██║  ██║    ██║     ╚██████╔╝██║  ██║╚█████╔╝██║  ██║
╚═════╝ ╚═╝  ╚═╝    ╚═╝      ╚═════╝ ╚═╝  ╚═╝ ╚════╝ ╚═╝  ╚═╝
```

**Plataforma Micro-SaaS + Marketplace para o universo geek/RPG**  
*Geração de conteúdo via IA · Bundles temáticos · Entrega automatizada*

---

![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.111-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-18-61DAFB?style=for-the-badge&logo=react&logoColor=black)
![SQLite](https://img.shields.io/badge/SQLite-3-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?style=for-the-badge&logo=docker&logoColor=white)
![Stripe](https://img.shields.io/badge/Stripe-Checkout-635BFF?style=for-the-badge&logo=stripe&logoColor=white)

![Status](https://img.shields.io/badge/Status-MVP%20Semana%201-22c55e?style=flat-square)
![Licença](https://img.shields.io/badge/Licença-MIT-6366f1?style=flat-square)
![Versão](https://img.shields.io/badge/Versão-0.1.0-f59e0b?style=flat-square)

</div>

---

## ⚔️ O que é o Mestre da Forja?

O **Mestre da Forja** é uma plataforma híbrida que combina **SaaS de geração de conteúdo via IA** com um **Marketplace de bundles temáticos** para o nicho de RPG de mesa e cultura geek.

O objetivo é criar um ecossistema de **Suporte Zero e Alta Escalabilidade**: o usuário compra ou gera, e o sistema entrega — sem intervenção manual.

```
┌─────────────────────────────────────────────────────────────┐
│                    DOIS PILARES DO PRODUTO                  │
│                                                             │
│   🤖 GERADOR (SaaS)          🛒 MARKETPLACE                │
│   ─────────────────          ────────────────               │
│   NPCs via IA → JSON         Bundles temáticos              │
│   Lores e Mundos             Aventuras em PDF               │
│   Export para PDF            Mapas VTT                      │
│   Sistema de quota           Arquivos STL 3D                │
│   Planos free/pro            Entrega automatizada           │
└─────────────────────────────────────────────────────────────┘
```

---

## ✨ Funcionalidades

### 🤖 Gerador Dinâmico de Conteúdo

- **Fichas de NPC completas** — nome, atributos, combate, personalidade, história, ganchos de aventura e frase marcante, tudo em JSON estruturado
- **Geração de Lores** — mundos, facções, artefatos e lendas com coerência narrativa
- **Suporte multi-sistema** — D&D 5e, Pathfinder 2e, OSE e modo Genérico
- **Export para PDF diagramado** — fichas prontas para imprimir com identidade visual Terminal Dark
- **Fallback automático de IA** — se Gemini falhar, cai para OpenAI sem interrupção
- **Sistema de quota por plano** — free (5 gerações) / pro (ilimitado) / lifetime

### 🛒 Marketplace de Bundles

- Bundles temáticos com conteúdo curado e exclusivo
- Nicho inicial: **Horror Sobrenatural** com aventuras, mapas VTT e tokens de monstro
- Checkout via **Stripe** com link de pagamento direto
- **Entrega automatizada** via token de download seguro com expiração
- Preview gratuito de cada bundle antes da compra

### 🎨 Design Identity

Estética **Terminal Dark / Cyberpunk** — fontes monoespaçadas, paleta escura com acentos em verde néon e âmbar, tipografia que evoca terminais dos anos 80 com qualidade visual moderna.

---

## 🗂️ Estrutura do Projeto

```
mestre_forja/
│
├── app/
│   ├── core/
│   │   └── config.py           # Settings via pydantic-settings + .env
│   │
│   ├── db/
│   │   └── session.py          # Engine SQLite (WAL mode, FK ativas)
│   │
│   ├── models/
│   │   └── database.py         # ORM: User, NPC, Lore, Bundle, Order
│   │
│   ├── schemas/
│   │   └── generator.py        # Pydantic v2: request, NPC data, response
│   │
│   ├── services/
│   │   └── ai_generator.py     # Cliente Gemini + OpenAI, engenharia de prompt
│   │
│   ├── routers/
│   │   └── generator.py        # Endpoints: /generate/npc, /history
│   │
│   └── main.py                 # FastAPI app, middlewares, lifespan
│
├── .env.example                # Template de variáveis de ambiente
├── Dockerfile                  # Python 3.12-slim + WeasyPrint
├── docker-compose.yml          # FastAPI + Nginx + SQLite volume
├── requirements.txt            # Dependências pinadas
├── test_api.py                 # Script de smoke test end-to-end
└── ROADMAP.md                  # Roadmap completo das 4 semanas
```

---

## 🛠️ Stack Tecnológica

| Camada | Tecnologia | Motivo da escolha |
|---|---|---|
| **Backend** | FastAPI + Python 3.12 | Performance async, tipagem nativa, integração IA |
| **Validação** | Pydantic v2 | Schema enforcement no input e no JSON da IA |
| **Banco** | SQLite + SQLAlchemy 2.0 | Zero infra no MVP, migração fácil para PostgreSQL |
| **IA** | Google Gemini + OpenAI | Gemini Flash é barato; OpenAI como fallback |
| **PDF** | WeasyPrint + Jinja2 | HTML/CSS → PDF, templates customizáveis |
| **Pagamentos** | Stripe Checkout | Link direto, webhooks confiáveis, sem PCI |
| **Frontend** | React 18 + Tailwind CSS | Componentização + utilitários para Dark Mode |
| **Infra** | Docker + Nginx + VPS Linux | Controle total, custo baixo, deploys simples |

---

## 🚀 Início Rápido

### Pré-requisitos

- Docker e Docker Compose instalados
- Chave de API do [Google AI Studio](https://aistudio.google.com/) (Gemini) ou [OpenAI](https://platform.openai.com/)
- (Opcional) Conta Stripe para o módulo de pagamentos

### 1. Clone e configure

```bash
git clone https://github.com/seu-usuario/mestre-da-forja.git
cd mestre-da-forja

cp .env.example .env
# Edite .env com sua GEMINI_API_KEY (e demais variáveis)
```

### 2. Suba os containers

```bash
docker-compose up --build
```

A API estará disponível em `http://localhost:8000`  
Documentação interativa (Swagger) em `http://localhost:8000/docs`

### 3. Teste a geração

```bash
python test_api.py
```

Ou via curl:

```bash
curl -X POST http://localhost:8000/api/v1/generate/npc \
  -H "Content-Type: application/json" \
  -d '{
    "setting": "horror",
    "archetype": "cultista",
    "tone": "sombrio",
    "name_hint": "Irmã Valdívia",
    "system": "D&D 5e",
    "language": "pt-BR"
  }'
```

---

## 📡 Endpoints da API

```
GET  /health                          → Status da aplicação
GET  /docs                            → Swagger UI (modo DEBUG)

POST /api/v1/generate/npc             → Gera NPC completo via IA
GET  /api/v1/generate/npc/{id}        → Busca NPC pelo ID
GET  /api/v1/generate/npc/{id}/pdf    → Download do PDF (Semana 2)
GET  /api/v1/generate/history         → Histórico de gerações do usuário

POST /api/v1/auth/register            → Registro (Semana 2)
POST /api/v1/auth/login               → Login JWT (Semana 2)

GET  /api/v1/bundles                  → Lista bundles do marketplace (Semana 3)
GET  /api/v1/bundles/{slug}           → Detalhe do bundle (Semana 3)
POST /api/v1/checkout/session         → Inicia checkout Stripe (Semana 3)
POST /api/v1/webhook/stripe           → Recebe eventos Stripe (Semana 3)
GET  /api/v1/download/{token}         → Entrega segura de assets (Semana 3)
```

---

## 🗺️ Roadmap

```
Semana 1  ██████████  Fundação: banco, API, gerador de NPC, Docker
Semana 2  ░░░░░░░░░░  Auth JWT, gerador de PDF, gerador de Lores
Semana 3  ░░░░░░░░░░  Marketplace, Stripe Checkout, entrega automatizada
Semana 4  ░░░░░░░░░░  Frontend React, deploy VPS, CI/CD
```

Veja o [ROADMAP.md](./ROADMAP.md) completo com checklist de tarefas, estimativas de receita e notas técnicas.

---

## ⚙️ Variáveis de Ambiente

| Variável | Descrição | Padrão |
|---|---|---|
| `AI_PROVIDER` | Provider principal: `gemini` ou `openai` | `gemini` |
| `GEMINI_API_KEY` | Chave da API Google AI Studio | — |
| `OPENAI_API_KEY` | Chave da API OpenAI (fallback) | — |
| `AI_TEMPERATURE` | Criatividade da geração (0.0–1.0) | `0.85` |
| `STRIPE_SECRET_KEY` | Chave secreta Stripe | — |
| `STRIPE_WEBHOOK_SECRET` | Segredo para validar webhooks | — |
| `DATABASE_URL` | URL do banco de dados | `sqlite:///./mestre_forja.db` |
| `DEBUG` | Ativa Swagger UI e logs verbose | `false` |

---

## 🧠 Engenharia de Prompt

O gerador utiliza um sistema de prompt em duas camadas:

**System Prompt** — define o papel da IA como especialista em RPG e impõe regras absolutas de formato (JSON puro, zero texto extra).

**User Prompt** — construído dinamicamente a partir dos parâmetros do formulário, incluindo: contexto do setting, arquétipo, tom narrativo, sistema de RPG e hints opcionais de nome e backstory.

O Gemini recebe `responseMimeType: "application/json"` para garantir saída JSON sem markdown. O retorno é validado obrigatoriamente pelo schema Pydantic antes de ser persistido — qualquer desvio gera erro tratável com mensagem clara.

---

## 🏗️ Schema do Banco de Dados

```
users          → id, email, hashed_password, plan, generations_used/limit, stripe_customer_id
npcs           → id, user_id, name, archetype, setting, tone, json_data, pdf_path, ai_provider
lores          → id, user_id, title, lore_type, json_data, pdf_path
bundles        → id, slug, name, price_cents, includes_pdf/maps/stl, assets_manifest, stripe_price_id
orders         → id, user_id, bundle_id, stripe_session_id, status, download_token, download_expires_at
```

---

## 💰 Modelo de Negócio

| Produto | Preço | Tipo |
|---|---|---|
| Plano Free | Gratuito | 5 gerações/mês |
| Plano Pro | R$ 19,90/mês | Gerações ilimitadas |
| Plano Lifetime | R$ 149,90 | Acesso vitalício |
| Bundle Horror Sobrenatural | R$ 29,90 | Compra única |
| Bundles futuros | R$ 19,90–49,90 | Compra única por nicho |

**Custo operacional estimado:** ~R$ 80/mês (VPS + APIs de IA)  
**Break-even:** ~5 assinantes Pro ou ~3 vendas de bundle por mês

---

## 🤝 Contribuindo

Este é um projeto pessoal em desenvolvimento ativo. Sugestões, issues e pull requests são bem-vindos.

```bash
# Fork e clone
git checkout -b feature/minha-feature
git commit -m "feat: descrição da feature"
git push origin feature/minha-feature
# Abra um Pull Request
```

---

## 📄 Licença

Distribuído sob a licença MIT. Veja [LICENSE](./LICENSE) para mais informações.

---

<div align="center">

*Forjado com* ⚔️ *por um Mestre que também é desenvolvedor.*

**[⬆ Voltar ao topo](#)**

</div>
