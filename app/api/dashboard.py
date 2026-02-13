"""
数据看板接口

API endpoints for dashboard statistics and monitoring.
"""

from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select, func, and_
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Staff, RoutingRule, MessageLog, CustomerStaffRelation
from app.schemas.common import MessageResponse

router = APIRouter()


@router.get("/stats", response_model=MessageResponse)
def get_dashboard_stats(db: Session = Depends(get_db)):
    """
    获取看板统计数据

    Returns:
    - total_staff: 员工总数
    - online_staff: 在线员工数
    - total_rules: 路由规则总数
    - active_rules: 活跃规则数
    - total_customers: 客户总数
    - today_messages: 今日消息数
    """
    # Staff stats
    total_staff = db.execute(select(func.count()).select_from(Staff)).scalar()
    online_staff = db.execute(
        select(func.count()).select_from(Staff).where(Staff.status == 1)
    ).scalar()

    # Rule stats
    total_rules = db.execute(
        select(func.count()).select_from(RoutingRule)
    ).scalar()
    active_rules = db.execute(
        select(func.count())
        .select_from(RoutingRule)
        .where(RoutingRule.status == 1)
    ).scalar()

    # Customer stats
    total_customers = db.execute(
        select(func.count()).select_from(CustomerStaffRelation)
    ).scalar()

    # Today's message count
    today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    today_messages = db.execute(
        select(func.count())
        .select_from(MessageLog)
        .where(MessageLog.created_at >= today_start)
    ).scalar()

    return MessageResponse(
        data={
            "total_staff": total_staff,
            "online_staff": online_staff,
            "total_rules": total_rules,
            "active_rules": active_rules,
            "total_customers": total_customers,
            "today_messages": today_messages,
        }
    )


@router.get("/messages/trend", response_model=MessageResponse)
def get_message_trend(
    days: int = Query(7, ge=1, le=30, description="统计天数"),
    db: Session = Depends(get_db),
):
    """获取消息趋势数据（按天统计）"""
    today = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    start_date = today - timedelta(days=days - 1)

    stmt = (
        select(
            func.date(MessageLog.created_at).label("date"),
            func.count().label("count"),
        )
        .where(MessageLog.created_at >= start_date)
        .group_by(func.date(MessageLog.created_at))
        .order_by(func.date(MessageLog.created_at))
    )

    results = db.execute(stmt).all()
    trend = [{"date": str(row.date), "count": row.count} for row in results]

    return MessageResponse(data=trend)


@router.get("/staff/workload", response_model=MessageResponse)
def get_staff_workload(db: Session = Depends(get_db)):
    """获取员工工作负载数据"""
    stmt = (
        select(
            Staff.id,
            Staff.name,
            Staff.current_customers,
            Staff.max_customers,
            Staff.status,
        )
        .order_by(Staff.current_customers.desc())
    )

    results = db.execute(stmt).all()
    workload = [
        {
            "id": row.id,
            "name": row.name,
            "current_customers": row.current_customers,
            "max_customers": row.max_customers,
            "status": row.status,
            "load_percentage": round(
                row.current_customers / row.max_customers * 100, 1
            )
            if row.max_customers > 0
            else 0,
        }
        for row in results
    ]

    return MessageResponse(data=workload)
