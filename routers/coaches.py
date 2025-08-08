from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from models import Coach
from schemas import CoachCreate, CoachOut
from database import get_db

router = APIRouter(prefix="/coaches", tags=["Coaches"])

@router.post("/", response_model=CoachOut)
def create_coach(coach: CoachCreate, db: Session = Depends(get_db)):
    if db.query(Coach).filter(Coach.email == coach.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")
    new_coach = Coach(**coach.dict())
    db.add(new_coach)
    db.commit()
    db.refresh(new_coach)
    return new_coach

@router.get("/", response_model=list[CoachOut])
def list_coaches(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.query(Coach).offset(skip).limit(limit).all()

@router.get("/{coach_id}", response_model=CoachOut)
def get_coach(coach_id: int, db: Session = Depends(get_db)):
    coach = db.query(Coach).filter(Coach.id == coach_id).first()
    if not coach:
        raise HTTPException(status_code=404, detail="Coach not found")
    return coach