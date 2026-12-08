from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.models.genre import Genre
from src.models.platform import Platform
from src.models.title import Title
from src.schemas.genre import GenreCreate, GenreUpdate
from src.schemas.platform import PlatformCreate, PlatformUpdate
from src.schemas.title import TitleCreate, TitleUpdate


class NotFoundError(Exception):
    """Raised when a requested domain entity does not exist."""


class ConflictError(Exception):
    """Raised when creating or updating violates a uniqueness constraint."""


class CatalogService:
    """Orchestrates CRUD operations for Genres, Platforms, and Titles."""

    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    # -------------------------
    # Genre CRUD
    # -------------------------
    async def list_genres(self) -> list[Genre]:
        result = await self.db.execute(select(Genre).order_by(Genre.name.asc()))
        return list(result.scalars().all())

    async def get_genre(self, genre_id: int) -> Genre:
        result = await self.db.execute(select(Genre).where(Genre.id == genre_id))
        genre = result.scalar_one_or_none()
        if genre is None:
            raise NotFoundError(f"Genre with id {genre_id} not found")
        return genre

    async def create_genre(self, data: GenreCreate) -> Genre:
        genre = Genre(name=data.name, description=data.description)
        self.db.add(genre)
        try:
            await self.db.commit()
        except IntegrityError as error:
            await self.db.rollback()
            raise ConflictError(f"Genre '{data.name}' already exists") from error
        await self.db.refresh(genre)
        return genre

    async def update_genre(self, genre_id: int, data: GenreUpdate) -> Genre:
        genre = await self.get_genre(genre_id)
        updates = data.model_dump(exclude_unset=True)
        for field, value in updates.items():
            setattr(genre, field, value)
        try:
            await self.db.commit()
        except IntegrityError as error:
            await self.db.rollback()
            raise ConflictError(f"Genre '{data.name}' already exists") from error
        await self.db.refresh(genre)
        return genre

    async def delete_genre(self, genre_id: int) -> None:
        genre = await self.get_genre(genre_id)
        await self.db.delete(genre)
        await self.db.commit()

    # -------------------------
    # Platform CRUD
    # -------------------------
    async def list_platforms(self, active_only: bool = False) -> list[Platform]:
        stmt = select(Platform).order_by(Platform.name.asc())
        if active_only:
            stmt = stmt.where(Platform.is_active.is_(True))
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def get_platform(self, platform_id: int) -> Platform:
        result = await self.db.execute(
            select(Platform).where(Platform.id == platform_id)
        )
        platform = result.scalar_one_or_none()
        if platform is None:
            raise NotFoundError(f"Platform with id {platform_id} not found")
        return platform

    async def create_platform(self, data: PlatformCreate) -> Platform:
        platform = Platform(
            name=data.name,
            website_url=str(data.website_url) if data.website_url else None,
            is_active=data.is_active,
        )
        self.db.add(platform)
        try:
            await self.db.commit()
        except IntegrityError as error:
            await self.db.rollback()
            raise ConflictError(f"Platform '{data.name}' already exists") from error
        await self.db.refresh(platform)
        return platform

    async def update_platform(
        self, platform_id: int, data: PlatformUpdate
    ) -> Platform:
        platform = await self.get_platform(platform_id)
        updates = data.model_dump(exclude_unset=True)
        if "website_url" in updates and updates["website_url"] is not None:
            updates["website_url"] = str(updates["website_url"])
        for field, value in updates.items():
            setattr(platform, field, value)
        try:
            await self.db.commit()
        except IntegrityError as error:
            await self.db.rollback()
            raise ConflictError(f"Platform '{data.name}' already exists") from error
        await self.db.refresh(platform)
        return platform

    async def delete_platform(self, platform_id: int) -> None:
        platform = await self.get_platform(platform_id)
        await self.db.delete(platform)
        await self.db.commit()

    # -------------------------
    # Title CRUD
    # -------------------------
    async def _resolve_genres(self, genre_ids: list[int]) -> list[Genre]:
        unique_ids = list(dict.fromkeys(genre_ids))
        if not unique_ids:
            return []
        result = await self.db.execute(
            select(Genre).where(Genre.id.in_(unique_ids))
        )
        genres = list(result.scalars().all())
        found_ids = {g.id for g in genres}
        missing = [gid for gid in unique_ids if gid not in found_ids]
        if missing:
            raise NotFoundError(f"Genres not found for ids: {missing}")
        return genres

    async def _resolve_platforms(self, platform_ids: list[int]) -> list[Platform]:
        unique_ids = list(dict.fromkeys(platform_ids))
        if not unique_ids:
            return []
        result = await self.db.execute(
            select(Platform).where(Platform.id.in_(unique_ids))
        )
        platforms = list(result.scalars().all())
        found_ids = {p.id for p in platforms}
        missing = [pid for pid in unique_ids if pid not in found_ids]
        if missing:
            raise NotFoundError(f"Platforms not found for ids: {missing}")
        return platforms

    async def list_titles(
        self,
        limit: int = 20,
        offset: int = 0,
    ) -> list[Title]:
        stmt = (
            select(Title)
            .options(selectinload(Title.genres), selectinload(Title.platforms))
            .order_by(Title.id.desc())
            .limit(limit)
            .offset(offset)
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def get_title(self, title_id: int) -> Title:
        stmt = (
            select(Title)
            .options(selectinload(Title.genres), selectinload(Title.platforms))
            .where(Title.id == title_id)
        )
        result = await self.db.execute(stmt)
        title = result.scalar_one_or_none()
        if title is None:
            raise NotFoundError(f"Title with id {title_id} not found")
        return title

    async def create_title(self, data: TitleCreate) -> Title:
        genres = await self._resolve_genres(data.genre_ids)
        platforms = await self._resolve_platforms(data.platform_ids)

        title = Title(
            name=data.name,
            description=data.description,
            release_year=data.release_year,
            duration_minutes=data.duration_minutes,
            rating=data.rating,
            title_type=data.title_type,
            genres=genres,
            platforms=platforms,
        )
        self.db.add(title)
        await self.db.commit()
        return await self.get_title(title.id)

    async def update_title(self, title_id: int, data: TitleUpdate) -> Title:
        title = await self.get_title(title_id)
        updates = data.model_dump(exclude_unset=True)

        genre_ids = updates.pop("genre_ids", None)
        platform_ids = updates.pop("platform_ids", None)

        for field, value in updates.items():
            setattr(title, field, value)

        if genre_ids is not None:
            title.genres = await self._resolve_genres(genre_ids)
        if platform_ids is not None:
            title.platforms = await self._resolve_platforms(platform_ids)

        await self.db.commit()
        return await self.get_title(title.id)

    async def delete_title(self, title_id: int) -> None:
        title = await self.get_title(title_id)
        await self.db.delete(title)
        await self.db.commit()
