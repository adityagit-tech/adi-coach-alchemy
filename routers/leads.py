from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from models import Lead, Coach
from schemas import LeadCreate, LeadOut
from database import get_db
from typing import List

router = APIRouter(prefix="/leads", tags=["Lead Management"])

@router.post("/", response_model=LeadOut)
def create_lead(lead: LeadCreate, db: Session = Depends(get_db)):
    if not db.query(Coach).filter(Coach.id == lead.coach_id).first():
        raise HTTPException(status_code=404, detail="Coach not found")
    existing = db.query(Lead).filter(Lead.coach_id == lead.coach_id, Lead.phone == lead.phone).first()
    if existing:
        raise HTTPException(status_code=400, detail="Lead with this phone already exists for this coach")
    new_lead = Lead(**lead.dict())
    db.add(new_lead)
    db.commit()
    db.refresh(new_lead)
    return new_lead

@router.get("/coach/{coach_id}", response_model=List[LeadOut])
def get_leads_by_coach(coach_id: int, db: Session = Depends(get_db)):
    if not db.query(Coach).filter(Coach.id == coach_id).first():
        raise HTTPException(status_code=404, detail="Coach not found")
    return db.query(Lead).filter(Lead.coach_id == coach_id).all()

@router.put("/{lead_id}/status", response_model=LeadOut)
def update_lead_status(lead_id: int, status: str, db: Session = Depends(get_db)):
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    lead.status = status
    db.commit()
    db.refresh(lead)
    return lead