from sqlalchemy.orm import Session
from app.db.models import Patient, Visit, DietPlan
from datetime import datetime


def create_patient(db: Session, name: str, age: int, gender: str, symptoms: str = None):
    patient = Patient(name=name, age=age, gender=gender)
    db.add(patient)
    db.commit()
    db.refresh(patient)

    if symptoms:
        visit = Visit(
            patient_id=patient.id,
            symptoms=symptoms,
            visit_date=datetime.utcnow()
        )
        db.add(visit)
        db.commit()

    return patient


def get_patients_by_name(db: Session, name: str):
    """Returns list of all matching patients."""
    return db.query(Patient).filter(
        Patient.name.ilike(f"%{name}%")
    ).all()


def get_patient_by_id(db: Session, patient_id: int):
    """Get specific patient by ID."""
    return db.query(Patient).filter(Patient.id == patient_id).first()


def get_patient_history_by_id(db: Session, patient_id: int):
    patient = get_patient_by_id(db, patient_id)
    if not patient:
        return None

    visits = db.query(Visit).filter(
        Visit.patient_id == patient.id
    ).order_by(Visit.visit_date.desc()).all()

    diet_plans = db.query(DietPlan).filter(
        DietPlan.patient_id == patient.id
    ).order_by(DietPlan.created_at.desc()).all()

    return {
        "patient": {
            "id": patient.id,
            "name": patient.name,
            "age": patient.age,
            "gender": patient.gender,
            "created_at": str(patient.created_at)
        },
        "visits": [
            {
                "id": v.id,
                "symptoms": v.symptoms,
                "diagnosis": v.diagnosis,
                "notes": v.notes,
                "visit_date": str(v.visit_date)
            } for v in visits
        ],
        "diet_plans": [
            {
                "id": d.id,
                "plan_text": d.plan_text,
                "conditions_targeted": d.conditions_targeted,
                "created_at": str(d.created_at)
            } for d in diet_plans
        ]
    }


def add_visit_by_id(db: Session, patient_id: int, symptoms: str, diagnosis: str = None, notes: str = None):
    patient = get_patient_by_id(db, patient_id)
    if not patient:
        return None

    visit = Visit(
        patient_id=patient.id,
        symptoms=symptoms,
        diagnosis=diagnosis,
        notes=notes,
        visit_date=datetime.utcnow()
    )
    db.add(visit)
    db.commit()
    db.refresh(visit)
    return visit


def create_diet_plan_by_id(db: Session, patient_id: int, plan_text: str, conditions: str, notes: str = None):
    patient = get_patient_by_id(db, patient_id)
    if not patient:
        return None

    plan = DietPlan(
        patient_id=patient.id,
        plan_text=plan_text,
        conditions_targeted=conditions,
        notes=notes,
        created_at=datetime.utcnow()
    )
    db.add(plan)
    db.commit()
    db.refresh(plan)
    return plan


def search_patients(db: Session, query: str):
    patients = db.query(Patient).filter(
        Patient.name.ilike(f"%{query}%")
    ).all()

    return [
        {
            "id": p.id,
            "name": p.name,
            "age": p.age,
            "gender": p.gender
        } for p in patients
    ]