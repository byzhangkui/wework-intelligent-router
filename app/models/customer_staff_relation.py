from datetime import datetime

from sqlalchemy import Integer, String, DateTime, BigInteger, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class CustomerStaffRelation(Base):
    """客户员工关系表"""

    __tablename__ = "customer_staff_relations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    customer_external_userid: Mapped[str] = mapped_column(
        String(100), nullable=False, index=True, comment="客户外部联系人UserID"
    )
    staff_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("staff.id"), nullable=False, comment="分配的员工ID"
    )
    assigned_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, comment="分配时间"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, comment="创建时间"
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间"
    )
