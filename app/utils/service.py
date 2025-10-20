import typing

if typing.TYPE_CHECKING:
    from app.api.app import Application

class Services:
    def __init__(self, app: "Application"):
        from app.service.service import OrganizationService, ActivityService, BuildingService

        self.organizations = OrganizationService(app)
        self.activities = ActivityService(app)
        self.buildings = BuildingService(app)


def setup_services(app: "Application") -> None:
    app.service = Services(app)