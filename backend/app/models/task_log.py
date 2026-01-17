from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey
from sqlalchemy.sql import func
from app.db.session import Base
import datetime

class TaskLog(Base):
    __tablename__ = "task_logs"

    id = Column(Integer, primary_key=True, index=True)
    task_id = Column(String, index=True)
    node_id = Column(String, index=True)
    script_name = Column(String)
    status = Column(String) # SUCCESS / FAILURE
    output = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
