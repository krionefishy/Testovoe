from typing import List, Optional
from sqlalchemy import select, func, and_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from app.repository.models import Organization, Building, Activity, Phone, organization_activities
from app.repository.base import BaseAccessor
import math

class OrganizationAccessor(BaseAccessor):
    async def get_by_id(self, org_id: int) -> Optional[Organization]:
        async with self.app.db.session() as session:
            result = await session.execute(
                select(Organization)
                .where(Organization.id == org_id)
                .options(
                    selectinload(Organization.building),
                    selectinload(Organization.phones),
                    selectinload(Organization.activities)
                )
            )
            return result.scalar_one_or_none()

    async def get_by_building_id(self, building_id: int) -> List[Organization]:
        async with self.app.db.session() as session:
            result = await session.execute(
                select(Organization)
                .where(Organization.building_id == building_id)
                .options(
                    selectinload(Organization.phones),
                    selectinload(Organization.activities),
                    selectinload(Organization.building)
                )
            )
            return result.scalars().all()

    async def search_by_name(self, name_query: str) -> List[Organization]:
        async with self.app.db.session() as session:
            result = await session.execute(
                select(Organization)
                .where(Organization.name.icontains(name_query))
                .options(
                    selectinload(Organization.building),
                    selectinload(Organization.phones),
                    selectinload(Organization.activities)
                )
            )
            return result.scalars().all()

    async def get_by_activity_subtree(self, activity_name: str) -> List[Organization]:
        async with self.app.db.session() as session:
            lower_name = activity_name.lower()
            activity_cte = (
                select(Activity.id)
                .where(func.lower(Activity.name) == lower_name)
                .cte(name="activity_tree", recursive=True)
            )

            activity_alias = Activity.__table__.alias()
            activity_cte = activity_cte.union_all(
                select(activity_alias.c.id)
                .where(activity_alias.c.parent_id == activity_cte.c.id)
            )

            result = await session.execute(
                select(Organization)
                .join(organization_activities)
                .where(organization_activities.c.activity_id.in_(select(activity_cte)))
                .options(
                    selectinload(Organization.building),
                    selectinload(Organization.phones),
                    selectinload(Organization.activities)
                )
            )
            return result.scalars().all()

    async def get_in_radius(
        self,
        lat: float,
        lon: float,
        radius_km: float
    ) -> List[Organization]:
        async with self.app.db.session() as session:
            earth_radius_km = 6371.0
            
            distance = 2 * earth_radius_km * func.asin(
                func.sqrt(
                    func.pow(func.sin((func.radians(Building.latitude) - func.radians(lat)) / 2), 2) +
                    func.cos(func.radians(lat)) *
                    func.cos(func.radians(Building.latitude)) *
                    func.pow(func.sin((func.radians(Building.longitude) - func.radians(lon)) / 2), 2)
                )
            )

            result = await session.execute(
                select(Organization)
                .join(Building)
                .where(distance <= radius_km)
                .options(
                    selectinload(Organization.building),
                    selectinload(Organization.phones),
                    selectinload(Organization.activities)
                )
            )
            return result.scalars().all()

    async def get_in_rectangle(
        self,
        min_lat: float,
        max_lat: float,
        min_lon: float,
        max_lon: float
    ) -> List[Organization]:
        async with self.app.db.session() as session:
            result = await session.execute(
                select(Organization)
                .join(Building)
                .where(
                    and_(
                        Building.latitude >= min_lat,
                        Building.latitude <= max_lat,
                        Building.longitude >= min_lon,
                        Building.longitude <= max_lon
                    )
                )
                .options(
                    selectinload(Organization.building),
                    selectinload(Organization.phones),
                    selectinload(Organization.activities)
                )
            )
            return result.scalars().all()

class ActivityAccessor(BaseAccessor):
    async def create_activity(self, name: str, parent_id: Optional[int] = None) -> Activity:
        async with self.app.db.session() as session:
            if parent_id:
                parent_depth = await self._get_activity_depth(parent_id)
                if parent_depth >= 3:
                    raise ValueError("Максимальная глубина вложенности - 3 уровня")
            
            activity = Activity(name=name, parent_id=parent_id)
            session.add(activity)
            await session.commit()
            await session.refresh(activity)
            return activity

    async def _get_activity_depth(self, activity_id: int) -> int:
        async with self.app.db.session() as session:
            activity_cte = (
                select(
                    Activity.id,
                    Activity.parent_id,
                    (1).label('depth')
                )
                .where(Activity.id == activity_id)
                .cte(name="depth_cte", recursive=True)
            )

            activity_alias = Activity.__table__.alias()
            activity_cte = activity_cte.union_all(
                select(
                    activity_alias.c.id,
                    activity_alias.c.parent_id,
                    (activity_cte.c.depth + 1).label('depth')
                )
                .where(activity_alias.c.id == activity_cte.c.parent_id)
            )

            result = await session.execute(select(func.max(activity_cte.c.depth)))
            return result.scalar() or 0


class BuildingAccessor(BaseAccessor):
    async def get_all_buildings(self) -> List[Building]:
        async with self.app.db.session() as session:
            result = await session.execute(select(Building))
            return result.scalars().all()


    async def create_building(
        self, 
        address: str, 
        latitude: float, 
        longitude: float) -> Building:
        async with self.app.db.session() as session:
            building = Building(
                address=address,
                latitude=latitude,
                longitude=longitude
            )
            session.add(building)
            await session.commit()
            await session.refresh(building)
            return building