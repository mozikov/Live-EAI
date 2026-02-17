from fastapi import APIRouter

from app.router import admin, games, login, users, uploads

api_router = APIRouter()
api_router.include_router(login.router, prefix="/api", tags=["login"])
api_router.include_router(games.router, prefix="/api/games", tags=["games"])
api_router.include_router(admin.router, prefix="/api/admin", tags=["admin"])
api_router.include_router(users.router, prefix="/api/users", tags=["users"])
api_router.include_router(uploads.router, prefix="/api/uploads", tags=["uploads"])
