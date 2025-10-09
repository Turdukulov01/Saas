# app/models/seller_schemas.py
import uuid
from datetime import datetime
from typing import Optional

import sqlalchemy as sa
from sqlalchemy import String, BigInteger, DateTime, Boolean, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, CITEXT
from sqlalchemy.orm import Mapped, mapped_column, relationship

from dbpostgres.base_models import Base

class Seller(Base):
    __tablename__ = "sellers"

    # Профиль
    avatar_url: Mapped[Optional[str]] = mapped_column(
        String(1024),
        nullable=True
    )

    name: Mapped[str] = mapped_column(
        String(25),
        nullable=False
    )

    # Учётные данные
    email: Mapped[str] = mapped_column(
        CITEXT,
        unique=True,
        nullable=False,
        index=True
    )

    password_hash: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    # Канал уведомлений
    tg_chat_id: Mapped[Optional[int]] = mapped_column(
        BigInteger,
        nullable=True
    )

    # Подписка/статус
    trial_ends_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        server_default=sa.text("true")
    )

    # Служебные поля
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=sa.func.now(),
        nullable=False
    )

    updated_at: Mapped[
        datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=sa.func.now(),
        onupdate=sa.func.now(),
        nullable=False
    )

    # ORM-связи (если они есть в других моделях)
    products: Mapped[list["Product"]] = relationship(back_populates="seller", cascade="all, delete-orphan")
    orders: Mapped[list["Order"]] = relationship(back_populates="seller")



