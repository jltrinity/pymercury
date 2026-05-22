from dataclasses import dataclass
from datetime import datetime


@dataclass(slots=True)
class Tag:
    id: int | None
    name: str
    slug: str
    created_at: datetime
    updated_at: datetime

