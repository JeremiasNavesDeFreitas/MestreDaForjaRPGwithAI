#!/usr/bin/env python3
"""
Script de teste rápido para verificar a API do Mestre da Forja.
Execute: python test_api.py
"""
import asyncio
import json
import httpx

BASE_URL = "http://localhost:8000"


async def test_health():
    async with httpx.AsyncClient() as client:
        r = await client.get(f"{BASE_URL}/health")
        print(f"✅ Health: {r.json()}")


async def test_generate_npc():
    payload = {
        "setting": "horror",
        "archetype": "cultista",
        "tone": "sombrio",
        "name_hint": "Irmã Valdívia",
        "backstory_hint": "Perdeu toda a família para uma praga sobrenatural e culpa os deuses",
        "system": "D&D 5e",
        "language": "pt-BR",
        "generate_pdf": False,
    }

    print("\n🎲 Gerando NPC...")
    print(f"   Payload: {json.dumps(payload, ensure_ascii=False, indent=2)}")

    async with httpx.AsyncClient(timeout=90.0) as client:
        r = await client.post(f"{BASE_URL}/api/v1/generate/npc", json=payload)

    if r.status_code == 201:
        data = r.json()
        npc = data["npc"]
        print(f"\n✅ NPC Gerado em {data['generation_time_ms']}ms via {data['ai_provider']}")
        print(f"   📛 Nome: {npc['nome']}")
        print(f"   ⚔️  Arquétipo: {npc['arquetipo']}")
        print(f"   🎭 Alinhamento: {npc['alinhamento']}")
        print(f"   ❤️  HP: {npc['combate']['pontos_de_vida']} | CA: {npc['combate']['classe_de_armadura']}")
        print(f"   💬 Frase: \"{npc['narrativa']['frase_marcante']}\"")
        print(f"   🔑 Segredo: {npc['narrativa']['segredo']}")
        print(f"\n   ID: {data['id']}")
    else:
        print(f"❌ Erro {r.status_code}: {r.text}")


async def test_history():
    async with httpx.AsyncClient() as client:
        r = await client.get(f"{BASE_URL}/api/v1/generate/history")
        data = r.json()
        print(f"\n📚 Histórico: {data['total']} NPCs | Quota: {data['quota']}")


async def main():
    print("⚔️  MESTRE DA FORJA — Teste de API\n" + "─" * 40)
    await test_health()
    await test_generate_npc()
    await test_history()


if __name__ == "__main__":
    asyncio.run(main())
