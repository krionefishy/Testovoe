import typing
import logging

if typing.TYPE_CHECKING:
    from app.api.app import Application

class BaseAccessor:
    def __init__(self, app: "Application"):
        self.app = app
        self.logger = logging.getLogger("Accessor")


class BaseService:
    def __init__(self, app: "Application"):
        self.app = app
        self.logger = logging.getLogger("Service")
