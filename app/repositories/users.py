from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.db.models import User, ROLE_USER
from app.repositories.decorator import handle_db_errors

class UserRepository:
    def __init__(self, session: AsyncSession):
        self._session = session

    @handle_db_errors
    async def get_by_id(self, id: int) -> User | None:
        """
        Получение пользователя по ID.
        Args:
            id: int - Уникальный идентификатор пользователя
        Return:
            User | None: Объект пользователя или None если не найден
        """
        stmt = select(User).where(User.id == id)

        result = await self._session.execute(stmt)
        user = result.scalar_one_or_none()

        return user
    
    @handle_db_errors
    async def get_by_email(self, email: str) -> User | None:
        """
        Получение пользователя по email.
        Args:
            email: str - Email пользователя
        Return:
            User | None: Объект пользователя или None если не найден
        """
        stmt = select(User).where(User.email == email)

        result = await self._session.execute(stmt)
        user = result.scalar_one_or_none()

        return user
    
    @handle_db_errors
    async def create(self, email: str, password_hash, role: str | None) -> User:
        """
        Добавление нового пользователя в базу данных.
        Args:
            email: str - Email адрес пользователя
            password_hash: str - Хеш пароля пользователя
            role: str | None - Роль пользователя (если None, присваивается ROLE_USER)
        Return:
            User: Объект созданного пользователя с присвоенным ID
        """
        if role is None:
            role = ROLE_USER
        user = User(email=email, password_hash=password_hash, role=role)

        self._session.add(user)
        await self._session.commit()
        await self._session.refresh(user)

        return user