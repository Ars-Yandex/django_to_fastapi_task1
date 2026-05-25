from typing import List

from fastapi import UploadFile

from src.exceptions.database_exceptions import RecordNotFound
from src.exceptions.domain_exceptions import (CategoryNotFoundError,
                                              LocationNotFoundError,
                                              UserNotFoundError)
from src.repositories.category import CategoryRepository
from src.repositories.location import LocationRepository
from src.repositories.post import PostRepository
from src.repositories.post_image import PostImageRepository
from src.repositories.user import UserRepository
from src.services.media_uploader import save_file


class CreatePostUseCase:
    def __init__(self, repo: PostRepository, cat_repo: CategoryRepository, 
                 loc_repo: LocationRepository, user_repo: UserRepository,
                 img_repo: PostImageRepository):
        self.repo = repo
        self.cat_repo = cat_repo
        self.loc_repo = loc_repo
        self.user_repo = user_repo
        self.img_repo = img_repo

    async def execute(self, data: dict, image_files: List[UploadFile] = None):
        author_id = data.pop("author_id")
        try:
            await self.user_repo.get_by_id(author_id)
            if data.get("category_id"):
                await self.cat_repo.get_by_id(data["category_id"])
            if data.get("location_id"):
                await self.loc_repo.get_by_id(data["location_id"])

            post = await self.repo.create(data, author_id)
            
            if image_files:
                for file in image_files:
                    file_path = await save_file(file)
                    await self.img_repo.create({"url": file_path, "post_id": post.id})

            await self.repo.session.commit()
            return await self.repo.get_by_id(post.id)
            
        except RecordNotFound as e:
            await self.repo.session.rollback()
            
            if e.model == "User": 
                raise UserNotFoundError(author_id)
            
            if e.model == "Category": 
                raise CategoryNotFoundError(data.get("category_id"))
            
            if e.model == "Location": 
                raise LocationNotFoundError(data.get("location_id"))
                
            raise
