from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from app.db.database import Base


class Patient(Base):
    __tablename__ = "patients"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), index=True)
    age = Column(Integer)
    gender = Column(String(20))
    created_at = Column(DateTime, default=datetime.utcnow)

    visits = relationship("Visit", back_populates="patient")
    diet_plans = relationship("DietPlan", back_populates="patient")


class Visit(Base):
    __tablename__ = "visits"

    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"))
    symptoms = Column(Text)
    diagnosis = Column(Text)
    notes = Column(Text)
    visit_date = Column(DateTime, default=datetime.utcnow)

    patient = relationship("Patient", back_populates="visits")


class DietPlan(Base):
    __tablename__ = "diet_plans"

    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"))
    plan_text = Column(Text)
    conditions_targeted = Column(String(200))
    created_at = Column(DateTime, default=datetime.utcnow)
    notes = Column(Text)

    patient = relationship("Patient", back_populates="diet_plans")