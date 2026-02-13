"""Tests for the routing engine logic."""

from app.models import RoutingRule, Staff, CustomerStaffRelation
from app.services.router import RoutingEngine


def test_route_to_existing_staff(db):
    """Test that a customer with existing assignment routes to their staff."""
    staff = Staff(name="张三", wework_userid="zhangsan", status=1, max_customers=100)
    db.add(staff)
    db.commit()
    db.refresh(staff)

    relation = CustomerStaffRelation(
        customer_external_userid="customer_001", staff_id=staff.id
    )
    db.add(relation)
    db.commit()

    engine = RoutingEngine(db)
    result = engine.route_message(
        from_external_userid="customer_001",
        msg_type="text",
        content="你好",
        msg_id="msg_001",
    )

    assert result is not None
    assert result.id == staff.id


def test_route_by_keyword_rule(db):
    """Test routing by keyword matching rule."""
    staff = Staff(name="VIP客服", wework_userid="vip_staff", status=1, max_customers=50)
    db.add(staff)
    db.commit()
    db.refresh(staff)

    rule = RoutingRule(
        name="VIP规则",
        priority=1,
        conditions={"keywords": ["VIP", "高级"]},
        target_type="staff",
        target_id=staff.id,
        status=1,
    )
    db.add(rule)
    db.commit()

    engine = RoutingEngine(db)
    result = engine.route_message(
        from_external_userid="new_customer",
        msg_type="text",
        content="我是VIP客户，需要帮助",
        msg_id="msg_002",
    )

    assert result is not None
    assert result.wework_userid == "vip_staff"


def test_route_by_msg_type_rule(db):
    """Test routing by message type rule."""
    staff = Staff(name="图片客服", wework_userid="img_staff", status=1, max_customers=50)
    db.add(staff)
    db.commit()
    db.refresh(staff)

    rule = RoutingRule(
        name="图片消息规则",
        priority=1,
        conditions={"msg_type": ["image"]},
        target_type="staff",
        target_id=staff.id,
        status=1,
    )
    db.add(rule)
    db.commit()

    engine = RoutingEngine(db)
    result = engine.route_message(
        from_external_userid="customer_003",
        msg_type="image",
        content="",
        msg_id="msg_003",
    )

    assert result is not None
    assert result.wework_userid == "img_staff"


def test_route_priority_order(db):
    """Test that higher priority rules (lower number) are matched first."""
    staff1 = Staff(name="普通客服", wework_userid="normal", status=1, max_customers=50)
    staff2 = Staff(name="高级客服", wework_userid="senior", status=1, max_customers=50)
    db.add_all([staff1, staff2])
    db.commit()
    db.refresh(staff1)
    db.refresh(staff2)

    # Lower priority number = higher priority
    rule_high = RoutingRule(
        name="高优先级",
        priority=1,
        conditions={"keywords": ["帮助"]},
        target_type="staff",
        target_id=staff2.id,
        status=1,
    )
    rule_low = RoutingRule(
        name="低优先级",
        priority=10,
        conditions={"keywords": ["帮助"]},
        target_type="staff",
        target_id=staff1.id,
        status=1,
    )
    db.add_all([rule_high, rule_low])
    db.commit()

    engine = RoutingEngine(db)
    result = engine.route_message(
        from_external_userid="customer_004",
        msg_type="text",
        content="需要帮助",
        msg_id="msg_004",
    )

    assert result is not None
    assert result.wework_userid == "senior"


def test_route_fallback_to_least_busy(db):
    """Test fallback routing to least busy available staff."""
    staff1 = Staff(
        name="忙碌客服",
        wework_userid="busy",
        status=1,
        max_customers=50,
        current_customers=30,
    )
    staff2 = Staff(
        name="空闲客服",
        wework_userid="free",
        status=1,
        max_customers=50,
        current_customers=5,
    )
    db.add_all([staff1, staff2])
    db.commit()

    engine = RoutingEngine(db)
    result = engine.route_message(
        from_external_userid="customer_005",
        msg_type="text",
        content="普通消息",
        msg_id="msg_005",
    )

    assert result is not None
    assert result.wework_userid == "free"


def test_route_skip_offline_staff(db):
    """Test that offline staff are not assigned."""
    staff_offline = Staff(
        name="离线客服", wework_userid="offline", status=0, max_customers=50
    )
    staff_online = Staff(
        name="在线客服", wework_userid="online", status=1, max_customers=50
    )
    db.add_all([staff_offline, staff_online])
    db.commit()

    engine = RoutingEngine(db)
    result = engine.route_message(
        from_external_userid="customer_006",
        msg_type="text",
        content="你好",
        msg_id="msg_006",
    )

    assert result is not None
    assert result.wework_userid == "online"


def test_route_skip_full_staff(db):
    """Test that staff at max capacity are not assigned."""
    staff_full = Staff(
        name="已满客服",
        wework_userid="full",
        status=1,
        max_customers=10,
        current_customers=10,
    )
    staff_available = Staff(
        name="可用客服",
        wework_userid="available",
        status=1,
        max_customers=10,
        current_customers=5,
    )
    db.add_all([staff_full, staff_available])
    db.commit()

    engine = RoutingEngine(db)
    result = engine.route_message(
        from_external_userid="customer_007",
        msg_type="text",
        content="你好",
        msg_id="msg_007",
    )

    assert result is not None
    assert result.wework_userid == "available"


def test_route_no_staff_available(db):
    """Test behavior when no staff is available."""
    engine = RoutingEngine(db)
    result = engine.route_message(
        from_external_userid="customer_008",
        msg_type="text",
        content="你好",
        msg_id="msg_008",
    )

    assert result is None
