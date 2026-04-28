from fastapi import APIRouter
from app.api.v1.auth import router as auth_router
from app.api.v1.monitor import router as monitor_router
from app.api.v1.novel import router as novel_router
from app.api.v1.relation import router as relation_router
from app.api.v1.sync import router as sync_router

api_router = APIRouter()
api_router.include_router(auth_router)
api_router.include_router(monitor_router)
api_router.include_router(novel_router)
api_router.include_router(relation_router)
api_router.include_router(sync_router)
