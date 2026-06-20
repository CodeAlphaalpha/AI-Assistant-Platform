"""User repository for data access."""

from typing import Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import User
from app.repositories.base import BaseRepository


class UserRepository(BaseRepository[User]):
    """Repository for User model operations."""

    def __init__(self, session: AsyncSession):
        super().__init__(User, session)

    async def get_by_email(self, email: str) -> Optional[User]:
        """Get user by email address."""
        result = await self.session.execute(
            select(User).filter(User.email == email.lower())
        )
        return result.scalars().first()

    async def email_exists(self, email: str) -> bool:
        """Check if email already exists."""
        user = await self.get_by_email(email)
        return user is not None

    async def get_active_users(self, skip: int = 0, limit: int = 100):
        """Get all active users."""
        result = await self.session.execute(
            select(User)
            .filter(User.is_active == True)
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def deactivate_user(self, user_id) -> bool:
        """Soft delete by deactivating user."""
        user = await self.get_by_id(user_id)
        if not user:
            return False
        
        user.is_active = False
        await self.session.commit()
        return True

    async def activate_user(self, user_id) -> bool:
        """Reactivate deactivated user."""
        user = await self.get_by_id(user_id)
        if not user:
            return False
        
        user.is_active = True
        await self.session.commit()
        return True
