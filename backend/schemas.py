from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime


# ========== 通用响应 ==========

class SuccessResponse(BaseModel):
    success: bool = True
    data: Optional[dict] = None
    message: str = "操作成功"


class ErrorResponse(BaseModel):
    success: bool = False
    error: str
    code: int = 400


class PaginatedResponse(BaseModel):
    success: bool = True
    data: dict


# ========== 用户相关 ==========

class UserCreate(BaseModel):
    username: str = Field(..., min_length=2, max_length=50, description="用户名")
    email: str = Field(..., max_length=100, description="邮箱")
    password: str = Field(..., min_length=6, max_length=100, description="密码")


class UserLogin(BaseModel):
    username: str = Field(..., description="用户名")
    password: str = Field(..., description="密码")


class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    role: str
    avatar: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class UserUpdate(BaseModel):
    email: Optional[str] = Field(None, max_length=100, description="邮箱")
    avatar: Optional[str] = Field(None, max_length=255, description="头像 URL")


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class LoginResponse(BaseModel):
    success: bool = True
    data: TokenResponse


# ========== 分类相关 ==========

class CategoryBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=50, description="分类名称")
    description: Optional[str] = Field(None, max_length=200, description="分类描述")
    sort_order: int = Field(0, description="排序序号")


class CategoryCreate(CategoryBase):
    pass


class CategoryUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=50)
    description: Optional[str] = Field(None, max_length=200)
    sort_order: Optional[int] = None


class CategoryResponse(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    sort_order: int
    created_at: datetime

    model_config = {"from_attributes": True}


# ========== Skill 相关 ==========

class SkillCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100, description="Skill 名称")
    description: Optional[str] = Field(None, description="Skill 描述")
    category_id: int = Field(..., description="分类 ID")
    repo_url: Optional[str] = Field(None, max_length=500, description="仓库地址")
    doc_url: Optional[str] = Field(None, max_length=500, description="文档链接")


class SkillUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = None
    category_id: Optional[int] = None
    repo_url: Optional[str] = Field(None, max_length=500)
    doc_url: Optional[str] = Field(None, max_length=500)


class SkillResponse(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    category_id: int
    category_name: Optional[str] = None
    author_id: int
    author_name: Optional[str] = None
    repo_url: Optional[str] = None
    doc_url: Optional[str] = None
    status: str
    current_version: Optional[str] = None
    install_count: int
    avg_rating: float
    rating_count: int
    reject_reason: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


# ========== 版本相关 ==========

class VersionCreate(BaseModel):
    version: str = Field(..., min_length=1, max_length=50, description="版本号")
    changelog: Optional[str] = Field(None, description="更新说明")


class VersionResponse(BaseModel):
    id: int
    skill_id: int
    version: str
    changelog: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}


# ========== 安装相关 ==========

class InstallationResponse(BaseModel):
    id: int
    user_id: int
    skill_id: int
    version_id: int
    created_at: datetime

    model_config = {"from_attributes": True}


# ========== 评价相关 ==========

class ReviewCreate(BaseModel):
    rating: int = Field(..., ge=1, le=5, description="评分（1-5）")
    comment: Optional[str] = Field(None, description="评价内容")


class ReviewResponse(BaseModel):
    id: int
    user_id: int
    username: Optional[str] = None
    skill_id: int
    rating: int
    comment: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


# ========== 管理员相关 ==========

class RejectRequest(BaseModel):
    reason: str = Field(..., min_length=1, description="拒绝原因")
