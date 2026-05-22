from __future__ import annotations

from typing import Protocol

from app.domain.articles.entities import Article


class ArticleRepository(Protocol):
    def list(self, include_unpublished: bool = False) -> list[Article]:
        ...

    def get(self, article_id: int) -> Article | None:
        ...

    def get_by_slug(self, slug: str) -> Article | None:
        ...

    def create(
        self,
        title: str,
        slug: str,
        summary: str,
        body: str,
        image_path: str | None,
        published: bool,
        tag_ids: list[int] | None = None,
    ) -> Article:
        ...

    def update(
        self,
        article_id: int,
        title: str,
        slug: str,
        summary: str,
        body: str,
        image_path: str | None,
        published: bool,
        tag_ids: list[int] | None = None,
    ) -> Article | None:
        ...

    def delete(self, article_id: int) -> None:
        ...
