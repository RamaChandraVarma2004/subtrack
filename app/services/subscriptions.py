import uuid
from decimal import Decimal
from sqlalchemy.orm import Session
from datetime import date, timedelta

from app.models import Subscription, User
from app.schemas.subscription import SubscriptionCreate,SubscriptionUpdate


def create_subscription(
    subscription_data: SubscriptionCreate,
    db: Session,
    current_user: User
):
    new_subscription = Subscription(
        **subscription_data.model_dump(),
        user_id=current_user.id,
        status="active"
    )

    db.add(new_subscription)
    db.commit()
    db.refresh(new_subscription)

    return new_subscription


def get_user_subscriptions(
        db: Session,
        current_user: User,
        status_filter: str | None = None,
        billing_cycle: str | None = None,
        skip: int = 0,
        limit: int = 20
        ):
    query = db.query(Subscription).filter(
        Subscription.user_id == current_user.id
    )

    if status_filter:
        query = query.filter(Subscription.status == status_filter)

    if billing_cycle:
        query = query.filter(Subscription.billing_cycle == billing_cycle)

    subscriptions = query.offset(skip).limit(limit).all()

    return subscriptions


def get_subscription_by_id(
    subscription_id: uuid.UUID,
    db: Session,
    current_user: User
):
    return db.query(Subscription).filter(
        Subscription.id == subscription_id,
        Subscription.user_id == current_user.id
    ).first()

def update_subscription(
    subscription_id: uuid.UUID,
    subscription_data: SubscriptionUpdate,
    db: Session,
    current_user: User
):
    subscription = db.query(Subscription).filter(
        Subscription.id == subscription_id,
        Subscription.user_id == current_user.id
    ).first()

    if subscription is None:
        return None

    update_data = subscription_data.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(subscription, key, value)

    db.commit()
    db.refresh(subscription)

    return subscription


def update_subscription_status(
    subscription_id: uuid.UUID,
    status: str,
    db: Session,
    current_user: User
):
    subscription = db.query(Subscription).filter(
        Subscription.id == subscription_id,
        Subscription.user_id == current_user.id
    ).first()

    if subscription is None:
        return None

    subscription.status = status
    if status == "cancelled":
        subscription.next_billing_date = None
    

    db.commit()
    db.refresh(subscription)

    return subscription

def delete_subscription(
        subscription_id : uuid.UUID,
        db: Session,
        current_user : User
):
    subscription = db.query(Subscription).filter(
        Subscription.id == subscription_id,
        Subscription.user_id == current_user.id
    ).first()

    if subscription is None:
        return None

    db.delete(subscription)
    db.commit()

    return True

def get_spending_summary(db: Session, current_user: User):
    subscriptions = db.query(Subscription).filter(
        Subscription.user_id == current_user.id,
        Subscription.status == "active"
    ).all()

    monthly_spending = Decimal("0.00")

    cycle_months = {
        "monthly": 1,
        "quarterly": 3,
        "half_yearly": 6,
        "yearly": 12
    }

    for subscription in subscriptions:
        monthly_spending += (
            subscription.amount / cycle_months[subscription.billing_cycle]
        )

    return {
        "monthly_spending": monthly_spending.quantize(Decimal("0.01")),
        "yearly_spending": (monthly_spending * 12).quantize(Decimal("0.01"))
    }

def get_upcoming_renewals(db: Session, current_user: User):
    today = date.today()
    reminder_date = today + timedelta(days=7)

    return db.query(Subscription).filter(
        Subscription.user_id == current_user.id,
        Subscription.status == "active",
        Subscription.next_billing_date >= today,
        Subscription.next_billing_date <= reminder_date
    ).order_by(Subscription.next_billing_date).all()
