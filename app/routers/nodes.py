from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Edge, Node
from app.schemas import NodeCreate, NodePageResponseModel, NodeResponseModel

router = APIRouter(prefix="/nodes", tags=["nodes"])


@router.post("", response_model=NodeResponseModel, status_code=201)
def create_node(payload: NodeCreate | None = None, db: Session = Depends(get_db)):
    name = (payload.name or "").strip() if payload else ""
    if not name:
        raise HTTPException(status_code=400, detail="Node name is required")

    node = Node(name=name)
    db.add(node)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail=f"Node '{name}' already exists")
    return node


@router.get("", response_model=NodePageResponseModel)
def list_nodes(page: int = 1, page_size: int = 50, db: Session = Depends(get_db)):
    if page < 1:
        raise HTTPException(status_code=400, detail="page must be 1 or greater")
    if page_size < 1:
        raise HTTPException(status_code=400, detail="page_size must be greater than 0")
    if page_size > 100:
        raise HTTPException(status_code=400, detail="page_size must be 100 or less")

    offset = (page - 1) * page_size
    nodes = db.query(Node).order_by(Node.id).offset(offset).limit(page_size + 1).all()

    next_url = None
    if len(nodes) > page_size:
        next_url = f"/nodes?page={page + 1}&page_size={page_size}"
        nodes = nodes[:page_size]

    previous_url = None
    if page > 1 and len(nodes) > 0:
        previous_url = f"/nodes?page={page - 1}&page_size={page_size}"

    items = []
    for node in nodes:
        items.append({"id": node.id, "name": node.name})

    return {
        "nodes": items,
        "page": page,
        "page_size": page_size,
        "count": len(items),
        "next": next_url,
        "previous": previous_url,
    }


@router.delete("/{node_id}", status_code=200)
def delete_node(node_id: int, db: Session = Depends(get_db)):
    node = db.get(Node, node_id)
    if node is None:
        raise HTTPException(status_code=404, detail=f"Node {node_id} not found")

    edges = db.query(Edge).filter(or_(Edge.source_id == node_id, Edge.destination_id == node_id)).count()
    if edges:
        raise HTTPException(status_code=400, detail=f"Node {node_id} has {edges} edge(s), delete them first")

    db.delete(node)
    db.commit()
    return {"message": f"Node {node_id} deleted"}
