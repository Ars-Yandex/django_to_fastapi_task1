from sqlalchemy import Column, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from src.models.base import Base


class CommentImageModel(Base):
    __tablename__ = "comment_image"
    id = Column(Integer, primary_key=True, index=True)
    url = Column(String, nullable=False)
    comment_id = Column(
        Integer, 
        ForeignKey("blog_comment.id", ondelete="CASCADE"), 
        nullable=False
    )
    comment = relationship("CommentModel", back_populates="images")
