from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from models import WhatsAppSequence, Lead
from schemas import WhatsAppSequenceCreate, WhatsAppSequenceOut
from database import get_db
from services.nudge_agent import send_whatsapp_message
import json
from typing import List

router = APIRouter(prefix="/automation", tags=["WhatsApp Automation"])

@router.post("/sequences", response_model=WhatsAppSequenceOut)
def create_sequence(sequence: WhatsAppSequenceCreate, db: Session = Depends(get_db)):
    messages_data = [msg.dict() for msg in sequence.messages]
    db_sequence = WhatsAppSequence(
        name=sequence.name,
        pain_point_target=sequence.pain_point_target,
        messages_json=json.dumps(messages_data)
    )
    db.add(db_sequence)
    db.commit()
    db.refresh(db_sequence)
    return db_sequence

@router.get("/sequences", response_model=List[WhatsAppSequenceOut])
def list_sequences(db: Session = Depends(get_db)):
    return db.query(WhatsAppSequence).all()

@router.post("/trigger/sequence/{sequence_id}/lead/{lead_id}")
async def trigger_sequence_for_lead(sequence_id: int, lead_id: int, db: Session = Depends(get_db)):
    sequence = db.query(WhatsAppSequence).filter(WhatsAppSequence.id == sequence_id).first()
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not sequence or not lead:
        raise HTTPException(status_code=404, detail="Sequence or Lead not found")
    if not lead.phone:
        raise HTTPException(status_code=400, detail="Lead does not have a phone number")
    messages = json.loads(sequence.messages_json)
    first_message = next((msg for msg in messages if msg['day'] == 1), None)
    if first_message:
        try:
            send_whatsapp_message(to_number=lead.phone, message_body=first_message['message_text'])
            lead.status = "Nurturing"
            db.commit()
            return {"status": "success", "message": f"Day 1 of '{sequence.name}' sent to {lead.name}."}
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to send WhatsApp message: {str(e)}")
    return {"status": "error", "message": "No Day 1 message found in sequence."}