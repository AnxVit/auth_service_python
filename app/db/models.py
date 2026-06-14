from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, Enum, DateTime, func

from datetime import datetime, timezone

from app.db.base import Base

ROLE_USER = "user"

USERS_TABLE = "users"

class User(Base):
    __tablename__ = USERS_TABLE

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(50), nullable=False, unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(100), nullable=False)
    role: Mapped[str] = mapped_column(Enum(ROLE_USER, 
        name="user_role",
        create_type=True
    ), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), 
        default=lambda: datetime.now(timezone.utc),
        server_default=func.now(), 
        nullable=False)