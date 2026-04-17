"""Skill 相关 API 路由：市场列表、详情、创建、编辑、提交审核、安装、版本管理等"""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session, selectinload
from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError
from typing import Optional

from database import get_db
from models import Skill, SkillVersion, Installation, User
from schemas import SkillCreate, SkillUpdate, VersionCreate
from auth import get_current_user

router = APIRouter()


# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------

def skill_to_dict(skill: Skill) -> dict:
    """将 Skill ORM 对象转为响应字典，包含 author_name 和 category_name。"""
    return {
        "id": skill.id,
        "name": skill.name,
        "description": skill.description,
        "category_id": skill.category_id,
        "category_name": skill.category.name if skill.category else None,
        "author_id": skill.author_id,
        "author_name": skill.author.username if skill.author else None,
        "repo_url": skill.repo_url,
        "doc_url": skill.doc_url,
        "status": skill.status,
        "current_version": skill.current_version,
        "install_count": skill.install_count,
        "avg_rating": skill.avg_rating,
        "rating_count": skill.rating_count,
        "reject_reason": skill.reject_reason,
        "created_at": skill.created_at.isoformat() if skill.created_at else None,
        "updated_at": skill.updated_at.isoformat() if skill.updated_at else None,
    }


# ---------------------------------------------------------------------------
# 7. GET /my/published  — 我发布的 Skill（需要登录）
#    *** 放在 /{id} 之前，避免 "my" 被当作 id ***
# ---------------------------------------------------------------------------

@router.get("/my/published")
def my_published_skills(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    skills = (
        db.query(Skill)
        .options(selectinload(Skill.author), selectinload(Skill.category))
        .filter(Skill.author_id == current_user.id)
        .all()
    )
    return {"success": True, "data": [skill_to_dict(s) for s in skills]}


# ---------------------------------------------------------------------------
# 8. GET /my/installed  — 我安装的 Skill（需要登录）
# ---------------------------------------------------------------------------

@router.get("/my/installed")
def my_installed_skills(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页条数"),
    sort: Optional[str] = Query("newest", description="排序方式: newest / rating / name"),
    keyword: Optional[str] = Query(None, description="搜索关键词"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = (
        db.query(Installation)
        .options(
            selectinload(Installation.skill).selectinload(Skill.author),
            selectinload(Installation.skill).selectinload(Skill.category),
            selectinload(Installation.version),
        )
        .join(Skill, Installation.skill_id == Skill.id)
        .filter(Installation.user_id == current_user.id)
    )

    # 关键词搜索
    if keyword:
        like_pattern = f"%{keyword}%"
        query = query.filter(
            or_(Skill.name.like(like_pattern), Skill.description.like(like_pattern))
        )

    # 排序
    if sort == "rating":
        query = query.order_by(Skill.avg_rating.desc())
    elif sort == "name":
        query = query.order_by(Skill.name.asc())
    else:  # newest (default)
        query = query.order_by(Installation.created_at.desc())

    total = query.count()
    installations = query.offset((page - 1) * page_size).limit(page_size).all()

    result = []
    for inst in installations:
        item = skill_to_dict(inst.skill)
        item["installation_id"] = inst.id
        item["installed_version_id"] = inst.version_id
        item["installed_version"] = inst.version.version if inst.version else None
        item["installed_at"] = inst.created_at.isoformat() if inst.created_at else None
        result.append(item)

    return {
        "success": True,
        "data": {
            "list": result,
            "total": total,
        },
    }


# ---------------------------------------------------------------------------
# 8b. GET /my/installed/ids — 已安装 Skill ID 列表（轻量，需要登录）
# ---------------------------------------------------------------------------

@router.get("/my/installed/ids")
def my_installed_skill_ids(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    ids = (
        db.query(Installation.skill_id)
        .filter(Installation.user_id == current_user.id)
        .all()
    )
    return {"success": True, "data": [row[0] for row in ids]}


# ---------------------------------------------------------------------------
# 1. GET / — 市场列表（公开）
# ---------------------------------------------------------------------------

@router.get("")
def list_skills(
    category_id: Optional[int] = Query(None, description="分类 ID"),
    keyword: Optional[str] = Query(None, description="搜索关键词"),
    sort: Optional[str] = Query("popular", description="排序方式: popular / newest / rating"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(12, ge=1, le=100, description="每页条数"),
    db: Session = Depends(get_db),
):
    query = (
        db.query(Skill)
        .options(selectinload(Skill.author), selectinload(Skill.category))
        .filter(Skill.status == "published")
    )

    if category_id is not None:
        query = query.filter(Skill.category_id == category_id)

    if keyword:
        like_pattern = f"%{keyword}%"
        query = query.filter(
            or_(Skill.name.like(like_pattern), Skill.description.like(like_pattern))
        )

    # 排序
    if sort == "newest":
        query = query.order_by(Skill.created_at.desc())
    elif sort == "rating":
        query = query.order_by(Skill.avg_rating.desc())
    else:  # popular (default)
        query = query.order_by(Skill.install_count.desc())

    total = query.count()
    skills = query.offset((page - 1) * page_size).limit(page_size).all()

    return {
        "success": True,
        "data": {
            "list": [skill_to_dict(s) for s in skills],
            "total": total,
        },
    }


# ---------------------------------------------------------------------------
# 2. GET /{id} — Skill 详情（公开）
# ---------------------------------------------------------------------------

@router.get("/{id}")
def get_skill(id: int, db: Session = Depends(get_db)):
    skill = (
        db.query(Skill)
        .options(
            selectinload(Skill.author),
            selectinload(Skill.category),
            selectinload(Skill.versions),
        )
        .filter(Skill.id == id)
        .first()
    )
    if not skill:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Skill 不存在")

    data = skill_to_dict(skill)
    data["versions"] = [
        {
            "id": v.id,
            "skill_id": v.skill_id,
            "version": v.version,
            "changelog": v.changelog,
            "created_at": v.created_at.isoformat() if v.created_at else None,
        }
        for v in sorted(skill.versions, key=lambda v: v.created_at, reverse=True)
    ]
    return {"success": True, "data": data}


# ---------------------------------------------------------------------------
# 3. POST / — 创建 Skill（需要登录）
# ---------------------------------------------------------------------------

@router.post("", status_code=status.HTTP_201_CREATED)
def create_skill(
    payload: SkillCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    skill = Skill(
        name=payload.name,
        description=payload.description,
        category_id=payload.category_id,
        repo_url=payload.repo_url,
        doc_url=payload.doc_url,
        status="draft",
        author_id=current_user.id,
    )
    db.add(skill)
    db.commit()
    db.refresh(skill)

    # 加载关联对象以构建响应
    db.refresh(skill, attribute_names=["author", "category"])

    return {"success": True, "data": skill_to_dict(skill)}


# ---------------------------------------------------------------------------
# 4. PUT /{id} — 编辑 Skill（需要登录，作者或管理员）
# ---------------------------------------------------------------------------

@router.put("/{id}")
def update_skill(
    id: int,
    payload: SkillUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    skill = (
        db.query(Skill)
        .options(selectinload(Skill.author), selectinload(Skill.category))
        .filter(Skill.id == id)
        .first()
    )
    if not skill:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Skill 不存在")

    if skill.author_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权编辑此 Skill")

    update_data = payload.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(skill, field, value)

    db.commit()
    db.refresh(skill)

    # 如果 category_id 被更新，需要重新加载关联
    db.refresh(skill, attribute_names=["author", "category"])

    return {"success": True, "data": skill_to_dict(skill)}


# ---------------------------------------------------------------------------
# 5. POST /{id}/submit — 提交审核（需要登录，作者）
# ---------------------------------------------------------------------------

@router.post("/{id}/submit")
def submit_skill(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    skill = db.query(Skill).filter(Skill.id == id).first()
    if not skill:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Skill 不存在")

    if skill.author_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="只有作者可以提交审核")

    if skill.status not in ("draft", "unpublished"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="只有草稿或已下架状态的 Skill 才能提交审核",
        )

    skill.status = "pending"
    db.commit()
    db.refresh(skill)

    return {"success": True, "data": {"id": skill.id, "status": skill.status}}


# ---------------------------------------------------------------------------
# 6. POST /{id}/install — 安装 Skill（需要登录）
# ---------------------------------------------------------------------------

@router.post("/{id}/install")
def install_skill(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    skill = db.query(Skill).filter(Skill.id == id).first()
    if not skill or skill.status != "published":
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Skill 不存在或未发布")

    # 获取最新版本
    latest_version = (
        db.query(SkillVersion)
        .filter(SkillVersion.skill_id == id)
        .order_by(SkillVersion.created_at.desc())
        .first()
    )

    # UPSERT: 查找已有安装记录
    existing = (
        db.query(Installation)
        .filter(Installation.user_id == current_user.id, Installation.skill_id == id)
        .first()
    )

    if existing:
        # 已安装过 —— 仅更新版本
        existing.version_id = latest_version.id if latest_version else None
        db.commit()
        db.refresh(existing)
        installation = existing
    else:
        # 新安装 —— 创建记录并原子递增 install_count
        try:
            installation = Installation(
                user_id=current_user.id,
                skill_id=id,
                version_id=latest_version.id if latest_version else None,
            )
            db.add(installation)
            db.execute(
                Skill.__table__.update()
                .where(Skill.__table__.c.id == id)
                .values(install_count=Skill.install_count + 1)
            )
            db.commit()
            db.refresh(installation)
        except IntegrityError:
            db.rollback()
            return {"success": True, "message": "已安装"}

    return {
        "success": True,
        "data": {
            "id": installation.id,
            "user_id": installation.user_id,
            "skill_id": installation.skill_id,
            "version_id": installation.version_id,
            "created_at": installation.created_at.isoformat() if installation.created_at else None,
        },
    }


# ---------------------------------------------------------------------------
# 9. GET /{skill_id}/versions — 版本列表（公开）
# ---------------------------------------------------------------------------

@router.get("/{skill_id}/versions")
def list_versions(skill_id: int, db: Session = Depends(get_db)):
    versions = (
        db.query(SkillVersion)
        .filter(SkillVersion.skill_id == skill_id)
        .order_by(SkillVersion.created_at.desc())
        .all()
    )

    # 无版本时再校验 Skill 是否存在
    if not versions:
        exists = db.query(
            db.query(Skill).filter(Skill.id == skill_id).exists()
        ).scalar()
        if not exists:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Skill 不存在")

    return {
        "success": True,
        "data": [
            {
                "id": v.id,
                "skill_id": v.skill_id,
                "version": v.version,
                "changelog": v.changelog,
                "created_at": v.created_at.isoformat() if v.created_at else None,
            }
            for v in versions
        ],
    }


# ---------------------------------------------------------------------------
# 10. POST /{skill_id}/versions — 创建版本（需要登录，作者）
# ---------------------------------------------------------------------------

@router.post("/{skill_id}/versions", status_code=status.HTTP_201_CREATED)
def create_version(
    skill_id: int,
    payload: VersionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    skill = db.query(Skill).filter(Skill.id == skill_id).first()
    if not skill:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Skill 不存在")

    if skill.author_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="只有作者可以创建版本")

    # 检查版本号是否重复
    duplicate = (
        db.query(SkillVersion)
        .filter(SkillVersion.skill_id == skill_id, SkillVersion.version == payload.version)
        .first()
    )
    if duplicate:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"版本号 {payload.version} 已存在",
        )

    version = SkillVersion(
        skill_id=skill_id,
        version=payload.version,
        changelog=payload.changelog,
    )
    db.add(version)

    # 更新 skill 的 current_version
    skill.current_version = payload.version

    db.commit()
    db.refresh(version)

    return {
        "success": True,
        "data": {
            "id": version.id,
            "skill_id": version.skill_id,
            "version": version.version,
            "changelog": version.changelog,
            "created_at": version.created_at.isoformat() if version.created_at else None,
        },
    }
