from __future__ import annotations

from datetime import UTC, datetime

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.application.articles.use_cases import ArticleService, slugify
from app.domain.articles.entities import Article
from app.infrastructure.articles.sqlalchemy_repository import SqlAlchemyArticleRepository
from app.infrastructure.db.session import Base
from app.infrastructure.tags.sqlalchemy_repository import SqlAlchemyTagRepository


class InMemoryArticleRepository:
    def __init__(self) -> None:
        self.articles: list[Article] = []
        self.next_id = 1

    def list(self, include_unpublished: bool = False) -> list[Article]:
        if include_unpublished:
            return list(self.articles)
        return [article for article in self.articles if article.published]

    def get(self, article_id: int) -> Article | None:
        return next((article for article in self.articles if article.id == article_id), None)

    def get_by_slug(self, slug: str) -> Article | None:
        return next((article for article in self.articles if article.slug == slug), None)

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
        now = datetime.now(UTC)
        article = Article(
            id=self.next_id,
            title=title,
            slug=slug,
            summary=summary,
            body=body,
            image_path=image_path,
            published=published,
            tags=[],
            created_at=now,
            updated_at=now,
        )
        self.next_id += 1
        self.articles.append(article)
        return article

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
        article = self.get(article_id)
        if article is None:
            return None
        article.title = title
        article.slug = slug
        article.summary = summary
        article.body = body
        article.image_path = image_path
        article.published = published
        article.updated_at = datetime.now(UTC)
        return article

    def delete(self, article_id: int) -> None:
        self.articles = [article for article in self.articles if article.id != article_id]


def test_slugify_generates_url_friendly_slugs() -> None:
    assert slugify(" Mi primer articulo!! ") == "mi-primer-articulo"
    assert slugify("") == "articulo"


def test_article_service_only_exposes_published_articles() -> None:
    repository = InMemoryArticleRepository()
    service = ArticleService(repository)

    published = service.create_article("Publicado", "", "Resumen", "Texto", None, True)
    draft = service.create_article("Borrador", "", "Resumen", "Texto", None, False)

    assert service.list_public() == [published]
    assert service.list_admin() == [published, draft]
    assert service.get_public_by_slug(published.slug) == published
    assert service.get_public_by_slug(draft.slug) is None


def test_sqlalchemy_repository_persists_articles_in_sqlite(tmp_path) -> None:
    engine = create_engine(f"sqlite:///{tmp_path / 'test.db'}")
    Base.metadata.create_all(bind=engine)
    Session = sessionmaker(bind=engine)

    session = Session()
    try:
        tag_repository = SqlAlchemyTagRepository(session)
        repository = SqlAlchemyArticleRepository(session)
        tag = tag_repository.create("Python", "python")
        article = repository.create(
            title="Articulo SQL",
            slug="articulo-sql",
            summary="Resumen",
            body="Cuerpo",
            image_path="/static/uploads/test.jpg",
            published=True,
            tag_ids=[tag.id],
        )

        assert article.id is not None
        assert article.tags == [tag]
        assert repository.get_by_slug("articulo-sql").title == "Articulo SQL"
        assert repository.list(include_unpublished=False)[0].published is True

        updated = repository.update(
            article.id,
            title="Articulo actualizado",
            slug="articulo-actualizado",
            summary="Nuevo resumen",
            body="Nuevo cuerpo",
            image_path=None,
            published=False,
            tag_ids=[],
        )

        assert updated.title == "Articulo actualizado"
        assert updated.tags == []
        assert repository.list(include_unpublished=False) == []
        assert repository.list(include_unpublished=True)[0].slug == "articulo-actualizado"

        repository.delete(article.id)
        assert repository.get(article.id) is None
    finally:
        session.close()


def test_sqlalchemy_tag_repository_persists_tags_in_sqlite(tmp_path) -> None:
    engine = create_engine(f"sqlite:///{tmp_path / 'tags.db'}")
    Base.metadata.create_all(bind=engine)
    Session = sessionmaker(bind=engine)

    session = Session()
    try:
        repository = SqlAlchemyTagRepository(session)
        tag = repository.create("FastAPI", "fastapi")

        assert tag.id is not None
        assert repository.get_by_slug("fastapi").name == "FastAPI"
        assert repository.list() == [tag]

        updated = repository.update(tag.id, "FastAPI avanzado", "fastapi-avanzado")

        assert updated.name == "FastAPI avanzado"
        assert repository.get(tag.id).slug == "fastapi-avanzado"

        repository.delete(tag.id)
        assert repository.get(tag.id) is None
    finally:
        session.close()
