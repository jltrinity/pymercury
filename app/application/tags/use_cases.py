from app.application.articles.use_cases import slugify
from app.domain.tags.entities import Tag
from app.domain.tags.repositories import TagRepository
from app.shared.logging import get_logger

logger = get_logger(__name__)


class TagService:
    def __init__(self, repository: TagRepository):
        self.repository = repository

    def list_admin(self) -> list[Tag]:
        tags = self.repository.list()
        logger.debug("Listing tags: %d found", len(tags))
        return tags

    def get_admin(self, tag_id: int) -> Tag | None:
        tag = self.repository.get(tag_id)
        if tag:
            logger.debug("Found tag id=%s", tag_id)
        else:
            logger.debug("Tag id=%s not found", tag_id)
        return tag

    def create_tag(self, name: str, slug: str) -> Tag:
        clean_slug = slugify(slug or name)
        tag = self.repository.create(name, clean_slug)
        logger.info("Tag created id=%s slug=%s", tag.id, tag.slug)
        return tag

    def update_tag(self, tag_id: int, name: str, slug: str) -> Tag | None:
        clean_slug = slugify(slug or name)
        tag = self.repository.update(tag_id, name, clean_slug)
        if tag:
            logger.info("Tag updated id=%s", tag.id)
        return tag

    def delete_tag(self, tag_id: int) -> None:
        self.repository.delete(tag_id)
        logger.info("Tag deleted id=%s", tag_id)

