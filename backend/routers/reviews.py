"""评价路由：评价列表 + 提交/修改评价（UPSERT）"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func as sql_func

from database import get_db
from models import Review, Skill, Installation, User
from schemas import ReviewCreate
from auth import get_current_user

router = APIRouter()


@router.get("/{skill_id}/reviews")
def get_reviews(skill_id: int, db: Session = Depends(get_db)):
    """获取 Skill 评价列表（公开，按 created_at 降序）"""
    reviews = (
        db.query(Review)
        .options(joinedload(Review.user))
        .filter(Review.skill_id == skill_id)
        .order_by(Review.created_at.desc())
        .all()
    )

    # 无评价时再校验 Skill 是否存在
    if not reviews:
        exists = db.query(
            db.query(Skill).filter(Skill.id == skill_id).exists()
        ).scalar()
        if not exists:
            raise HTTPException(status_code=404, detail="Skill 不存在")

    result = []
    for r in reviews:
        result.append({
            "id": r.id,
            "user_id": r.user_id,
            "username": r.user.username if r.user else "未知用户",
            "skill_id": r.skill_id,
            "rating": r.rating,
            "comment": r.comment,
            "created_at": r.created_at.isoformat() if r.created_at else None,
            "updated_at": r.updated_at.isoformat() if r.updated_at else None,
        })

    return {"success": True, "data": result}


@router.post("/{skill_id}/reviews")
def submit_review(
    skill_id: int,
    body: ReviewCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """提交/修改评价（UPSERT）：需认证 + 已安装校验 + 禁止自评"""
    # 检查 Skill 存在（使用 FOR UPDATE 行级锁保护后续评分聚合）
    skill = db.query(Skill).filter(Skill.id == skill_id).with_for_update().first()
    if not skill:
        raise HTTPException(status_code=404, detail="Skill 不存在")

    # 禁止作者自评
    if skill.author_id == current_user.id:
        raise HTTPException(status_code=400, detail="不能评价自己发布的 Skill")

    # 检查是否已安装
    installation = (
        db.query(Installation)
        .filter(Installation.user_id == current_user.id, Installation.skill_id == skill_id)
        .first()
    )
    if not installation:
        raise HTTPException(status_code=400, detail="请先安装该 Skill")

    # UPSERT：查找已有评价
    existing_review = (
        db.query(Review)
        .filter(Review.user_id == current_user.id, Review.skill_id == skill_id)
        .first()
    )

    if existing_review:
        # 更新
        existing_review.rating = body.rating
        existing_review.comment = body.comment
    else:
        # 创建
        new_review = Review(
            user_id=current_user.id,
            skill_id=skill_id,
            rating=body.rating,
            comment=body.comment,
        )
        db.add(new_review)

    db.flush()

    # 重新计算平均评分
    stats = (
        db.query(
            sql_func.avg(Review.rating).label("avg_rating"),
            sql_func.count(Review.id).label("rating_count"),
        )
        .filter(Review.skill_id == skill_id)
        .first()
    )

    skill.avg_rating = round(float(stats.avg_rating or 0), 1)
    skill.rating_count = int(stats.rating_count or 0)

    db.commit()

    return {"success": True, "message": "评价提交成功"}