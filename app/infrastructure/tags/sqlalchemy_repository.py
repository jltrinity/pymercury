from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domain.tags.entities import Tag
from app.infrastructure.db.models import TagModel


def tag_to_entity(model: TagModel) -> Tag:
    return Tag(
        id=model.id,
        name=model.name,
        slug=model.slug,
        created_at=model.created_at,
        updated_at=model.updated_at,
    )


class SqlAlchemyTagRepository:
    def __init__(self, session: Session):
        self.session = session

    def list(self) -> list[Tag]:
        statement = select(TagModel).order_by(TagModel.name.asc())
        return [tag_to_entity(model) for model in self.session.scalars(statement).all()]

    def get(self, tag_id: int) -> Tag | None:
        model = self.session.get(TagModel, tag_id)
        return tag_to_entity(model) if model else None

    def get_by_slug(self, slug: str) -> Tag | None:
        model = self.session.scalar(select(TagModel).where(TagModel.slug == slug))
        return tag_to_entity(model) if model else None

    def create(self, name: str, slug: str) -> Tag:
        model = TagModel(name=name, slug=slug)
        self.session.add(model)
        self.session.commit()
        self.session.refresh(model)
        return tag_to_entity(model)

    def update(self, tag_id: int, name: str, slug: str) -> Tag | None:
        model = self.session.get(TagModel, tag_id)
        if not model:
            return None
        model.name = name
        model.slug = slug
        self.session.commit()
        self.session.refresh(model)
        return tag_to_entity(model)

    def delete(self, tag_id: int) -> None:
        model = self.session.get(TagModel, tag_id)
        if model:
            self.session.delete(model)
            self.session.commit()
