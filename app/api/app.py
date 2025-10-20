from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.repository.database import Database
import logging
import asyncio
from contextlib import asynccontextmanager
from app.utils.config import setup_config, Settings
from app.utils.store import setup_store, Store
from app.utils.service import Services, setup_services
from app.utils.db_init import initialize_test_data


class Application:
    def __init__(self):
        self.app: FastAPI = FastAPI(title="Catalog Service", lifespan=self.lifespan)
        self.db: Database = Database()
        self.store: Store | None = None
        self.service: Services | None = None
        self.settings: Settings = None
        

        self._setup_middleware()

    def _setup_middleware(self):
        self.app.add_middleware(
            CORSMiddleware,
            allow_origins=["*"],
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )


    def _setup_logging(self):
        logging.basicConfig(
            level=self.settings.LOGGING_LEVEL,
            format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
        )

    def _setup_routes(self):
        from app.api.endpoints.routes import router
        
        self.app.include_router(router)


    async def _on_startup(self):
        logger = logging.getLogger("main")
        logger.info("Service is starting")
        self.settings = setup_config()
        logger.info("Config setupped")
        
        setup_store(self)
        setup_services(self)

        self._setup_logging()

        await self.db.connect(self.settings.DATABASE_URL)

        self.app.state.db = self.db
        self.app.state.store = self.store
        self.app.state.service = self.service
        self.app.state.settings = self.settings

        self._setup_routes()
 
        await initialize_test_data(self)
        logger.info("Test data initialization completed")
        


    async def _on_shutdown(self):
        logger = logging.getLogger("main")
        logger.info("service is shutting down")
        
        await self.db.disconnect()


    @asynccontextmanager
    async def lifespan(self, app: FastAPI):
        await self._on_startup()
        yield
        await self._on_shutdown()


app = Application()