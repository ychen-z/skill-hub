"""分类路由：公开分类列表 + 管理员 CRUD"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models import Category, Skill, User
from schemas import CategoryCreate, CategoryUpdate
from auth import require_admin

router = APIRouter()


@router.get("")
def get_categories(db: Session = Depends(get_db)):
    """获取分类列表（公开，按 sort_order 升序）"""
    categories = (
        db.query(Category)
        .order_by(Category.sort_order.asc())
        .all()
    )
    return {
        "success": True,
        "data": [
            {
                "id": c.id,
                "name": c.name,
                "description": c.description,
                "sort_order": c.sort_order,
                "created_at": c.created_at.isoformat() if c.created_at else None,
            }
            for c in categories
        ],
    }


@router.post("")
def create_category(
    body: CategoryCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    """创建分类（管理员）"""
    existing = db.query(Category).filter(Category.name == body.name).first()
    if existing:
        raise HTTPException(status_code=400, detail="分类名称已存在")

    category = Category(
        name=body.name,
        description=body.description,
        sort_order=body.sort_order,
    )
    db.add(category)
    db.commit()
    db.refresh(category)

    return {
        "success": True,
        "data": {
            "id": category.id,
            "name": category.name,
            "description": category.description,
            "sort_order": category.sort_order,
            "created_at": category.created_at.isoformat() if category.created_at else None,
        },
        "message": "分类创建成功",
    }


@router.put("/{category_id}")
def update_category(
    category_id: int,
    body: CategoryUpdate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    """更新分类（管理员）"""
    category = db.query(Category).filter(Category.id == category_id).first()
    if not category:
        raise HTTPException(status_code=404, detail="分类不存在")

    # 检查名称唯一
    if body.name and body.name != category.name:
        existing = db.query(Category).filter(Category.name == body.name).first()
        if existing:
            raise HTTPException(status_code=400, detail="分类名称已存在")

    if body.name is not None:
        category.name = body.name
    if body.description is not None:
        category.description = body.description
    if body.sort_order is not None:
        category.sort_order = body.sort_order

    db.commit()
    db.refresh(category)

    return {
        "success": True,
        "data": {
            "id": category.id,
            "name": category.name,
            "description": category.description,
            "sort_order": category.sort_order,
            "created_at": category.created_at.isoformat() if category.created_at else None,
        },
        "message": "分类更新成功",
    }


@router.delete("/{category_id}")
def delete_category(
    category_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    """删除分类（管理员，有关联 Skill 则禁止删除）"""
    category = db.query(Category).filter(Category.id == category_id).first()
    if not category:
        raise HTTPException(status_code=404, detail="分类不存在")

    # 检查关联
    skill_count = db.query(Skill).filter(Skill.category_id == category_id).count()
    if skill_count > 0:
        raise HTTPException(status_code=400, detail="该分类下有 Skill，无法删除")

    db.delete(category)
    db.commit()

    return {"success": True, "message": "分类删除成功"}