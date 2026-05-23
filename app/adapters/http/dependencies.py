from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.shared.logging import get_logger
from app.application.articles.use_cases import ArticleService
from app.application.tags.use_cases import TagService
from app.infrastructure.articles.sqlalchemy_repository import SqlAlchemyArticleRepository
from app.infrastructure.db.session import get_session
from app.infrastructure.tags.sqlalchemy_repository import SqlAlchemyTagRepository

logger = get_logger(__name__)


def get_article_service(session: Annotated[Session, Depends(get_session)]) -> ArticleService:
    logger.debug("Creating ArticleService with new repository")
    return ArticleService(SqlAlchemyArticleRepository(session))


def get_tag_service(session: Annotated[Session, Depends(get_session)]) -> TagService:
    logger.debug("Creating TagService with new repository")
    return TagService(SqlAlchemyTagRepository(session))
