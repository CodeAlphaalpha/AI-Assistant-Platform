"""Pagination utilities for API responses."""

from typing import Generic, TypeVar, List, Optional
from pydantic import BaseModel, Field
from sqlalchemy import Select, func
from sqlalchemy.ext.asyncio import AsyncSession

T = TypeVar("T")


class PaginationParams(BaseModel):
    """Standard pagination parameters."""
    page: int = Field(default=1, ge=1, description="Page number (1-indexed)")
    page_size: int = Field(default=20, ge=1, le=100, description="Items per page")
    
    @property
    def offset(self) -> int:
        """Calculate SQL offset."""
        return (self.page - 1) * self.page_size
    
    @property
    def limit(self) -> int:
        """Get SQL limit."""
        return self.page_size


class PageInfo(BaseModel):
    """Pagination metadata."""
    page: int
    page_size: int
    total_items: int
    total_pages: int
    has_next: bool
    has_previous: bool


class PaginatedResponse(BaseModel, Generic[T]):
    """Generic paginated response."""
    items: List[T]
    page_info: PageInfo


async def paginate(
    session: AsyncSession,
    query: Select,
    params: PaginationParams,
) -> tuple[List, PageInfo]:
    """
    Paginate a SQLAlchemy query.
    
    Args:
        session: Database session
        query: SQLAlchemy select query
        params: Pagination parameters
    
    Returns:
        Tuple of (items, page_info)
    
    Example:
        query = select(User).filter(User.is_active == True)
        items, page_info = await paginate(session, query, PaginationParams(page=1, page_size=20))
    """
    # Get total count
    count_query = query.with_only_columns(func.count()).order_by(None)
    total_result = await session.execute(count_query)
    total_items = total_result.scalar() or 0
    
    # Calculate pagination
    total_pages = (total_items + params.page_size - 1) // params.page_size
    has_next = params.page < total_pages
    has_previous = params.page > 1
    
    # Get paginated items
    paginated_query = query.offset(params.offset).limit(params.limit)
    result = await session.execute(paginated_query)
    items = result.scalars().all()
    
    # Build page info
    page_info = PageInfo(
        page=params.page,
        page_size=params.page_size,
        total_items=total_items,
        total_pages=total_pages,
        has_next=has_next,
        has_previous=has_previous,
    )
    
    return items, page_info


def create_paginated_response(
    items: List[T],
    page_info: PageInfo,
) -> PaginatedResponse[T]:
    """Create a paginated response."""
    return PaginatedResponse(items=items, page_info=page_info)


# ── Cursor-based Pagination (for real-time feeds) ────────────────

class CursorParams(BaseModel):
    """Cursor-based pagination parameters."""
    cursor: Optional[str] = None
    limit: int = Field(default=20, ge=1, le=100)


class CursorPageInfo(BaseModel):
    """Cursor pagination metadata."""
    next_cursor: Optional[str] = None
    has_more: bool = False


class CursorPaginatedResponse(BaseModel, Generic[T]):
    """Generic cursor-paginated response."""
    items: List[T]
    page_info: CursorPageInfo
