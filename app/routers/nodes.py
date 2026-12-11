from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Node
from app.schemas import NodeCreate, NodeResponseModel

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


@router.get("", response_model=list[NodeResponseModel])
def list_nodes(db: Session = Depends(get_db)):
    return db.query(Node).order_by(Node.id).all()
