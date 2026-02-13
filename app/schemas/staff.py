from datetime import datetime
from pydantic import BaseModel, Field


class StaffCreate(BaseModel):
    """Create staff request schema."""

    name: str = Field(..., max_length=100, description="员工姓名")
    wework_userid: str = Field(..., max_length=100, description="企业微信UserID")
    department: str | None = Field(None, max_length=200, description="所属部门")
    max_customers: int = Field(100, description="最大接待客户数")
    status: int = Field(1, description="状态: 0=离线, 1=在线, 2=忙碌")
    skills: dict | None = Field(None, description="技能标签")


class StaffUpdate(BaseModel):
    """Update staff request schema."""

    name: str | None = Field(None, max_length=100, description="员工姓名")
    department: str | None = Field(None, max_length=200, description="所属部门")
    max_customers: int | None = Field(None, description="最大接待客户数")
    status: int | None = Field(None, description="状态")
    skills: dict | None = Field(None, description="技能标签")


class StaffResponse(BaseModel):
    """Staff response schema."""

    id: int
    name: str
    wework_userid: str
    department: str | None
    max_customers: int
    current_customers: int
    status: int
    skills: dict | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
