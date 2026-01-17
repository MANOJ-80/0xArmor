from sqlalchemy import Column, Integer, String, DateTime, JSON
from sqlalchemy.sql import func
from app.db.session import Base
import datetime

class Node(Base):
    __tablename__ = "nodes"

    id = Column(String, primary_key=True, index=True) # UUID
    hostname = Column(String, index=True)
    ip_address = Column(String)
    os_info = Column(String)
    status = Column(String, default="online") 
    last_seen = Column(DateTime(timezone=True), onupdate=func.now())
    # Pending tasks for Pull model
    # Simple JSON list for MVP: [{"id": 1, "cmd": "..."}]
    pending_tasks = Column(JSON, default=list)
    compliance_score = Column(Integer, default=0)
    compliance_detail = Column(JSON, default={}) 
