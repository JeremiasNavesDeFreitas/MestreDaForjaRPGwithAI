"""
Mestre da Forja - Modelos do Banco de Dados
Schema SQLite via SQLAlchemy 2.0 (estilo declarativo moderno)
"""
import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import (
    Boolean, DateTime, Float, ForeignKey,
    Integer, String, Text, func, JSON
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


def gen_uuid() -> str:
    return str(uuid.uuid4())


class Base(DeclarativeBase):
    pass


# ─────────────────────────────────────────────
# USERS
# ─────────────────────────────────────────────
class User(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=gen_uuid
    )
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    display_name: Mapped[Optional[str]] = mapped_column(String(100))
    plan: Mapped[str] = mapped_column(
        String(20), default="free"
    )  # free | pro | lifetime
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False)
    stripe_customer_id: Mapped[Optional[str]] = mapped_column(String(100))
    generations_used: Mapped[int] = mapped_column(Integer, default=0)
    generations_limit: Mapped[int] = mapped_column(Integer, default=5)  # free tier
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    # Relacionamentos
    npcs: Mapped[list["NPC"]] = relationship(back_populates="owner", cascade="all, delete-orphan")
    lores: Mapped[list["Lore"]] = relationship(back_populates="owner", cascade="all, delete-orphan")
    orders: Mapped[list["Order"]] = relationship(back_populates="user")

    def __repr__(self) -> str:
        return f"<User {self.email} [{self.plan}]>"


# ─────────────────────────────────────────────
# NPCs GERADOS
# ─────────────────────────────────────────────
class NPC(Base):
    __tablename__ = "npcs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=gen_uuid)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)

    # Metadados da geração
    name: Mapped[str] = mapped_column(String(150))
    archetype: Mapped[Optional[str]] = mapped_column(String(100))  # Guerreiro, Mago, etc.
    setting: Mapped[Optional[str]] = mapped_column(String(100))    # Horror, Fantasy, Sci-Fi
    tone: Mapped[Optional[str]] = mapped_column(String(50))        # Dark, Heroic, Comic

    # Conteúdo gerado
    json_data: Mapped[dict] = mapped_column(JSON, nullable=False)  # ficha completa
    prompt_used: Mapped[Optional[str]] = mapped_column(Text)       # prompt enviado à IA
    ai_provider: Mapped[str] = mapped_column(String(20), default="gemini")
    ai_model: Mapped[str] = mapped_column(String(50))

    # Assets gerados
    pdf_path: Mapped[Optional[str]] = mapped_column(String(500))
    pdf_generated: Mapped[bool] = mapped_column(Boolean, default=False)

    # Qualidade e moderação
    is_public: Mapped[bool] = mapped_column(Boolean, default=False)
    rating: Mapped[Optional[int]] = mapped_column(Integer)  # 1-5 estrelas

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    # Relacionamentos
    owner: Mapped["User"] = relationship(back_populates="npcs")

    def __repr__(self) -> str:
        return f"<NPC {self.name} [{self.archetype}]>"


# ─────────────────────────────────────────────
# LORES GERADAS
# ─────────────────────────────────────────────
class Lore(Base):
    __tablename__ = "lores"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=gen_uuid)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)

    title: Mapped[str] = mapped_column(String(200))
    lore_type: Mapped[str] = mapped_column(String(50))  # world, faction, artifact, legend
    setting: Mapped[Optional[str]] = mapped_column(String(100))

    json_data: Mapped[dict] = mapped_column(JSON, nullable=False)
    prompt_used: Mapped[Optional[str]] = mapped_column(Text)
    ai_provider: Mapped[str] = mapped_column(String(20), default="gemini")

    pdf_path: Mapped[Optional[str]] = mapped_column(String(500))
    pdf_generated: Mapped[bool] = mapped_column(Boolean, default=False)
    is_public: Mapped[bool] = mapped_column(Boolean, default=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    owner: Mapped["User"] = relationship(back_populates="lores")


# ─────────────────────────────────────────────
# BUNDLES DO MARKETPLACE
# ─────────────────────────────────────────────
class Bundle(Base):
    __tablename__ = "bundles"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=gen_uuid)
    slug: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text)
    short_description: Mapped[Optional[str]] = mapped_column(String(300))

    # Categoria e nicho
    category: Mapped[str] = mapped_column(String(50))   # horror, fantasy, cyberpunk
    tags: Mapped[Optional[dict]] = mapped_column(JSON)  # ["VTT", "STL", "PDF", "sistema:D&D5e"]

    # Preços (em centavos para Stripe)
    price_cents: Mapped[int] = mapped_column(Integer, nullable=False)
    original_price_cents: Mapped[Optional[int]] = mapped_column(Integer)
    currency: Mapped[str] = mapped_column(String(3), default="BRL")

    # Conteúdo incluído
    includes_pdf: Mapped[bool] = mapped_column(Boolean, default=True)
    includes_maps: Mapped[bool] = mapped_column(Boolean, default=False)
    includes_stl: Mapped[bool] = mapped_column(Boolean, default=False)
    includes_tokens: Mapped[bool] = mapped_column(Boolean, default=False)

    # Assets (paths ou URLs)
    cover_image_url: Mapped[Optional[str]] = mapped_column(String(500))
    preview_pdf_url: Mapped[Optional[str]] = mapped_column(String(500))  # preview gratuito
    assets_manifest: Mapped[Optional[dict]] = mapped_column(JSON)  # lista de arquivos para entrega

    # Stripe
    stripe_price_id: Mapped[Optional[str]] = mapped_column(String(100))
    stripe_product_id: Mapped[Optional[str]] = mapped_column(String(100))

    # Métricas
    total_sales: Mapped[int] = mapped_column(Integer, default=0)
    is_featured: Mapped[bool] = mapped_column(Boolean, default=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    orders: Mapped[list["Order"]] = relationship(back_populates="bundle")

    def price_brl(self) -> str:
        return f"R$ {self.price_cents / 100:.2f}"


# ─────────────────────────────────────────────
# PEDIDOS / COMPRAS
# ─────────────────────────────────────────────
class Order(Base):
    __tablename__ = "orders"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=gen_uuid)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    bundle_id: Mapped[str] = mapped_column(ForeignKey("bundles.id"), nullable=False, index=True)

    # Stripe
    stripe_session_id: Mapped[Optional[str]] = mapped_column(String(200), unique=True, index=True)
    stripe_payment_intent: Mapped[Optional[str]] = mapped_column(String(200))
    amount_paid_cents: Mapped[int] = mapped_column(Integer, nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="BRL")

    # Status do pedido
    status: Mapped[str] = mapped_column(
        String(20), default="pending"
    )  # pending | paid | delivered | refunded | failed

    # Entrega dos assets
    delivery_email_sent: Mapped[bool] = mapped_column(Boolean, default=False)
    download_token: Mapped[Optional[str]] = mapped_column(String(100), unique=True)
    download_expires_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    download_count: Mapped[int] = mapped_column(Integer, default=0)
    max_downloads: Mapped[int] = mapped_column(Integer, default=5)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    paid_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))

    user: Mapped["User"] = relationship(back_populates="orders")
    bundle: Mapped["Bundle"] = relationship(back_populates="orders")

    def __repr__(self) -> str:
        return f"<Order {self.id[:8]} [{self.status}]>"
