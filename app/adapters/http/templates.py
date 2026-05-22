from fastapi import Request
from fastapi.templating import Jinja2Templates

from app.shared.config import settings


def common_template_context(request: Request) -> dict[str, str]:
    return {"footer_text": settings.footer_text}


templates = Jinja2Templates(
    directory="app/templates",
    context_processors=[common_template_context],
)

