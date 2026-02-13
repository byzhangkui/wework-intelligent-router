from datetime import datetime
from pydantic import BaseModel, Field


class RoutingRuleCreate(BaseModel):
    """Create routing rule request schema."""

    name: str = Field(..., max_length=100, description="规则名称")
    description: str | None = Field(None, description="规则描述")
    priority: int = Field(0, description="优先级，数值越小优先级越高")
    conditions: dict = Field(..., description="匹配条件")
    target_type: str = Field(..., description="目标类型: staff/department/group")
    target_id: int = Field(..., description="目标ID")
    status: int = Field(1, description="状态: 0=禁用, 1=启用")


class RoutingRuleUpdate(BaseModel):
    """Update routing rule request schema."""

    name: str | None = Field(None, max_length=100, description="规则名称")
    description: str | None = Field(None, description="规则描述")
    priority: int | None = Field(None, description="优先级")
    conditions: dict | None = Field(None, description="匹配条件")
    target_type: str | None = Field(None, description="目标类型")
    target_id: int | None = Field(None, description="目标ID")
    status: int | None = Field(None, description="状态")


class RoutingRuleResponse(BaseModel):
    """Routing rule response schema."""

    id: int
    name: str
    description: str | None
    priority: int
    conditions: dict
    target_type: str
    target_id: int
    status: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
