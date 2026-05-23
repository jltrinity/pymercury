from fastapi import FastAPI
from app.shared.logging import configure_logging, get_logger
from fastapi.staticfiles import StaticFiles

from app.adapters.http.admin.routes import router as admin_router
from app.adapters.http.user.routes import router as user_router
from app.infrastructure.db.session import init_db
from app.shared.config import settings


logger = get_logger(__name__)


def create_app() -> FastAPI:
    configure_logging()
    logger.info("Starting application: %s", settings.app_name)

    app = FastAPI(title=settings.app_name)

    logger.debug("Initializing database")
    init_db()

    app.mount("/static", StaticFiles(directory="app/static"), name="static")
    app.include_router(user_router)
    app.include_router(admin_router)

    logger.info("Application initialized")
    return app


app = create_app()

