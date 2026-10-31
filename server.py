from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, EmailStr
from typing import Optional

app = FastAPI(title="AeroMail Lead Ingestion MVP")

class LeadPayload(BaseModel):
    timestamp: Optional[str] = None
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    message: Optional[str] = None

@app.post("/webhook")
async def receive_lead(lead: LeadPayload):
    # Here you can process or log the lead data coming from your Google Sheet/Form
    print(f"Received lead: {lead.dict()}")
    return {
        "status": "success",
        "message": "Lead ingested successfully",
        "data": lead.dict()
    }

@app.get("/")
async def health_check():
    return {"status": "online", "service": "mailer-backend"}