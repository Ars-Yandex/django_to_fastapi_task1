from datetime import datetime
from typing import List, Optional

from sqlalchemy import delete, select
from sqlalchemy.orm import joinedload

from src.exceptions.database_exceptions import RecordNotFound
from src.models.post import PostModel
from src.models.post_image import PostImageModel
from src.repositories.base import BaseRepository


class PostRepository(BaseRepository):
    def _get_base_query(self):
        return select(PostModel).options(
            joinedload(PostModel.author),
            joinedload(PostModel.location),
            joinedload(PostModel.category),
            joinedload(PostModel.images)
        )

    async def get_all(self) -> List[PostModel]:
        query = self._get_base_query()
        result = await self.session.execute(query)
        return list(result.unique().scalars().all())

    async def get_by_id(self, post_id: int) -> PostModel:
        query = self._get_base_query().where(PostModel.id == post_id)
        result = await self.session.execute(query)
        post = result.unique().scalar_one_or_none()
        if not post:
            raise RecordNotFound(model="Post", id_value=post_id)
        return post

    async def create(self, post_data: dict, author_id: int) -> PostModel:
        clean_data = {k: v for k, v in post_data.items() if v is not None}
        
        new_post = PostModel(**clean_data, author_id=author_id)
        self.session.add(new_post)
        await self.session.flush()
        return new_post

    async def add_image(self, post_id: int, image_url: str):
        new_image = PostImageModel(url=image_url, post_id=post_id)
        self.session.add(new_image)
        await self.session.flush()

    async def update(self, post_id: int, update_data: dict) -> PostModel:
        post = await self.get_by_id(post_id)
        clean_data = {k: v for k, v in update_data.items() if v is not None}
        
        for key, value in clean_data.items():
            setattr(post, key, value)
            
        await self.session.commit()
        return post

    async def delete_image_by_id(self, image_id: int):
        stmt = delete(PostImageModel).where(PostImageModel.id == image_id)
        await self.session.execute(stmt)
        await self.session.commit()
