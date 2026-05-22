from pathlib import Path
from typing import Annotated
from uuid import uuid4

from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile, status
from fastapi.responses import HTMLResponse, RedirectResponse

from app.adapters.http.dependencies import get_article_service
from app.adapters.http.templates import templates
from app.application.articles.use_cases import ArticleService
from app.shared.config import settings
from app.shared.security import (
    admin_credentials_are_valid,
    get_admin_session,
    login_admin,
    logout_admin,
)

router = APIRouter(prefix="/admin", tags=["admin"])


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
        return templates.TemplateResponse(
            request,
            "admin/login.html",
            {"error": "Credenciales incorrectas"},
            status_code=status.HTTP_401_UNAUTHORIZED,
        )
    response = _redirect("/admin")
    login_admin(response, username)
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
    admin: Annotated[dict, Depends(require_admin)],
) -> HTMLResponse:
    articles = service.list_admin()
    return templates.TemplateResponse(
        request,
        "admin/dashboard.html",
        {"admin": admin, "articles": articles},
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
    admin: Annotated[dict, Depends(require_admin)],
) -> HTMLResponse:
    return templates.TemplateResponse(
        request,
        "admin/articles/form.html",
        {"admin": admin, "article": None, "action": "/admin/articles"},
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
    image: Annotated[UploadFile | None, File()] = None,
) -> RedirectResponse:
    image_path = await _save_upload(image)
    service.create_article(title, slug, summary, body, image_path, published)
    return _redirect("/admin/articles")


@router.get("/articles/{article_id}/edit", response_class=HTMLResponse)
def article_edit_form(
    request: Request,
    article_id: int,
    service: Annotated[ArticleService, Depends(get_article_service)],
    admin: Annotated[dict, Depends(require_admin)],
) -> HTMLResponse:
    article = service.get_admin(article_id)
    if article is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return templates.TemplateResponse(
        request,
        "admin/articles/form.html",
        {
            "admin": admin,
            "article": article,
            "action": f"/admin/articles/{article_id}",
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
    image: Annotated[UploadFile | None, File()] = None,
) -> RedirectResponse:
    image_path = await _save_upload(image)
    article = service.update_article(article_id, title, slug, summary, body, image_path, published)
    if article is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return _redirect("/admin/articles")


@router.post("/articles/{article_id}/delete")
def article_delete(
    article_id: int,
    service: Annotated[ArticleService, Depends(get_article_service)],
    admin: Annotated[dict, Depends(require_admin)],
) -> RedirectResponse:
    service.delete_article(article_id)
    return _redirect("/admin/articles")
