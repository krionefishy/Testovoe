from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional


class PhoneResponse(BaseModel):
    id: int
    number: str

    class Config:
        from_attributes = True


class ActivityResponse(BaseModel):
    id: int
    name: str
    parent_id: Optional[int] = None

    model_config = ConfigDict(from_attributes=True)



class ActivityTreeResponse(ActivityResponse):
    children: List[ActivityResponse] = Field(default_factory=list)


class BuildingResponse(BaseModel):
    id: int
    address: str
    latitude: float
    longitude: float

    model_config = ConfigDict(from_attributes=True)


class OrganizationResponse(BaseModel):
    id: int
    name: str
    building: BuildingResponse
    phones: List[PhoneResponse]
    activities: List[ActivityResponse]

    model_config = ConfigDict(from_attributes=True)



