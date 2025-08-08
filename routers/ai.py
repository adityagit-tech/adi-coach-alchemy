from fastapi import APIRouter, HTTPException
from schemas import AIGenerateRequest
from services.ai_service import (
    generate_grand_slam_offer,
    generate_lead_magnet_ideas,
    generate_whatsapp_nurture_sequence
)

router = APIRouter(prefix="/ai", tags=["AI Alchemy Engine"])

@router.post("/generate-grand-slam-offer")
async def generate_offer_endpoint(payload: AIGenerateRequest):
    try:
        return await generate_grand_slam_offer(
            payload.knowledge_dump,
            payload.target_audience,
            payload.program_price
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI service error: {str(e)}")

@router.post("/generate-lead-magnets")
async def generate_lead_magnets_endpoint(payload: AIGenerateRequest):
    try:
        return await generate_lead_magnet_ideas(payload.knowledge_dump, payload.target_audience)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI service error: {str(e)}")

@router.post("/generate-whatsapp-sequence")
async def generate_whatsapp_sequence_endpoint(payload: AIGenerateRequest):
    try:
        return await generate_whatsapp_nurture_sequence(payload.knowledge_dump, payload.target_audience)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI service error: {str(e)}")