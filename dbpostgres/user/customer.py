from sqlalchemy.dialects.postgresql import CITEXT

from dbpostgres.base_models import Base

from sqlalchemy.orm import mapped_column, Mapped
from sqlalchemy import String, ForeignKey, BigInteger, TIMESTAMP, text


class Customer(Base):
    __tablename__ = "customers"

    avatar_url: Mapped[str | None] = mapped_column(
        String,
        nullable=False
    )

    seller_id: Mapped[int] = mapped_column(
        ForeignKey("sellers.id",
        ondelete="RESTRICT"),
        index=True,
        nullable=False
    )

    phone: Mapped[str | None] = mapped_column(
        String(16),
        nullable=True
    )

    tg_user_id: Mapped[int | None] = mapped_column(
        BigInteger,
        index=True,
        nullable=True,
    )

    name: Mapped[str | None] = mapped_column(
        CITEXT
    )

    language_code: Mapped[str | None] = mapped_column(
        String(10)
    )

    first_seen_at: Mapped[str] = mapped_column(
        TIMESTAMP(timezone=True),
        server_default=text("now()"),
        nullable=False
    )

    last_seen_at: Mapped[str | None] = mapped_column(
        TIMESTAMP(timezone=True)
    )


