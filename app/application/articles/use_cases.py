import re
from app.shared.logging import get_logger

from app.domain.articles.entities import Article
from app.domain.articles.repositories import ArticleRepository

logger = get_logger(__name__)


def slugify(value: str) -> str:
    value = value.strip().lower()
    value = re.sub(r"[^a-z0-9]+", "-", value)
    value = re.sub(r"-+", "-", value).strip("-")
    return value or "articulo"


class ArticleService:
    def __init__(self, repository: ArticleRepository):
        self.repository = repository

    def list_public(self) -> list[Article]:
        articles = self.repository.list(include_unpublished=False)
        logger.debug("Listing public articles: %d found", len(articles))
        return articles

    def list_admin(self) -> list[Article]:
        articles = self.repository.list(include_unpublished=True)
        logger.debug("Listing admin articles: %d found", len(articles))
        return articles

    def get_public_by_slug(self, slug: str) -> Article | None:
        article = self.repository.get_by_slug(slug)
        if article is None or not article.published:
            return None
        return article

    def get_admin(self, article_id: int) -> Article | None:
        return self.repository.get(article_id)

    def create_article(
        self,
        title: str,
        slug: str,
        summary: str,
        body: str,
        image_path: str | None,
        published: bool,
        tag_ids: list[int] | None = None,
    ) -> Article:
        clean_slug = slugify(slug or title)
        article = self.repository.create(title, clean_slug, summary, body, image_path, published, tag_ids)
        logger.info("Article created via service id=%s slug=%s", article.id, article.slug)
        return article

    def update_article(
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
        clean_slug = slugify(slug or title)
        article = self.repository.update(
            article_id, title, clean_slug, summary, body, image_path, published, tag_ids
        )
        if article:
            logger.info("Article updated via service id=%s", article.id)
        return article

    def delete_article(self, article_id: int) -> None:
        self.repository.delete(article_id)
        logger.info("Article delete requested via service id=%s", article_id)
