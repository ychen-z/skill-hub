from sqlalchemy import (
    Column, Integer, String, Text, Float, DateTime, ForeignKey,
    UniqueConstraint, func,
)
from sqlalchemy.orm import relationship

from database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(100), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(20), default="user", index=True)
    avatar = Column(String(255), nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # Relationships
    skills = relationship("Skill", back_populates="author")
    installations = relationship("Installation", back_populates="user")
    reviews = relationship("Review", back_populates="user")


class Category(Base):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(50), unique=True, nullable=False)
    description = Column(String(200), nullable=True)
    sort_order = Column(Integer, default=0, index=True)
    created_at = Column(DateTime, server_default=func.now())

    # Relationships
    skills = relationship("Skill", back_populates="category")


class Skill(Base):
    __tablename__ = "skills"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False, index=True)
    description = Column(Text, nullable=True)
    category_id = Column(Integer, ForeignKey("categories.id"), index=True)
    author_id = Column(Integer, ForeignKey("users.id"), index=True)
    repo_url = Column(String(500), nullable=True)
    doc_url = Column(String(500), nullable=True)
    status = Column(String(20), default="draft", index=True)
    current_version = Column(String(50), nullable=True)
    install_count = Column(Integer, default=0, index=True)
    avg_rating = Column(Float, default=0.0, index=True)
    rating_count = Column(Integer, default=0)
    reject_reason = Column(String(500), nullable=True)
    created_at = Column(DateTime, server_default=func.now(), index=True)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # Relationships
    author = relationship("User", back_populates="skills")
    category = relationship("Category", back_populates="skills")
    versions = relationship("SkillVersion", back_populates="skill")
    installations = relationship("Installation", back_populates="skill")
    reviews = relationship("Review", back_populates="skill")


class SkillVersion(Base):
    __tablename__ = "skill_versions"
    __table_args__ = (
        UniqueConstraint("skill_id", "version", name="uq_skill_version"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    skill_id = Column(Integer, ForeignKey("skills.id"), index=True)
    version = Column(String(50), nullable=False)
    changelog = Column(Text, nullable=True)
    created_at = Column(DateTime, server_default=func.now(), index=True)

    # Relationships
    skill = relationship("Skill", back_populates="versions")


class Installation(Base):
    __tablename__ = "installations"
    __table_args__ = (
        UniqueConstraint("user_id", "skill_id", name="uq_user_skill_install"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    skill_id = Column(Integer, ForeignKey("skills.id"), index=True)
    version_id = Column(Integer, ForeignKey("skill_versions.id"))
    created_at = Column(DateTime, server_default=func.now())

    # Relationships
    user = relationship("User", back_populates="installations")
    skill = relationship("Skill", back_populates="installations")
    version = relationship("SkillVersion")


class Review(Base):
    __tablename__ = "reviews"
    __table_args__ = (
        UniqueConstraint("user_id", "skill_id", name="uq_user_skill_review"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    skill_id = Column(Integer, ForeignKey("skills.id"), index=True)
    rating = Column(Integer, nullable=False)
    comment = Column(Text, nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # Relationships
    user = relationship("User", back_populates="reviews")
    skill = relationship("Skill", back_populates="reviews")
