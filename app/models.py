from sqlalchemy import String,Uuid,DateTime, func
from sqlalchemy.orm import DeclarativeBase,Mapped,mapped_column
from datetime import datetime

import uuid

class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        primary_key=True,
        default = uuid.uuid4
    )

    username: Mapped[str] = mapped_column(
        String(50),
        nullable = False   
    )

    email: Mapped[str] = mapped_column(
        String(255),
        nullable = False,
        unique = True
    )

    password_hash: Mapped[str] = mapped_column(
        String(255),
        nullable = False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )