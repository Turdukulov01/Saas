from __future__ import annotations

import uuid
from typing import Sequence, Mapping, Any

from sqlalchemy import select, update, delete
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from dbpostgres.item.product import Product as ProductModel


class ProductRepository:
    """Низкоуровневые операции с таблицей products."""

    @staticmethod
    async def list_by_seller(
        db: AsyncSession,
        seller_id: uuid.UUID,
        *,
        only_active: bool = True,
        limit: int | None = None,
        offset: int | None = None,
    ) -> Sequence[ProductModel]:
        stmt = (
            select(ProductModel)
            .where(ProductModel.seller_id == seller_id)
            .order_by(ProductModel.created_at.desc())
        )
        if only_active:
            stmt = stmt.where(ProductModel.is_active.is_(True))
        if offset:
            stmt = stmt.offset(offset)
        if limit:
            stmt = stmt.limit(limit)
        result = await db.execute(stmt)
        return result.scalars().all()

    @staticmethod
    async def get(
        db: AsyncSession,
        product_id: uuid.UUID,
        *,
        seller_id: uuid.UUID | None = None,
        with_images: bool = False,
    ) -> ProductModel | None:
        stmt = select(ProductModel).where(ProductModel.id == product_id)
        if seller_id is not None:
            stmt = stmt.where(ProductModel.seller_id == seller_id)
        if with_images:
            stmt = stmt.options(joinedload(ProductModel.images))
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    @staticmethod
    async def create(db: AsyncSession, data: Mapping[str, Any]) -> ProductModel:
        obj = ProductModel(**data)
        db.add(obj)
        await db.flush()          # получим PK без полного commit
        await db.refresh(obj)
        await db.commit()
        return obj

    @staticmethod
    async def update(
        db: AsyncSession,
        product_id: uuid.UUID,
        data: Mapping[str, Any],
        *,
        seller_id: uuid.UUID | None = None,
    ) -> ProductModel | None:
        stmt = update(ProductModel).where(ProductModel.id == product_id).values(**data).returning(ProductModel)
        if seller_id is not None:
            stmt = stmt.where(ProductModel.seller_id == seller_id)
        result = await db.execute(stmt)
        row = result.fetchone()
        if row is None:
            await db.rollback()
            return None
        await db.commit()
        # row[0] — это ProductModel благодаря .returning(Model)
        return row[0]

    @staticmethod
    async def delete(
        db: AsyncSession,
        product_id: uuid.UUID,
        *,
        seller_id: uuid.UUID | None = None,
    ) -> int:
        stmt = delete(ProductModel).where(ProductModel.id == product_id)
        if seller_id is not None:
            stmt = stmt.where(ProductModel.seller_id == seller_id)
        result = await db.execute(stmt)
        await db.commit()
        return result.rowcount or 0
