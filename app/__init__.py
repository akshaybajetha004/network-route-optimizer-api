from contextlib import asynccontextmanager

from fastapi import FastAPI

from app import models
from app.database import Base, engine
from app.logger import logger
from app.middleware import RouterLoggingMiddleware
from app.routers import edges, nodes, routes


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


application = FastAPI(
    title="Network Route Optimizer API",
    description="Manage a network graph (nodes and edges) and compute optimal routes",
    lifespan=lifespan,
)


def get_application() -> FastAPI:
    application.add_middleware(RouterLoggingMiddleware, logger=logger)
    application.include_router(nodes.router)
    application.include_router(edges.router)
    application.include_router(routes.router)
    return application


@application.get("/health", tags=["meta"])
def health() -> dict[str, str]:
    return {"status": "ok"}
