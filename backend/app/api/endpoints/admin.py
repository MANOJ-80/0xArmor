from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.node import Node
from app.models.task_log import TaskLog
from pydantic import BaseModel
import uuid

router = APIRouter()

class TaskCreate(BaseModel):
    node_id: str
    script_name: str

@router.get("/nodes")
def list_nodes(db: Session = Depends(get_db)):
    return db.query(Node).all()

@router.post("/tasks")
def create_task(task: TaskCreate, db: Session = Depends(get_db)):
    node = db.query(Node).filter(Node.id == task.node_id).first()
    if not node:
        raise HTTPException(status_code=404, detail="Node not found")
    
    # Append to pending_tasks
    current_tasks = list(node.pending_tasks) if node.pending_tasks else []
    new_task = {
        "id": str(uuid.uuid4()),
        "command": "run_script",
        "script": task.script_name,
        "status": "pending"
    }
    current_tasks.append(new_task)
    
    # Explicitly re-assign to trigger mutation tracking if needed, 
    # though for JSON types usually simpler.
    node.pending_tasks = current_tasks
    db.commit()
    
    return {"status": "queued", "task": new_task}

@router.get("/logs")
def get_logs(limit: int = 50, db: Session = Depends(get_db)):
    logs = db.query(TaskLog).order_by(TaskLog.created_at.desc()).limit(limit).all()
    return logs
