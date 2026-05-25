from sqlalchemy import (Boolean, Column, DateTime, ForeignKey, Integer, String,
                        Text)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from src.models.base import Base


class PostModel(Base):
    __tablename__ = "blog_post"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(256))
    text = Column(Text)
    pub_date = Column(DateTime(timezone=True))
    is_published = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    author_id = Column(Integer, ForeignKey("auth_user.id", ondelete="CASCADE"), nullable=False) 
    location_id = Column(Integer, ForeignKey("blog_location.id", ondelete="SET NULL"), nullable=True)
    category_id = Column(Integer, ForeignKey("blog_category.id", ondelete="SET NULL"), nullable=True)

    author = relationship("UserModel", back_populates="posts")
    location = relationship("LocationModel")
    category = relationship("CategoryModel")
    images = relationship("PostImageModel", back_populates="post", cascade="all, delete-orphan")

    comments = relationship(
        "CommentModel", 
        back_populates="post", 
        cascade="all, delete-orphan"
    )
