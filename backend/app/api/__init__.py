"""API 路由"""

from fastapi import APIRouter

from app.api.auth import router as auth_router
from app.api.health import router as health_router
from app.api.chat import router as chat_router
from app.api.knowledge import router as knowledge_router


api_router = APIRouter(prefix="/api")

api_router.include_router(auth_router)
api_router.include_router(health_router)
api_router.include_router(chat_router)
api_router.include_router(knowledge_router)
