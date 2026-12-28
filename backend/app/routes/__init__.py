from fastapi import APIRouter

from app.routes import admin, auth, dashboard, events

router = APIRouter()
router.include_router(auth.router)
router.include_router(admin.router)
router.include_router(events.router)
router.include_router(dashboard.router)

__all__ = ["router"]
