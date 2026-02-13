from datetime import datetime

from sqlalchemy import Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class MessageLog(Base):
    """消息日志表"""

    __tablename__ = "message_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    msg_id: Mapped[str] = mapped_column(
        String(100), nullable=False, index=True, comment="企业微信消息ID"
    )
    from_external_userid: Mapped[str] = mapped_column(
        String(100), nullable=False, comment="发送者（客户外部联系人UserID）"
    )
    to_userid: Mapped[str] = mapped_column(
        String(100), nullable=False, comment="接收者（员工UserID）"
    )
    msg_type: Mapped[str] = mapped_column(
        String(50), nullable=False, comment="消息类型: text/image/voice/video/file/link"
    )
    content: Mapped[str | None] = mapped_column(
        Text, nullable=True, comment="消息内容"
    )
    routed_to_staff_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("staff.id"), nullable=True, comment="路由到的员工ID"
    )
    route_rule_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("routing_rules.id"), nullable=True, comment="匹配的路由规则ID"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, comment="创建时间"
    )
