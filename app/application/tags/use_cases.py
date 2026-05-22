from app.application.articles.use_cases import slugify
from app.domain.tags.entities import Tag
from app.domain.tags.repositories import TagRepository


class TagService:
    def __init__(self, repository: TagRepository):
        self.repository = repository

    def list_admin(self) -> list[Tag]:
        return self.repository.list()

    def get_admin(self, tag_id: int) -> Tag | None:
        return self.repository.get(tag_id)

    def create_tag(self, name: str, slug: str) -> Tag:
        clean_slug = slugify(slug or name)
        return self.repository.create(name, clean_slug)

    def update_tag(self, tag_id: int, name: str, slug: str) -> Tag | None:
        clean_slug = slugify(slug or name)
        return self.repository.update(tag_id, name, clean_slug)

    def delete_tag(self, tag_id: int) -> None:
        self.repository.delete(tag_id)

