"""管理员路由：审核管理 + Skill 列表 + 下架 + 运营统计"""

from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, selectinload
from sqlalchemy import func as sql_func, cast, Date

from database import get_db
from models import Skill, User, Installation, Review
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


@router.get("/stats")
def get_stats(
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    """运营统计：概览 + Top10 热门 + 安装趋势"""

    # ===== Overview =====
    total_skills = db.query(sql_func.count(Skill.id)).scalar() or 0
    total_installations = db.query(sql_func.count(Installation.id)).scalar() or 0
    total_authors = db.query(sql_func.count(sql_func.distinct(Skill.author_id))).scalar() or 0
    total_reviews = db.query(sql_func.count(Review.id)).scalar() or 0
    pending_count = db.query(sql_func.count(Skill.id)).filter(Skill.status == "pending").scalar() or 0

    # ===== Top 10 热门 Skill =====
    top_skills_orm = (
        db.query(Skill)
        .options(selectinload(Skill.author))
        .order_by(Skill.install_count.desc())
        .limit(10)
        .all()
    )
    top_skills = [
        {
            "id": s.id,
            "name": s.name,
            "author_name": s.author.username if s.author else "-",
            "install_count": s.install_count,
            "avg_rating": round(float(s.avg_rating or 0), 1),
        }
        for s in top_skills_orm
    ]

    # ===== 安装趋势（近 7 天）=====
    seven_days_ago = datetime.now() - timedelta(days=6)
    trend_rows = (
        db.query(
            cast(Installation.created_at, Date).label("date"),
            sql_func.count(Installation.id).label("count"),
        )
        .filter(Installation.created_at >= seven_days_ago.date())
        .group_by(cast(Installation.created_at, Date))
        .order_by(cast(Installation.created_at, Date))
        .all()
    )

    # 补齐无数据的日期为 0
    trend_map = {str(row.date): row.count for row in trend_rows}
    install_trend = []
    for i in range(7):
        d = (seven_days_ago + timedelta(days=i)).strftime("%Y-%m-%d")
        install_trend.append({"date": d, "count": trend_map.get(d, 0)})

    return {
        "success": True,
        "data": {
            "overview": {
                "total_skills": total_skills,
                "total_installations": total_installations,
                "total_authors": total_authors,
                "total_reviews": total_reviews,
                "pending_count": pending_count,
            },
            "top_skills": top_skills,
            "install_trend": install_trend,
        },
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
