import json
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text, Boolean
from sqlalchemy.sql import func
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()

class Coach(Base):
    __tablename__ = "coaches"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    phone = Column(String, default="")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    projects = relationship("LaunchProject", back_populates="coach", cascade="all, delete-orphan")
    leads = relationship("Lead", back_populates="coach", cascade="all, delete-orphan")

class LaunchProject(Base):
    __tablename__ = "launch_projects"
    id = Column(Integer, primary_key=True, index=True)
    coach_id = Column(Integer, ForeignKey("coaches.id"), nullable=False)
    project_name = Column(String, nullable=False)
    program_price = Column(Float, default=99999)
    
    leads_generated = Column(Integer, default=0)
    calls_booked = Column(Integer, default=0)
    application_deposits = Column(Integer, default=0)
    reservation_deposits = Column(Integer, default=0)
    clients_acquired = Column(Integer, default=0)
    
    total_revenue = Column(Float, default=0.0)
    ad_spend = Column(Float, default=0.0)
    target_crore = Column(Float, default=1.0)
    
    coach = relationship("Coach", back_populates="projects")
    grand_slam_offer = relationship("GrandSlamOffer", back_populates="project", uselist=False, cascade="all, delete-orphan")

class GrandSlamOffer(Base):
    __tablename__ = "grand_slam_offers"
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("launch_projects.id"), nullable=False)
    
    offer_name = Column(String, default="My Grand Slam Offer")
    dream_outcome = Column(Text, default="")
    problem_list = Column(Text, default="[]")
    solution_list = Column(Text, default="[]")
    value_stack_json = Column(Text, default="[]")
    urgency = Column(Text, default="")
    scarcity = Column(Text, default="")
    guarantee = Column(Text, default="")
    
    project = relationship("LaunchProject", back_populates="grand_slam_offer")

class Lead(Base):
    __tablename__ = "leads"
    id = Column(Integer, primary_key=True, index=True)
    coach_id = Column(Integer, ForeignKey("coaches.id"), nullable=False)
    name = Column(String, index=True)
    email = Column(String, index=True, nullable=True)
    phone = Column(String, unique=True, index=True, nullable=False)
    status = Column(String, default="New")
    pain_point = Column(String, default="General")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    coach = relationship("Coach", back_populates="leads")

class WhatsAppSequence(Base):
    __tablename__ = "whatsapp_sequences"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    pain_point_target = Column(String, nullable=False)
    messages_json = Column(Text, default="[]")