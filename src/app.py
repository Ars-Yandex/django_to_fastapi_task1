import logging
from pathlib import Path
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError, HTTPException
from starlette.middleware.cors import CORSMiddleware

from src.api.posts import router as post_router
from src.api.category import router as category_router
from src.api.location import router as location_router
from src.api.users import router as user_router
from src.api.comment import router as comment_router
from src.api.auth import router as auth_router
from src.exceptions.base import AppError

BASE_DIR = Path(__file__).resolve().parent.parent
LOG_DIR = BASE_DIR / "logs"
LOG_FILE = LOG_DIR / "app.log"
LOG_DIR.mkdir(exist_ok=True)

def setup_logging():
    formatter = logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s")
    
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)
    
    file_handler = logging.FileHandler(LOG_FILE)
    file_handler.setLevel(logging.ERROR)
    file_handler.setFormatter(formatter)
    
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)
    root_logger.addHandler(console_handler)
    root_logger.addHandler(file_handler)
    
    for name in ["sqlalchemy", "sqlalchemy.engine", "sqlalchemy.pool", "sqlalchemy.dialects", "sqlalchemy.orm"]:
        logging.getLogger(name).setLevel(logging.WARNING)

setup_logging()
logger = logging.getLogger("uvicorn.error")

def create_app() -> FastAPI:
    app = FastAPI(title="Yatube FastAPI") 

    @app.middleware("http")
    async def log_requests(request: Request, call_next):
        logger.info(f"Запрос: {request.method} {request.url.path}")
        response = await call_next(request)
        logger.info(f"Ответ: {response.status_code}")
        return response
    
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.exception_handler(AppError)
    async def app_error_handler(request: Request, exc: AppError):
        status_code = exc.status_code
        if status_code == 500:
            message_lc = exc.message.lower()
            if "не найден" in message_lc: status_code = status.HTTP_404_NOT_FOUND
            elif any(w in message_lc for w in ["уже существует", "занят"]): status_code = status.HTTP_409_CONFLICT
            elif any(w in message_lc for w in ["недостаточно прав", "запрещено"]): status_code = status.HTTP_403_FORBIDDEN
            else: status_code = status.HTTP_400_BAD_REQUEST
        return JSONResponse(status_code=status_code, content={"detail": exc.message})

    @app.exception_handler(Exception)
    async def global_exception_handler(request: Request, exc: Exception):
        logger.error(f"Критическая ошибка на {request.url.path}: {exc}", exc_info=True)
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"detail": "Произошла неизвестная ошибка."}
        )

    app.include_router(auth_router)
    app.include_router(post_router)
    app.include_router(category_router)
    app.include_router(location_router)
    app.include_router(user_router)
    app.include_router(comment_router)

    return app