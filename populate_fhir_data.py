"""
Script to populate FHIR server with dummy clinical data.
Creates realistic past medical records for testing the clinical assistant.
"""

import requests
import json
from datetime import datetime, timedelta
import random

# FHIR server configuration
FHIR_SERVER_URL = "http://localhost:8080/fhir"

# Patient IDs from the FHIR server
PATIENT_IDS = ["pat-001", "pat-002", "pat-003"]


def create_condition(patient_id: str, code: str, display: str, onset_date: str, status: str = "active"):
    """Create a FHIR Condition resource."""
    condition = {
        "resourceType": "Condition",
        "subject": {"reference": f"Patient/{patient_id}"},
        "code": {
            "coding": [{
                "system": "http://snomed.info/sct",
                "code": code,
                "display": display
            }],
            "text": display
        },
        "clinicalStatus": {
            "coding": [{
                "system": "http://terminology.hl7.org/CodeSystem/condition-clinical",
                "code": status
            }]
        },
        "onsetDateTime": onset_date
    }
    return condition


def create_medication(patient_id: str, medication_name: str, dosage: str, start_date: str, status: str = "active"):
    """Create a FHIR MedicationStatement resource."""
    medication = {
        "resourceType": "MedicationStatement",
        "status": status,
        "medicationCodeableConcept": {
            "coding": [{
                "system": "http://www.nlm.nih.gov/research/umls/rxnorm",
                "display": medication_name
            }],
            "text": medication_name
        },
        "subject": {"reference": f"Patient/{patient_id}"},
        "effectivePeriod": {
            "start": start_date
        },
        "dosage": [{
            "text": dosage
        }]
    }
    return medication


def create_allergy(patient_id: str, allergen: str, reaction: str, severity: str = "moderate"):
    """Create a FHIR AllergyIntolerance resource."""
    allergy = {
        "resourceType": "AllergyIntolerance",
        "clinicalStatus": {
            "coding": [{
                "system": "http://terminology.hl7.org/CodeSystem/allergyintolerance-clinical",
                "code": "active"
            }]
        },
        "code": {
            "coding": [{
                "system": "http://snomed.info/sct",
                "display": allergen
            }],
            "text": allergen
        },
        "patient": {"reference": f"Patient/{patient_id}"},
        "reaction": [{
            "manifestation": [{
                "text": reaction
            }]
        }],
        "criticality": severity
    }
    return allergy


def create_procedure(patient_id: str, procedure_name: str, performed_date: str, code: str = ""):
    """Create a FHIR Procedure resource."""
    procedure = {
        "resourceType": "Procedure",
        "status": "completed",
        "code": {
            "coding": [{
                "system": "http://snomed.info/sct",
                "code": code if code else "procedure",
                "display": procedure_name
            }],
            "text": procedure_name
        },
        "subject": {"reference": f"Patient/{patient_id}"},
        "performedDateTime": performed_date
    }
    return procedure


def create_observation(patient_id: str, obs_type: str, value: str, unit: str, date: str, code: str = ""):
    """Create a FHIR Observation resource."""
    observation = {
        "resourceType": "Observation",
        "status": "final",
        "code": {
            "coding": [{
                "system": "http://loinc.org",
                "code": code if code else "obs",
                "display": obs_type
            }],
            "text": obs_type
        },
        "subject": {"reference": f"Patient/{patient_id}"},
        "effectiveDateTime": date,
        "valueQuantity": {
            "value": float(value.split()[0]) if value.split()[0].replace('.', '').isdigit() else 0,
            "unit": unit
        }
    }
    return observation


def post_resource(resource):
    """Post a FHIR resource to the server."""
    try:
        response = requests.post(
            f"{FHIR_SERVER_URL}/{resource['resourceType']}",
            json=resource,
            headers={"Content-Type": "application/json"}
        )
        response.raise_for_status()
        print(f"✓ Created {resource['resourceType']} for {resource.get('subject', resource.get('patient', {})).get('reference', 'unknown')}")
        return True
    except Exception as e:
        print(f"✗ Failed to create {resource['resourceType']}: {str(e)}")
        return False


def populate_patient_001():
    """Populate data for pat-001 - Diabetes and Hypertension patient."""
    print("\n" + "="*60)
    print("Populating data for pat-001 (Alice Smith)")
    print("Profile: Type 2 Diabetes, Hypertension")
    print("="*60)
    
    resources = []
    
    # Conditions
    resources.append(create_condition("pat-001", "44054006", "Type 2 Diabetes Mellitus", "2018-03-15", "active"))
    resources.append(create_condition("pat-001", "38341003", "Essential Hypertension", "2019-06-20", "active"))
    resources.append(create_condition("pat-001", "13644009", "Hyperlipidemia", "2020-01-10", "active"))
    
    # Medications
    resources.append(create_medication("pat-001", "Metformin 500mg", "500mg twice daily", "2018-03-20", "active"))
    resources.append(create_medication("pat-001", "Lisinopril 10mg", "10mg once daily", "2019-06-25", "active"))
    resources.append(create_medication("pat-001", "Atorvastatin 20mg", "20mg once daily at bedtime", "2020-01-15", "active"))
    
    # Allergies
    resources.append(create_allergy("pat-001", "Penicillin", "Rash and itching", "high"))
    
    # Procedures
    resources.append(create_procedure("pat-001", "Annual diabetic eye examination", "2024-11-15"))
    resources.append(create_procedure("pat-001", "Diabetic foot examination", "2024-11-15"))
    
    # Observations
    resources.append(create_observation("pat-001", "HbA1c", "7.2 %", "%", "2024-11-10", "4548-4"))
    resources.append(create_observation("pat-001", "Blood Pressure", "135/85 mmHg", "mmHg", "2024-11-15", "85354-9"))
    resources.append(create_observation("pat-001", "LDL Cholesterol", "110 mg/dL", "mg/dL", "2024-11-10", "13457-7"))
    resources.append(create_observation("pat-001", "Body Mass Index", "28.5 kg/m2", "kg/m2", "2024-11-15", "39156-5"))
    
    for resource in resources:
        post_resource(resource)


def populate_patient_002():
    """Populate data for pat-002 - Asthma and Allergies patient."""
    print("\n" + "="*60)
    print("Populating data for pat-002 (Bob Johnson)")
    print("Profile: Asthma, Seasonal Allergies")
    print("="*60)
    
    resources = []
    
    # Conditions
    resources.append(create_condition("pat-002", "195967001", "Asthma", "2015-05-10", "active"))
    resources.append(create_condition("pat-002", "21719001", "Allergic Rhinitis", "2015-05-10", "active"))
    resources.append(create_condition("pat-002", "24079001", "Atopic Dermatitis", "2016-08-20", "active"))
    
    # Medications
    resources.append(create_medication("pat-002", "Albuterol Inhaler", "2 puffs as needed", "2015-05-15", "active"))
    resources.append(create_medication("pat-002", "Fluticasone Nasal Spray", "2 sprays each nostril daily", "2015-05-15", "active"))
    resources.append(create_medication("pat-002", "Cetirizine 10mg", "10mg once daily", "2015-05-15", "active"))
    resources.append(create_medication("pat-002", "Montelukast 10mg", "10mg once daily at bedtime", "2016-03-10", "active"))
    
    # Allergies
    resources.append(create_allergy("pat-002", "Pollen", "Sneezing, watery eyes", "moderate"))
    resources.append(create_allergy("pat-002", "Dust mites", "Nasal congestion, cough", "moderate"))
    resources.append(create_allergy("pat-002", "Shellfish", "Hives, difficulty breathing", "high"))
    
    # Procedures
    resources.append(create_procedure("pat-002", "Pulmonary Function Test", "2024-09-20"))
    resources.append(create_procedure("pat-002", "Allergy Skin Testing", "2023-04-15"))
    
    # Observations
    resources.append(create_observation("pat-002", "Peak Expiratory Flow", "450 L/min", "L/min", "2024-09-20", "33452-4"))
    resources.append(create_observation("pat-002", "Oxygen Saturation", "98 %", "%", "2024-09-20", "59408-5"))
    
    for resource in resources:
        post_resource(resource)


def populate_patient_003():
    """Populate data for pat-003 - Post-surgical patient."""
    print("\n" + "="*60)
    print("Populating data for pat-003 (Carol Williams)")
    print("Profile: Post-surgical, Osteoarthritis")
    print("="*60)
    
    resources = []
    
    # Conditions
    resources.append(create_condition("pat-003", "396275006", "Osteoarthritis of knee", "2019-02-10", "active"))
    resources.append(create_condition("pat-003", "13746004", "Hypothyroidism", "2017-11-05", "active"))
    resources.append(create_condition("pat-003", "64859006", "Osteoporosis", "2021-06-15", "active"))
    
    # Medications
    resources.append(create_medication("pat-003", "Levothyroxine 75mcg", "75mcg once daily", "2017-11-10", "active"))
    resources.append(create_medication("pat-003", "Ibuprofen 400mg", "400mg three times daily as needed", "2019-02-15", "active"))
    resources.append(create_medication("pat-003", "Calcium with Vitamin D", "One tablet twice daily", "2021-06-20", "active"))
    resources.append(create_medication("pat-003", "Alendronate 70mg", "70mg once weekly", "2021-06-20", "active"))
    
    # Allergies
    resources.append(create_allergy("pat-003", "Sulfa drugs", "Severe rash", "high"))
    resources.append(create_allergy("pat-003", "Latex", "Contact dermatitis", "moderate"))
    
    # Procedures
    resources.append(create_procedure("pat-003", "Total Knee Replacement (Right)", "2023-08-15", "609588000"))
    resources.append(create_procedure("pat-003", "Physical Therapy - Post-operative", "2023-09-01"))
    resources.append(create_procedure("pat-003", "DEXA Bone Density Scan", "2024-06-10"))
    
    # Observations
    resources.append(create_observation("pat-003", "TSH", "2.5 mIU/L", "mIU/L", "2024-10-15", "3016-3"))
    resources.append(create_observation("pat-003", "Bone Density T-score", "-2.2 SD", "SD", "2024-06-10", "38265-5"))
    resources.append(create_observation("pat-003", "Pain Scale", "3 /10", "/10", "2024-11-01", "72514-3"))
    
    for resource in resources:
        post_resource(resource)


def main():
    """Main function to populate all patients."""
    print("\n" + "="*60)
    print("FHIR Server Data Population Script")
    print("="*60)
    print(f"Target Server: {FHIR_SERVER_URL}")
    print(f"Patients: {', '.join(PATIENT_IDS)}")
    
    # Test FHIR server connectivity
    try:
        response = requests.get(f"{FHIR_SERVER_URL}/Patient")
        response.raise_for_status()
        print("✓ FHIR server is accessible")
    except Exception as e:
        print(f"✗ Cannot connect to FHIR server: {str(e)}")
        print("\nPlease ensure your FHIR server is running at http://localhost:8080/fhir")
        return
    
    # Populate each patient
    populate_patient_001()
    populate_patient_002()
    populate_patient_003()
    
    print("\n" + "="*60)
    print("Data Population Complete!")
    print("="*60)
    print("\nYou can now test the clinical assistant with:")
    print("  - pat-001: Diabetes and Hypertension patient")
    print("  - pat-002: Asthma and Allergies patient")
    print("  - pat-003: Post-surgical patient with Osteoarthritis")
    print("\nRun: python test_medgemma.py --patient-id pat-001")
    print("Or use the Streamlit UI at: http://localhost:8501")


if __name__ == "__main__":
    main()
