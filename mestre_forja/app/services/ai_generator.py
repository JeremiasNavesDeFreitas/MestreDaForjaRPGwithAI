"""
Mestre da Forja - Serviço de IA
Engenharia de prompt otimizada para geração de NPCs estruturados em JSON.
Suporta Gemini (padrão) e OpenAI como fallback.
"""
import json
import time
import logging
from typing import Optional

import httpx

from app.core.config import get_settings
from app.schemas.generator import NPCGenerateRequest, NPCGeneratedData

logger = logging.getLogger(__name__)
settings = get_settings()


# ─────────────────────────────────────────────
# ENGENHARIA DE PROMPT
# ─────────────────────────────────────────────
SYSTEM_PROMPT = """Você é o Mestre da Forja, uma IA especialista em criação de conteúdo para RPG de mesa.
Sua tarefa é gerar NPCs (Personagens Não-Jogáveis) ricos, detalhados e imersivos.

REGRAS ABSOLUTAS:
1. Responda APENAS com JSON válido. Zero texto antes ou depois do JSON.
2. Siga EXATAMENTE o schema fornecido. Nenhum campo extra, nenhum campo faltando.
3. O conteúdo deve ser coeso — personalidade, história e motivação devem ser interdependentes.
4. Evite clichês óbvios. Prefira nuances e contradições que tornem o NPC memorável.
5. Atributos numéricos devem refletir o arquétipo logicamente.
6. Os ganchos de aventura devem ser específicos e acionáveis pelo Mestre."""

NPC_JSON_SCHEMA = """{
  "nome": "string",
  "titulo": "string ou null",
  "arquetipo": "string",
  "alinhamento": "string (ex: Caótico Neutro)",
  "nivel": number ou null,
  "atributos": {
    "forca": 1-20, "destreza": 1-20, "constituicao": 1-20,
    "inteligencia": 1-20, "sabedoria": 1-20, "carisma": 1-20
  },
  "combate": {
    "pontos_de_vida": number,
    "classe_de_armadura": number,
    "iniciativa": number (pode ser negativo),
    "velocidade": "string (ex: 9m)",
    "nivel_de_desafio": "string (ex: 3) ou null"
  },
  "personalidade": {
    "tracos": ["trait1", "trait2"],
    "ideal": "string (1 frase)",
    "vinculo": "string (1 frase)",
    "fraqueza": "string (1 frase)",
    "medo_secreto": "string ou null"
  },
  "habilidades": {
    "proficiencias": ["lista"],
    "habilidades_especiais": ["lista"],
    "idiomas": ["lista"],
    "equipamento": ["lista de itens notáveis"]
  },
  "narrativa": {
    "historia_origem": "string (150-800 chars, vívida e específica)",
    "aparencia": "string (30-300 chars, detalhes físicos marcantes)",
    "motivacao_atual": "string (30-300 chars, o que move o NPC AGORA)",
    "segredo": "string (algo que o NPC esconde)",
    "ganchos_de_aventura": [
      "Gancho 1: específico e acionável",
      "Gancho 2: específico e acionável"
    ],
    "frase_marcante": "string (frase que o NPC diria, em primeira pessoa)"
  },
  "setting": "string",
  "tom": "string",
  "sistema": "string",
  "versao_schema": "1.0"
}"""


def build_npc_prompt(req: NPCGenerateRequest) -> str:
    """Constrói o prompt otimizado para geração de NPC."""

    name_instruction = (
        f'Use "{req.name_hint}" como nome base (pode adaptar/estilizar)'
        if req.name_hint
        else "Crie um nome original e memorável adequado ao setting"
    )

    backstory_instruction = (
        f'\n\nELEMENTO NARRATIVO OBRIGATÓRIO: "{req.backstory_hint}" — incorpore isso na história de origem.'
        if req.backstory_hint
        else ""
    )

    setting_context = {
        "horror": "Horror Sobrenatural (atmosfera opressiva, elementos do desconhecido, terror psicológico)",
        "fantasy": "Fantasia Medieval (magia, bestiário clássico, política de reinos)",
        "cyberpunk": "Cyberpunk Distópico (megacorporações, implantes, submundo digital)",
        "sci-fi": "Ficção Científica (exploração espacial, IA, dilemas éticos futuristas)",
        "western": "Velho Oeste (fronteiras, lei e ordem, duelos, código de honra)",
        "folklore": "Folclore Brasileiro (lendas regionais, entidades míticas, magia do sertão)",
    }.get(req.setting, req.setting)

    return f"""Gere um NPC completo seguindo EXATAMENTE este schema JSON:

{NPC_JSON_SCHEMA}

PARÂMETROS DA GERAÇÃO:
- Setting: {setting_context}
- Arquétipo: {req.archetype}
- Tom narrativo: {req.tone}
- Sistema de RPG: {req.system}
- Idioma do conteúdo: {req.language}
- Nome: {name_instruction}{backstory_instruction}

DIRETRIZES DE QUALIDADE:
- Faça o NPC sentir-se como uma pessoa real com contradições genuínas
- Os atributos devem refletir a profissão/arquétipo de forma lógica
- A "frase_marcante" deve soar natural, não como descrição — é o NPC falando
- Os ganchos devem envolver os jogadores de forma ativa, não passiva
- O segredo deve ter peso narrativo real e consequências se revelado

JSON APENAS, SEM MARKDOWN, SEM EXPLICAÇÕES:"""


# ─────────────────────────────────────────────
# CLIENTES DE IA
# ─────────────────────────────────────────────
async def call_gemini(prompt: str) -> tuple[str, Optional[int]]:
    """Chama a API do Google Gemini."""
    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{settings.AI_MODEL_GEMINI}:generateContent"
        f"?key={settings.GEMINI_API_KEY}"
    )

    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "systemInstruction": {"parts": [{"text": SYSTEM_PROMPT}]},
        "generationConfig": {
            "temperature": settings.AI_TEMPERATURE,
            "maxOutputTokens": settings.AI_MAX_TOKENS,
            "responseMimeType": "application/json",  # Força JSON puro no Gemini
        },
    }

    async with httpx.AsyncClient(timeout=60.0) as client:
        response = await client.post(url, json=payload)
        response.raise_for_status()

    data = response.json()
    content = data["candidates"][0]["content"]["parts"][0]["text"]
    tokens = data.get("usageMetadata", {}).get("totalTokenCount")

    return content, tokens


async def call_openai(prompt: str) -> tuple[str, Optional[int]]:
    """Chama a API da OpenAI com JSON mode."""
    async with httpx.AsyncClient(timeout=60.0) as client:
        response = await client.post(
            "https://api.openai.com/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {settings.OPENAI_API_KEY}",
                "Content-Type": "application/json",
            },
            json={
                "model": settings.AI_MODEL_OPENAI,
                "messages": [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": prompt},
                ],
                "temperature": settings.AI_TEMPERATURE,
                "max_tokens": settings.AI_MAX_TOKENS,
                "response_format": {"type": "json_object"},
            },
        )
        response.raise_for_status()

    data = response.json()
    content = data["choices"][0]["message"]["content"]
    tokens = data.get("usage", {}).get("total_tokens")

    return content, tokens


# ─────────────────────────────────────────────
# SERVIÇO PRINCIPAL
# ─────────────────────────────────────────────
class AIGeneratorService:
    """Serviço central de geração via IA."""

    async def generate_npc(
        self, req: NPCGenerateRequest
    ) -> tuple[NPCGeneratedData, str, Optional[int], int]:
        """
        Gera um NPC via IA.

        Returns:
            (npc_data, ai_provider, tokens_used, generation_time_ms)
        """
        prompt = build_npc_prompt(req)
        start_time = time.monotonic()

        provider = settings.AI_PROVIDER
        raw_json: str
        tokens: Optional[int]

        try:
            if provider == "gemini":
                raw_json, tokens = await call_gemini(prompt)
            else:
                raw_json, tokens = await call_openai(prompt)

        except httpx.HTTPStatusError as e:
            logger.warning(
                f"Falha no provider {provider}: {e.response.status_code}. "
                f"Tentando fallback..."
            )
            # Fallback automático
            if provider == "gemini" and settings.OPENAI_API_KEY:
                raw_json, tokens = await call_openai(prompt)
                provider = "openai"
            elif provider == "openai" and settings.GEMINI_API_KEY:
                raw_json, tokens = await call_gemini(prompt)
                provider = "gemini"
            else:
                raise

        elapsed_ms = int((time.monotonic() - start_time) * 1000)

        # Parse e validação via Pydantic
        try:
            npc_dict = json.loads(raw_json)
            npc_data = NPCGeneratedData(**npc_dict)
        except (json.JSONDecodeError, Exception) as e:
            logger.error(f"Falha ao parsear JSON da IA: {e}\nRaw: {raw_json[:500]}")
            raise ValueError(f"IA retornou JSON inválido: {e}") from e

        logger.info(
            f"NPC '{npc_data.nome}' gerado em {elapsed_ms}ms "
            f"via {provider} ({tokens} tokens)"
        )

        return npc_data, provider, tokens, elapsed_ms
