from dataclasses import dataclass
from datetime import datetime

from app.domain.tags.entities import Tag


@dataclass(slots=True)
class Article:
    id: int | None
    title: str
    slug: str
    summary: str
    body: str
    image_path: str | None
    published: bool
    tags: list[Tag]
    created_at: datetime
    updated_at: datetime
