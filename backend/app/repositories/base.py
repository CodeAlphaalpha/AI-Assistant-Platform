"""Base repository pattern for data access layer."""

from typing import Generic, TypeVar, Type, Optional, List, Any
from uuid import UUID

from sqlalchemy import Select, select, func, delete
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import DeclarativeBase

from app.core.logging import get_logger
from app.utils.pagination import PaginationParams, PageInfo, paginate

ModelType = TypeVar("ModelType", bound=DeclarativeBase)

logger = get_logger("repository")


class BaseRepository(Generic[ModelType]):
    """Base repository with common CRUD operations."""

    def __init__(self, model: Type[ModelType], session: AsyncSession):
        """
        Initialize repository.
        
        Args:
            model: SQLAlchemy model class
            session: Database session
        """
        self.model = model
        self.session = session

    async def create(self, **kwargs) -> ModelType:
        """Create a new record."""
        instance = self.model(**kwargs)
        self.session.add(instance)
        await self.session.commit()
        await self.session.refresh(instance)
        logger.debug(f"Created {self.model.__name__}: {instance}")
        return instance

    async def get_by_id(self, id: UUID) -> Optional[ModelType]:
        """Get record by ID."""
        result = await self.session.execute(
            select(self.model).filter(self.model.id == id)
        )
        return result.scalars().first()

    async def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
        order_by: Optional[Any] = None,
    ) -> List[ModelType]:
        """Get all records with optional pagination."""
        query = select(self.model)
        
        if order_by is not None:
            query = query.order_by(order_by)
        
        query = query.offset(skip).limit(limit)
        result = await self.session.execute(query)
        return result.scalars().all()

    async def get_paginated(
        self,
        pagination: PaginationParams,
        filters: Optional[List] = None,
        order_by: Optional[Any] = None,
    ) -> tuple[List[ModelType], PageInfo]:
        """Get paginated records with filters."""
        query = select(self.model)
        
        if filters:
            for filter_condition in filters:
                query = query.filter(filter_condition)
        
        if order_by is not None:
            query = query.order_by(order_by)
        
        return await paginate(self.session, query, pagination)

    async def update(self, id: UUID, **kwargs) -> Optional[ModelType]:
        """Update record by ID."""
        instance = await self.get_by_id(id)
        if not instance:
            return None
        
        for key, value in kwargs.items():
            if hasattr(instance, key):
                setattr(instance, key, value)
        
        await self.session.commit()
        await self.session.refresh(instance)
        logger.debug(f"Updated {self.model.__name__}: {id}")
        return instance

    async def delete(self, id: UUID) -> bool:
        """Delete record by ID."""
        instance = await self.get_by_id(id)
        if not instance:
            return False
        
        await self.session.delete(instance)
        await self.session.commit()
        logger.debug(f"Deleted {self.model.__name__}: {id}")
        return True

    async def delete_many(self, filters: List) -> int:
        """Delete multiple records matching filters."""
        stmt = delete(self.model)
        for filter_condition in filters:
            stmt = stmt.where(filter_condition)
        
        result = await self.session.execute(stmt)
        await self.session.commit()
        deleted_count = result.rowcount
        logger.debug(f"Deleted {deleted_count} {self.model.__name__} records")
        return deleted_count

    async def count(self, filters: Optional[List] = None) -> int:
        """Count records with optional filters."""
        query = select(func.count(self.model.id))
        
        if filters:
            for filter_condition in filters:
                query = query.filter(filter_condition)
        
        result = await self.session.execute(query)
        return result.scalar() or 0

    async def exists(self, id: UUID) -> bool:
        """Check if record exists."""
        result = await self.session.execute(
            select(func.count(self.model.id)).filter(self.model.id == id)
        )
        return (result.scalar() or 0) > 0

    async def get_by_field(self, field: str, value: Any) -> Optional[ModelType]:
        """Get record by any field."""
        if not hasattr(self.model, field):
            return None
        
        result = await self.session.execute(
            select(self.model).filter(getattr(self.model, field) == value)
        )
        return result.scalars().first()

    async def get_many_by_field(
        self, field: str, value: Any, limit: int = 100
    ) -> List[ModelType]:
        """Get multiple records by field value."""
        if not hasattr(self.model, field):
            return []
        
        result = await self.session.execute(
            select(self.model)
            .filter(getattr(self.model, field) == value)
            .limit(limit)
        )
        return result.scalars().all()
