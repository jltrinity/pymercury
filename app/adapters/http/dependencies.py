from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.application.articles.use_cases import ArticleService
from app.application.tags.use_cases import TagService
from app.infrastructure.articles.sqlalchemy_repository import SqlAlchemyArticleRepository
from app.infrastructure.db.session import get_session
from app.infrastructure.tags.sqlalchemy_repository import SqlAlchemyTagRepository


def get_article_service(session: Annotated[Session, Depends(get_session)]) -> ArticleService:
    return ArticleService(SqlAlchemyArticleRepository(session))


def get_tag_service(session: Annotated[Session, Depends(get_session)]) -> TagService:
    return TagService(SqlAlchemyTagRepository(session))
