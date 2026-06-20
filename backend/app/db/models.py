"""SQLAlchemy ORM models for LinguaAI."""

import uuid
from datetime import datetime, timezone

from sqlalchemy import Column, String, DateTime, ForeignKey, Text, Boolean, Integer, Enum as SAEnum
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship

from app.db.database import Base


# ── Utility ──────────────────────────────────────────────────────

def utcnow():
    return datetime.now(timezone.utc)


# ── User ─────────────────────────────────────────────────────────

class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, index=True, nullable=False)
    full_name = Column(String(255), nullable=True)
    avatar_url = Column(String(512), nullable=True)
    hashed_password = Column(String(255), nullable=False)
    role = Column(String(20), default="user", nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    preferred_language = Column(String(10), default="en", nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    # Relationships
    conversations = relationship("Conversation", back_populates="user", lazy="selectin")
    meetings = relationship("Meeting", back_populates="user", lazy="selectin")
    documents = relationship("Document", back_populates="user", lazy="selectin")

    def __repr__(self):
        return f"<User {self.email}>"


# ── Conversation ─────────────────────────────────────────────────

class Conversation(Base):
    __tablename__ = "conversations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(255), nullable=True)
    source_lang = Column(String(10), nullable=True)
    target_lang = Column(String(10), nullable=True)
    is_archived = Column(Boolean, default=False, nullable=False)
    message_count = Column(Integer, default=0, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    # Relationships
    user = relationship("User", back_populates="conversations")
    messages = relationship("Message", back_populates="conversation", cascade="all, delete-orphan", order_by="Message.created_at")

    def __repr__(self):
        return f"<Conversation {self.title}>"


# ── Message ──────────────────────────────────────────────────────

class Message(Base):
    __tablename__ = "messages"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    conversation_id = Column(UUID(as_uuid=True), ForeignKey("conversations.id", ondelete="CASCADE"), nullable=False, index=True)
    sender = Column(String(20), default="user", nullable=False)  # "user" | "assistant"
    source_lang = Column(String(10), nullable=True)
    target_lang = Column(String(10), nullable=True)
    original_text = Column(Text, nullable=False)
    translated_text = Column(Text, nullable=True)
    audio_url = Column(String(512), nullable=True)
    summary = Column(Text, nullable=True)
    intent = Column(Text, nullable=True)
    tone = Column(String(50), nullable=True)
    action_items = Column(JSONB, nullable=True, default=list)
    suggested_replies = Column(JSONB, nullable=True, default=list)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    # Relationships
    conversation = relationship("Conversation", back_populates="messages")

    def __repr__(self):
        return f"<Message {self.id} in {self.conversation_id}>"


# ── Meeting ──────────────────────────────────────────────────────

class Meeting(Base):
    __tablename__ = "meetings"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(255), nullable=False, default="Untitled Meeting")
    status = Column(String(20), default="pending", nullable=False)  # pending | processing | completed | failed
    audio_file_url = Column(String(512), nullable=True)
    duration_seconds = Column(Integer, nullable=True)
    source_lang = Column(String(10), nullable=True)
    target_lang = Column(String(10), nullable=True)
    transcript = Column(Text, nullable=True)
    translated_transcript = Column(Text, nullable=True)
    summary = Column(Text, nullable=True)
    action_items = Column(JSONB, nullable=True, default=list)
    key_decisions = Column(JSONB, nullable=True, default=list)
    follow_up_email = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    # Relationships
    user = relationship("User", back_populates="meetings")

    def __repr__(self):
        return f"<Meeting {self.title}>"


# ── Document ─────────────────────────────────────────────────────

class Document(Base):
    __tablename__ = "documents"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    file_name = Column(String(255), nullable=False)
    file_url = Column(String(512), nullable=False)
    file_type = Column(String(20), nullable=False)
    file_size_bytes = Column(Integer, nullable=True)
    source_lang = Column(String(10), nullable=True)
    target_lang = Column(String(10), nullable=True)
    status = Column(String(20), default="pending", nullable=False)  # pending | processing | completed | failed
    translated_file_url = Column(String(512), nullable=True)
    extracted_text = Column(Text, nullable=True)
    translated_text = Column(Text, nullable=True)
    summary = Column(Text, nullable=True)
    key_points = Column(JSONB, nullable=True, default=list)
    action_items = Column(JSONB, nullable=True, default=list)
    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    # Relationships
    user = relationship("User", back_populates="documents")

    def __repr__(self):
        return f"<Document {self.file_name}>"
