from fastapi import APIRouter, Depends, Query
from typing import List

from app.api.schemas.models import OrganizationResponse, BuildingResponse
from app.api.dependencies import verify_api_key, get_services


router = APIRouter(prefix="/api", tags=["catalog"], dependencies=[Depends(verify_api_key)])

@router.get(
    "/organizations/search", 
    response_model=List[OrganizationResponse])
async def search_organizations(
    name: str = Query(..., min_length=1), 
    services = Depends(get_services)):
    return await services.organizations.search_by_name(name)


@router.get(
    "/organizations/nearby/radius", 
    response_model=List[OrganizationResponse])
async def list_orgs_in_radius(
    lat: float,
    lon: float,
    radius_km: float = Query(..., gt=0),
    services = Depends(get_services)
):
    return await services.organizations.get_in_radius(lat, lon, radius_km)


@router.get(
    "/organizations/nearby/rectangle", 
    response_model=List[OrganizationResponse])
async def list_orgs_in_rectangle(
    min_lat: float,
    max_lat: float,
    min_lon: float,
    max_lon: float,
    services = Depends(get_services)
):
    return await services.organizations.get_in_rectangle(min_lat, max_lat, min_lon, max_lon)


@router.get(
    "/organizations/{organization_id}", 
    response_model=OrganizationResponse)
async def get_organization(
    organization_id: int, 
    services = Depends(get_services)):
    org = await services.organizations.get_by_id(organization_id)
    return org


@router.get(
    "/buildings", 
    response_model=List[BuildingResponse])
async def list_buildings(services = Depends(get_services)):
    return await services.buildings.get_all_buildings()


@router.get(
    "/buildings/{building_id}/organizations", 
    response_model=List[OrganizationResponse])
async def list_orgs_in_building(
    building_id: int, 
    services = Depends(get_services)):
    return await services.organizations.get_by_building_id(building_id)


@router.get("/activities/{activity_name}/organizations", response_model=List[OrganizationResponse])
async def list_orgs_by_activity(activity_name: str, services = Depends(get_services)):
    return await services.organizations.get_by_activity_subtree(activity_name)


