from typing import List, Optional

from fastapi import (APIRouter, Depends, File, Form, HTTPException, UploadFile,
                     status)
from fastapi.encoders import jsonable_encoder
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.dependencies import get_current_user
from src.database import get_db
from src.repositories.comment import CommentRepository
from src.repositories.comment_image import CommentImageRepository
from src.repositories.post import PostRepository
from src.repositories.user import UserRepository
from src.schemas.comments import Comment, CommentCreate, CommentUpdate
from src.schemas.posts import StatusMessage
from src.schemas.users import User as UserSchema
from src.services.media_uploader import save_file
from src.use_cases.comment.create_comment import CreateCommentUseCase
from src.use_cases.comment.delete_comment import DeleteCommentUseCase
from src.use_cases.comment.get_all_comments import GetAllCommentsUseCase
from src.use_cases.comment.get_comment_by_id import GetCommentByIdUseCase
from src.use_cases.comment.update_comment import UpdateCommentUseCase

router = APIRouter(prefix="/comments", tags=["Comments"])

@router.get("/", response_model=List[Comment], summary="Get All Comments")
async def get_comments(session: AsyncSession = Depends(get_db)):
    repo = CommentRepository(session)
    return await GetAllCommentsUseCase(repo).execute()

@router.post("/", response_model=Comment, status_code=status.HTTP_201_CREATED)
async def create_comment(
    text: str = Form(...),
    post_id: int = Form(...),
    image: Optional[UploadFile] = File(None),
    session: AsyncSession = Depends(get_db),
    current_user: UserSchema = Depends(get_current_user)
):
    repo = CommentRepository(session)
    new_comment = await CreateCommentUseCase(
        repo=repo, 
        post_repo=PostRepository(session), 
        user_repo=UserRepository(session)
    ).execute({"text": text, "post_id": post_id, "author_id": current_user.id})

    if image:
        url = await save_file(image)
        await CommentImageRepository(session).add(new_comment.id, url)
        return await repo.get_by_id(new_comment.id)

    return await repo.get_by_id(new_comment.id)

@router.patch("/{id}", response_model=Comment, summary="Update Comment")
async def update_comment(
    id: int, 
    comm_in: CommentUpdate, 
    session: AsyncSession = Depends(get_db),
    current_user: UserSchema = Depends(get_current_user)
):
    repo = CommentRepository(session)
    use_case = UpdateCommentUseCase(repo)
    return await use_case.execute(id, comm_in, current_user_id=current_user.id)

@router.delete("/{id}", status_code=status.HTTP_200_OK, summary="Delete Comment")
async def delete_comment(
    id: int, 
    session: AsyncSession = Depends(get_db),
    current_user: UserSchema = Depends(get_current_user)
):
    repo = CommentRepository(session)
    use_case = DeleteCommentUseCase(repo)
    return await use_case.execute(id, current_user=current_user)

@router.post("/{comment_id}/images/", summary="Add a picture to a comment")
async def add_comment_image(
    comment_id: int,
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: UserSchema = Depends(get_current_user)
):
    repo = CommentRepository(db)
    comment = await repo.get_by_id(comment_id)
    
    if comment.author_id != current_user.id:
        raise HTTPException(status_code=403, detail="Только автор может добавлять изображения к своему комментарию")
    
    image_url = await save_file(file)
    return await CommentImageRepository(db).add(comment_id, image_url)

@router.delete("/images/{image_id}", response_model=StatusMessage, summary="Delete a picture from a comment by ID")
async def delete_comment_image(
    image_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: UserSchema = Depends(get_current_user)
):
    img_repo = CommentImageRepository(db)
    image = await img_repo.get_by_id(image_id)
    
    if not image:
        raise HTTPException(status_code=404, detail="Картинка не найдена")
        
    comment = await CommentRepository(db).get_by_id(image.comment_id)
    
    if comment.author_id != current_user.id and not current_user.is_superuser:
        raise HTTPException(status_code=403, detail="Вы не можете удалять картинки чужого комментария")
        
    await img_repo.delete(image)
    return {"message": "Картинка удалена"}
