from typing import List, Optional
from sqlalchemy import ForeignKey, String, Float, Integer, Table, Column, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.repository.declarative_base import Base


organization_activities = Table(
    "organization_activities",
    Base.metadata,
    Column("organization_id", Integer, ForeignKey("organizations.id"), primary_key=True),
    Column("activity_id", Integer, ForeignKey("activities.id"), primary_key=True),
    UniqueConstraint("organization_id", "activity_id"),
)


class Building(Base):
    __tablename__ = "buildings"

    id: Mapped[int] = mapped_column(primary_key=True)
    address: Mapped[str] = mapped_column(String, nullable=False)
    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)

    organizations: Mapped[List["Organization"]] = relationship(
        back_populates="building", cascade="all, delete-orphan"
    )


class Phone(Base):
    __tablename__ = "phones"

    id: Mapped[int] = mapped_column(primary_key=True)
    number: Mapped[str] = mapped_column(String, nullable=False)
    organization_id: Mapped[int] = mapped_column(ForeignKey("organizations.id"), nullable=False)



class Activity(Base):
    __tablename__ = "activities"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    parent_id: Mapped[Optional[int]] = mapped_column(ForeignKey("activities.id"), nullable=True)

    children: Mapped[List["Activity"]] = relationship(
        back_populates="parent",
        remote_side="[Activity.id]",
        cascade="save-update, merge"
    )
    parent: Mapped[Optional["Activity"]] = relationship(back_populates="children")

    organizations: Mapped[List["Organization"]] = relationship(
        secondary=organization_activities,
        back_populates="activities"
    )


class Organization(Base):
    __tablename__ = "organizations"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    building_id: Mapped[int] = mapped_column(ForeignKey("buildings.id"), nullable=False)

    building: Mapped["Building"] = relationship(back_populates="organizations")
    phones: Mapped[List["Phone"]] = relationship(
        cascade="all, delete-orphan"
    )
    activities: Mapped[List["Activity"]] = relationship(
        secondary=organization_activities,
        back_populates="organizations"
    )