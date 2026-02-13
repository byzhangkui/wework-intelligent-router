from datetime import datetime

from sqlalchemy import Integer, String, Text, JSON, DateTime, SmallInteger
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class RoutingRule(Base):
    """路由规则表"""

    __tablename__ = "routing_rules"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False, comment="规则名称")
    description: Mapped[str | None] = mapped_column(Text, nullable=True, comment="规则描述")
    priority: Mapped[int] = mapped_column(Integer, default=0, comment="优先级，数值越小优先级越高")
    conditions: Mapped[dict] = mapped_column(JSON, nullable=False, comment="匹配条件")
    target_type: Mapped[str] = mapped_column(
        String(50), nullable=False, comment="目标类型: staff/department/group"
    )
    target_id: Mapped[int] = mapped_column(Integer, nullable=False, comment="目标ID")
    status: Mapped[int] = mapped_column(
        SmallInteger, default=1, comment="状态: 0=禁用, 1=启用"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, comment="创建时间"
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间"
    )
