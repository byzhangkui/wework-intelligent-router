from datetime import datetime

from sqlalchemy import Integer, String, JSON, DateTime, SmallInteger
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Staff(Base):
    """员工表"""

    __tablename__ = "staff"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False, comment="员工姓名")
    wework_userid: Mapped[str] = mapped_column(
        String(100), unique=True, nullable=False, comment="企业微信UserID"
    )
    department: Mapped[str | None] = mapped_column(
        String(200), nullable=True, comment="所属部门"
    )
    max_customers: Mapped[int] = mapped_column(
        Integer, default=100, comment="最大接待客户数"
    )
    current_customers: Mapped[int] = mapped_column(
        Integer, default=0, comment="当前接待客户数"
    )
    status: Mapped[int] = mapped_column(
        SmallInteger, default=1, comment="状态: 0=离线, 1=在线, 2=忙碌"
    )
    skills: Mapped[dict | None] = mapped_column(
        JSON, nullable=True, comment="技能标签"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, comment="创建时间"
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间"
    )
