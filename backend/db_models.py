from datetime import UTC, datetime

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from backend.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, nullable=False)
    password = Column(String(255), nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        default=datetime.now(UTC)
    )

    saved_items = relationship(
        "SavedItems",
        back_populates="user"
    )


class SavedItems(Base):
    __tablename__ = "saved_items"

    id = Column(Integer, primary_key=True, index=True)

    title = Column(String(255), nullable=False)

    description = Column(Text)

    url = Column(String(255), nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        default=datetime.now(UTC)
    )

    user_id = Column(ForeignKey("users.id"), nullable=False)
    user = relationship("User", back_populates="saved_items")
    classification = relationship(
        "Classification",
        back_populates="saved_item"
    )


class Classification(Base):
    __tablename__ = "classifications"

    id = Column(Integer, primary_key=True, index=True)

    topic = Column(String(255), nullable=False)
    subtopic = Column(String(255), nullable=False)
    depth = Column(String(255), nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        default=datetime.now(UTC)
    )

    saved_item_id = Column(ForeignKey("saved_items.id"), nullable=False)
    saved_item = relationship("SavedItems", back_populates="classification")