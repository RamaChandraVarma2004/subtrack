from fastapi import APIRouter, Depends, status, HTTPException, Query
from sqlalchemy.orm import Session

import uuid
from app.database import get_db
from app.dependencies import get_current_user
from app.models import User,Subscription
from app.schemas.subscription import SubscriptionCreate, SubscriptionResponse ,SubscriptionUpdate,SubscriptionStatusUpdate,SpendingSummaryResponse
from app.services.subscriptions import create_subscription,get_upcoming_renewals
from app.services.subscriptions import get_user_subscriptions,delete_subscription,get_spending_summary
from app.services.subscriptions import get_subscription_by_id,update_subscription,update_subscription_status

router = APIRouter(prefix="/subscriptions", tags=["Subscriptions"])


@router.post("/",response_model=SubscriptionResponse,status_code=status.HTTP_201_CREATED)
def add_subscription(
    subscription_data: SubscriptionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return create_subscription(subscription_data, db, current_user)

@router.get("/reminders", response_model=list[SubscriptionResponse])
def upcoming_renewals(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return get_upcoming_renewals(db, current_user)

@router.get("/", response_model=list[SubscriptionResponse])
def get_subscriptions(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    status_filter: str | None = Query(
        default=None,
        pattern="^(active|cancelled)$"
    ),
    billing_cycle: str | None = Query(
        default=None,
        pattern="^(monthly|quarterly|half_yearly|yearly)$"
    ),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100)
    ):

    return get_user_subscriptions(db, current_user, status_filter, billing_cycle, skip, limit)

@router.get("/summary",response_model=SpendingSummaryResponse)
def spending_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return get_spending_summary(db, current_user)

@router.get("/{subscription_id}", response_model=SubscriptionResponse)
def get_subscription(
    subscription_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    subscription = get_subscription_by_id(
        subscription_id, db, current_user
    )

    if subscription is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Subscription not found"
        )

    return subscription


@router.patch("/{subscription_id}", response_model=SubscriptionResponse)
def edit_subscription(
    subscription_id: uuid.UUID,
    subscription_data: SubscriptionUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    subscription = update_subscription(
        subscription_id, subscription_data, db, current_user
    )

    if subscription is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Subscription not found"
        )

    return subscription


@router.patch("/{subscription_id}/status", response_model=SubscriptionResponse)
def change_subscription_status(
    subscription_id: uuid.UUID,
    status_data:SubscriptionStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    subscription = update_subscription_status(
        subscription_id,status_data.status, db, current_user
    )

    if subscription is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Subscription not found"
        )

    return subscription


@router.delete("/{subscription_id}",status_code=status.HTTP_204_NO_CONTENT)
def subscription_deletion(
        subscription_id:uuid.UUID,
        db: Session = Depends(get_db),
        current_user = Depends(get_current_user)
):
    subscription = delete_subscription(
        subscription_id,db,current_user
    )

    if subscription is None:
        raise HTTPException (
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Subscription not found"
        )

