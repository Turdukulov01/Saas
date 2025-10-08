import uuid
import sqlalchemy as sa
from sqlalchemy import Integer, Boolean, TEXT, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from dbPostgres.base_models import Base

# ВАЖНО: объяви этот Enum один раз в проекте (не дублируй в разных файлах)
storage_enum = sa.Enum("telegram", "s3", "local", name="image_storage")

class ProductImage(Base):
    __tablename__ = "product_images"

    # id, created_at, updated_at, is_active — уже есть в Base

    product_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("products.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )

    # Носители (используем одно из двух)
    tg_file_id: Mapped[str | None] = mapped_column(TEXT, nullable=True)
    url:        Mapped[str | None] = mapped_column(sa.String(1024), nullable=True)

    storage: Mapped[str] = mapped_column(
        storage_enum, nullable=False, server_default=sa.text("'telegram'")
    )

    content_type: Mapped[str | None] = mapped_column(sa.String(100), nullable=True)
    size:         Mapped[int  | None] = mapped_column(Integer, nullable=True)
    width:        Mapped[int  | None] = mapped_column(Integer, nullable=True)
    height:       Mapped[int  | None] = mapped_column(Integer, nullable=True)

    is_primary: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=sa.text("false"))
    sort_order: Mapped[int]  = mapped_column(Integer, nullable=False, server_default=sa.text("0"))

    product: Mapped["Product"] = relationship(back_populates="images")

    __table_args__ = (
        # хотя бы один источник изображения должен быть указан
        sa.CheckConstraint(
            "(tg_file_id IS NOT NULL) OR (url IS NOT NULL)",
            name="ck_product_images_has_source",
        ),
        sa.CheckConstraint("size IS NULL OR size >= 0",   name="ck_product_images_size_nonneg"),
        sa.CheckConstraint("width IS NULL OR width >= 0",  name="ck_product_images_width_nonneg"),
        sa.CheckConstraint("height IS NULL OR height >= 0", name="ck_product_images_height_nonneg"),
        # Ровно одна главная картинка на товар (partial unique индекс)
        sa.Index(
            "uq_product_images_primary_per_product",
            "product_id",
            unique=True,
            postgresql_where=sa.text("is_primary = true"),
        ),
        # Ускорим сортировку
        sa.Index("ix_product_images_product_sort", "product_id", "sort_order"),
    )

