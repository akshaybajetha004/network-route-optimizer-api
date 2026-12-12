from pydantic import BaseModel, ConfigDict


class NodeCreate(BaseModel):
    # optional on purpose as a missing name is reported as 400 by the endpoint,instead of fastAPI automatic 422
    name: str | None = None


class NodeResponseModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str


class NodePageResponseModel(BaseModel):
    nodes: list[NodeResponseModel]
    page: int
    page_size: int
    count: int
    next: str | None = None
    previous: str | None = None


class EdgeCreate(BaseModel):
    # optional on purpose as a missing fields are reported as 400 by the endpoint, not 422 status_code
    source: str | None = None
    destination: str | None = None
    latency: float | None = None


class EdgeResponseModel(BaseModel):
    id: int
    source: str
    destination: str
    latency: float


class EdgePageResponseModel(BaseModel):
    edges: list[EdgeResponseModel]
    page: int
    page_size: int
    count: int
    next: str | None = None
    previous: str | None = None


class RouteRequest(BaseModel):
    # optional on purpose as missing fields are reported as 400 by the endpoint, not 422
    source: str | None = None
    destination: str | None = None


class RouteResponseModel(BaseModel):
    total_latency: float
    path: list[str]


class HistoryResponseModel(BaseModel):
    id: int
    source: str
    destination: str
    total_latency: float
    path: list[str]
    created_at: str
