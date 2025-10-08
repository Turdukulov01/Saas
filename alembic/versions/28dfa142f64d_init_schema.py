"""init schema

Revision ID: 28dfa142f64d
Revises:
Create Date: 2025-09-28 15:08:04.724986
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql as pg

# revision identifiers, used by Alembic.
revision: str = "28dfa142f64d"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 0) Базовые экстеншены сразу, чтобы не ловить «не существует»
    op.execute("CREATE EXTENSION IF NOT EXISTS pgcrypto;")  # gen_random_uuid()
    op.execute("CREATE EXTENSION IF NOT EXISTS citext;")    # CITEXT для email'ов

    # 1) ENUM для статуса заказа (нижний регистр — канонично)
    op.execute(
        """
        DO $$
        BEGIN
          IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'order_status') THEN
            CREATE TYPE order_status AS ENUM (
              'created','pending','paid','cancelled','failed','shipped'
            );
          END IF;
        END$$;
        """
    )

    # 2) sellers — арендатор (мультиаренда)
    op.create_table(
        "sellers",
        sa.Column(
            "id",
            pg.UUID(as_uuid=True),
            primary_key=True,
            nullable=False,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column("email", pg.CITEXT(), nullable=False, unique=True),
        sa.Column("password_hash", sa.String(255)),
        sa.Column("name", sa.String(64), nullable=False),
        sa.Column("tg_chat_ig", sa.BigInteger),  # если нужен чат айди продавца
        sa.Column(
            "trial_ends_at",
            sa.TIMESTAMP(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column("is_active", sa.Boolean, nullable=False, server_default=sa.text("true")),
        sa.Column("created_at", sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.Column("updated_at", sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.text("now()")),
    )

    # 3) customers — покупатели телеграм-канала продавца
    op.create_table(
        "customers",
        sa.Column(
            "id",
            pg.UUID(as_uuid=True),
            primary_key=True,
            nullable=False,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column(
            "seller_id",
            pg.UUID(as_uuid=True),
            sa.ForeignKey("sellers.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("tg_user_id", sa.BigInteger, nullable=True),
        sa.Column("name", sa.Text, nullable=True),
        sa.Column("phone", sa.Text, nullable=True),
        sa.Column("language_code", sa.String(10), nullable=True),
        sa.Column(
            "first_seen_at",
            sa.TIMESTAMP(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column("last_seen_at", sa.TIMESTAMP(timezone=True)),
        sa.Column("created_at", sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.Column("updated_at", sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.text("now()")),
    )
    op.create_index("ix_customers_seller", "customers", ["seller_id"])
    op.create_index("ix_customers_tg", "customers", ["tg_user_id"])
    # partial unique по (seller_id, tg_user_id) — только если tg_user_id не NULL
    op.execute(
        """
        CREATE UNIQUE INDEX customers_seller_tg_user_uniq
        ON customers (seller_id, tg_user_id)
        WHERE tg_user_id IS NOT NULL;
        """
    )

    # 4) orders — заказы
    op.create_table(
        "orders",
        sa.Column(
            "id",
            pg.UUID(as_uuid=True),
            primary_key=True,
            nullable=False,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column(
            "seller_id",
            pg.UUID(as_uuid=True),
            sa.ForeignKey("sellers.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column(
            "customer_id",
            pg.UUID(as_uuid=True),
            sa.ForeignKey("customers.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        # MVP: items в JSONB (потом легко вынести в order_items)
        sa.Column("items", pg.JSONB(), nullable=False, server_default=sa.text("'[]'::jsonb")),
        # КОЛОНКА ENUM: используем уже созданный тип, не создаём повторно
        sa.Column(
            "status",
            pg.ENUM(name="order_status", create_type=False),
            nullable=False,
            server_default=sa.text("'created'::order_status"),
        ),
        sa.Column("total_amount", sa.Integer, nullable=False, server_default="0"),
        sa.Column("is_active", sa.Boolean, nullable=False, server_default=sa.text("true")),
        sa.Column("created_at", sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.Column("updated_at", sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.text("now()")),
    )
    op.create_index("ix_orders_seller", "orders", ["seller_id"])
    op.create_index("ix_orders_customer", "orders", ["customer_id"])
    op.create_index("ix_orders_items_gin", "orders", ["items"], postgresql_using="gin")


def downgrade() -> None:
    # откатываемся в обратном порядке зависимостей
    op.drop_index("ix_orders_items_gin", table_name="orders")
    op.drop_index("ix_orders_customer", table_name="orders")
    op.drop_index("ix_orders_seller", table_name="orders")
    op.drop_table("orders")

    op.execute("DROP INDEX IF EXISTS customers_seller_tg_user_uniq;")
    op.drop_index("ix_customers_tg", table_name="customers")
    op.drop_index("ix_customers_seller", table_name="customers")
    op.drop_table("customers")

    op.drop_table("sellers")

    # Тип ENUM обычно не дропаем в downgrade (могут быть зависимости у других ревизий).
    # Если очень надо — раскомментируй:
    # op.execute("DROP TYPE IF EXISTS order_status;")
