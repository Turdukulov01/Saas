import uuid
from decimal import Decimal
from typing import Any

import sqlalchemy as sa
from sqlalchemy import ForeignKey, String, Numeric
from sqlalchemy.ext.mutable import MutableList
from dbPostgres.base_models import Base
from utils.utilsEnum.order_enum_utils import OrderStatusEnum, order_status
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import mapped_column, Mapped, relationship


class Order(Base):
    __tablename__ = "orders"

    seller_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("sellers.id",ondelete="RESTRICT",),
        index=True,
        nullable=False
    )
    customer_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("customers.id",ondelete="RESTRICT",),
        index=True,
        nullable=False
    )
    total_amount: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False
    )

    currency: Mapped[str] = mapped_column(
        String(3),
        nullable=False,
        default="KGS"
    )

    items: Mapped[list[dict[str, Any]]] = mapped_column(
        MutableList.as_mutable(JSONB),  # отслеживаем in-place изменения
        nullable=False,
        server_default=sa.text("'[]'::jsonb")
    )

    status: Mapped[OrderStatusEnum] = mapped_column(
        order_status,
        nullable = False,
        server_default = sa.text("'created'::order_status"),
    )

    # Опционально: связь с платежом (если таблица payments уже есть)
    # payment_id: Mapped[uuid.UUID | None] = mapped_column(
    #     UUID(as_uuid=True),
    #     ForeignKey("payments.id", ondelete="SET NULL"),
    #     index=True,
    #     nullable=True,
    # )
    payments: Mapped[list["Payment"]] = relationship(back_populates="orders")

    # ORM-связи (при условии, что в Seller/Customer есть back_populates)
    seller: Mapped["Seller"] = relationship(back_populates="orders")
    customer: Mapped["Customer"] = relationship(back_populates="orders")
    # payment: Mapped["Payment"] = relationship(back_populates="order", uselist=False)