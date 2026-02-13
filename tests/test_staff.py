"""Tests for staff management CRUD API."""


def test_create_staff(client):
    """Test creating a new staff member."""
    payload = {
        "name": "张三",
        "wework_userid": "zhangsan",
        "department": "客服部",
        "max_customers": 50,
        "status": 1,
        "skills": {"tags": ["售前", "技术支持"]},
    }
    response = client.post("/api/staff", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["code"] == 0
    assert data["data"]["name"] == "张三"
    assert data["data"]["wework_userid"] == "zhangsan"
    assert data["data"]["current_customers"] == 0


def test_create_duplicate_staff(client):
    """Test creating a staff with duplicate wework_userid."""
    payload = {
        "name": "张三",
        "wework_userid": "zhangsan",
        "department": "客服部",
    }
    client.post("/api/staff", json=payload)
    response = client.post("/api/staff", json=payload)
    assert response.status_code == 400


def test_list_staff(client):
    """Test listing staff members."""
    for i in range(3):
        client.post(
            "/api/staff",
            json={
                "name": f"员工{i}",
                "wework_userid": f"user{i}",
                "department": "客服部",
            },
        )

    response = client.get("/api/staff")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 3


def test_list_staff_filter_by_department(client):
    """Test filtering staff by department."""
    client.post(
        "/api/staff",
        json={"name": "A", "wework_userid": "a", "department": "销售部"},
    )
    client.post(
        "/api/staff",
        json={"name": "B", "wework_userid": "b", "department": "客服部"},
    )

    response = client.get("/api/staff?department=客服部")
    assert response.status_code == 200
    assert response.json()["total"] == 1


def test_update_staff(client):
    """Test updating a staff member."""
    create_resp = client.post(
        "/api/staff",
        json={"name": "原名", "wework_userid": "user1"},
    )
    staff_id = create_resp.json()["data"]["id"]

    response = client.put(
        f"/api/staff/{staff_id}",
        json={"name": "新名", "max_customers": 200},
    )
    assert response.status_code == 200
    assert response.json()["data"]["name"] == "新名"
    assert response.json()["data"]["max_customers"] == 200


def test_delete_staff(client):
    """Test deleting a staff member."""
    create_resp = client.post(
        "/api/staff",
        json={"name": "待删除", "wework_userid": "del_user"},
    )
    staff_id = create_resp.json()["data"]["id"]

    response = client.delete(f"/api/staff/{staff_id}")
    assert response.status_code == 200

    get_resp = client.get(f"/api/staff/{staff_id}")
    assert get_resp.status_code == 404
