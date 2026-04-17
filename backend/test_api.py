"""
SkillsOps 后端单元测试
运行方式: cd backend && pytest test_api.py -v
使用 SQLite 内存数据库，不依赖外部 MySQL 服务
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from main import app
from database import Base, get_db

# ============ 使用 SQLite 内存数据库（StaticPool 保证单连接共享） ============
SQLALCHEMY_TEST_URL = "sqlite://"
engine = create_engine(
    SQLALCHEMY_TEST_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

# SQLite 默认不开启外键约束，需手动开启
@event.listens_for(engine, "connect")
def _set_sqlite_pragma(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()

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
    """每个测试前重建数据库，测试后销毁"""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


client = TestClient(app)


# ==================== 辅助函数 ====================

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


def setup_published_skill():
    """辅助函数：创建一个已上架 Skill，返回 (user_headers, admin_headers, skill_id)"""
    register_user()
    headers = get_auth_header()
    admin_headers = create_admin()
    create_category(admin_headers)
    resp = create_skill(headers)
    skill_id = resp.json()["data"]["id"]
    # 提交审核
    client.post(f"/api/v1/skills/{skill_id}/submit", headers=headers)
    # 管理员审核通过
    client.post(f"/api/v1/admin/skills/{skill_id}/approve", headers=admin_headers)
    return headers, admin_headers, skill_id


# ==================== 测试用例 ====================

class TestAuthLogin:
    """认证模块：登录相关"""

    def test_register_success(self):
        """测试 1: 用户注册成功 → 201"""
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
        """测试 4: 密码错误登录失败 → 401"""
        register_user()
        resp = login_user(password="wrong")
        assert resp.status_code == 401

    def test_login_nonexistent_user(self):
        """测试 5: 不存在的用户登录失败 → 401"""
        resp = login_user(username="nobody", password="whatever")
        assert resp.status_code == 401

    def test_login_missing_fields(self):
        """测试 6: 登录缺少必填参数 → 400（全局异常处理器统一返回）"""
        resp = client.post("/api/v1/auth/login", json={})
        assert resp.status_code == 400

        resp2 = client.post("/api/v1/auth/login", json={"username": "testuser"})
        assert resp2.status_code == 400


class TestAuthProtected:
    """认证模块：受保护接口（HTTPBearer 未携带 Token 返回 403）"""

    def test_get_me_success(self):
        """测试 7: 已登录获取当前用户信息"""
        register_user()
        headers = get_auth_header()
        resp = client.get("/api/v1/auth/me", headers=headers)
        assert resp.status_code == 200
        assert resp.json()["data"]["username"] == "testuser"

    def test_get_me_no_token(self):
        """测试 8: 未携带 Token 访问 /me → 403"""
        resp = client.get("/api/v1/auth/me")
        assert resp.status_code == 403

    def test_get_me_invalid_token(self):
        """测试 9: 无效 Token 访问 /me → 401"""
        resp = client.get("/api/v1/auth/me", headers={"Authorization": "Bearer invalid.token.here"})
        assert resp.status_code == 401

    def test_my_published_no_token(self):
        """测试 10: 未携带 Token 访问 /my/published → 403"""
        resp = client.get("/api/v1/skills/my/published")
        assert resp.status_code == 403

    def test_my_installed_no_token(self):
        """测试 11: 未携带 Token 访问 /my/installed → 403"""
        resp = client.get("/api/v1/skills/my/installed")
        assert resp.status_code == 403

    def test_update_me(self):
        """测试 12: 更新个人信息"""
        register_user()
        headers = get_auth_header()
        resp = client.put("/api/v1/auth/me", json={
            "email": "new@test.com",
            "avatar": "https://example.com/avatar.png",
        }, headers=headers)
        assert resp.status_code == 200
        assert resp.json()["data"]["email"] == "new@test.com"


class TestSkills:
    """Skill 模块"""

    def test_market_list_empty(self):
        """测试 13: 市场列表（无上架 Skill）"""
        resp = client.get("/api/v1/skills")
        assert resp.status_code == 200
        data = resp.json()
        assert data["success"] is True
        assert data["data"]["list"] == []
        assert data["data"]["total"] == 0

    def test_create_skill_success(self):
        """测试 14: 已登录创建 Skill → 201"""
        register_user()
        headers = get_auth_header()
        admin_headers = create_admin()
        create_category(admin_headers)

        resp = create_skill(headers)
        assert resp.status_code == 201
        assert resp.json()["success"] is True
        assert resp.json()["data"]["status"] == "draft"

    def test_create_skill_no_token(self):
        """测试 15: 未携带 Token 创建 Skill → 403"""
        resp = client.post("/api/v1/skills", json={
            "name": "Test", "description": "test", "category_id": 1
        })
        assert resp.status_code == 403

    def test_submit_and_approve_flow(self):
        """测试 16: 提交上架 → 审核通过 → 市场可见"""
        headers, admin_headers, skill_id = setup_published_skill()

        # 市场可见
        resp = client.get("/api/v1/skills")
        assert len(resp.json()["data"]["list"]) == 1

    def test_skill_detail(self):
        """测试 17: 查看 Skill 详情（公开接口）"""
        headers, admin_headers, skill_id = setup_published_skill()
        resp = client.get(f"/api/v1/skills/{skill_id}")
        assert resp.status_code == 200
        assert resp.json()["data"]["name"] == "Test Skill"

    def test_skill_detail_not_found(self):
        """测试 18: 查看不存在的 Skill → 404"""
        resp = client.get("/api/v1/skills/99999")
        assert resp.status_code == 404

    def test_install_skill(self):
        """测试 19: 安装已上架的 Skill"""
        headers, admin_headers, skill_id = setup_published_skill()

        # 用另一个用户安装
        register_user("user2", "user2@test.com", "user2pass")
        user2_headers = get_auth_header("user2", "user2pass")
        resp = client.post(f"/api/v1/skills/{skill_id}/install", headers=user2_headers)
        assert resp.status_code == 200
        assert resp.json()["success"] is True

    def test_install_skill_no_token(self):
        """测试 20: 未携带 Token 安装 Skill → 403"""
        resp = client.post("/api/v1/skills/1/install")
        assert resp.status_code == 403

    def test_my_published(self):
        """测试 21: 已登录查看我发布的 Skill 列表"""
        register_user()
        headers = get_auth_header()
        admin_headers = create_admin()
        create_category(admin_headers)
        create_skill(headers)

        resp = client.get("/api/v1/skills/my/published", headers=headers)
        assert resp.status_code == 200
        assert len(resp.json()["data"]) == 1

    def test_my_installed(self):
        """测试 22: 已登录查看我安装的 Skill 列表（分页结构）"""
        headers, admin_headers, skill_id = setup_published_skill()

        # 用另一个用户安装
        register_user("user2", "user2@test.com", "user2pass")
        user2_headers = get_auth_header("user2", "user2pass")
        client.post(f"/api/v1/skills/{skill_id}/install", headers=user2_headers)

        resp = client.get("/api/v1/skills/my/installed", headers=user2_headers)
        assert resp.status_code == 200
        data = resp.json()["data"]
        assert data["total"] == 1
        assert len(data["list"]) == 1


class TestCategories:
    """分类模块"""

    def test_category_crud(self):
        """测试 23: 分类完整 CRUD 流程（含删除资源验证）"""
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

        # 验证已删除
        resp = client.get("/api/v1/categories")
        assert len(resp.json()["data"]) == 0

    def test_category_create_non_admin(self):
        """测试 24: 非管理员创建分类 → 403"""
        register_user()
        headers = get_auth_header()
        resp = client.post("/api/v1/categories", json={
            "name": "Test", "sort_order": 0
        }, headers=headers)
        assert resp.status_code == 403

    def test_delete_category_with_skills(self):
        """测试 25: 删除有关联 Skill 的分类 → 被保护"""
        admin_headers = create_admin()
        create_category(admin_headers)
        register_user()
        headers = get_auth_header()
        create_skill(headers, category_id=1)

        resp = client.delete("/api/v1/categories/1", headers=admin_headers)
        assert resp.status_code == 400


class TestReviews:
    """评价模块"""

    def test_review_requires_installation(self):
        """测试 26: 未安装 Skill 不可评价"""
        headers, admin_headers, skill_id = setup_published_skill()

        # 用另一个用户直接评价（未安装）
        register_user("user2", "user2@test.com", "user2pass")
        user2_headers = get_auth_header("user2", "user2pass")
        resp = client.post(f"/api/v1/skills/{skill_id}/reviews", json={
            "rating": 5,
            "comment": "Great!"
        }, headers=user2_headers)
        assert resp.status_code == 400
        assert "安装" in resp.json()["detail"]

    def test_review_after_install(self):
        """测试 27: 安装后可以评价"""
        headers, admin_headers, skill_id = setup_published_skill()

        register_user("user2", "user2@test.com", "user2pass")
        user2_headers = get_auth_header("user2", "user2pass")
        # 先安装
        client.post(f"/api/v1/skills/{skill_id}/install", headers=user2_headers)
        # 再评价
        resp = client.post(f"/api/v1/skills/{skill_id}/reviews", json={
            "rating": 4,
            "comment": "很好用"
        }, headers=user2_headers)
        assert resp.status_code == 200
        assert resp.json()["success"] is True

    def test_author_cannot_review_own_skill(self):
        """测试 28: 作者不能评价自己的 Skill"""
        headers, admin_headers, skill_id = setup_published_skill()

        # 作者自己安装
        client.post(f"/api/v1/skills/{skill_id}/install", headers=headers)
        # 作者尝试评价自己的 Skill
        resp = client.post(f"/api/v1/skills/{skill_id}/reviews", json={
            "rating": 5,
            "comment": "自吹自擂"
        }, headers=headers)
        assert resp.status_code == 400
        assert "自己" in resp.json()["detail"]

    def test_review_list_public(self):
        """测试 29: 评价列表是公开的"""
        headers, admin_headers, skill_id = setup_published_skill()

        resp = client.get(f"/api/v1/skills/{skill_id}/reviews")
        assert resp.status_code == 200
        assert resp.json()["success"] is True

    def test_review_no_token(self):
        """测试 30: 未携带 Token 提交评价 → 403"""
        resp = client.post("/api/v1/skills/1/reviews", json={
            "rating": 5, "comment": "test"
        })
        assert resp.status_code == 403


class TestAdmin:
    """管理员模块"""

    def test_admin_stats(self):
        """测试 31: 管理员获取运营统计"""
        admin_headers = create_admin()
        resp = client.get("/api/v1/admin/stats", headers=admin_headers)
        assert resp.status_code == 200
        data = resp.json()["data"]
        assert "overview" in data
        assert "top_skills" in data
        assert "install_trend" in data
        assert len(data["install_trend"]) == 7

    def test_admin_stats_non_admin(self):
        """测试 32: 非管理员访问统计 → 403"""
        register_user()
        headers = get_auth_header()
        resp = client.get("/api/v1/admin/stats", headers=headers)
        assert resp.status_code == 403

    def test_admin_reject_skill(self):
        """测试 33: 管理员拒绝 Skill"""
        register_user()
        headers = get_auth_header()
        admin_headers = create_admin()
        create_category(admin_headers)
        resp = create_skill(headers)
        skill_id = resp.json()["data"]["id"]

        # 提交审核
        client.post(f"/api/v1/skills/{skill_id}/submit", headers=headers)
        # 拒绝
        resp = client.post(f"/api/v1/admin/skills/{skill_id}/reject", json={
            "reason": "描述不够详细"
        }, headers=admin_headers)
        assert resp.status_code == 200
        assert "拒绝" in resp.json()["message"]

    def test_admin_unpublish_skill(self):
        """测试 34: 管理员下架已上架的 Skill"""
        headers, admin_headers, skill_id = setup_published_skill()

        resp = client.post(f"/api/v1/admin/skills/{skill_id}/unpublish", headers=admin_headers)
        assert resp.status_code == 200
        assert "下架" in resp.json()["message"]

    def test_admin_all_skills(self):
        """测试 35: 管理员查看全部 Skill 列表"""
        admin_headers = create_admin()
        resp = client.get("/api/v1/admin/skills", headers=admin_headers)
        assert resp.status_code == 200
        assert resp.json()["success"] is True


class TestVersions:
    """版本模块"""

    def test_create_version(self):
        """测试 36: 作者创建版本 → 201"""
        register_user()
        headers = get_auth_header()
        admin_headers = create_admin()
        create_category(admin_headers)
        resp = create_skill(headers)
        skill_id = resp.json()["data"]["id"]

        resp = client.post(f"/api/v1/skills/{skill_id}/versions", json={
            "version": "1.0.0",
            "changelog": "初始版本"
        }, headers=headers)
        assert resp.status_code == 201
        assert resp.json()["data"]["version"] == "1.0.0"

    def test_version_list_public(self):
        """测试 37: 版本列表是公开的"""
        register_user()
        headers = get_auth_header()
        admin_headers = create_admin()
        create_category(admin_headers)
        resp = create_skill(headers)
        skill_id = resp.json()["data"]["id"]

        resp = client.get(f"/api/v1/skills/{skill_id}/versions")
        assert resp.status_code == 200
        assert resp.json()["success"] is True


class TestConcurrencySafety:
    """并发安全测试"""

    def test_duplicate_install_returns_success(self):
        """测试 38: 重复安装同一 Skill 不返回 500（IntegrityError 兜底）"""
        headers, admin_headers, skill_id = setup_published_skill()

        register_user("user2", "user2@test.com", "user2pass")
        user2_headers = get_auth_header("user2", "user2pass")

        # 第一次安装
        resp1 = client.post(f"/api/v1/skills/{skill_id}/install", headers=user2_headers)
        assert resp1.status_code == 200
        assert resp1.json()["success"] is True

        # 第二次安装（已安装 —— 走 existing 分支，更新版本）
        resp2 = client.post(f"/api/v1/skills/{skill_id}/install", headers=user2_headers)
        assert resp2.status_code == 200
        assert resp2.json()["success"] is True

    def test_install_count_increments_once(self):
        """测试 39: 安装后 install_count 仅递增 1"""
        headers, admin_headers, skill_id = setup_published_skill()

        # 安装前查看 install_count
        resp = client.get(f"/api/v1/skills/{skill_id}")
        count_before = resp.json()["data"]["install_count"]

        register_user("user2", "user2@test.com", "user2pass")
        user2_headers = get_auth_header("user2", "user2pass")

        # 安装
        client.post(f"/api/v1/skills/{skill_id}/install", headers=user2_headers)

        # 重复安装（应走 existing 分支，不递增）
        client.post(f"/api/v1/skills/{skill_id}/install", headers=user2_headers)

        # 检查 install_count 仅递增 1
        resp = client.get(f"/api/v1/skills/{skill_id}")
        count_after = resp.json()["data"]["install_count"]
        assert count_after == count_before + 1

    def test_review_avg_rating_accuracy(self):
        """测试 40: 评分提交后 avg_rating 计算准确"""
        headers, admin_headers, skill_id = setup_published_skill()

        # user2 安装并评分 4
        register_user("user2", "user2@test.com", "user2pass")
        user2_headers = get_auth_header("user2", "user2pass")
        client.post(f"/api/v1/skills/{skill_id}/install", headers=user2_headers)
        client.post(f"/api/v1/skills/{skill_id}/reviews", json={
            "rating": 4, "comment": "不错"
        }, headers=user2_headers)

        # user3 安装并评分 2
        register_user("user3", "user3@test.com", "user3pass")
        user3_headers = get_auth_header("user3", "user3pass")
        client.post(f"/api/v1/skills/{skill_id}/install", headers=user3_headers)
        client.post(f"/api/v1/skills/{skill_id}/reviews", json={
            "rating": 2, "comment": "一般"
        }, headers=user3_headers)

        # 检查 avg_rating = (4 + 2) / 2 = 3.0, rating_count = 2
        resp = client.get(f"/api/v1/skills/{skill_id}")
        data = resp.json()["data"]
        assert data["avg_rating"] == 3.0
        assert data["rating_count"] == 2

    def test_installed_ids_returns_list(self):
        """测试 42: /my/installed/ids 返回已安装 Skill ID 列表"""
        headers, admin_headers, skill_id = setup_published_skill()

        register_user("user2", "user2@test.com", "user2pass")
        user2_headers = get_auth_header("user2", "user2pass")
        client.post(f"/api/v1/skills/{skill_id}/install", headers=user2_headers)

        resp = client.get("/api/v1/skills/my/installed/ids", headers=user2_headers)
        assert resp.status_code == 200
        assert skill_id in resp.json()["data"]

    def test_installed_ids_empty(self):
        """测试 43: 无安装记录返回空数组"""
        register_user()
        headers = get_auth_header()

        resp = client.get("/api/v1/skills/my/installed/ids", headers=headers)
        assert resp.status_code == 200
        assert resp.json()["data"] == []

    def test_installed_ids_no_token(self):
        """测试 44: 未携带 Token 访问 /my/installed/ids → 403"""
        resp = client.get("/api/v1/skills/my/installed/ids")
        assert resp.status_code == 403

    def test_installed_list_pagination(self):
        """测试 45: 安装列表分页参数"""
        headers, admin_headers, skill_id = setup_published_skill()

        register_user("user2", "user2@test.com", "user2pass")
        user2_headers = get_auth_header("user2", "user2pass")
        client.post(f"/api/v1/skills/{skill_id}/install", headers=user2_headers)

        # page_size=1 应只返回 1 条
        resp = client.get("/api/v1/skills/my/installed?page=1&page_size=1", headers=user2_headers)
        assert resp.status_code == 200
        data = resp.json()["data"]
        assert data["total"] == 1
        assert len(data["list"]) == 1

        # page=2 应返回空
        resp = client.get("/api/v1/skills/my/installed?page=2&page_size=1", headers=user2_headers)
        data = resp.json()["data"]
        assert data["total"] == 1
        assert len(data["list"]) == 0

    def test_installed_list_empty(self):
        """测试 46: 无安装记录返回空分页"""
        register_user()
        headers = get_auth_header()

        resp = client.get("/api/v1/skills/my/installed", headers=headers)
        assert resp.status_code == 200
        data = resp.json()["data"]
        assert data["total"] == 0
        assert data["list"] == []

    def test_review_update_recalculates_avg(self):
        """测试 41: 修改评分后 avg_rating 重新计算"""
        headers, admin_headers, skill_id = setup_published_skill()

        register_user("user2", "user2@test.com", "user2pass")
        user2_headers = get_auth_header("user2", "user2pass")
        client.post(f"/api/v1/skills/{skill_id}/install", headers=user2_headers)

        # 初始评分 4
        client.post(f"/api/v1/skills/{skill_id}/reviews", json={
            "rating": 4, "comment": "不错"
        }, headers=user2_headers)

        # 修改评分为 2
        client.post(f"/api/v1/skills/{skill_id}/reviews", json={
            "rating": 2, "comment": "改评价"
        }, headers=user2_headers)

        resp = client.get(f"/api/v1/skills/{skill_id}")
        data = resp.json()["data"]
        assert data["avg_rating"] == 2.0
        assert data["rating_count"] == 1


# ==================== 安全相关测试 ====================

class TestSecurity:
    """P0 安全修复验证"""

    def test_security_headers_present(self):
        """5.1 验证 API 响应包含全部安全头"""
        register_user()
        resp = client.post("/api/v1/auth/login", json={
            "username": "testuser", "password": "test123"
        })
        assert resp.headers.get("X-Content-Type-Options") == "nosniff"
        assert resp.headers.get("X-Frame-Options") == "DENY"
        assert resp.headers.get("X-XSS-Protection") == "1; mode=block"
        assert "default-src 'self'" in resp.headers.get("Content-Security-Policy", "")
        assert resp.headers.get("Referrer-Policy") == "strict-origin-when-cross-origin"

    def test_security_headers_on_get(self):
        """GET 请求同样包含安全头"""
        resp = client.get("/api/v1/categories")
        assert resp.headers.get("X-Content-Type-Options") == "nosniff"
        assert resp.headers.get("X-Frame-Options") == "DENY"

    def test_hsts_not_in_dev(self):
        """开发环境不包含 HSTS"""
        resp = client.get("/api/v1/categories")
        assert "Strict-Transport-Security" not in resp.headers

    def test_validation_error_returns_400(self):
        """5.2 验证 RequestValidationError 返回 400 统一格式"""
        # 发送缺少必填字段的请求体触发校验错误
        resp = client.post("/api/v1/auth/register", json={})
        assert resp.status_code == 400
        body = resp.json()
        assert body["success"] is False
        assert body["error"] == "请求参数无效"

    def test_validation_error_no_detail_leak(self):
        """校验错误不暴露 Pydantic 详细信息"""
        resp = client.post("/api/v1/auth/login", json={"username": 123})
        assert resp.status_code == 400
        body = resp.json()
        assert "success" in body
        assert "error" in body
        # 不应包含 pydantic 字段级错误详情
        assert "detail" not in body
        assert "msg" not in body
