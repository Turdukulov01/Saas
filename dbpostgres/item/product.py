import uuid
from decimal import Decimal

from sqlalchemy import ForeignKey, String, TEXT, Numeric
from sqlalchemy.dialects.postgresql.base import UUID
from dbpostgres.base_models import Base
from sqlalchemy.orm import mapped_column, Mapped, relationship


class Product(Base):
    __tablename__ = "products"

    seller_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("sellers.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    price_amount: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False
    )

    price_currency: Mapped[str] = mapped_column(
        String(3),
        nullable=False,
        default="KGS"
    )

    stock: Mapped[int] = mapped_column(
        default=0,
        nullable=False
    )

    title: Mapped[str] = mapped_column(
        String(200),
        nullable=False
    )

    image_tg_file_id: Mapped[str| None] = mapped_column(
        TEXT,
        nullable= False
    )

    image_url: Mapped[str| None] = mapped_column(
        TEXT,
        nullable=False
    )

    seller: Mapped["Seller"] = relationship(
        back_populates="products"
    )











