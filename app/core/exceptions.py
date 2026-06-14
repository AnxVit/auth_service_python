from __future__ import annotations

from dataclasses import dataclass, field

from fastapi import Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError, HTTPException

@dataclass
class BaseHTTPException(HTTPException):  # TODO: наследование от HTTPException
    status_code: int = 400
    error_code: str = "APP_ERROR"
    message: str = "Ошибка приложения"
    meta: dict = field(default_factory=dict)
    headers: dict = field(default_factory=dict)
    
    def __str__(self)-> str:
        return f"{self.error_code}: {self.message}"
    
@dataclass
class UserAlreadyExistsError(BaseHTTPException):
    status_code: int = 409
    error_code: str = "CONFLICT"
    message: str = "Пользователь уже существует"

@dataclass
class InvalidCredentialsError(BaseHTTPException):
    status_code: int = 401
    error_code: str = "UNAUTHORIZED"
    message: str = "Не авторизован"

@dataclass
class InvalidTokenError(BaseHTTPException):
    status_code: int = 401
    error_code: str = "UNAUTHORIZED"
    message: str = "Недопустимый токен доступа"
    headers: dict = field(default_factory=lambda: {"WWW-Authenticate": "Bearer"})

@dataclass
class TokenExpiredError(BaseHTTPException):
    status_code: int = 401
    error_code: str = "UNAUTHORIZED"
    message: str = "Истек срок действия токена доступа"
    headers: dict = field(default_factory=lambda: {"WWW-Authenticate": "Bearer"})

@dataclass
class UserNotFoundError(BaseHTTPException):
    status_code: int = 404
    error_code: str = "NOT_FOUND"
    message: str = "Пользователь не найден"

@dataclass
class ServiceUnavailableError(BaseHTTPException):
    error_code: str = "SERVICE_UNAVAILABLE"
    message: str = "Сервис временно недоступен"
    status_code: int = 503

def register_exception_handlers(app):
    """
    Регистрация глобальных обработчиков исключений для FastAPI приложения.
    Args:
        app: FastAPI - Экземпляр приложения FastAPI
    Return:
        None
    """
    @app.exception_handler(BaseHTTPException)
    async def app_error_handler(request: Request, exc: BaseHTTPException):
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error_code": exc.error_code,
                "message": exc.message,
                "meta": exc.meta,
                "path": request.url.path,
            },
            headers=exc.headers
        )
    
    @app.exception_handler(Exception)
    async def unexpected_error_handler(request: Request, exc: Exception):
        return JSONResponse(
            status_code=500,
            content={
                "error_code": "INTERNAL_ERROR",
                "message": "Внутренняя ошибка сервера",
                "path": request.url.path,
            },
        )
    
    @app.exception_handler(RequestValidationError)
    async def validation_error_handler(
        request: Request,
        exc: RequestValidationError,
    ):
        simplified_errors = []

        for error in exc.errors():
            field_path = [
                str(loc) for loc in error["loc"] if loc not in ("body", "query", "path")
            ]
            field = ".".join(field_path)
            simplified_errors.append(
                {
                    "field": field,
                    "message": error["msg"],
                }
            )

        return JSONResponse(
            status_code=422,
            content={
                "error_code": "VALIDATION_ERROR",
                "message": "Некорректные данные запроса",
                "errors": simplified_errors,
                "path": request.url.path,
            },
        )