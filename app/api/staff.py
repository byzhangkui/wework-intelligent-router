"""
员工管理 CRUD 接口

API endpoints for managing staff members.
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Staff
from app.schemas.staff import StaffCreate, StaffUpdate, StaffResponse
from app.schemas.common import MessageResponse, PaginatedResponse

router = APIRouter()


@router.get("", response_model=PaginatedResponse[StaffResponse])
def list_staff(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    status: int | None = Query(None, description="状态筛选"),
    department: str | None = Query(None, description="部门筛选"),
    db: Session = Depends(get_db),
):
    """获取员工列表"""
    stmt = select(Staff)
    count_stmt = select(func.count()).select_from(Staff)

    if status is not None:
        stmt = stmt.where(Staff.status == status)
        count_stmt = count_stmt.where(Staff.status == status)

    if department:
        stmt = stmt.where(Staff.department == department)
        count_stmt = count_stmt.where(Staff.department == department)

    total = db.execute(count_stmt).scalar()
    staff_list = (
        db.execute(
            stmt.order_by(Staff.id.asc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
        .scalars()
        .all()
    )

    return PaginatedResponse(
        data=[StaffResponse.model_validate(s) for s in staff_list],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/{staff_id}", response_model=MessageResponse)
def get_staff(staff_id: int, db: Session = Depends(get_db)):
    """获取员工详情"""
    staff = db.get(Staff, staff_id)
    if not staff:
        raise HTTPException(status_code=404, detail="员工不存在")
    return MessageResponse(data=StaffResponse.model_validate(staff))


@router.post("", response_model=MessageResponse)
def create_staff(payload: StaffCreate, db: Session = Depends(get_db)):
    """添加员工"""
    # Check for duplicate wework_userid
    existing = db.execute(
        select(Staff).where(Staff.wework_userid == payload.wework_userid)
    ).scalar_one_or_none()
    if existing:
        raise HTTPException(status_code=400, detail="该企业微信UserID已存在")

    staff = Staff(**payload.model_dump())
    db.add(staff)
    db.commit()
    db.refresh(staff)
    return MessageResponse(data=StaffResponse.model_validate(staff))


@router.put("/{staff_id}", response_model=MessageResponse)
def update_staff(
    staff_id: int, payload: StaffUpdate, db: Session = Depends(get_db)
):
    """更新员工信息"""
    staff = db.get(Staff, staff_id)
    if not staff:
        raise HTTPException(status_code=404, detail="员工不存在")

    update_data = payload.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(staff, key, value)

    db.commit()
    db.refresh(staff)
    return MessageResponse(data=StaffResponse.model_validate(staff))


@router.delete("/{staff_id}", response_model=MessageResponse)
def delete_staff(staff_id: int, db: Session = Depends(get_db)):
    """删除员工"""
    staff = db.get(Staff, staff_id)
    if not staff:
        raise HTTPException(status_code=404, detail="员工不存在")

    db.delete(staff)
    db.commit()
    return MessageResponse(message="删除成功")
