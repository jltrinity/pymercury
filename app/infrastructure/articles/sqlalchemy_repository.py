from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.domain.articles.entities import Article
from app.infrastructure.db.models import ArticleModel, TagModel
from app.infrastructure.tags.sqlalchemy_repository import tag_to_entity


def to_entity(model: ArticleModel) -> Article:
    return Article(
        id=model.id,
        title=model.title,
        slug=model.slug,
        summary=model.summary,
        body=model.body,
        image_path=model.image_path,
        published=model.published,
        tags=[tag_to_entity(tag) for tag in model.tags],
        created_at=model.created_at,
        updated_at=model.updated_at,
    )


class SqlAlchemyArticleRepository:
    def __init__(self, session: Session):
        self.session = session

    def list(self, include_unpublished: bool = False) -> list[Article]:
        statement = (
            select(ArticleModel)
            .options(selectinload(ArticleModel.tags))
            .order_by(ArticleModel.created_at.desc())
        )
        if not include_unpublished:
            statement = statement.where(ArticleModel.published.is_(True))
        return [to_entity(model) for model in self.session.scalars(statement).all()]

    def get(self, article_id: int) -> Article | None:
        model = self.session.scalar(
            select(ArticleModel)
            .options(selectinload(ArticleModel.tags))
            .where(ArticleModel.id == article_id)
        )
        return to_entity(model) if model else None

    def get_by_slug(self, slug: str) -> Article | None:
        model = self.session.scalar(
            select(ArticleModel)
            .options(selectinload(ArticleModel.tags))
            .where(ArticleModel.slug == slug)
        )
        return to_entity(model) if model else None

    def _get_tags(self, tag_ids: list[int] | None) -> list[TagModel]:
        if not tag_ids:
            return []
        statement = select(TagModel).where(TagModel.id.in_(tag_ids)).order_by(TagModel.name.asc())
        return list(self.session.scalars(statement).all())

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
        model = ArticleModel(
            title=title,
            slug=slug,
            summary=summary,
            body=body,
            image_path=image_path,
            published=published,
        )
        model.tags = self._get_tags(tag_ids)
        self.session.add(model)
        self.session.commit()
        self.session.refresh(model)
        self.session.refresh(model, attribute_names=["tags"])
        return to_entity(model)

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
        model = self.session.scalar(
            select(ArticleModel)
            .options(selectinload(ArticleModel.tags))
            .where(ArticleModel.id == article_id)
        )
        if not model:
            return None
        model.title = title
        model.slug = slug
        model.summary = summary
        model.body = body
        if image_path is not None:
            model.image_path = image_path
        model.published = published
        if tag_ids is not None:
            model.tags = self._get_tags(tag_ids)
        self.session.commit()
        self.session.refresh(model)
        self.session.refresh(model, attribute_names=["tags"])
        return to_entity(model)

    def delete(self, article_id: int) -> None:
        model = self.session.get(ArticleModel, article_id)
        if model:
            self.session.delete(model)
            self.session.commit()
