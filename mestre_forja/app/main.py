"""
Mestre da Forja — API Principal
FastAPI com configuração de produção para o MVP.
"""
import logging
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse

from app.core.config import get_settings
from app.db.session import create_tables
from app.routers import generator  # Semana 2: + marketplace, auth, webhook

# ─────────────────────────────────────────────
# LOGGING
# ─────────────────────────────────────────────
logging.basicConfig(
    level=logging.DEBUG if get_settings().DEBUG else logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s → %(message)s",
)
logger = logging.getLogger("mestre_forja")
settings = get_settings()


# ─────────────────────────────────────────────
# LIFESPAN (startup / shutdown)
# ─────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Inicialização e encerramento da aplicação."""
    logger.info(f"⚔️  Iniciando {settings.APP_NAME} v{settings.APP_VERSION}")

    # Cria diretórios necessários
    os.makedirs(settings.PDF_OUTPUT_DIR, exist_ok=True)
    os.makedirs(settings.ASSETS_DIR, exist_ok=True)

    # Inicializa banco de dados
    create_tables()
    logger.info("📦 Banco de dados inicializado.")

    yield

    logger.info("🔒 Encerrando Mestre da Forja.")


# ─────────────────────────────────────────────
# APP
# ─────────────────────────────────────────────
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="""
## ⚔️ Mestre da Forja API

Plataforma Micro-SaaS para geração de conteúdo RPG via IA.

### Funcionalidades do MVP
- **Gerador de NPCs**: Fichas completas em JSON + PDF
- **Gerador de Lores**: Mundos, facções e artefatos (Semana 2)
- **Marketplace**: Bundles temáticos com entrega automatizada (Semana 3)
- **Stripe Checkout**: Pagamentos e webhooks (Semana 3)
    """,
    lifespan=lifespan,
    docs_url="/docs" if settings.DEBUG else None,
    redoc_url="/redoc" if settings.DEBUG else None,
)

# ─────────────────────────────────────────────
# MIDDLEWARES
# ─────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "https://mestreforja.com.br"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(GZipMiddleware, minimum_size=1000)


# ─────────────────────────────────────────────
# EXCEPTION HANDLERS GLOBAIS
# ─────────────────────────────────────────────
@app.exception_handler(404)
async def not_found_handler(request: Request, exc):
    return JSONResponse(
        status_code=404,
        content={"error": "not_found", "path": str(request.url.path)},
    )


@app.exception_handler(500)
async def internal_error_handler(request: Request, exc):
    logger.exception(f"Erro interno: {exc}")
    return JSONResponse(
        status_code=500,
        content={
            "error": "internal_error",
            "message": "Algo deu errado na Forja. Tente novamente.",
        },
    )


# ─────────────────────────────────────────────
# ROUTERS
# ─────────────────────────────────────────────
API_PREFIX = "/api/v1"

app.include_router(generator.router, prefix=API_PREFIX)
# Semana 2: app.include_router(auth.router, prefix=API_PREFIX)
# Semana 3: app.include_router(marketplace.router, prefix=API_PREFIX)
# Semana 3: app.include_router(webhook.router, prefix=API_PREFIX)


# ─────────────────────────────────────────────
# HEALTH CHECK
# ─────────────────────────────────────────────
@app.get("/health", tags=["Sistema"])
async def health_check():
    return {
        "status": "online",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "ai_provider": settings.AI_PROVIDER,
    }


@app.get("/", tags=["Sistema"])
async def root():
    return {
        "message": "⚔️ Bem-vindo ao Mestre da Forja",
        "docs": "/docs",
        "version": settings.APP_VERSION,
    }
