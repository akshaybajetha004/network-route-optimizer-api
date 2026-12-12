from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Edge, Node
from app.schemas import RouteRequest, RouteResponseModel
from app.services.routing import find_shortest_path

router = APIRouter(prefix="/routes", tags=["routes"])


def build_graph(db):
    names = {}
    for node in db.query(Node).all():
        names[node.id] = node.name

    graph = {}
    for edge in db.query(Edge).order_by(Edge.id).all():
        source = names[edge.source_id]
        destination = names[edge.destination_id]
        if source not in graph:
            graph[source] = []
        graph[source].append((destination, edge.latency))
    return graph


@router.post("/shortest", response_model=RouteResponseModel)
def get_shortest_route(payload: RouteRequest | None = None, db: Session = Depends(get_db)):
    source = ""
    destination = ""
    if payload:
        source = (payload.source or "").strip()
        destination = (payload.destination or "").strip()

    if not source:
        raise HTTPException(status_code=400, detail="Source is required")
    if not destination:
        raise HTTPException(status_code=400, detail="Destination is required")
    if source == destination:
        raise HTTPException(status_code=400, detail="Source and destination must be different")

    if not db.query(Node).filter(Node.name == source).first():
        raise HTTPException(status_code=400, detail=f"Node '{source}' not found")
    if not db.query(Node).filter(Node.name == destination).first():
        raise HTTPException(status_code=400, detail=f"Node '{destination}' not found")

    graph = build_graph(db)
    result = find_shortest_path(graph, source, destination)
    if result is None:
        raise HTTPException(status_code=404, detail=f"No path exists between {source} and {destination}")

    total_latency, path = result
    return RouteResponseModel(total_latency=round(total_latency, 2), path=path)
