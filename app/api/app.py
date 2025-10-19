from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

import logging
import asyncio


class Application:
    def __init__(self):
        self.app: FastAPI = FastAPI(title="Pet_Paws_service", lifespan=self.lifespan)
        self.db: Database = Database()
        self.store: Store | None = None
        self.service: Service | None = None
        self.settings: Settings = None
        

        self._setup_routes()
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


    async def _on_startup(self):
        logger = logging.getLogger("main")
        logger.info("Service is starting")
        self.settings = setup_config(config_path="/app/config.yaml")
        logger.info("Config setupped")
        
        #TODO засетапить уровни 
        #setup_store(self)
        #setup_services(self)

        self._setup_logging()

        await self.db.connect(self.settings.DATABASE_URL)


        self.app.state.db = self.db
        self.app.state.store = self.store
        self.app.state.service = self.service
        self.app.state.envi = self.settings.ENVI


    async def _on_shutdown(self):
        logger = logging.getLogger("main")
        logger.info("service is shutting down")
        
        await self.db.disconnect()


app = Application()