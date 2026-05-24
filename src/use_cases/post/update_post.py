from src.exceptions.database_exceptions import RecordNotFound
from src.exceptions.domain_exceptions import (CategoryNotFoundError,
                                              ForbiddenError,
                                              LocationNotFoundError,
                                              PostNotFoundError)
from src.repositories.category import CategoryRepository
from src.repositories.location import LocationRepository
from src.repositories.post import PostRepository
from src.schemas.posts import PostUpdate


class UpdatePostUseCase:
    def __init__(self, repo: PostRepository, cat_repo: CategoryRepository, loc_repo: LocationRepository):
        self.repo = repo
        self.cat_repo = cat_repo
        self.loc_repo = loc_repo

    async def execute(self, post_id: int, update_data: PostUpdate, current_user):
        data = update_data.model_dump(exclude_unset=True)

        if data.get("image") == "":
            data.pop("image")

        for field in ["category_id", "location_id"]:
            if data.get(field) == 0:
                data[field] = None

        try:
            post = await self.repo.get_by_id(post_id)
            
            if post.author_id != current_user.id:
                raise ForbiddenError("Вы не можете редактировать чужой пост")

            if data.get("category_id"):
                await self.cat_repo.get_by_id(data["category_id"])
            
            if data.get("location_id"):
                await self.loc_repo.get_by_id(data["location_id"])

            updated_post = await self.repo.update(post_id, data)
            await self.repo.session.refresh(updated_post, ["author", "location", "category"])
            
            return updated_post
            
        except RecordNotFound as e:
            if e.model == "Post": 
                raise PostNotFoundError(post_id)
            if e.model == "Category": 
                raise CategoryNotFoundError(data["category_id"])
            if e.model == "Location": 
                raise LocationNotFoundError(data["location_id"])
            raise
