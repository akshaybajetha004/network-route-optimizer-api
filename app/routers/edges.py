from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, aliased

from app.database import get_db
from app.models import Edge, Node
from app.schemas import EdgeCreate, EdgeResponseModel

router = APIRouter(prefix="/edges", tags=["edges"])


@router.post("", response_model=EdgeResponseModel, status_code=201)
def create_edge(payload: EdgeCreate | None = None, db: Session = Depends(get_db)):
    payload = payload or EdgeCreate()
    source_name = (payload.source or "").strip()
    destination_name = (payload.destination or "").strip()

    if not source_name:
        raise HTTPException(status_code=400, detail="Source is required")
    if not destination_name:
        raise HTTPException(status_code=400, detail="Destination is required")
    if payload.latency is None:
        raise HTTPException(status_code=400, detail="Latency is required")
    if payload.latency <= 0:
        raise HTTPException(status_code=400, detail="Latency must be greater than 0")
    if source_name == destination_name:
        raise HTTPException(status_code=400, detail="Source and destination must be different")

    source = db.query(Node).filter(Node.name == source_name).first()
    if source is None:
        raise HTTPException(status_code=400, detail=f"Node '{source_name}' not found")
    destination = db.query(Node).filter(Node.name == destination_name).first()
    if destination is None:
        raise HTTPException(status_code=400, detail=f"Node '{destination_name}' not found")

    edge = Edge(source_id=source.id, destination_id=destination.id, latency=payload.latency)
    db.add(edge)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail=f"Edge {source_name} -> {destination_name} already exists",)

    return EdgeResponseModel(
        id=edge.id,
        source=source.name,
        destination=destination.name,
        latency=edge.latency,
    )


@router.get("", response_model=list[EdgeResponseModel])
def list_edges(db: Session = Depends(get_db)):
    source = aliased(Node)
    destination = aliased(Node)
    rows = (
        db.query(Edge, source.name, destination.name).join(source, Edge.source_id == source.id)
        .join(destination, Edge.destination_id == destination.id).order_by(Edge.id).all()
    )
    return [
        EdgeResponseModel(id=edge.id, source=source_name, destination=destination_name, latency=edge.latency)
        for edge, source_name, destination_name in rows
    ]


@router.delete("/{edge_id}", status_code=200)
def delete_edge(edge_id: int, db: Session = Depends(get_db)):
    edge = db.get(Edge, edge_id)
    if edge is None:
        raise HTTPException(status_code=404, detail=f"Edge {edge_id} not found")
    db.delete(edge)
    db.commit()
    return {"message": f"Edge {edge_id} deleted"}
