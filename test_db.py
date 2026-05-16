from app.db.database import init_db, SessionLocal
from app.db.operations import create_patient, get_patient_history, add_visit, create_diet_plan

init_db()

db = SessionLocal()

# Test create patient
patient = create_patient(db, "Rahul Kumar", 32, "Male", "Fatigue and weight gain")
print(f"Created: {patient.name}, ID: {patient.id}")

# Test add visit
visit = add_visit(db, "Rahul Kumar", "High BP 140/90", "Hypertension", "Monitor weekly")
print(f"Visit added: {visit.id}")

# Test diet plan
plan = create_diet_plan(db, "Rahul Kumar", "Low sodium diet, avoid processed foods", "Hypertension")
print(f"Diet plan created: {plan.id}")

# Test history
history = get_patient_history(db, "Rahul Kumar")
print(f"History: {history}")

db.close()
print("\nAll database tests passed.")