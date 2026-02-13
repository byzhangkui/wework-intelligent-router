from fastapi import APIRouter

from app.api.callback import router as callback_router
from app.api.rules import router as rules_router
from app.api.staff import router as staff_router
from app.api.dashboard import router as dashboard_router

api_router = APIRouter()
api_router.include_router(callback_router, prefix="/callback", tags=["回调接口"])
api_router.include_router(rules_router, prefix="/rules", tags=["路由规则"])
api_router.include_router(staff_router, prefix="/staff", tags=["员工管理"])
api_router.include_router(dashboard_router, prefix="/dashboard", tags=["数据看板"])
