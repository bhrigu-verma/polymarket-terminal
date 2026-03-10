"""
Alerts API endpoints.
"""
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from pydantic import BaseModel, Field

from app.core.db import get_db
from app.models.alert import Alert
from app.models.user import User
from app.core.security import get_current_active_user


router = APIRouter()


# Pydantic schemas
class AlertCreate(BaseModel):
    market_id: Optional[str] = None
    alert_type: str = Field(..., description="Alert type: price_above, price_below, volume_spike, whale, arbitrage, sentiment, resolution")
    condition: Optional[str] = Field(None, description="Condition: >, <, >=")
    target_value: Optional[float] = None
    notification_channel: str = Field(default="telegram", description="telegram, discord, email, webhook")


class AlertUpdate(BaseModel):
    alert_type: Optional[str] = None
    condition: Optional[str] = None
    target_value: Optional[float] = None
    is_active: Optional[bool] = None
    notification_channel: Optional[str] = None


class AlertResponse(BaseModel):
    id: int
    market_id: Optional[str]
    alert_type: str
    condition: Optional[str]
    target_value: Optional[float]
    is_active: bool
    is_triggered: bool
    triggered_at: Optional[str]
    triggered_value: Optional[float]
    notification_channel: str
    created_at: str

    class Config:
        from_attributes = True


@router.get("")
async def get_alerts(
    active_only: bool = Query(True, description="Show only active alerts"),
    alert_type: Optional[str] = Query(None, description="Filter by alert type"),
    limit: int = Query(50, ge=1, le=100),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """
    Get user's alerts.

    Returns:
        dict: User's alerts
    """
    query = select(Alert).where(Alert.user_id == current_user.id)

    if active_only:
        query = query.where(Alert.is_active == True)

    if alert_type:
        query = query.where(Alert.alert_type == alert_type)

    query = query.order_by(desc(Alert.created_at)).limit(limit)

    result = await db.execute(query)
    alerts = result.scalars().all()

    return {
        "alerts": [
            {
                "id": a.id,
                "market_id": a.market_id,
                "alert_type": a.alert_type,
                "condition": a.condition,
                "target_value": a.target_value,
                "is_active": a.is_active,
                "is_triggered": a.is_triggered,
                "triggered_at": a.triggered_at.isoformat() if a.triggered_at else None,
                "triggered_value": a.triggered_value,
                "notification_channel": a.notification_channel,
                "created_at": a.created_at.isoformat(),
            }
            for a in alerts
        ]
    }


@router.post("")
async def create_alert(
    alert_data: AlertCreate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """
    Create a new alert.

    Returns:
        dict: Created alert
    """
    # Check alert limit for free tier
    if current_user.tier == "free":
        count_query = select(Alert).where(
            Alert.user_id == current_user.id,
            Alert.is_active == True
        )
        result = await db.execute(count_query)
        alert_count = len(result.scalars().all())

        if alert_count >= 3:
            raise HTTPException(
                status_code=403,
                detail="Free tier limit: 3 active alerts. Upgrade to Pro for unlimited."
            )

    alert = Alert(
        user_id=current_user.id,
        market_id=alert_data.market_id,
        alert_type=alert_data.alert_type,
        condition=alert_data.condition,
        target_value=alert_data.target_value,
        notification_channel=alert_data.notification_channel,
    )

    db.add(alert)
    await db.commit()
    await db.refresh(alert)

    return {
        "id": alert.id,
        "market_id": alert.market_id,
        "alert_type": alert.alert_type,
        "condition": alert.condition,
        "target_value": alert.target_value,
        "is_active": alert.is_active,
        "is_triggered": alert.is_triggered,
        "notification_channel": alert.notification_channel,
        "created_at": alert.created_at.isoformat(),
    }


@router.get("/{alert_id}")
async def get_alert(
    alert_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """
    Get specific alert.

    Args:
        alert_id: Alert ID

    Returns:
        dict: Alert details
    """
    query = select(Alert).where(
        Alert.id == alert_id,
        Alert.user_id == current_user.id
    )

    result = await db.execute(query)
    alert = result.scalar_one_or_none()

    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")

    return {
        "id": alert.id,
        "market_id": alert.market_id,
        "alert_type": alert.alert_type,
        "condition": alert.condition,
        "target_value": alert.target_value,
        "is_active": alert.is_active,
        "is_triggered": alert.is_triggered,
        "triggered_at": alert.triggered_at.isoformat() if alert.triggered_at else None,
        "triggered_value": alert.triggered_value,
        "notification_channel": alert.notification_channel,
        "created_at": alert.created_at.isoformat(),
    }


@router.patch("/{alert_id}")
async def update_alert(
    alert_id: int,
    alert_data: AlertUpdate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """
    Update an alert.

    Args:
        alert_id: Alert ID

    Returns:
        dict: Updated alert
    """
    query = select(Alert).where(
        Alert.id == alert_id,
        Alert.user_id == current_user.id
    )

    result = await db.execute(query)
    alert = result.scalar_one_or_none()

    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")

    # Update fields
    if alert_data.alert_type is not None:
        alert.alert_type = alert_data.alert_type
    if alert_data.condition is not None:
        alert.condition = alert_data.condition
    if alert_data.target_value is not None:
        alert.target_value = alert_data.target_value
    if alert_data.is_active is not None:
        alert.is_active = alert_data.is_active
    if alert_data.notification_channel is not None:
        alert.notification_channel = alert_data.notification_channel

    await db.commit()
    await db.refresh(alert)

    return {
        "id": alert.id,
        "market_id": alert.market_id,
        "alert_type": alert.alert_type,
        "condition": alert.condition,
        "target_value": alert.target_value,
        "is_active": alert.is_active,
        "notification_channel": alert.notification_channel,
    }


@router.delete("/{alert_id}")
async def delete_alert(
    alert_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """
    Delete an alert.

    Args:
        alert_id: Alert ID

    Returns:
        dict: Success message
    """
    query = select(Alert).where(
        Alert.id == alert_id,
        Alert.user_id == current_user.id
    )

    result = await db.execute(query)
    alert = result.scalar_one_or_none()

    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")

    await db.delete(alert)
    await db.commit()

    return {"status": "deleted", "id": alert_id}


@router.post("/{alert_id}/trigger")
async def trigger_alert(
    alert_id: int,
    triggered_value: float,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """
    Manually trigger an alert (for testing).

    Args:
        alert_id: Alert ID
        triggered_value: The value that triggered the alert

    Returns:
        dict: Triggered alert
    """
    from datetime import datetime

    query = select(Alert).where(
        Alert.id == alert_id,
        Alert.user_id == current_user.id
    )

    result = await db.execute(query)
    alert = result.scalar_one_or_none()

    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")

    alert.is_triggered = True
    alert.triggered_at = datetime.utcnow()
    alert.triggered_value = triggered_value
    alert.notification_sent = False

    await db.commit()

    return {
        "id": alert.id,
        "is_triggered": True,
        "triggered_at": alert.triggered_at.isoformat(),
        "triggered_value": triggered_value,
    }
