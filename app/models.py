
from sqlalchemy import Column, Integer, String, Text, Float, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy import DateTime

from .database import Base


class SecurityEvent(Base):
    __tablename__ = "security_events"

    id = Column(Integer, primary_key=True, index=True)
    source = Column(String(50), nullable=False)
    event_type = Column(String(100))
    timestamp = Column(String(100))
    hostname = Column(String(100))
    username = Column(String(100))
    source_ip = Column(String(50))
    raw_log = Column(Text, nullable=False)


class Alert(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    severity = Column(String(20), nullable=False)
    description = Column(Text)
    event_id = Column(Integer, ForeignKey("security_events.id"))
    status = Column(String(30), default="open")


class Case(Base):
    __tablename__ = "cases"

    id = Column(Integer, primary_key=True, index=True)
    alert_id = Column(Integer, ForeignKey("alerts.id"))
    status = Column(String(30), default="open")
    assigned_to = Column(String(100))
    verdict = Column(String(50))
    closure_reason = Column(Text)


class AgentRun(Base):
    __tablename__ = "agent_runs"

    id = Column(Integer, primary_key=True, index=True)
    case_id = Column(Integer, ForeignKey("cases.id"))
    status = Column(String(30))
    suggested_verdict = Column(String(50))
    confidence = Column(Float)
    trace_json = Column(Text)
    duration_ms = Column(Integer)
