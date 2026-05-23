from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.responses import HTMLResponse

from app.adapters.http.dependencies import get_article_service
from app.adapters.http.templates import templates
from app.application.articles.use_cases import ArticleService
from app.shared.logging import get_logger

router = APIRouter(tags=["user"])

logger = get_logger(__name__)


@router.get("/", response_class=HTMLResponse)
def home(
    request: Request,
    service: Annotated[ArticleService, Depends(get_article_service)],
) -> HTMLResponse:
    articles = service.list_public()
    logger.debug("Rendering home with %d articles", len(articles))
    return templates.TemplateResponse(
        request,
        "user/home.html",
        {"articles": articles},
    )


@router.get("/articles", response_class=HTMLResponse)
def articles(
    request: Request,
    service: Annotated[ArticleService, Depends(get_article_service)],
) -> HTMLResponse:
    articles = service.list_public()
    logger.debug("Rendering articles list with %d articles", len(articles))
    return templates.TemplateResponse(
        request,
        "user/articles/list.html",
        {"articles": articles},
    )


@router.get("/articles/{slug}", response_class=HTMLResponse)
def article_detail(
    request: Request,
    slug: str,
    service: Annotated[ArticleService, Depends(get_article_service)],
) -> HTMLResponse:
    article = service.get_public_by_slug(slug)
    if article is None:
        logger.debug("Article detail not found slug=%s", slug)
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    logger.debug("Rendering article detail slug=%s", slug)
    return templates.TemplateResponse(
        request,
        "user/articles/detail.html",
        {"article": article},
    )
