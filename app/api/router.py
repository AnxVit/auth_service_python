from fastapi import APIRouter

from app.api.routes_auth import router_auth

router = APIRouter()

router.include_router(router_auth)