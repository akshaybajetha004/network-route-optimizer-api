from pydantic import BaseModel, ConfigDict


class NodeCreate(BaseModel):
    # optional on purpose as a missing name is reported as 400 by the endpoint,instead of fastAPI automatic 422
    name: str | None = None


class NodeResponseModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
