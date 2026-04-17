"""
SkillsOps 后端单元测试
运行方式: cd backend && pytest test_api.py -v
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from main import app
from database import Base, get_db

# 使用 SQLite 内存数据库进行测试
SQLALCHEMY_TEST_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_TEST_URL, connect_args={"check_same_thread": False})
TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(autouse=True)
def setup_db():
    """每个测试前重建数据库"""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


client = TestClient(app)


# ========== 辅助函数 ==========

def register_user(username="testuser", email="test@test.com", password="test123"):
    return client.post("/api/v1/auth/register", json={
        "username": username,
        "email": email,
        "password": password,
    })


def login_user(username="testuser", password="test123"):
    return client.post("/api/v1/auth/login", json={
        "username": username,
        "password": password,
    })


def get_auth_header(username="testuser", password="test123"):
    resp = login_user(username, password)
    token = resp.json()["data"]["access_token"]
    return {"Authorization": f"Bearer {token}"}


def create_admin():
    """注册管理员（直接修改数据库角色）"""
    register_user("admin", "admin@test.com", "admin123")
    db = TestSessionLocal()
    from models import User
    user = db.query(User).filter(User.username == "admin").first()
    user.role = "admin"
    db.commit()
    db.close()
    return get_auth_header("admin", "admin123")


def create_category(headers):
    return client.post("/api/v1/categories", json={
        "name": "自动化脚本",
        "description": "自动化相关",
        "sort_order": 0,
    }, headers=headers)


def create_skill(headers, category_id=1):
    return client.post("/api/v1/skills", json={
        "name": "Test Skill",
        "description": "A test skill",
        "category_id": category_id,
        "repo_url": "https://github.com/test/skill",
    }, headers=headers)


# ========== 测试用例 ==========

class TestAuth:
    """认证模块测试"""

    def test_register_success(self):
        """测试 1: 用户注册成功"""
        resp = register_user()
        assert resp.status_code == 201
        data = resp.json()
        assert data["success"] is True
        assert data["data"]["username"] == "testuser"

    def test_register_duplicate_username(self):
        """测试 2: 重复用户名注册失败"""
        register_user()
        resp = register_user(email="other@test.com")
        assert resp.status_code == 400
        assert "已存在" in resp.json()["detail"]

    def test_login_success(self):
        """测试 3: 登录成功返回 Token"""
        register_user()
        resp = login_user()
        assert resp.status_code == 200
        data = resp.json()["data"]
        assert "access_token" in data
        assert data["user"]["username"] == "testuser"

    def test_login_wrong_password(self):
        """测试 4: 密码错误登录失败"""
        register_user()
        resp = login_user(password="wrong")
        assert resp.status_code == 401

    def test_get_me(self):
        """测试 5: 获取当前用户信息"""
        register_user()
        headers = get_auth_header()
        resp = client.get("/api/v1/auth/me", headers=headers)
        assert resp.status_code == 200
        assert resp.json()["data"]["username"] == "testuser"


class TestSkills:
    """Skill 模块测试"""

    def test_create_skill(self):
        """测试 6: 创建 Skill"""
        register_user()
        headers = get_auth_header()
        admin_headers = create_admin()
        create_category(admin_headers)

        resp = create_skill(headers)
        assert resp.status_code == 200
        assert resp.json()["success"] is True
        assert resp.json()["data"]["status"] == "draft"

    def test_market_list_empty(self):
        """测试 7: 市场列表（无已上架 Skill）"""
        resp = client.get("/api/v1/skills")
        assert resp.status_code == 200
        data = resp.json()
        assert data["success"] is True
        assert data["data"]["items"] == []

    def test_submit_and_approve_flow(self):
        """测试 8: 提交上架 → 审核通过完整流程"""
        register_user()
        headers = get_auth_header()
        admin_headers = create_admin()
        create_category(admin_headers)
        create_skill(headers)

        # 提交上架
        resp = client.post("/api/v1/skills/1/submit", headers=headers)
        assert resp.status_code == 200

        # 管理员审核通过
        resp = client.post("/api/v1/admin/skills/1/approve", headers=admin_headers)
        assert resp.status_code == 200

        # 市场可见
        resp = client.get("/api/v1/skills")
        assert len(resp.json()["data"]["items"]) == 1


class TestCategories:
    """分类模块测试"""

    def test_category_crud(self):
        """测试 9: 分类 CRUD 全流程"""
        admin_headers = create_admin()

        # 创建
        resp = create_category(admin_headers)
        assert resp.status_code == 200
        cat_id = resp.json()["data"]["id"]

        # 列表
        resp = client.get("/api/v1/categories")
        assert len(resp.json()["data"]) == 1

        # 更新
        resp = client.put(f"/api/v1/categories/{cat_id}", json={
            "name": "更新后的分类"
        }, headers=admin_headers)
        assert resp.status_code == 200

        # 删除
        resp = client.delete(f"/api/v1/categories/{cat_id}", headers=admin_headers)
        assert resp.status_code == 200


class TestReviews:
    """评价模块测试"""

    def test_review_requires_installation(self):
        """测试 10: 未安装不可评价"""
        register_user()
        headers = get_auth_header()
        admin_headers = create_admin()
        create_category(admin_headers)
        create_skill(headers)

        resp = client.post("/api/v1/skills/1/reviews", json={
            "rating": 5,
            "comment": "Great!"
        }, headers=headers)
        assert resp.status_code == 400
        assert "安装" in resp.json()["detail"]
