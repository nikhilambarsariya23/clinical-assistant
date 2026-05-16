import json
from app.db.database import SessionLocal
from app.db import operations

def create_patient_record(name: str, age: int, gender: str, symptoms: str = None) -> str:
    """Create a new patient record."""
    db = SessionLocal()
    try:
        patient = operations.create_patient(db, name, age, gender, symptoms)
        return json.dumps({
            "success": True,
            "message": f"Patient record created for {patient.name}",
            "patient_id": patient.id,
            "name": patient.name,
            "age": patient.age,
            "gender": patient.gender
        })
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)})
    finally:
        db.close()


def find_patient(patient_name: str) -> str:
    """
    Find a patient by name. Returns disambiguation info if multiple matches.
    Agent should call this FIRST before any patient-specific action.
    """
    db = SessionLocal()
    try:
        patients = operations.get_patients_by_name(db, patient_name)

        if not patients:
            return json.dumps({
                "success": False,
                "message": f"No patient found with name {patient_name}"
            })

        if len(patients) == 1:
            p = patients[0]
            return json.dumps({
                "success": True,
                "found": "single",
                "patient_id": p.id,
                "name": p.name,
                "age": p.age,
                "gender": p.gender
            })

        # Multiple matches — needs disambiguation
        return json.dumps({
            "success": True,
            "found": "multiple",
            "message": f"Found {len(patients)} patients matching {patient_name}. Please ask the doctor to specify which one by ID.",
            "patients": [
                {"patient_id": p.id, "name": p.name, "age": p.age, "gender": p.gender}
                for p in patients
            ]
        })
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)})
    finally:
        db.close()


def get_patient_history(patient_id: int) -> str:
    """Get full history of a patient by ID."""
    db = SessionLocal()
    try:
        history = operations.get_patient_history_by_id(db, patient_id)
        if not history:
            return json.dumps({
                "success": False,
                "message": f"No patient found with ID {patient_id}"
            })
        return json.dumps({"success": True, "history": history})
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)})
    finally:
        db.close()


def add_visit(patient_id: int, symptoms: str, diagnosis: str = None, notes: str = None) -> str:
    """Add a new visit record. Requires patient_id from find_patient."""
    db = SessionLocal()
    try:
        visit = operations.add_visit_by_id(db, patient_id, symptoms, diagnosis, notes)
        if not visit:
            return json.dumps({
                "success": False,
                "message": f"Patient ID {patient_id} not found"
            })
        return json.dumps({
            "success": True,
            "message": f"Visit added for patient ID {patient_id}",
            "visit_id": visit.id,
            "symptoms": visit.symptoms,
            "diagnosis": visit.diagnosis
        })
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)})
    finally:
        db.close()


def create_diet_plan(patient_id: int, conditions: str, plan_text: str = None) -> str:
    """Create a diet plan. Requires patient_id from find_patient."""
    db = SessionLocal()
    try:
        if not plan_text:
            plan_text = generate_diet_plan(conditions)

        plan = operations.create_diet_plan_by_id(db, patient_id, plan_text, conditions)
        if not plan:
            return json.dumps({
                "success": False,
                "message": f"Patient ID {patient_id} not found"
            })
        return json.dumps({
            "success": True,
            "message": f"Diet plan created for patient ID {patient_id}",
            "plan_id": plan.id,
            "conditions": conditions,
            "plan": plan_text
        })
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)})
    finally:
        db.close()


def search_patients(query: str) -> str:
    """Search for patients by name."""
    db = SessionLocal()
    try:
        patients = operations.search_patients(db, query)
        return json.dumps({
            "success": True,
            "patients": patients,
            "count": len(patients)
        })
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)})
    finally:
        db.close()


def generate_diet_plan(conditions: str) -> str:
    conditions_lower = conditions.lower()
    plan = []

    if "diabetes" in conditions_lower:
        plan.append("- Low glycemic index foods (oats, lentils, beans)")
        plan.append("- Avoid sugar and refined carbohydrates")
        plan.append("- Small frequent meals every 3-4 hours")
        plan.append("- Include fiber rich vegetables")

    if "hypertension" in conditions_lower or "blood pressure" in conditions_lower:
        plan.append("- Low sodium diet — less than 1500mg per day")
        plan.append("- DASH diet — fruits, vegetables, whole grains")
        plan.append("- Avoid processed and packaged foods")
        plan.append("- Include potassium rich foods — bananas, spinach")

    if "obesity" in conditions_lower or "weight" in conditions_lower:
        plan.append("- Calorie deficit of 500 calories per day")
        plan.append("- High protein diet to maintain muscle mass")
        plan.append("- Avoid fried and fast foods")
        plan.append("- Drink 3 liters of water daily")

    if "migraine" in conditions_lower:
        plan.append("- Avoid aged cheese, processed meats, alcohol")
        plan.append("- Regular meal timing — no skipping meals")
        plan.append("- Stay hydrated — 8 glasses of water daily")
        plan.append("- Limit caffeine to one cup per day")

    if not plan:
        plan.append("- Balanced diet with fruits and vegetables")
        plan.append("- 8 glasses of water daily")
        plan.append("- Avoid processed and junk foods")
        plan.append("- Regular meal timing")

    return "\n".join(plan)


TOOL_DEFINITIONS = [
    {
        "type": "function",
        "function": {
            "name": "create_patient_record",
            "description": "Create a new patient record. Use when doctor mentions a NEW patient.",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "age": {"type": "integer"},
                    "gender": {"type": "string"},
                    "symptoms": {"type": "string"}
                },
                "required": ["name", "age", "gender"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "find_patient",
            "description": "Find a patient by name. ALWAYS call this first before any patient-specific action. Returns patient_id needed for other tools. Returns disambiguation info if multiple matches found.",
            "parameters": {
                "type": "object",
                "properties": {
                    "patient_name": {"type": "string"}
                },
                "required": ["patient_name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_patient_history",
            "description": "Get complete history of a patient using their patient_id.",
            "parameters": {
                "type": "object",
                "properties": {
                    "patient_id": {"type": "integer"}
                },
                "required": ["patient_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "add_visit",
            "description": "Add a new visit using patient_id from find_patient.",
            "parameters": {
                "type": "object",
                "properties": {
                    "patient_id": {"type": "integer"},
                    "symptoms": {"type": "string"},
                    "diagnosis": {"type": "string"},
                    "notes": {"type": "string"}
                },
                "required": ["patient_id", "symptoms"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "create_diet_plan",
            "description": "Create a diet plan using patient_id from find_patient.",
            "parameters": {
                "type": "object",
                "properties": {
                    "patient_id": {"type": "integer"},
                    "conditions": {"type": "string"},
                    "plan_text": {"type": "string"}
                },
                "required": ["patient_id", "conditions"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_patients",
            "description": "Search for patients by name.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string"}
                },
                "required": ["query"]
            }
        }
    }
]

TOOL_MAP = {
    "create_patient_record": create_patient_record,
    "find_patient": find_patient,
    "get_patient_history": get_patient_history,
    "add_visit": add_visit,
    "create_diet_plan": create_diet_plan,
    "search_patients": search_patients
}