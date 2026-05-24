from src.exceptions.database_exceptions import RecordNotFound
from src.exceptions.domain_exceptions import ForbiddenError, PostNotFoundError
from src.repositories.post import PostRepository


class DeletePostImageUseCase:
    def __init__(self, repo: PostRepository):
        self.repo = repo

    async def execute(self, post_id: int, current_user):
        try:
            post = await self.repo.get_by_id(post_id)
            
            if post.author_id != current_user.id and not current_user.is_superuser:
                raise ForbiddenError("Вы не можете удалять картинки из чужих постов")

            if post.image is None:
                return post
            
            return await self.repo.remove_image(post_id)
            
        except RecordNotFound:
            raise PostNotFoundError(post_id)
