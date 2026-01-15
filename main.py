from fastapi import FastAPI
from pydantic import BaseModel
from typing import List, Optional, Dict
from google.cloud import aiplatform

app = FastAPI()

# Define the function to query Vertex AI
def query_vertex_ai(prompt: str, project_id: str, location: str, model_id: str):
    # Initialize the AI Platform client
    client = aiplatform.gapic.PredictionServiceClient()

    # Construct the endpoint URL
    endpoint = f"projects/{project_id}/locations/{location}/models/{model_id}"

    # Create the instance (input) to send to the model
    instances = [{"content": prompt}]
    
    # Optional: Set additional parameters like temperature or max tokens
    parameters = {}

    # Query the model for predictions
    response = client.predict(endpoint=endpoint, instances=instances, parameters=parameters)

    # Return the model's prediction or reasoning
    return response.predictions[0]

# Input Models
class SymptomInput(BaseModel):
    symptoms: List[str]
    vitals: Optional[Dict[str, str]] = None  # e.g., age, gender, BP, glucose
    context: Optional[Dict[str, str]] = None  # e.g., duration, severity, chronic disease

# Output Models
class IntakeTriageOutput(BaseModel):
    symptoms: List[str]
    red_flags: List[str]
    triage_level: str
    clarifying_questions: Optional[List[str]] = None

class RiskAssessmentOutput(BaseModel):
    risks: List[str]
    explanations: List[str]
    monitoring_criteria: Optional[List[str]] = None

class GuidanceOutput(BaseModel):
    plan: str
    red_flags: List[str]
    prevention_tips: List[str]

class HealthcareWorkerSummary(BaseModel):
    chief_complaint: str
    history_summary: str
    possible_risks: List[str]
    red_flags_checked: List[str]
    suggested_next_steps: str
    patient_education: List[str]

# Agent 1: Intake & Triage Agent (Symptom Analyzer)
@app.post("/intake/")
async def intake_and_triage(input_data: SymptomInput) -> IntakeTriageOutput:
    # Example logic to process input and generate output
    symptoms = input_data.symptoms
    red_flags = []
    triage_level = "Routine"
    
    # Check for red flags based on symptoms
    if "fever" in symptoms and "cough" in symptoms:
        red_flags.append("Possible respiratory infection")
        triage_level = "Urgent"
    
    # Initial triage level
    triage_level = "Emergency" if "severe" in input_data.context else triage_level

    # Return triage output
    return IntakeTriageOutput(
        symptoms=symptoms,
        red_flags=red_flags,
        triage_level=triage_level
    )

# Agent 2: Risk & Nutrition Agent
@app.post("/risk/")
async def risk_assessment(input_data: SymptomInput) -> RiskAssessmentOutput:
    # Prepare the prompt for Vertex AI based on the user's symptoms
    prompt = f"User reports symptoms: {', '.join(input_data.symptoms)}. Assess potential health risks."

    # Define the GCP project details
    project_id = "idea92"  # Replace with your project ID
    location = "us-central1"  # Replace with your model's location
    model_id = "your-model-id"  # Replace with your model ID

    # Call the Vertex AI function for reasoning
    model_output = query_vertex_ai(prompt, project_id, location, model_id)

    # Process and return the response
    risks = model_output.get("risks", [])
    explanations = model_output.get("explanations", [])
    
    return RiskAssessmentOutput(
        risks=risks,
        explanations=explanations,
        monitoring_criteria=["Track hydration", "Monitor symptoms"]
    )

# Agent 3: Prevention & Guidance Agent
@app.post("/guidance/")
async def prevention_and_guidance(input_data: SymptomInput) -> GuidanceOutput:
    # Example logic for providing preventive guidance
    guidance = "Drink plenty of fluids, take rest."
    red_flags = []
    
    if "fever" in input_data.symptoms:
        red_flags.append("Go to ER if fever persists for more than 48 hours")
    
    prevention_tips = [
        "Keep hydrated",
        "Eat nutritious food",
        "Take rest"
    ]
    
    return GuidanceOutput(
        plan="For the next 3 days: Rest, drink water, monitor temperature.",
        red_flags=red_flags,
        prevention_tips=prevention_tips
    )

# Optional: Agent 4 — Healthcare Worker Summary Agent
@app.post("/summary/")
async def healthcare_worker_summary(input_data: SymptomInput) -> HealthcareWorkerSummary:
    # Example logic to generate a clinician summary
    chief_complaint = "Patient presents with fatigue and headache."
    history_summary = "Symptoms of fatigue and mild headache for the past 3 days."
    possible_risks = ["Dehydration", "Anemia"]
    red_flags_checked = ["Severe headache"]
    suggested_next_steps = "Monitor hydration and nutrition, seek medical attention if no improvement."
    patient_education = ["Stay hydrated", "Eat iron-rich food"]
    
    return HealthcareWorkerSummary(
        chief_complaint=chief_complaint,
        history_summary=history_summary,
        possible_risks=possible_risks,
        red_flags_checked=red_flags_checked,
        suggested_next_steps=suggested_next_steps,
        patient_education=patient_education
    )
