"""Tests for routing rules CRUD API."""


def test_create_rule(client):
    """Test creating a new routing rule."""
    payload = {
        "name": "VIP客户规则",
        "description": "VIP客户优先分配给高级客服",
        "priority": 1,
        "conditions": {"keywords": ["VIP", "重要"]},
        "target_type": "staff",
        "target_id": 1,
        "status": 1,
    }
    response = client.post("/api/rules", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["code"] == 0
    assert data["data"]["name"] == "VIP客户规则"
    assert data["data"]["priority"] == 1


def test_list_rules(client):
    """Test listing routing rules."""
    # Create two rules
    for i in range(2):
        client.post(
            "/api/rules",
            json={
                "name": f"规则{i}",
                "priority": i,
                "conditions": {"keywords": [f"keyword{i}"]},
                "target_type": "staff",
                "target_id": 1,
            },
        )

    response = client.get("/api/rules")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 2
    assert len(data["data"]) == 2


def test_get_rule(client):
    """Test getting a single routing rule."""
    # Create a rule
    create_resp = client.post(
        "/api/rules",
        json={
            "name": "测试规则",
            "priority": 1,
            "conditions": {"msg_type": "text"},
            "target_type": "department",
            "target_id": 10,
        },
    )
    rule_id = create_resp.json()["data"]["id"]

    response = client.get(f"/api/rules/{rule_id}")
    assert response.status_code == 200
    assert response.json()["data"]["name"] == "测试规则"


def test_update_rule(client):
    """Test updating a routing rule."""
    create_resp = client.post(
        "/api/rules",
        json={
            "name": "原始规则",
            "priority": 5,
            "conditions": {"keywords": ["test"]},
            "target_type": "staff",
            "target_id": 1,
        },
    )
    rule_id = create_resp.json()["data"]["id"]

    response = client.put(
        f"/api/rules/{rule_id}",
        json={"name": "更新后的规则", "priority": 1},
    )
    assert response.status_code == 200
    assert response.json()["data"]["name"] == "更新后的规则"
    assert response.json()["data"]["priority"] == 1


def test_delete_rule(client):
    """Test deleting a routing rule."""
    create_resp = client.post(
        "/api/rules",
        json={
            "name": "待删除规则",
            "priority": 1,
            "conditions": {},
            "target_type": "staff",
            "target_id": 1,
        },
    )
    rule_id = create_resp.json()["data"]["id"]

    response = client.delete(f"/api/rules/{rule_id}")
    assert response.status_code == 200

    # Verify deletion
    get_resp = client.get(f"/api/rules/{rule_id}")
    assert get_resp.status_code == 404


def test_get_nonexistent_rule(client):
    """Test getting a rule that doesn't exist."""
    response = client.get("/api/rules/9999")
    assert response.status_code == 404
