import json
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from models import LaunchProject, Coach, GrandSlamOffer
from schemas import LaunchProjectCreate, LaunchProjectOut, LaunchMetricsUpdate, GrandSlamOfferUpdate, GrandSlamOfferOut
from database import get_db

router = APIRouter(prefix="/projects", tags=["Projects & Offers"])

@router.post("/", response_model=LaunchProjectOut)
def create_project(payload: LaunchProjectCreate, db: Session = Depends(get_db)):
    if not db.query(Coach).filter(Coach.id == payload.coach_id).first():
        raise HTTPException(status_code=404, detail="Coach not found")
    project = LaunchProject(**payload.dict())
    db.add(project)
    db.commit()
    db.refresh(project)
    default_offer = GrandSlamOffer(project_id=project.id)
    db.add(default_offer)
    db.commit()
    return project

@router.post("/{project_id}/update_metrics", response_model=LaunchProjectOut)
def update_metrics(project_id: int, data: LaunchMetricsUpdate, db: Session = Depends(get_db)):
    project = db.query(LaunchProject).filter(LaunchProject.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    update_data = data.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(project, key, value)
    project.total_revenue = project.clients_acquired * project.program_price
    db.commit()
    db.refresh(project)
    return project

@router.get("/{project_id}", response_model=LaunchProjectOut)
def get_project(project_id: int, db: Session = Depends(get_db)):
    project = db.query(LaunchProject).filter(LaunchProject.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return project

@router.get("/{project_id}/offer", response_model=GrandSlamOfferOut)
def get_offer(project_id: int, db: Session = Depends(get_db)):
    offer = db.query(GrandSlamOffer).filter(GrandSlamOffer.project_id == project_id).first()
    if not offer:
        raise HTTPException(status_code=404, detail="Offer not found for this project")
    return offer

@router.put("/{project_id}/offer", response_model=GrandSlamOfferOut)
def update_offer(project_id: int, payload: GrandSlamOfferUpdate, db: Session = Depends(get_db)):
    offer = db.query(GrandSlamOffer).filter(GrandSlamOffer.project_id == project_id).first()
    if not offer:
        raise HTTPException(status_code=404, detail="Offer not found for this project")
    update_data = payload.dict(exclude_unset=True)
    for key, value in update_data.items():
        if isinstance(value, list):
            setattr(offer, key, json.dumps(value))
        else:
            setattr(offer, key, value)
    db.commit()
    db.refresh(offer)
    return offer

@router.get("/{project_id}/kpi")
def get_kpi(project_id: int, db: Session = Depends(get_db)):
    p = db.query(LaunchProject).filter(LaunchProject.id == project_id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Project not found")
    target_inr = p.target_crore * 10000000
    needed_clients = int(target_inr / p.program_price) if p.program_price > 0 else 0
    remaining_clients = max(needed_clients - p.clients_acquired, 0)
    cfa_status = "Positive" if p.total_revenue > p.ad_spend else "Negative"
    return {
        "projectId": p.id,
        "projectName": p.project_name,
        "targetInr": target_inr,
        "pricePerClient": p.program_price,
        "leadsGenerated": p.leads_generated,
        "callsBooked": p.calls_booked,
        "clientsAcquired": p.clients_acquired,
        "totalRevenue": p.total_revenue,
        "adSpend": p.ad_spend,
        "clientsNeededForTarget": needed_clients,
        "clientsRemaining": remaining_clients,
        "clientFinancedAcquisitionStatus": cfa_status,
        "leadToClientClosingRate": f"{((p.clients_acquired / p.leads_generated) * 100) if p.leads_generated > 0 else 0:.2f}%"
    }