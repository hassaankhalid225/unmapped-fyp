from __future__ import annotations

from sqlalchemy import Row, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.regions.models import Region

_COLS = (
    Region,
    func.ST_Y(func.ST_GeomFromWKB(func.ST_AsBinary(Region.center))).label("lat"),
    func.ST_X(func.ST_GeomFromWKB(func.ST_AsBinary(Region.center))).label("lng"),
    func.ST_XMin(Region.bbox).label("min_lng"),
    func.ST_YMin(Region.bbox).label("min_lat"),
    func.ST_XMax(Region.bbox).label("max_lng"),
    func.ST_YMax(Region.bbox).label("max_lat"),
)


class RegionRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.s = session

    async def list_active(self) -> list[Row]:
        return list(
            (await self.s.execute(select(*_COLS).where(Region.is_active).order_by(Region.name))).all()
        )

    async def get_by_slug(self, slug: str) -> Row | None:
        return (await self.s.execute(select(*_COLS).where(Region.slug == slug))).first()
