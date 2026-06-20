"""Conversation repository for data access."""

from typing import List, Optional
from uuid import UUID

from sqlalchemy import select, desc, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.models import Conversation, Message
from app.repositories.base import BaseRepository
from app.utils.pagination import PaginationParams, PageInfo, paginate


class ConversationRepository(BaseRepository[Conversation]):
    """Repository for Conversation model operations."""

    def __init__(self, session: AsyncSession):
        super().__init__(Conversation, session)

    async def get_user_conversations(
        self,
        user_id: UUID,
        pagination: PaginationParams,
        archived: bool = False,
    ) -> tuple[List[Conversation], PageInfo]:
        """Get conversations for a user with pagination."""
        query = (
            select(Conversation)
            .filter(
                Conversation.user_id == user_id,
                Conversation.is_archived == archived
            )
            .order_by(desc(Conversation.updated_at))
        )
        return await paginate(self.session, query, pagination)

    async def get_with_messages(
        self, conversation_id: UUID, user_id: UUID
    ) -> Optional[Conversation]:
        """Get conversation with all messages loaded."""
        result = await self.session.execute(
            select(Conversation)
            .options(selectinload(Conversation.messages))
            .filter(
                Conversation.id == conversation_id,
                Conversation.user_id == user_id
            )
        )
        return result.scalars().first()

    async def archive_conversation(self, conversation_id: UUID) -> bool:
        """Archive a conversation."""
        return await self.update(conversation_id, is_archived=True) is not None

    async def unarchive_conversation(self, conversation_id: UUID) -> bool:
        """Unarchive a conversation."""
        return await self.update(conversation_id, is_archived=False) is not None

    async def get_user_conversation_count(self, user_id: UUID) -> int:
        """Get total conversation count for user."""
        result = await self.session.execute(
            select(func.count(Conversation.id))
            .filter(Conversation.user_id == user_id)
        )
        return result.scalar() or 0

    async def search_conversations(
        self, user_id: UUID, search_query: str, limit: int = 20
    ) -> List[Conversation]:
        """Search conversations by title."""
        result = await self.session.execute(
            select(Conversation)
            .filter(
                Conversation.user_id == user_id,
                Conversation.title.ilike(f"%{search_query}%")
            )
            .order_by(desc(Conversation.updated_at))
            .limit(limit)
        )
        return result.scalars().all()


class MessageRepository(BaseRepository[Message]):
    """Repository for Message model operations."""

    def __init__(self, session: AsyncSession):
        super().__init__(Message, session)

    async def get_conversation_messages(
        self,
        conversation_id: UUID,
        pagination: PaginationParams,
    ) -> tuple[List[Message], PageInfo]:
        """Get messages for a conversation with pagination."""
        query = (
            select(Message)
            .filter(Message.conversation_id == conversation_id)
            .order_by(Message.created_at)
        )
        return await paginate(self.session, query, pagination)

    async def get_latest_messages(
        self, conversation_id: UUID, limit: int = 50
    ) -> List[Message]:
        """Get latest N messages from conversation."""
        result = await self.session.execute(
            select(Message)
            .filter(Message.conversation_id == conversation_id)
            .order_by(desc(Message.created_at))
            .limit(limit)
        )
        return list(reversed(result.scalars().all()))

    async def count_conversation_messages(self, conversation_id: UUID) -> int:
        """Count messages in conversation."""
        result = await self.session.execute(
            select(func.count(Message.id))
            .filter(Message.conversation_id == conversation_id)
        )
        return result.scalar() or 0
