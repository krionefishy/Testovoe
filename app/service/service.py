from typing import List, Optional, TYPE_CHECKING
import logging
from fastapi import HTTPException, status
from app.repository.base import BaseService
from app.repository.models import Organization, Building, Activity

if TYPE_CHECKING:
    from app.api.app import Application


class OrganizationService(BaseService):
    def __init__(self, app: "Application"):
        super().__init__(app)
        self.logger = logging.getLogger("OrganizationService")

    @property
    def accessor(self):
        return self.app.store.organizations

    async def get_by_id(self, org_id: int) -> Optional[Organization]:
        try:
            org = await self.accessor.get_by_id(org_id)
        except Exception as e:
            self.logger.exception("Failed to get organization by id: %s", org_id)
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal error")
        if org is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Organization not found")
        return org

    async def get_by_building_id(self, building_id: int) -> List[Organization]:
        try:
            return await self.accessor.get_by_building_id(building_id)
        except Exception:
            self.logger.exception("Failed to list organizations by building: %s", building_id)
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal error")

    async def search_by_name(self, name_query: str) -> List[Organization]:
        try:
            return await self.accessor.search_by_name(name_query)
        except Exception:
            self.logger.exception("Failed to search organizations by name: %s", name_query)
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal error")

    async def get_by_activity_subtree(self, activity_name: str) -> List[Organization]:
        try:
            return await self.accessor.get_by_activity_subtree(activity_name)
        except Exception:
            self.logger.exception("Failed to list organizations by activity subtree: %s", activity_name)
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal error")

    async def get_in_radius(self, lat: float, lon: float, radius_km: float) -> List[Organization]:
        try:
            return await self.accessor.get_in_radius(lat, lon, radius_km)
        except Exception:
            self.logger.exception("Failed to list organizations in radius: lat=%s lon=%s r=%s", lat, lon, radius_km)
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal error")

    async def get_in_rectangle(self, min_lat: float, max_lat: float, min_lon: float, max_lon: float) -> List[Organization]:
        try:
            return await self.accessor.get_in_rectangle(min_lat, max_lat, min_lon, max_lon)
        except Exception:
            self.logger.exception("Failed to list organizations in rectangle")
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal error")


class ActivityService(BaseService):
    def __init__(self, app: "Application"):
        super().__init__(app)
        self.logger = logging.getLogger("ActivityService")

    @property
    def accessor(self):
        return self.app.store.activities

    async def create_activity(self, name: str, parent_id: Optional[int] = None) -> Activity:
        try:
            return await self.accessor.create_activity(name, parent_id)
        except ValueError as e:
            self.logger.warning("Validation error creating activity: %s", e)
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
        except Exception:
            self.logger.exception("Failed to create activity")
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal error")


class BuildingService(BaseService):
    def __init__(self, app: "Application"):
        super().__init__(app)
        self.logger = logging.getLogger("BuildingService")

    @property
    def accessor(self):
        return self.app.store.buildings

    async def get_all_buildings(self) -> List[Building]:
        try:
            return await self.accessor.get_all_buildings()
        except Exception:
            self.logger.exception("Failed to list buildings")
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal error")


