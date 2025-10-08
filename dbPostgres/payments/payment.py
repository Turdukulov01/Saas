import uuid
from decimal import Decimal
import sqlalchemy as sa
from sqlalchemy import String, Numeric, ForeignKey, text
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.ext.mutable import MutableDict
from sqlalchemy.orm import Mapped, mapped_column, relationship

from dbPostgres.base_models import Base
from utils.utilsEnum.payment_enum_utils import PaymentStatusEnum, payment_status

class Payment(Base):
    __tablename__ = "payments"

    order_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("orders.id", ondelete="RESTRICT"),
        index=True,
        nullable=False,
    )

    provider: Mapped[str] = mapped_column(String(32), nullable=False)
    provider_txn_id: Mapped[str | None] = mapped_column(String(128), nullable=True, index=True)

    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), nullable=False, server_default=text("'KGS'"))

    status: Mapped[PaymentStatusEnum] = mapped_column(
        payment_status, nullable=False, server_default=text("'initiated'::payment_status")
    )

    meta: Mapped[dict] = mapped_column(
        MutableDict.as_mutable(JSONB),
        nullable=False,
        server_default=text("'{}'::jsonb"),
    )

    order: Mapped["Order"] = relationship(back_populates="payments")

    __table_args__ = (
        # включишь, если провайдер всегда даёт уникальный txn_id
        # sa.UniqueConstraint("provider", "provider_txn_id", name="uq_payment_provider_txn"),
    )
