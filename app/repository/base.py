import typing
from sqlalchemy.orm import DeclarativeBase
import logging

if typing.TYPE_CHECKING:
    from backend.app.api.app import Application


class Base(DeclarativeBase):
    pass

class BaseAccessor:
    def __init__(self, app: "Application"):
        self.app = app
        self.logger = logging.getLogger("Accessor")

    async def initialize(self):
        self.logger.info(f"Connecting {self.__class__.__name__}")
        try:
            await self._on_startup()
            self.logger.info(f"Successfully connected {self.__class__.__name__}")
        except Exception as e:
            self.logger.error(f"Connection failed in {self.__class__.__name__}: {e}")
            raise

    async def _on_startup(self):
        # Добавить инициализацию бд тестовыми данными + преварительную очистку всех старых 
        pass



class BaseService:
    def __init__(self, app: "Application"):
        self.app = app
        self.logger = logging.getLogger("Service")
