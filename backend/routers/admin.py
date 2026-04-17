"""管理员路由：审核管理 + Skill 列表 + 下架"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, selectinload

from database import get_db
from models import Skill, User
from schemas import RejectRequest
from auth import require_admin

router = APIRouter()


@router.get("/skills/pending")
def get_pending_skills(
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    """待审核 Skill 列表"""
    skills = (
        db.query(Skill)
        .options(selectinload(Skill.author), selectinload(Skill.category))
        .filter(Skill.status == "pending")
        .order_by(Skill.created_at.desc())
        .all()
    )
    return {
        "success": True,
        "data": [_skill_to_dict(s) for s in skills],
    }


@router.post("/skills/{skill_id}/approve")
def approve_skill(
    skill_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    """审核通过：pending → published"""
    skill = db.query(Skill).filter(Skill.id == skill_id).first()
    if not skill:
        raise HTTPException(status_code=404, detail="Skill 不存在")
    if skill.status != "pending":
        raise HTTPException(status_code=400, detail="当前状态不可审核通过")
    skill.status = "published"
    skill.reject_reason = None
    db.commit()
    return {"success": True, "message": "审核通过"}


@router.post("/skills/{skill_id}/reject")
def reject_skill(
    skill_id: int,
    body: RejectRequest,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    """审核拒绝：pending → draft，记录 reject_reason"""
    skill = db.query(Skill).filter(Skill.id == skill_id).first()
    if not skill:
        raise HTTPException(status_code=404, detail="Skill 不存在")
    if skill.status != "pending":
        raise HTTPException(status_code=400, detail="当前状态不可拒绝")
    skill.status = "draft"
    skill.reject_reason = body.reason
    db.commit()
    return {"success": True, "message": "已拒绝"}


@router.post("/skills/{skill_id}/unpublish")
def unpublish_skill(
    skill_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    """下架 Skill：published → unpublished"""
    skill = db.query(Skill).filter(Skill.id == skill_id).first()
    if not skill:
        raise HTTPException(status_code=404, detail="Skill 不存在")
    if skill.status != "published":
        raise HTTPException(status_code=400, detail="仅已上架的 Skill 可下架")
    skill.status = "unpublished"
    db.commit()
    return {"success": True, "message": "已下架"}


@router.get("/skills")
def get_all_skills(
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    """管理员 Skill 列表（全状态）"""
    skills = (
        db.query(Skill)
        .options(selectinload(Skill.author), selectinload(Skill.category))
        .order_by(Skill.created_at.desc())
        .all()
    )
    return {
        "success": True,
        "data": [_skill_to_dict(s) for s in skills],
    }


def _skill_to_dict(s: Skill) -> dict:
    """将 Skill ORM 对象转换为字典"""
    return {
        "id": s.id,
        "name": s.name,
        "description": s.description,
        "category_id": s.category_id,
        "category_name": s.category.name if s.category else None,
        "author_id": s.author_id,
        "author_name": s.author.username if s.author else None,
        "repo_url": s.repo_url,
        "doc_url": s.doc_url,
        "status": s.status,
        "current_version": s.current_version,
        "install_count": s.install_count,
        "avg_rating": s.avg_rating,
        "rating_count": s.rating_count,
        "reject_reason": s.reject_reason,
        "created_at": s.created_at.isoformat() if s.created_at else None,
        "updated_at": s.updated_at.isoformat() if s.updated_at else None,
    }
