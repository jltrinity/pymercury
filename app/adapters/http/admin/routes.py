from pathlib import Path
from typing import Annotated
from uuid import uuid4

from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile, status
from fastapi.responses import HTMLResponse, RedirectResponse

from app.adapters.http.dependencies import get_article_service, get_tag_service
from app.adapters.http.templates import templates
from app.shared.logging import get_logger
from app.application.articles.use_cases import ArticleService
from app.application.tags.use_cases import TagService
from app.shared.config import settings
from app.shared.security import (
    admin_credentials_are_valid,
    get_admin_session,
    login_admin,
    logout_admin,
)

router = APIRouter(prefix="/admin", tags=["admin"])

logger = get_logger(__name__)


def require_admin(request: Request) -> dict:
    session = get_admin_session(request)
    if not session:
        raise HTTPException(
            status_code=status.HTTP_303_SEE_OTHER,
            headers={"Location": "/admin/login"},
        )
    return session


def _redirect(url: str) -> RedirectResponse:
    return RedirectResponse(url=url, status_code=status.HTTP_303_SEE_OTHER)


async def _save_upload(upload: UploadFile | None) -> str | None:
    if upload is None or not upload.filename:
        return None
    suffix = Path(upload.filename).suffix.lower()
    filename = f"{uuid4().hex}{suffix}"
    destination = settings.upload_dir / filename
    content = await upload.read()
    destination.write_bytes(content)
    logger.info("Saved upload to %s", destination)
    return f"/static/uploads/{filename}"


@router.get("/login", response_class=HTMLResponse)
def login_form(request: Request) -> HTMLResponse:
    if get_admin_session(request):
        return _redirect("/admin")
    return templates.TemplateResponse(request, "admin/login.html", {"error": None})


@router.post("/login")
def login_submit(
    request: Request,
    username: Annotated[str, Form()],
    password: Annotated[str, Form()],
) -> HTMLResponse:
    if not admin_credentials_are_valid(username, password):
        logger.warning("Failed admin login attempt for username=%s", username)
        return templates.TemplateResponse(
            request,
            "admin/login.html",
            {"error": "Credenciales incorrectas"},
            status_code=status.HTTP_401_UNAUTHORIZED,
        )
    response = _redirect("/admin")
    login_admin(response, username)
    logger.info("Admin logged in: %s", username)
    return response


@router.post("/logout")
def logout() -> RedirectResponse:
    response = _redirect("/admin/login")
    logout_admin(response)
    return response


@router.get("", response_class=HTMLResponse)
def dashboard(
    request: Request,
    service: Annotated[ArticleService, Depends(get_article_service)],
    tag_service: Annotated[TagService, Depends(get_tag_service)],
    admin: Annotated[dict, Depends(require_admin)],
) -> HTMLResponse:
    articles = service.list_admin()
    tags = tag_service.list_admin()
    return templates.TemplateResponse(
        request,
        "admin/dashboard.html",
        {"admin": admin, "articles": articles, "tags": tags},
    )


@router.get("/articles", response_class=HTMLResponse)
def article_list(
    request: Request,
    service: Annotated[ArticleService, Depends(get_article_service)],
    admin: Annotated[dict, Depends(require_admin)],
) -> HTMLResponse:
    articles = service.list_admin()
    return templates.TemplateResponse(
        request,
        "admin/articles/list.html",
        {"admin": admin, "articles": articles},
    )


@router.get("/articles/new", response_class=HTMLResponse)
def article_new_form(
    request: Request,
    tag_service: Annotated[TagService, Depends(get_tag_service)],
    admin: Annotated[dict, Depends(require_admin)],
) -> HTMLResponse:
    tags = tag_service.list_admin()
    return templates.TemplateResponse(
        request,
        "admin/articles/form.html",
        {
            "admin": admin,
            "article": None,
            "action": "/admin/articles",
            "tags": tags,
            "selected_tag_ids": [],
        },
    )


@router.post("/articles")
async def article_create(
    service: Annotated[ArticleService, Depends(get_article_service)],
    admin: Annotated[dict, Depends(require_admin)],
    title: Annotated[str, Form()],
    slug: Annotated[str, Form()] = "",
    summary: Annotated[str, Form()] = "",
    body: Annotated[str, Form()] = "",
    published: Annotated[bool, Form()] = False,
    tag_ids: Annotated[list[int] | None, Form()] = None,
    image: Annotated[UploadFile | None, File()] = None,
) -> RedirectResponse:
    image_path = await _save_upload(image)
    article = service.create_article(title, slug, summary, body, image_path, published, tag_ids or [])
    logger.info("Article created from admin user id=%s", article.id)
    return _redirect("/admin/articles")


@router.get("/articles/{article_id}/edit", response_class=HTMLResponse)
def article_edit_form(
    request: Request,
    article_id: int,
    service: Annotated[ArticleService, Depends(get_article_service)],
    tag_service: Annotated[TagService, Depends(get_tag_service)],
    admin: Annotated[dict, Depends(require_admin)],
) -> HTMLResponse:
    article = service.get_admin(article_id)
    if article is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    tags = tag_service.list_admin()
    return templates.TemplateResponse(
        request,
        "admin/articles/form.html",
        {
            "admin": admin,
            "article": article,
            "action": f"/admin/articles/{article_id}",
            "tags": tags,
            "selected_tag_ids": [tag.id for tag in article.tags],
        },
    )


@router.post("/articles/{article_id}")
async def article_update(
    article_id: int,
    service: Annotated[ArticleService, Depends(get_article_service)],
    admin: Annotated[dict, Depends(require_admin)],
    title: Annotated[str, Form()],
    slug: Annotated[str, Form()] = "",
    summary: Annotated[str, Form()] = "",
    body: Annotated[str, Form()] = "",
    published: Annotated[bool, Form()] = False,
    tag_ids: Annotated[list[int] | None, Form()] = None,
    image: Annotated[UploadFile | None, File()] = None,
) -> RedirectResponse:
    image_path = await _save_upload(image)
    article = service.update_article(
        article_id, title, slug, summary, body, image_path, published, tag_ids or []
    )
    if article is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    logger.info("Article updated from admin user id=%s", article.id)
    return _redirect("/admin/articles")


@router.post("/articles/{article_id}/delete")
def article_delete(
    article_id: int,
    service: Annotated[ArticleService, Depends(get_article_service)],
    admin: Annotated[dict, Depends(require_admin)],
) -> RedirectResponse:
    service.delete_article(article_id)
    logger.info("Article deleted from admin user id=%s", article_id)
    return _redirect("/admin/articles")


@router.get("/tags", response_class=HTMLResponse)
def tag_list(
    request: Request,
    service: Annotated[TagService, Depends(get_tag_service)],
    admin: Annotated[dict, Depends(require_admin)],
) -> HTMLResponse:
    tags = service.list_admin()
    return templates.TemplateResponse(
        request,
        "admin/tags/list.html",
        {"admin": admin, "tags": tags},
    )


@router.get("/tags/new", response_class=HTMLResponse)
def tag_new_form(
    request: Request,
    admin: Annotated[dict, Depends(require_admin)],
) -> HTMLResponse:
    return templates.TemplateResponse(
        request,
        "admin/tags/form.html",
        {"admin": admin, "tag": None, "action": "/admin/tags"},
    )


@router.post("/tags")
def tag_create(
    service: Annotated[TagService, Depends(get_tag_service)],
    admin: Annotated[dict, Depends(require_admin)],
    name: Annotated[str, Form()],
    slug: Annotated[str, Form()] = "",
) -> RedirectResponse:
    service.create_tag(name, slug)
    return _redirect("/admin/tags")


@router.get("/tags/{tag_id}/edit", response_class=HTMLResponse)
def tag_edit_form(
    request: Request,
    tag_id: int,
    service: Annotated[TagService, Depends(get_tag_service)],
    admin: Annotated[dict, Depends(require_admin)],
) -> HTMLResponse:
    tag = service.get_admin(tag_id)
    if tag is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return templates.TemplateResponse(
        request,
        "admin/tags/form.html",
        {"admin": admin, "tag": tag, "action": f"/admin/tags/{tag_id}"},
    )


@router.post("/tags/{tag_id}")
def tag_update(
    tag_id: int,
    service: Annotated[TagService, Depends(get_tag_service)],
    admin: Annotated[dict, Depends(require_admin)],
    name: Annotated[str, Form()],
    slug: Annotated[str, Form()] = "",
) -> RedirectResponse:
    tag = service.update_tag(tag_id, name, slug)
    if tag is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return _redirect("/admin/tags")


@router.post("/tags/{tag_id}/delete")
def tag_delete(
    tag_id: int,
    service: Annotated[TagService, Depends(get_tag_service)],
    admin: Annotated[dict, Depends(require_admin)],
) -> RedirectResponse:
    service.delete_tag(tag_id)
    return _redirect("/admin/tags")
