from fastapi import FastAPI

application = FastAPI(
    title="Network Route Optimizer API",
    description="Manage a network graph (nodes and links) and compute optimal routes.",
    version="0.1.0",
)


def get_application() -> FastAPI:
    # Middleware and routers get registered here as we add them.
    return application


@application.get("/health", tags=["meta"])
def health() -> dict[str, str]:
    return {"status": "ok"}
