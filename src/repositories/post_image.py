from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.post_image import PostImageModel


class PostImageRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, data: dict) -> PostImageModel:
        new_image = PostImageModel(**data)
        self.session.add(new_image)
        await self.session.flush()
        return new_image

    async def get_by_post_id(self, post_id: int):
        result = await self.session.execute(
            select(PostImageModel).where(PostImageModel.post_id == post_id)
        )
        return result.scalars().all()

    async def get_by_id(self, image_id: int) -> PostImageModel:
        result = await self.session.execute(
            select(PostImageModel).where(PostImageModel.id == image_id)
        )
        return result.scalar_one_or_none()

    async def delete(self, image: PostImageModel):
        await self.session.delete(image)
        await self.session.commit()
