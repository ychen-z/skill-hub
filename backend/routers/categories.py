"""分类路由：公开分类列表"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from models import Category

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
