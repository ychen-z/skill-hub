"""数据库初始化脚本：自动建库 + 建表 + 种子数据"""

import re
import pymysql
from passlib.context import CryptContext

from config import settings
from database import engine, SessionLocal, Base
from models import User, Category, Skill, SkillVersion

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def ensure_database_exists(database_url: str) -> None:
    """自动创建数据库（如不存在）"""
    match = re.match(
        r"mysql\+pymysql://([^:]+):([^@]+)@([^:/]+):?(\d+)?/([^?]+)",
        database_url,
    )
    if not match:
        return
    user, password, host, port, dbname = match.groups()
    # 防御性校验：仅允许字母、数字、下划线，防止 SQL 注入
    if not re.match(r"^[a-zA-Z0-9_]+$", dbname):
        raise ValueError(f"Invalid database name: {dbname}")
    port = int(port) if port else 3306
    conn = pymysql.connect(
        host=host, port=port, user=user, password=password, charset="utf8mb4"
    )
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                f"CREATE DATABASE IF NOT EXISTS `{dbname}` "
                f"CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
            )
        conn.commit()
        print(f"✅ 数据库 `{dbname}` 已就绪")
    finally:
        conn.close()


def seed_data() -> None:
    """写入种子数据（幂等：已存在则跳过）"""
    db = SessionLocal()
    try:
        # ===== 种子用户 =====
        if not db.query(User).filter(User.username == "admin").first():
            admin = User(
                username="admin",
                email="admin@skillsops.com",
                password_hash=pwd_context.hash("admin123"),
                role="admin",
            )
            db.add(admin)
            print("✅ 创建管理员账号: admin / admin123")

        if not db.query(User).filter(User.username == "user1").first():
            user1 = User(
                username="user1",
                email="user1@skillsops.com",
                password_hash=pwd_context.hash("user123"),
                role="user",
            )
            db.add(user1)
            print("✅ 创建普通用户账号: user1 / user123")

        db.commit()

        # ===== 种子分类 =====
        categories_data = [
            {"name": "自动化脚本", "description": "自动化任务和脚本工具", "sort_order": 1},
            {"name": "工作流模板", "description": "可复用的工作流程模板", "sort_order": 2},
            {"name": "效率工具", "description": "提升工作效率的实用工具", "sort_order": 3},
            {"name": "AI 工具", "description": "AI 辅助和智能化工具", "sort_order": 4},
        ]

        for cat_data in categories_data:
            if not db.query(Category).filter(Category.name == cat_data["name"]).first():
                cat = Category(**cat_data)
                db.add(cat)

        db.commit()
        print("✅ 分类数据已就绪")

        # ===== 种子 Skill =====
        admin_user = db.query(User).filter(User.username == "admin").first()
        user1_user = db.query(User).filter(User.username == "user1").first()
        cat_auto = db.query(Category).filter(Category.name == "自动化脚本").first()
        cat_workflow = db.query(Category).filter(Category.name == "工作流模板").first()
        cat_ai = db.query(Category).filter(Category.name == "AI 工具").first()

        skills_data = [
            {
                "name": "Git 自动化助手",
                "description": "自动化 Git 操作，包括批量提交、分支管理、冲突检测等功能。支持自定义规则和定时任务。",
                "category_id": cat_auto.id if cat_auto else 1,
                "author_id": admin_user.id if admin_user else 1,
                "repo_url": "https://github.com/example/git-auto-helper",
                "doc_url": "https://docs.example.com/git-auto-helper",
                "status": "published",
                "current_version": "1.2.0",
                "install_count": 128,
                "avg_rating": 4.5,
                "rating_count": 20,
            },
            {
                "name": "CI/CD 流水线模板",
                "description": "标准化的 CI/CD 流水线配置模板，支持 GitHub Actions、GitLab CI、Jenkins 等主流平台。",
                "category_id": cat_workflow.id if cat_workflow else 2,
                "author_id": admin_user.id if admin_user else 1,
                "repo_url": "https://github.com/example/cicd-templates",
                "doc_url": "https://docs.example.com/cicd-templates",
                "status": "published",
                "current_version": "2.0.0",
                "install_count": 256,
                "avg_rating": 4.8,
                "rating_count": 35,
            },
            {
                "name": "AI Code Review",
                "description": "基于 AI 的代码审查工具，自动检测代码质量问题、安全漏洞，并提供改进建议。",
                "category_id": cat_ai.id if cat_ai else 4,
                "author_id": user1_user.id if user1_user else 2,
                "repo_url": "https://github.com/example/ai-code-review",
                "doc_url": "https://docs.example.com/ai-code-review",
                "status": "published",
                "current_version": "1.0.0",
                "install_count": 89,
                "avg_rating": 4.2,
                "rating_count": 12,
            },
        ]

        for skill_data in skills_data:
            if not db.query(Skill).filter(Skill.name == skill_data["name"]).first():
                skill = Skill(**skill_data)
                db.add(skill)
                db.commit()
                db.refresh(skill)

                # 为每个 Skill 创建初始版本
                version = SkillVersion(
                    skill_id=skill.id,
                    version=skill_data["current_version"],
                    changelog="初始发布版本",
                )
                db.add(version)

        db.commit()
        print("✅ 示例 Skill 数据已就绪")

    except Exception as e:
        db.rollback()
        print(f"❌ 种子数据写入失败: {e}")
        raise
    finally:
        db.close()


def main():
    """初始化入口：建库 → 建表 → 种子数据"""
    print("🚀 开始初始化数据库...")
    ensure_database_exists(settings.DATABASE_URL)
    Base.metadata.create_all(bind=engine)
    print("✅ 数据表已创建")
    seed_data()
    print("🎉 数据库初始化完成！")


if __name__ == "__main__":
    main()
