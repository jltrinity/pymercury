from __future__ import annotations

from typing import Protocol

from app.domain.tags.entities import Tag


class TagRepository(Protocol):
    def list(self) -> list[Tag]:
        ...

    def get(self, tag_id: int) -> Tag | None:
        ...

    def get_by_slug(self, slug: str) -> Tag | None:
        ...

    def create(self, name: str, slug: str) -> Tag:
        ...

    def update(self, tag_id: int, name: str, slug: str) -> Tag | None:
        ...

    def delete(self, tag_id: int) -> None:
        ...
