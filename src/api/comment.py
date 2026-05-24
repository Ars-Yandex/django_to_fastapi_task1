from typing import List

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.dependencies import get_current_user
from src.database import get_db
from src.repositories.comment import CommentRepository
from src.repositories.post import PostRepository
from src.repositories.user import UserRepository
from src.schemas.comments import Comment, CommentCreate, CommentUpdate
from src.schemas.users import User as UserSchema
from src.services.media_uploader import save_file
from src.use_cases.comment.create_comment import CreateCommentUseCase
from src.use_cases.comment.delete_comment import DeleteCommentUseCase
from src.use_cases.comment.delete_comment_image import \
    DeleteCommentImageUseCase
from src.use_cases.comment.get_all_comments import GetAllCommentsUseCase
from src.use_cases.comment.get_comment_by_id import GetCommentByIdUseCase
from src.use_cases.comment.update_comment import UpdateCommentUseCase

router = APIRouter(prefix="/comments", tags=["Comments"])

@router.get("/", response_model=List[Comment])
async def get_comments(session: AsyncSession = Depends(get_db)):
    repo = CommentRepository(session)
    return await GetAllCommentsUseCase(repo).execute()

@router.post("/", response_model=Comment, status_code=status.HTTP_201_CREATED)
async def create_comment(
    comm_in: CommentCreate, 
    session: AsyncSession = Depends(get_db),
    current_user: UserSchema = Depends(get_current_user)
):
    repo = CommentRepository(session)
    post_repo = PostRepository(session)
    user_repo = UserRepository(session)
    
    use_case = CreateCommentUseCase(
        repo=repo, 
        post_repo=post_repo, 
        user_repo=user_repo
    )
    
    comment_data = comm_in.model_dump()
    comment_data["author_id"] = current_user.id
    
    return await use_case.execute(comment_data)

@router.get("/{id}", response_model=Comment)
async def get_comment(id: int, session: AsyncSession = Depends(get_db)):
    repo = CommentRepository(session)
    return await GetCommentByIdUseCase(repo).execute(id)

@router.patch("/{id}", response_model=Comment)
async def update_comment(
    id: int, 
    comm_in: CommentUpdate, 
    session: AsyncSession = Depends(get_db),
    current_user: UserSchema = Depends(get_current_user)
):
    repo = CommentRepository(session)
    use_case = UpdateCommentUseCase(repo)
    return await use_case.execute(id, comm_in, current_user_id=current_user.id)

@router.delete("/{id}", status_code=status.HTTP_200_OK)
async def delete_comment(
    id: int, 
    session: AsyncSession = Depends(get_db),
    current_user: UserSchema = Depends(get_current_user)
):
    repo = CommentRepository(session)
    use_case = DeleteCommentUseCase(repo)
    return await use_case.execute(id, current_user=current_user)

@router.patch("/{id}/image", summary="Update Comment Image")
async def upload_comment_image(
    id: int,
    image: UploadFile = File(...),
    session: AsyncSession = Depends(get_db),
    current_user: UserSchema = Depends(get_current_user)
):
    repo = CommentRepository(session)
    comment = await repo.get_by_id(id)
    
    if comment.author_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Вы не можете добавлять изображения к чужим комментариям"
        )
    
    image_path = await save_file(image)
    updated_comment = await repo.update(id, {"image": image_path})
    
    return updated_comment

@router.delete("/{id}/image", summary="Delete Comment Image")
async def delete_comment_image(
    id: int,
    session: AsyncSession = Depends(get_db),
    current_user: UserSchema = Depends(get_current_user)
):
    repo = CommentRepository(session)
    use_case = DeleteCommentImageUseCase(repo)
    
    return await use_case.execute(id, current_user=current_user)
