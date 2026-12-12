import json
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Edge, Node, RouteQuery
from app.schemas import HistoryResponseModel, RouteRequest, RouteResponseModel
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
    total_latency = round(total_latency, 2)

    history = RouteQuery(
        source=source,
        destination=destination,
        total_latency=total_latency,
        path=json.dumps(path),
    )
    db.add(history)
    db.commit()

    return RouteResponseModel(total_latency=total_latency, path=path)


def parse_date(value, field_name):
    try:
        if len(value) != 10:
            raise ValueError
        return datetime.strptime(value, "%Y-%m-%d")
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid {field_name}, use YYYY-MM-DD")


@router.get("/history", response_model=list[HistoryResponseModel])
def get_history(
    source: str | None = None,
    destination: str | None = None,
    limit: int = 50,
    date_from: str | None = None,
    date_to: str | None = None,
    db: Session = Depends(get_db),
):
    if limit <= 0:
        raise HTTPException(status_code=400, detail="limit must be greater than 0")
    if limit > 100:
        raise HTTPException(status_code=400, detail="limit must be 100 or less")

    query = db.query(RouteQuery)

    if source:
        query = query.filter(RouteQuery.source == source.strip())
    if destination:
        query = query.filter(RouteQuery.destination == destination.strip())

    start = None
    end = None
    if date_from:
        start = parse_date(date_from, "date_from")
        query = query.filter(RouteQuery.created_at >= start)
    if date_to:
        end = parse_date(date_to, "date_to")
        # date_to includes the whole day, so go till the start of next day
        query = query.filter(RouteQuery.created_at < end + timedelta(days=1))
    if start and end and start > end:
        raise HTTPException(status_code=400, detail="date_from must not be after date_to")

    rows = query.order_by(RouteQuery.id.desc()).limit(limit).all()

    history = []
    for row in rows:
        history.append(
            HistoryResponseModel(
                id=row.id,
                source=row.source,
                destination=row.destination,
                total_latency=row.total_latency,
                path=json.loads(row.path),
                created_at=row.created_at.strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
        )
    return history
