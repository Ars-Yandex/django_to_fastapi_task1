from datetime import datetime
from typing import List, Optional

from pydantic import Field, field_validator

from src.schemas.base import BaseSchema
from src.schemas.category import Category
from src.schemas.location import Location
from src.schemas.users import User


class StatusMessage(BaseSchema):
    message: str

class PostImage(BaseSchema):
    id: int
    url: str

    class Config:
        from_attributes = True

class PostBase(BaseSchema):
    title: str = Field(..., min_length=1, max_length=256)
    text: str = Field(..., min_length=1)
    pub_date: Optional[datetime] = Field(default_factory=datetime.now)
    is_published: bool = True

    @field_validator('title', 'text', mode='before')
    @classmethod
    def not_empty(cls, v: str) -> str:
        if isinstance(v, str):
            v = v.strip()
            if not v:
                raise ValueError('Поле не может быть пустым или состоять только из пробелов')
        return v

class PostCreate(PostBase):
    location_id: Optional[int] = None
    category_id: Optional[int] = None

    @field_validator('location_id', 'category_id', mode='before')
    @classmethod
    def empty_to_none(cls, v):
        if v == 0:
            return None
        return v

class PostUpdate(BaseSchema):
    title: Optional[str] = Field(None, min_length=1, max_length=256)
    text: Optional[str] = Field(None, min_length=1)
    pub_date: Optional[datetime] = None
    is_published: Optional[bool] = None
    image: Optional[str] = None
    location_id: Optional[int] = None
    category_id: Optional[int] = None

    @field_validator('title', 'text', mode='before')
    @classmethod
    def validate_optional_fields(cls, v: Optional[str]) -> Optional[str]:
        if v is not None:
            v = v.strip()
            if not v:
                raise ValueError('Поле не может быть пустым')
        return v

class Post(PostBase):
    id: int
    author: User
    location: Optional[Location] = None 
    category: Optional[Category] = None
    
    images: List[PostImage] = [] 

    @property
    def full_image_url(self) -> Optional[str]:
        if self.image:
            if self.image.startswith("http"):
                return self.image
            return f"http://localhost:8000{self.image}"
        return None

    class Config:
        from_attributes = True
