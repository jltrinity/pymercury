from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.responses import HTMLResponse

from app.adapters.http.dependencies import get_article_service
from app.adapters.http.templates import templates
from app.application.articles.use_cases import ArticleService

router = APIRouter(tags=["user"])


@router.get("/", response_class=HTMLResponse)
def home(
    request: Request,
    service: Annotated[ArticleService, Depends(get_article_service)],
) -> HTMLResponse:
    articles = service.list_public()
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
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return templates.TemplateResponse(
        request,
        "user/articles/detail.html",
        {"article": article},
    )
