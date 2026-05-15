# ⚔️ Mestre da Forja — Roadmap MVP (4 Semanas)

## Semana 1: Fundação (ATUAL) ✅

### Backend Core
- [x] Schema SQLite (users, npcs, lores, bundles, orders)
- [x] FastAPI app com lifespan e middlewares
- [x] Serviço de IA (Gemini + OpenAI com fallback automático)
- [x] Engenharia de prompt para NPCs estruturados
- [x] Router /api/v1/generate/npc com validação Pydantic
- [x] Sistema de quota por plano (free/pro/lifetime)
- [x] Docker + docker-compose

### Próximos passos Semana 1
- [ ] Copiar .env.example → .env e preencher as API keys
- [ ] `docker-compose up --build` e testar com `python test_api.py`
- [ ] Testar geração com pelo menos 3 settings diferentes
- [ ] Ajustar temperature e max_tokens conforme qualidade

---

## Semana 2: Autenticação + PDF

### Auth JWT
- [ ] Instalar `python-jose` e `passlib`
- [ ] Rota POST /api/v1/auth/register
- [ ] Rota POST /api/v1/auth/login → retorna JWT
- [ ] Substituir `get_current_user_mock` por JWT real
- [ ] Middleware de verificação de token

### Gerador de PDF
- [ ] Template HTML/CSS Jinja2 para ficha de NPC (estética Terminal Dark)
- [ ] Serviço WeasyPrint: NPC JSON → HTML → PDF
- [ ] Rota GET /api/v1/generate/npc/{id}/pdf (download direto)
- [ ] Background task real para geração assíncrona
- [ ] Thumbnail/preview do PDF

### Gerador de Lore
- [ ] Schema Pydantic para Lore (world, faction, artifact, legend)
- [ ] Prompt engineering para Lores
- [ ] Router /api/v1/generate/lore (espelho do NPC)

---

## Semana 3: Marketplace + Stripe

### Stripe Integration
- [ ] Criar produtos/preços no Stripe Dashboard
- [ ] Rota POST /api/v1/checkout/session → Stripe Checkout
- [ ] Webhook /api/v1/webhook/stripe → processar `checkout.session.completed`
- [ ] Geração de download_token único com expiração
- [ ] Email de entrega com link de download (SMTP simples)

### Marketplace
- [ ] Router /api/v1/bundles (listagem com filtros)
- [ ] Rota GET /api/v1/bundles/{slug} (detalhe do bundle)
- [ ] Rota GET /api/v1/orders/my-purchases (downloads do usuário)
- [ ] Rota GET /api/v1/download/{token} (entrega segura dos assets)
- [ ] Seed do primeiro bundle: Horror Sobrenatural Pack

### Bundle Inicial: Horror Sobrenatural Pack (R$ 29,90)
- [ ] Aventura "A Mansão do Esquecimento" (PDF 20 páginas)
- [ ] 3 Mapas de Batalha VTT (1024x1024 PNG)
- [ ] 5 NPCs pré-gerados em PDF
- [ ] Token de Monstro STL (opcional Fase 2)

---

## Semana 4: Frontend React + Deploy

### Frontend
- [ ] Setup Create React App / Vite + Tailwind
- [ ] Tema Terminal Dark: paleta de cores, fontes (JetBrains Mono)
- [ ] Página Home com CTA para gerador e marketplace
- [ ] Formulário de geração de NPC (React Hook Form)
- [ ] Componente de visualização da ficha gerada
- [ ] Página de Marketplace com cards de bundles
- [ ] Página de Checkout → redirect Stripe
- [ ] Página pós-pagamento com download

### Deploy e Produção
- [ ] Configurar VPS Linux (Ubuntu 22.04)
- [ ] Certbot para SSL (Let's Encrypt)
- [ ] Nginx como reverse proxy
- [ ] CI/CD básico (GitHub Actions → deploy via SSH)
- [ ] Backup automático do SQLite (cron diário)
- [ ] Monitoramento básico (Uptime Robot gratuito)

---

## Estimativas de Receita (MVP Mínimo)

| Plano       | Preço    | Meta mês 1 | Receita |
|-------------|----------|------------|---------|
| Bundle único| R$ 29,90 | 10 vendas  | R$ 299  |
| Pro mensal  | R$ 19,90 | 5 assinantes| R$ 100 |
| **Total**   |          |            | **R$ 399** |

Meta realista: R$ 500-1000/mês até o 3º mês com marketing orgânico no nicho RPG.

---

## Notas Técnicas

### Performance SQLite para MVP
- WAL mode habilitado (múltiplas leituras simultâneas)
- Foreign keys ativadas
- Adequado para até ~1000 usuários concorrentes
- Migração para PostgreSQL quando necessário (SQLAlchemy facilita)

### Segurança
- Tokens de download com expiração (72h)
- Limite de downloads por pedido (5x)
- Validação de webhooks Stripe via assinatura HMAC
- Sanitização de inputs via Pydantic
- Rate limiting (implementar com slowapi na Semana 2)

### Custos Estimados (Operação Mensal)
- VPS 2GB RAM: R$ 40-80/mês (Hetzner/DigitalOcean)
- Gemini API: ~R$ 0,05 por NPC gerado (flash model)
- Stripe: 3,99% + R$ 0,39 por transação
- Total fixo: ~R$ 80/mês
