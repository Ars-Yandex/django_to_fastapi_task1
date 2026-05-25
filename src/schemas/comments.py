import re
from datetime import datetime
from typing import List, Optional

from pydantic import Field, field_validator

from src.schemas.base import BaseSchema


class CommentImageSchema(BaseSchema):
    id: int
    url: str

    class Config:
        from_attributes = True

class CommentBase(BaseSchema):
    text: str = Field(..., min_length=1, description="Текст комментария")
    is_published: bool = True

    @field_validator('text', mode='before')
    @classmethod
    def strip_text(cls, v: str) -> str:
        if isinstance(v, str):
            v = v.strip()
            if not v:
                raise ValueError('Комментарий не может быть пустым')
        return v

    @field_validator('text')
    @classmethod
    def validate_text_content(cls, v: str) -> str:
        if not re.match(r'^[a-zA-Zа-яА-Я0-9\s.,!?\-:;()"\']+$', v):
            raise ValueError('Текст содержит недопустимые спецсимволы')
        return v

class CommentCreate(CommentBase):
    post_id: int

class CommentUpdate(BaseSchema):
    text: Optional[str] = Field(None, min_length=1)
    is_published: Optional[bool] = None

class Comment(CommentBase):
    id: int
    author_id: int
    post_id: int
    created_at: datetime
    images: List[CommentImageSchema] = []

    class Config:
        from_attributes = True
