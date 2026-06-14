from typing import AsyncGenerator

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer

from jose.exceptions import ExpiredSignatureError, JWTError
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.users import UserRepository
from app.db.session import AsyncSessionLocal
from app.core.security import decode_token
from app.usecases.auth import AuthUsecase
from app.core.exceptions import InvalidTokenError, TokenExpiredError

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    Генератор сессии базы данных для Dependency Injection.
    Args: -
    Return:
        AsyncGenerator[AsyncSession, None]: Асинхронный генератор сессии SQLAlchemy
    """
    async with AsyncSessionLocal() as conn:
        yield conn

async def get_user_repo(db: AsyncSession = Depends(get_db)) -> UserRepository:
    """
    Получение репозитория пользователя.
    Args:
        db: AsyncSession - Сессия базы данных
    Return:
        UserRepository: Экземпляр репозитория для работы с пользователями
    """
    return UserRepository(db)

async def get_auth_uc(repo: UserRepository = Depends(get_user_repo)) -> AuthUsecase:
    """
    Получение usecase для аутентификации.
    Args:
        repo: UserRepository - Репозиторий пользователя
    Return:
        AuthUsecase: Экземпляр usecase для аутентификации
    """
    return AuthUsecase(repo)

def get_current_user_id(token: str = Depends(oauth2_scheme)) -> int:
    """
    Извлечение ID текущего пользователя из JWT токена.
    Args:
        token: str - JWT токен из заголовка Authorization
    Return:
        int: ID пользователя из поля sub токена
    """
    try:
        payload = decode_token(token)
    except ExpiredSignatureError:
        raise TokenExpiredError
    except JWTError:
        raise InvalidTokenError

    sub = payload.get("sub")
    if not sub:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token has no subject")

    return int(sub)