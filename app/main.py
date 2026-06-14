from fastapi import FastAPI
from contextlib import asynccontextmanager

from app.api.router import router
from app.core.config import settings
from app.db.session import engine
from app.db.base import Base
from app.core.exceptions import register_exception_handlers


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
    except Exception:
        raise

    yield
    
    await engine.dispose()


def create_app() -> FastAPI:
    """
    Создаёт и настраивает экземпляр приложения FastAPI.
    
    Returns:
        FastAPI: Настроенное приложение FastAPI
    """
    app = FastAPI(
        title=settings.APP_NAME,
        lifespan=lifespan
    )

    @app.get("/health", tags=["health"])
    async def health_check() -> dict:
        return {"status": "ok"}
    
    register_exception_handlers(app)
    
    app.include_router(router)

    return app

app = create_app()