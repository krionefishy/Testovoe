import typing

if typing.TYPE_CHECKING:
    from app.api.app import Application



class Store:
    def __init__(self, app: "Application"):
        from app.repository.accessors.accessor import OrganizationAccessor, ActivityAccessor, BuildingAccessor

        self.organizations = OrganizationAccessor(app)
        self.activities = ActivityAccessor(app)
        self.buildings = BuildingAccessor(app)
    

def setup_store(app: "Application") -> None:
    app.store = Store(app)