from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.comment_image import CommentImageModel


class CommentImageRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def add(self, comment_id: int, url: str) -> CommentImageModel:
        new_image = CommentImageModel(comment_id=comment_id, url=url)
        self.session.add(new_image)
        await self.session.commit()
        await self.session.refresh(new_image) 
        return new_image

    async def get_by_id(self, image_id: int) -> CommentImageModel:
        result = await self.session.execute(
            select(CommentImageModel).where(CommentImageModel.id == image_id)
        )
        return result.scalar_one_or_none()

    async def delete(self, image: CommentImageModel):
        await self.session.delete(image)
        await self.session.commit()
