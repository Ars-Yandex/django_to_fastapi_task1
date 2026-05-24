from typing import List

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.dependencies import get_current_user
from src.database import get_db
from src.repositories.user import UserRepository
from src.schemas.users import User, UserCreate, UserUpdate
from src.services.auth_service import AuthService
from src.use_cases.user.create_user import CreateUserUseCase
from src.use_cases.user.delete_user import DeleteUserUseCase
from src.use_cases.user.get_all_users import GetAllUsersUseCase
from src.use_cases.user.get_user_by_id import GetUserByIdUseCase
from src.use_cases.user.update_user import UpdateUserUseCase

router = APIRouter(prefix="/users", tags=["Users"])

@router.get("/", response_model=List[User])
async def get_users(
    session: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    repo = UserRepository(session)
    return await GetAllUsersUseCase(repo).execute()

@router.post("/", response_model=User, status_code=status.HTTP_201_CREATED)
async def create_user(user_in: UserCreate, session: AsyncSession = Depends(get_db)):
    repo = UserRepository(session)
    auth_service = AuthService()
    return await CreateUserUseCase(repo, auth_service).execute(user_in)

@router.get("/{id}", response_model=User, summary="Get User By Id")
async def get_user(
    id: int, 
    session: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    repo = UserRepository(session)
    return await GetUserByIdUseCase(repo).execute(id)

@router.patch("/{id}", response_model=User)
async def update_user(
    id: int, 
    user_in: UserUpdate, 
    session: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    repo = UserRepository(session)
    return await UpdateUserUseCase(repo).execute(
        user_id=id, 
        update_data=user_in, 
        current_user=current_user
    )

@router.delete("/{id}")
async def delete_user(
    id: int, 
    session: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    repo = UserRepository(session)
    return await DeleteUserUseCase(repo).execute(id, current_user)
