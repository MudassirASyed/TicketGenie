# backend/main.py

import os
from fastapi import FastAPI, Depends, HTTPException, Body
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from dotenv import load_dotenv
from pydantic import BaseModel, EmailStr

from database.db import Base, engine, get_db
from backend.models import Ticket, TicketStatus, Agent
from backend.email_sender import send_email
from passlib.context import CryptContext

pwd_context = CryptContext(
    schemes=["argon2"],
    deprecated="auto"
)
# Groq AI
from groq import Groq

# Load environment variables
load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
client = Groq(api_key=GROQ_API_KEY)

# Create tables
Base.metadata.create_all(bind=engine)

# Initialize FastAPI
app = FastAPI(title="AssistFlow AI")

# CORS for Streamlit or frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # restrict in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -----------------------------
# Root endpoint
# -----------------------------
@app.get("/")
def root():
    return {"message": "AssistFlow AI backend running"}


# -----------------------------
# Pydantic schemas
# -----------------------------
class TicketCreate(BaseModel):
    user_email: EmailStr
    complaint: str

class ApprovalRequest(BaseModel):
    approve: bool


# -----------------------------
# Create ticket endpoint
# -----------------------------
@app.post("/tickets")
def create_ticket(ticket: TicketCreate, db: Session = Depends(get_db)):
    new_ticket = Ticket(
        user_email=ticket.user_email,
        complaint=ticket.complaint,
        status=TicketStatus.pending
    )
    db.add(new_ticket)
    db.commit()
    db.refresh(new_ticket)
    return {"ticket_id": new_ticket.id, "status": new_ticket.status}


# -----------------------------
# Generate AI reply endpoint
# -----------------------------


@app.post("/tickets/{ticket_id}/generate-reply")
def generate_ai_reply(ticket_id: int, db: Session = Depends(get_db)):
    # Fetch ticket
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")

    # Groq AI prompt
    messages = [
        {"role": "system", "content": "You are a support agent. Reply professionally to the following user complaint."},
        {"role": "user", "content": ticket.complaint}
    ]

    # Use the correct Groq API method
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",  # or your desired model
        messages=messages
    )

    # Extract AI reply
    ai_reply = response.choices[0].message.content

    # Update ticket
    ticket.ai_reply = ai_reply
    ticket.status = TicketStatus.ai_generated
    db.commit()
    db.refresh(ticket)

    return {"ticket_id": ticket.id, "ai_reply": ticket.ai_reply, "status": ticket.status}

# -----------------------------
# Approve/reject ticket endpoint
# -----------------------------
@app.post("/tickets/{ticket_id}/approve")
def approve_ticket(ticket_id: int, req: ApprovalRequest, db: Session = Depends(get_db)):

    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    
    if not ticket.ai_reply:
        raise HTTPException(status_code=400, detail="AI reply not generated yet")

    ticket.agent_approved = req.approve
    ticket.status = TicketStatus.approved if req.approve else TicketStatus.rejected
    db.commit()
    db.refresh(ticket)

    # Send email if approved
    if req.approve:
        send_email(
            to_email=ticket.user_email,
            subject="AssistFlow AI Support Response",
            body=ticket.ai_reply
        )

    return {
        "ticket_id": ticket.id,
        "status": ticket.status,
        "agent_approved": ticket.agent_approved
    }


class AgentCreate(BaseModel):
    email: EmailStr
    password: str

@app.post("/agents/register")
def register_agent(agent: AgentCreate, db: Session = Depends(get_db)):
    existing = db.query(Agent).filter(Agent.email == agent.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    hashed = pwd_context.hash(agent.password)
    new_agent = Agent(email=agent.email, password_hash=hashed)
    db.add(new_agent)
    db.commit()
    db.refresh(new_agent)
    return {"id": new_agent.id, "email": new_agent.email, "message": "Agent registered successfully"}


class AgentLogin(BaseModel):
    email: EmailStr
    password: str

@app.post("/agents/login")
def login_agent(agent: AgentLogin, db: Session = Depends(get_db)):
    agent_record = db.query(Agent).filter(Agent.email == agent.email).first()
    if not agent_record or not pwd_context.verify(agent.password, agent_record.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    return {"id": agent_record.id, "email": agent_record.email, "message": "Login successful"}



@app.get("/tickets")
def list_tickets(db: Session = Depends(get_db)):

    tickets = db.query(Ticket).all()
    result = []
    for t in tickets:
        result.append({
            "id": t.id,
            "user_email": t.user_email,
            "complaint": t.complaint,
            "ai_reply": t.ai_reply,
            "status": t.status,
            "agent_approved": t.agent_approved
        })
    return result

@app.post("/tickets/{ticket_id}/skip")
def skip_ticket(ticket_id: int, db:Session = Depends(get_db)):
    ticket =db.query(Ticket).filter(Ticket.id ==ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="ticket not found")
    ticket.status= "skipped"
    db.commit()
    db.refresh(ticket)

    return{"ticket_id": ticket.id, "status": ticket.status, "message": "ticket skippped successfully"}

    