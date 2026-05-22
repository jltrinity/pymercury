from dataclasses import dataclass
from datetime import datetime


@dataclass(slots=True)
class Article:
    id: int | None
    title: str
    slug: str
    summary: str
    body: str
    image_path: str | None
    published: bool
    created_at: datetime
    updated_at: datetime

