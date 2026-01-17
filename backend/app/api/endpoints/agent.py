from fastapi import APIRouter, Depends, Header
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.node import Node
from app.models.task_log import TaskLog
from pydantic import BaseModel
import datetime

router = APIRouter()

class RegisterData(BaseModel):
    id: str
    hostname: str
    ip: str
    os: str

class ReportData(BaseModel):
    id: str
    task_id: str
    status: str
    log: str

@router.post("/register")
def register_node(data: RegisterData, db: Session = Depends(get_db)):
    node = db.query(Node).filter(Node.id == data.id).first()
    if not node:
        node = Node(
            id=data.id,
            hostname=data.hostname,
            ip_address=data.ip,
            os_info=data.os,
            last_seen=datetime.datetime.now()
        )
        db.add(node)
    else:
        node.hostname = data.hostname
        node.ip_address = data.ip
        node.last_seen = datetime.datetime.now()
        node.status = "online"
    
    db.commit()
    return {"status": "registered"}


# Redefining to use Body for Heartbeat for simplicity
class HeartbeatData(BaseModel):
    id: str

@router.post("/heartbeat")
def heartbeat(data: HeartbeatData, db: Session = Depends(get_db)):
    node = db.query(Node).filter(Node.id == data.id).first()
    if not node:
        return {"tasks": []} # Should probably register, but quiet fail ok
    
    node.last_seen = datetime.datetime.now()
    node.status = "online"
    
    # Check pending tasks
    tasks = node.pending_tasks if node.pending_tasks else []
    
    # Allow sending tasks, but we need to clear them or mark 'sent' 
    # so we don't loop. For MVP, we send and clear from 'pending' 
    # assuming agent will ACK. Or we keep until 'Report' comes.
    # Approach: Send and remove from 'pending list' immediately (Fire & Forget delivery)
    # Better: Move to 'sent_tasks' table.
    # MVP: Send and clear.
    
    response_tasks = list(tasks)
    node.pending_tasks = [] 
    db.commit()
    
    return {"tasks": response_tasks}

@router.post("/report")
def report_task(data: ReportData, db: Session = Depends(get_db)):
    # Save to TaskLog
    # Note: script_name is not in ReportData currently, we might need it.
    # But for now we just log what we have. API ReportData struct assumes client sends it?
    # Actually client sends: id, task_id, status, log. 
    # We can fetch script name from task_id if we stored sent tasks, but we don't.
    # Let's just log "Unknown" or parse it from log if possible, or just ignore specific script name column for now.
    # WAIT: I can extract script name from the log or just store it if I update Agent to send it.
    # Agent sends: "report = {id, task_id, status, log}".
    # Let's just store status and log. Script name is nice to have but not critical for basic log view.
    
    log_entry = TaskLog(
        task_id=data.task_id,
        node_id=data.id,
        script_name="script.sh", # Placeholder until we update Agent to send name or Backend to track it
        status=data.status,
        output=data.log
    )
    db.add(log_entry)
    db.commit()
    
    print(f"TASK REPORT [{data.id}]: {data.status}")
    return {"status": "received"}

class ComplianceData(BaseModel):
    id: str
    compliance_score: int
    compliance_detail: dict

@router.post("/compliance")
def report_compliance(data: ComplianceData, db: Session = Depends(get_db)):
    node = db.query(Node).filter(Node.id == data.id).first()
    if node:
        node.compliance_score = data.compliance_score
        node.compliance_detail = data.compliance_detail
        db.commit()
    return {"status": "updated"}
