import uuid
from datetime import date, datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class SubscriptionCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    billing_cycle: Literal["monthly", "quarterly", "half_yearly", "yearly"]
    amount: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    currency: str = Field(default="INR", min_length=3, max_length=3)
    start_date: date
    next_billing_date: date | None = None
    valid_until: date | None = None


class SubscriptionResponse(BaseModel):
    id: uuid.UUID
    name: str
    billing_cycle: str
    amount: Decimal
    currency: str
    start_date: date
    next_billing_date: date | None
    valid_until: date | None
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class SubscriptionUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    billing_cycle: Literal["monthly", "quarterly", "half_yearly", "yearly"] | None = None
    amount: Decimal | None = Field(default=None, gt=0, max_digits=10, decimal_places=2)
    currency: str | None = Field(default=None, min_length=3, max_length=3)
    start_date: date | None = None
    next_billing_date: date | None = None
    valid_until: date | None = None

class SubscriptionStatusUpdate(BaseModel):
    status: Literal["active", "cancelled"]

class SpendingSummaryResponse(BaseModel):
    monthly_spending: Decimal
    yearly_spending: Decimal