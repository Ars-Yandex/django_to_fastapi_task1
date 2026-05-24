from src.exceptions.domain_exceptions import ForbiddenError
from src.repositories.comment import CommentRepository


class DeleteCommentImageUseCase:
    def __init__(self, repo: CommentRepository):
        self.repo = repo

    async def execute(self, comment_id: int, current_user):
        comment = await self.repo.get_by_id(comment_id)
        
        is_author = (comment.author_id == current_user.id)
        is_admin = current_user.is_superuser
        
        if not (is_author or is_admin):
            raise ForbiddenError("У вас нет прав на удаление этого изображения")
            
        return await self.repo.update(comment_id, {"image": None})
