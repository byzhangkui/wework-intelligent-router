"""
Database initialization script.

Creates all tables and optionally seeds sample data.
Usage: python -m scripts.init_db [--seed]
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import engine, Base
from app.models import *  # noqa


def init_db(seed: bool = False):
    """Create all database tables."""
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("Database tables created successfully.")

    if seed:
        seed_data()


def seed_data():
    """Seed sample data for development."""
    from app.database import SessionLocal
    from app.models import Staff, RoutingRule

    db = SessionLocal()
    try:
        # Sample staff
        staff_list = [
            Staff(
                name="张三",
                wework_userid="zhangsan",
                department="客服部",
                max_customers=50,
                skills={"tags": ["售前", "产品咨询"]},
            ),
            Staff(
                name="李四",
                wework_userid="lisi",
                department="客服部",
                max_customers=50,
                skills={"tags": ["售后", "技术支持"]},
            ),
            Staff(
                name="王五",
                wework_userid="wangwu",
                department="VIP客服部",
                max_customers=20,
                skills={"tags": ["VIP", "大客户"]},
            ),
        ]
        db.add_all(staff_list)
        db.commit()

        # Sample routing rules
        rules = [
            RoutingRule(
                name="VIP客户关键词路由",
                description="包含VIP关键词的消息路由到VIP客服",
                priority=1,
                conditions={"keywords": ["VIP", "大客户", "重要"]},
                target_type="staff",
                target_id=3,
            ),
            RoutingRule(
                name="技术问题路由",
                description="技术相关问题路由到技术支持",
                priority=5,
                conditions={"keywords": ["技术", "故障", "报错", "bug"]},
                target_type="staff",
                target_id=2,
            ),
            RoutingRule(
                name="图片消息路由",
                description="图片类消息路由到售后客服",
                priority=10,
                conditions={"msg_type": ["image", "video"]},
                target_type="staff",
                target_id=2,
            ),
        ]
        db.add_all(rules)
        db.commit()

        print("Sample data seeded successfully.")
    finally:
        db.close()


if __name__ == "__main__":
    seed = "--seed" in sys.argv
    init_db(seed=seed)
