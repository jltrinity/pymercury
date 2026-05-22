from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.adapters.http.admin.routes import router as admin_router
from app.adapters.http.user.routes import router as user_router
from app.infrastructure.db.session import init_db
from app.shared.config import settings


def create_app() -> FastAPI:
    app = FastAPI(title=settings.app_name)

    init_db()

    app.mount("/static", StaticFiles(directory="app/static"), name="static")
    app.include_router(user_router)
    app.include_router(admin_router)

    return app


app = create_app()

