from pydantic import BaseModel, EmailStr
from typing import Optional, List, Dict, Any

class CoachCreate(BaseModel):
    name: str
    email: EmailStr
    phone: Optional[str] = ""

class CoachOut(BaseModel):
    id: int
    name: str
    email: EmailStr
    phone: str
    class Config:
        orm_mode = True

class LaunchProjectCreate(BaseModel):
    coach_id: int
    project_name: str
    program_price: Optional[float] = 99999.0
    target_crore: Optional[float] = 1.0

class LaunchMetricsUpdate(BaseModel):
    leads_generated: Optional[int] = None
    calls_booked: Optional[int] = None
    application_deposits: Optional[int] = None
    reservation_deposits: Optional[int] = None
    clients_acquired: Optional[int] = None
    ad_spend: Optional[float] = None

class LaunchProjectOut(BaseModel):
    id: int
    coach_id: int
    project_name: str
    program_price: float
    leads_generated: int
    calls_booked: int
    application_deposits: int
    reservation_deposits: int
    clients_acquired: int
    total_revenue: float
    ad_spend: float
    target_crore: float
    class Config:
        orm_mode = True

class GrandSlamOfferUpdate(BaseModel):
    offer_name: Optional[str] = None
    dream_outcome: Optional[str] = None
    problem_list: Optional[List[str]] = None
    solution_list: Optional[List[str]] = None
    value_stack_json: Optional[List[Dict[str, Any]]] = None
    urgency: Optional[str] = None
    scarcity: Optional[str] = None
    guarantee: Optional[str] = None

class GrandSlamOfferOut(GrandSlamOfferUpdate):
    id: int
    project_id: int
    class Config:
        orm_mode = True

class LeadCreate(BaseModel):
    coach_id: int
    name: str
    phone: str
    email: Optional[EmailStr] = None
    pain_point: Optional[str] = "General"

class LeadOut(BaseModel):
    id: int
    coach_id: int
    name: str
    phone: str
    email: Optional[EmailStr]
    status: str
    pain_point: str
    class Config:
        orm_mode = True

class MessageTemplate(BaseModel):
    day: int
    message_text: str

class WhatsAppSequenceCreate(BaseModel):
    name: str
    pain_point_target: str
    messages: List[MessageTemplate]

class WhatsAppSequenceOut(WhatsAppSequenceCreate):
    id: int
    class Config:
        orm_mode = True

class AIGenerateRequest(BaseModel):
    knowledge_dump: str
    target_audience: Optional[str] = "coaching clients"
    program_price: Optional[int] = 99999