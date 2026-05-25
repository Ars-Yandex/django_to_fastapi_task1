from typing import List, Optional

from fastapi import (APIRouter, Depends, File, Form, HTTPException, UploadFile,
                     status)
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.dependencies import get_current_user
from src.database import get_db
from src.repositories.category import CategoryRepository
from src.repositories.location import LocationRepository
from src.repositories.post import PostRepository
from src.repositories.post_image import PostImageRepository
from src.repositories.user import UserRepository
from src.schemas.posts import Post, PostCreate, PostUpdate, StatusMessage
from src.schemas.users import User as UserSchema
from src.services.media_uploader import save_file
from src.use_cases.post.create_post import CreatePostUseCase
from src.use_cases.post.delete_post import DeletePostUseCase
from src.use_cases.post.delete_post_image import DeletePostImageUseCase
from src.use_cases.post.get_all_posts import GetAllPostsUseCase
from src.use_cases.post.get_post_by_id import GetPostByIdUseCase
from src.use_cases.post.update_post import UpdatePostUseCase

router = APIRouter(prefix="/posts", tags=["Posts"])

@router.get("/", response_model=List[Post], summary="Get Posts")
async def get_posts(db: AsyncSession = Depends(get_db)):
    return await GetAllPostsUseCase(PostRepository(db)).execute()

@router.get("/{id}", response_model=Post, summary="Get Post By Id")
async def get_post_by_id(id: int, db: AsyncSession = Depends(get_db)):
    return await GetPostByIdUseCase(PostRepository(db)).execute(id)

@router.post("/", status_code=status.HTTP_201_CREATED, response_model=Post)
async def create_post(
    title: str = Form(...),
    text: str = Form(...),
    is_published: bool = Form(True),
    location_id: Optional[int] = Form(None),
    category_id: Optional[int] = Form(None),
    file: Optional[UploadFile] = File(None),
    db: AsyncSession = Depends(get_db),
    current_user: UserSchema = Depends(get_current_user)
):
    post_data = {
        "title": title,
        "text": text,
        "is_published": is_published,
        "location_id": category_id if category_id != 0 else None, # Защита от 0
        "category_id": location_id if location_id != 0 else None,
        "author_id": current_user.id
    }
    
    use_case = CreatePostUseCase(
        PostRepository(db), CategoryRepository(db), 
        LocationRepository(db), UserRepository(db),
        PostImageRepository(db)
    )
    images = [file] if file else []
    return await use_case.execute(post_data, image_files=images)

@router.post("/{post_id}/images/", summary="Add a Picture to a Post")
async def add_post_image(
    post_id: int, 
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: UserSchema = Depends(get_current_user)
):
    repo = PostRepository(db)
    post = await repo.get_by_id(post_id)
    
    if post.author_id != current_user.id:
        raise HTTPException(status_code=403, detail="Вы не можете добавить картинку к чужому посту")
    
    image_url = await save_file(file)
    await repo.add_image(post_id, image_url)
    await db.commit()
    
    return {"message": "Изображение добавлено", "url": image_url}

@router.patch("/{id}", response_model=Post, summary="Update Post")
async def update_post(
    id: int, post_in: PostUpdate, 
    db: AsyncSession = Depends(get_db),
    current_user: UserSchema = Depends(get_current_user)
):
    use_case = UpdatePostUseCase(
        PostRepository(db), CategoryRepository(db), LocationRepository(db)
    )
    return await use_case.execute(id, post_in, current_user=current_user)

@router.delete("/{id}", status_code=status.HTTP_200_OK, summary="Delete Post")
async def delete_post(
    id: int, db: AsyncSession = Depends(get_db),
    current_user: UserSchema = Depends(get_current_user)
):
    return await DeletePostUseCase(PostRepository(db)).execute(id, current_user=current_user)

@router.delete("/images/{image_id}", response_model=StatusMessage, summary="Delete Post Image")
async def delete_image(
    image_id: int, 
    db: AsyncSession = Depends(get_db),
    current_user: UserSchema = Depends(get_current_user)
):
    use_case = DeletePostImageUseCase(
        PostImageRepository(db), 
        PostRepository(db)
    )
    await use_case.execute(image_id, current_user)
    return {"message": f"Картинка с id {image_id} успешно удалена"}
