from sqlalchemy import Column, Integer, String, DateTime, Text, Enum, ForeignKey, Boolean
from sqlalchemy.sql import func
from database.db import Base  # Use the Base from your db.py
import enum

# ---- User roles ----
class UserRole(str, enum.Enum):
    admin = "admin"
    agent = "agent"

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, nullable=False)
    password = Column(String, nullable=False)
    role = Column(Enum(UserRole), default=UserRole.agent)

# ---- Ticket statuses ----
class TicketStatus(str, enum.Enum):
    pending = "pending"
    ai_generated = "ai_generated"
    approved = "approved"
    rejected = "rejected"
    skipped = "skipped"

class Ticket(Base):
    __tablename__ = "tickets"

    id = Column(Integer, primary_key=True, index=True)
    user_email = Column(String, nullable=False)
    complaint = Column(Text, nullable=False)
    ai_reply = Column(Text, nullable=True)
    status = Column(Enum(TicketStatus), default=TicketStatus.pending)
    agent_approved = Column(Boolean, default=False)

# ---- Audit log ----
class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    ticket_id = Column(Integer, ForeignKey("tickets.id"), nullable=False)
    action = Column(String, nullable=False)
    actor = Column(String, nullable=False)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())

class Agent(Base):
    __tablename__ = "agents"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, nullable=False, index=True)
    password_hash = Column(String, nullable=False)