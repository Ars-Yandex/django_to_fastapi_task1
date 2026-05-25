from src.exceptions.database_exceptions import RecordNotFound
from src.exceptions.domain_exceptions import ForbiddenError, PostNotFoundError
from src.repositories.post import PostRepository
from src.repositories.post_image import PostImageRepository


class DeletePostImageUseCase:
    def __init__(self, image_repo: PostImageRepository, post_repo: PostRepository):
        self.image_repo = image_repo
        self.post_repo = post_repo

    async def execute(self, image_id: int, current_user):
        image = await self.image_repo.get_by_id(image_id)
        if not image:
            raise RecordNotFound(model="PostImage", id_value=image_id)
            
        try:
            post = await self.post_repo.get_by_id(image.post_id)
        except RecordNotFound:
            raise PostNotFoundError(image.post_id)
        
        if post.author_id != current_user.id and not current_user.is_superuser:
            raise ForbiddenError("Вы не можете удалять картинки из чужих постов")
        
        await self.image_repo.delete(image)
        return {"message": "Изображение удалено"}
