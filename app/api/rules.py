"""
路由规则 CRUD 接口

API endpoints for managing routing rules.
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import RoutingRule
from app.schemas.routing_rule import (
    RoutingRuleCreate,
    RoutingRuleUpdate,
    RoutingRuleResponse,
)
from app.schemas.common import MessageResponse, PaginatedResponse

router = APIRouter()


@router.get("", response_model=PaginatedResponse[RoutingRuleResponse])
def list_rules(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    status: int | None = Query(None, description="状态筛选"),
    db: Session = Depends(get_db),
):
    """获取路由规则列表"""
    stmt = select(RoutingRule)
    count_stmt = select(func.count()).select_from(RoutingRule)

    if status is not None:
        stmt = stmt.where(RoutingRule.status == status)
        count_stmt = count_stmt.where(RoutingRule.status == status)

    total = db.execute(count_stmt).scalar()
    rules = (
        db.execute(
            stmt.order_by(RoutingRule.priority.asc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
        .scalars()
        .all()
    )

    return PaginatedResponse(
        data=[RoutingRuleResponse.model_validate(r) for r in rules],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/{rule_id}", response_model=MessageResponse)
def get_rule(rule_id: int, db: Session = Depends(get_db)):
    """获取路由规则详情"""
    rule = db.get(RoutingRule, rule_id)
    if not rule:
        raise HTTPException(status_code=404, detail="规则不存在")
    return MessageResponse(data=RoutingRuleResponse.model_validate(rule))


@router.post("", response_model=MessageResponse)
def create_rule(payload: RoutingRuleCreate, db: Session = Depends(get_db)):
    """创建路由规则"""
    rule = RoutingRule(**payload.model_dump())
    db.add(rule)
    db.commit()
    db.refresh(rule)
    return MessageResponse(data=RoutingRuleResponse.model_validate(rule))


@router.put("/{rule_id}", response_model=MessageResponse)
def update_rule(
    rule_id: int, payload: RoutingRuleUpdate, db: Session = Depends(get_db)
):
    """更新路由规则"""
    rule = db.get(RoutingRule, rule_id)
    if not rule:
        raise HTTPException(status_code=404, detail="规则不存在")

    update_data = payload.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(rule, key, value)

    db.commit()
    db.refresh(rule)
    return MessageResponse(data=RoutingRuleResponse.model_validate(rule))


@router.delete("/{rule_id}", response_model=MessageResponse)
def delete_rule(rule_id: int, db: Session = Depends(get_db)):
    """删除路由规则"""
    rule = db.get(RoutingRule, rule_id)
    if not rule:
        raise HTTPException(status_code=404, detail="规则不存在")

    db.delete(rule)
    db.commit()
    return MessageResponse(message="删除成功")
