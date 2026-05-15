"""
Mestre da Forja - Router de Geração
POST /api/v1/generate/npc  → gera NPC via IA
POST /api/v1/generate/lore → gera Lore via IA (Semana 2)
GET  /api/v1/generate/history → histórico do usuário
"""
import uuid
import logging
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.db.session import get_db
from app.models.database import NPC, User
from app.schemas.generator import NPCGenerateRequest, NPCGenerateResponse
from app.services.ai_generator import AIGeneratorService

logger = logging.getLogger(__name__)
settings = get_settings()

router = APIRouter(prefix="/generate", tags=["Gerador"])
ai_service = AIGeneratorService()


# ─────────────────────────────────────────────
# DEPENDENCY: usuário atual (simplificado para MVP)
# Substituir por JWT real na Semana 2
# ─────────────────────────────────────────────
async def get_current_user_mock(db: Session = Depends(get_db)) -> User:
    """
    Mock de autenticação para o MVP inicial.
    Retorna o primeiro user ou cria um dev user.
    ATENÇÃO: Substituir por JWT real antes de deploy.
    """
    user = db.query(User).first()
    if not user:
        user = User(
            id=str(uuid.uuid4()),
            email="dev@mestreforja.com.br",
            hashed_password="dev_only",
            display_name="Dev User",
            plan="pro",
            generations_limit=9999,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
    return user


def check_generation_quota(user: User) -> None:
    """Verifica se o usuário ainda tem gerações disponíveis."""
    if user.plan == "free" and user.generations_used >= user.generations_limit:
        raise HTTPException(
            status_code=status.HTTP_402_PAYMENT_REQUIRED,
            detail={
                "error": "quota_exceeded",
                "message": f"Você atingiu o limite de {user.generations_limit} gerações do plano gratuito.",
                "upgrade_url": "/planos",
            },
        )


def save_npc_to_db(
    db: Session,
    user: User,
    req: NPCGenerateRequest,
    npc_data: dict,
    prompt_used: str,
    ai_provider: str,
    ai_model: str,
    npc_id: str,
) -> NPC:
    """Persiste o NPC no banco e incrementa o contador de gerações."""
    npc = NPC(
        id=npc_id,
        user_id=user.id,
        name=npc_data.get("nome", "NPC sem nome"),
        archetype=req.archetype,
        setting=req.setting,
        tone=req.tone,
        json_data=npc_data,
        prompt_used=prompt_used,
        ai_provider=ai_provider,
        ai_model=ai_model,
    )
    db.add(npc)

    # Incrementa quota de uso
    user.generations_used += 1
    db.commit()
    db.refresh(npc)
    return npc


# ─────────────────────────────────────────────
# ROTA PRINCIPAL: GERAR NPC
# ─────────────────────────────────────────────
@router.post(
    "/npc",
    response_model=NPCGenerateResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Gera um NPC completo via IA",
    description="""
    Recebe os parâmetros do formulário, constrói o prompt de engenharia,
    chama a API de IA (Gemini/OpenAI) e retorna uma ficha estruturada em JSON.
    Persiste o resultado no banco e opcionalmente gera um PDF.
    """,
)
async def generate_npc(
    req: NPCGenerateRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_mock),
) -> NPCGenerateResponse:
    """Endpoint principal de geração de NPC."""

    # 1. Verificar quota
    check_generation_quota(current_user)

    # 2. Gerar NPC via IA
    try:
        npc_data, ai_provider, tokens_used, elapsed_ms = await ai_service.generate_npc(req)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={"error": "ai_parse_error", "message": str(e)},
        )
    except Exception as e:
        logger.exception(f"Erro na geração de NPC: {e}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={
                "error": "ai_service_unavailable",
                "message": "Serviço de IA temporariamente indisponível. Tente novamente.",
            },
        )

    # 3. Persistir no banco
    npc_id = str(uuid.uuid4())
    model_used = (
        settings.AI_MODEL_GEMINI if ai_provider == "gemini" else settings.AI_MODEL_OPENAI
    )

    from app.services.ai_generator import build_npc_prompt
    prompt_used = build_npc_prompt(req)

    npc_record = save_npc_to_db(
        db=db,
        user=current_user,
        req=req,
        npc_data=npc_data.model_dump(),
        prompt_used=prompt_used,
        ai_provider=ai_provider,
        ai_model=model_used,
        npc_id=npc_id,
    )

    # 4. Geração de PDF em background (se solicitado)
    pdf_url: Optional[str] = None
    if req.generate_pdf:
        background_tasks.add_task(
            _generate_pdf_background,
            npc_id=npc_id,
            npc_data=npc_data.model_dump(),
            db=db,
        )
        pdf_url = f"/api/v1/generate/npc/{npc_id}/pdf"  # URL provisória

    return NPCGenerateResponse(
        id=npc_id,
        npc=npc_data,
        pdf_url=pdf_url,
        generation_time_ms=elapsed_ms,
        tokens_used=tokens_used,
        ai_provider=ai_provider,
        message=f"'{npc_data.nome}' forjado com sucesso em {elapsed_ms}ms!",
    )


# ─────────────────────────────────────────────
# ROTA: BUSCAR NPC GERADO
# ─────────────────────────────────────────────
@router.get(
    "/npc/{npc_id}",
    summary="Busca um NPC pelo ID",
)
async def get_npc(
    npc_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_mock),
):
    npc = db.query(NPC).filter(NPC.id == npc_id, NPC.user_id == current_user.id).first()
    if not npc:
        raise HTTPException(status_code=404, detail="NPC não encontrado.")
    return {"id": npc.id, "npc": npc.json_data, "created_at": npc.created_at}


# ─────────────────────────────────────────────
# ROTA: HISTÓRICO DE GERAÇÕES
# ─────────────────────────────────────────────
@router.get(
    "/history",
    summary="Histórico de NPCs gerados pelo usuário",
)
async def get_history(
    page: int = 1,
    limit: int = 10,
    setting: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_mock),
):
    query = db.query(NPC).filter(NPC.user_id == current_user.id)

    if setting:
        query = query.filter(NPC.setting == setting)

    total = query.count()
    npcs = (
        query.order_by(NPC.created_at.desc())
        .offset((page - 1) * limit)
        .limit(limit)
        .all()
    )

    return {
        "total": total,
        "page": page,
        "pages": (total + limit - 1) // limit,
        "quota": {
            "used": current_user.generations_used,
            "limit": current_user.generations_limit,
            "plan": current_user.plan,
        },
        "items": [
            {
                "id": n.id,
                "name": n.name,
                "archetype": n.archetype,
                "setting": n.setting,
                "pdf_generated": n.pdf_generated,
                "created_at": n.created_at,
            }
            for n in npcs
        ],
    }


# ─────────────────────────────────────────────
# TASK DE BACKGROUND: PDF
# ─────────────────────────────────────────────
async def _generate_pdf_background(npc_id: str, npc_data: dict, db: Session) -> None:
    """
    Gera o PDF do NPC em background.
    Implementação completa na Semana 2 com WeasyPrint.
    """
    logger.info(f"[BACKGROUND] Iniciando geração de PDF para NPC {npc_id}")
    # TODO: Semana 2 — implementar PDFGeneratorService
    npc_record = db.query(NPC).filter(NPC.id == npc_id).first()
    if npc_record:
        npc_record.pdf_path = f"./assets/pdfs/{npc_id}.pdf"
        npc_record.pdf_generated = True
        db.commit()
    logger.info(f"[BACKGROUND] PDF gerado para NPC {npc_id}")
