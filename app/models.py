from sqlalchemy import String,Uuid,DateTime, func,ForeignKey ,Numeric,Date
from sqlalchemy.orm import DeclarativeBase,Mapped,mapped_column,relationship
from datetime import datetime,date
from decimal import Decimal
import uuid

class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"
    #columns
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

    #relationship with subscriptions
    subscriptions : Mapped[list["Subscription"]] = relationship(back_populates="user")



class Subscription(Base):
    __tablename__ = "subscriptions"
    #columns
    id: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        primary_key=True,
        default=uuid.uuid4
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        ForeignKey("users.id",ondelete="CASCADE"),
        nullable=False
    )

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    billing_cycle: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    amount: Mapped[Decimal] = mapped_column(
        Numeric(10,2),
        nullable=False
    )

    currency: Mapped[str] = mapped_column(
        String(3),
        server_default="INR",
        nullable=False
    )

    start_date: Mapped[date] = mapped_column(
        Date,
        nullable=False
    )

    next_billing_date: Mapped[date | None] = mapped_column(
        Date,
        nullable=True
    )

    valid_until: Mapped[date | None] = mapped_column(
        Date,
        nullable=True
    )

    status: Mapped[str] = mapped_column(
        String(10),
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )
    
    #relationship with user
    user: Mapped["User"] = relationship(back_populates="subscriptions")
