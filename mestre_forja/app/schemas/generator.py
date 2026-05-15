"""
Schemas Pydantic para o Gerador de NPCs.
Input do usuário → validação → chamada IA → resposta estruturada.
"""
from typing import Optional, Literal
from pydantic import BaseModel, Field, field_validator


# ─────────────────────────────────────────────
# INPUT DO USUÁRIO (formulário)
# ─────────────────────────────────────────────
class NPCGenerateRequest(BaseModel):
    """Payload recebido do frontend para gerar um NPC."""

    # Campos obrigatórios
    setting: Literal["horror", "fantasy", "cyberpunk", "sci-fi", "western", "folklore"] = Field(
        description="Cenário/ambientação do NPC"
    )
    archetype: Literal[
        "guerreiro", "mago", "ladrao", "clerigo", "bardo",
        "ranger", "monge", "necromante", "detetive", "mercenario",
        "viajante", "cultista", "cientistaLouco", "caçador", "outro"
    ] = Field(description="Arquétipo/classe base do NPC")
    tone: Literal["sombrio", "heroico", "comico", "neutro", "misterioso", "tragico"] = Field(
        description="Tom narrativo do NPC"
    )

    # Campos opcionais de personalização
    name_hint: Optional[str] = Field(
        None, max_length=60,
        description="Sugestão de nome (opcional — IA cria se vazio)"
    )
    backstory_hint: Optional[str] = Field(
        None, max_length=300,
        description="Fragmento de história para inspirar a IA"
    )
    system: Optional[Literal["D&D 5e", "Pathfinder 2e", "OSE", "Genérico"]] = Field(
        default="Genérico",
        description="Sistema de RPG para adequar as mecânicas"
    )
    language: Literal["pt-BR", "en-US", "es-ES"] = Field(
        default="pt-BR",
        description="Idioma do conteúdo gerado"
    )
    generate_pdf: bool = Field(
        default=False,
        description="Se True, gera PDF após criação do JSON"
    )

    @field_validator("name_hint", "backstory_hint", mode="before")
    @classmethod
    def strip_strings(cls, v):
        return v.strip() if v else None


# ─────────────────────────────────────────────
# ESTRUTURA DO NPC GERADO (JSON da IA)
# ─────────────────────────────────────────────
class NPCAttributes(BaseModel):
    """Atributos numéricos do NPC (agnósticos ao sistema)."""
    forca: int = Field(ge=1, le=20)
    destreza: int = Field(ge=1, le=20)
    constituicao: int = Field(ge=1, le=20)
    inteligencia: int = Field(ge=1, le=20)
    sabedoria: int = Field(ge=1, le=20)
    carisma: int = Field(ge=1, le=20)


class NPCCombatStats(BaseModel):
    """Estatísticas de combate básicas."""
    pontos_de_vida: int = Field(ge=1)
    classe_de_armadura: int = Field(ge=1)
    iniciativa: int
    velocidade: str = Field(example="9m")
    nivel_de_desafio: Optional[str] = Field(None, example="3")


class NPCPersonality(BaseModel):
    """Traços de personalidade e psicologia."""
    tracos: list[str] = Field(min_length=2, max_length=4)
    ideal: str
    vinculo: str
    fraqueza: str
    medo_secreto: Optional[str] = None


class NPCSkills(BaseModel):
    """Habilidades e proficiências."""
    proficiencias: list[str]
    habilidades_especiais: list[str]
    idiomas: list[str]
    equipamento: list[str]


class NPCNarrative(BaseModel):
    """Bloco narrativo completo."""
    historia_origem: str = Field(min_length=100, max_length=800)
    aparencia: str = Field(min_length=30, max_length=300)
    motivacao_atual: str = Field(min_length=30, max_length=300)
    segredo: str = Field(min_length=20, max_length=200)
    ganchos_de_aventura: list[str] = Field(min_length=2, max_length=4)
    frase_marcante: str = Field(max_length=150)


class NPCGeneratedData(BaseModel):
    """Schema completo do NPC gerado — saída canônica da IA."""
    nome: str
    titulo: Optional[str] = None
    arquetipo: str
    alinhamento: str
    nivel: Optional[int] = None

    atributos: NPCAttributes
    combate: NPCCombatStats
    personalidade: NPCPersonality
    habilidades: NPCSkills
    narrativa: NPCNarrative

    # Metadados da geração
    setting: str
    tom: str
    sistema: str
    versao_schema: str = "1.0"


# ─────────────────────────────────────────────
# RESPONSE DA API
# ─────────────────────────────────────────────
class NPCGenerateResponse(BaseModel):
    """Resposta completa da rota /generate/npc."""
    id: str
    npc: NPCGeneratedData
    pdf_url: Optional[str] = None
    generation_time_ms: int
    tokens_used: Optional[int] = None
    ai_provider: str
    message: str = "NPC gerado com sucesso!"

    model_config = {"from_attributes": True}
