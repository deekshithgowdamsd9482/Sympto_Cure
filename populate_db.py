from app import app
from db_models import Disease, Doctor
from extensions import db
import pandas as pd
import os

# Load doctors from CSV using Pandas
csv_path = os.path.join(os.path.dirname(__file__), 'doctors.csv')
if os.path.exists(csv_path):
    df = pd.read_csv(csv_path)
    doctors_raw = df.to_dict('records')
    doctors_data = []
    # Map CSV column names to model field names
    for d in doctors_raw:
        doctors_data.append({
            'name': d.get('Doctor Name'),
            'specialty': d.get('Specialization'),
            'hospital': d.get('Hospital / Clinic Name'),
            'city': d.get('City'),
            'email': d.get('Contact Email')
        })
else:
    doctors_data = [
        {
            "name": "Dr. Sarah Johnson",
            "specialty": "General Physician",
            "hospital": "City General Hospital",
            "email": "sarah.johnson@example.com"
        }
    ]

diseases_data = [
      {
        "name": "Common Cold",
        "symptoms": "runny nose, stuffy nose, sneezing, coughing, fatigue, headache, sore throat",
        "description": "A viral infection that affects the upper respiratory system.",
        "medicines": "Pain relievers like acetaminophen or ibuprofen, Decongestants like pseudoephedrine or phenylephrine, Cough suppressants like dextromethorphan",
        "precautions": "Stay hydrated, Rest, Use a humidifier, Avoid close contact with others, Avoid sharing utensils or personal items",
        "severity": "mild",
        "category": "respiratory"
      },
      {
        "name": "Influenza (Flu)",
        "symptoms": "high fever, chills, cough, body aches, headache, fatigue, sore throat, runny nose",
        "description": "A contagious respiratory illness caused by influenza viruses that infect the nose, throat, and sometimes the lungs.",
        "medicines": "Oseltamivir (Tamiflu), Zanamivir (Relenza), Paracetamol 650mg, Ibuprofen 400mg",
        "precautions": "Get annual flu vaccination, Stay home when sick, Cover coughs and sneezes, Wash hands frequently, Disinfect surfaces regularly",
        "severity": "moderate",
        "category": "respiratory"
      },
      {
        "name": "Migraine",
        "symptoms": "severe headache, sensitivity to light and sound, nausea and vomiting, dizziness, blurred vision",
        "description": "A neurological condition characterized by recurrent episodes of severe headaches.",
        "medicines": "Triptans like sumatriptan or rizatriptan, Ergotamines like ergotamine or dihydroergotamine, Anti-nausea medications like metoclopramide",
        "precautions": "Avoid triggers like certain foods or stress, Stay hydrated, Rest in a quiet, dark room, Avoid strenuous activities, Consider keeping a headache diary",
        "severity": "moderate",
        "category": "neurological"
      },
      {
        "name": "Gastroenteritis (Stomach Flu)",
        "symptoms": "diarrhea, vomiting, abdominal pain, fever, headache, fatigue",
        "description": "An inflammation of the stomach and intestines, usually caused by a viral or bacterial infection.",
        "medicines": "Anti-diarrheal medications like loperamide, Anti-vomiting medications like ondansetron, Pain relievers like acetaminophen or ibuprofen",
        "precautions": "Stay hydrated, Rest, Avoid solid foods for a while, Avoid close contact with others, Practice good hygiene",
        "severity": "mild",
        "category": "gastrointestinal"
      },
      {
        "name": "Allergic Rhinitis (Hay Fever)",
        "symptoms": "sneezing, runny nose, itchy eyes, nasal congestion, postnasal drip, watery eyes",
        "description": "An allergic response causing itchy, watery eyes, sneezing, and other similar symptoms when exposed to allergens.",
        "medicines": "Cetirizine 10mg, Loratadine 10mg, Fluticasone nasal spray, Antihistamine eye drops",
        "precautions": "Identify and avoid allergens, Keep windows closed during high pollen count, Use air purifiers, Wash bedding in hot water weekly, Shower after being outdoors",
        "severity": "mild",
        "category": "allergy"
      },
      {
        "name": "Dengue Fever",
        "symptoms": "high fever, severe headache, pain behind the eyes, joint and muscle pain, rash, mild bleeding",
        "description": "A mosquito-borne viral infection causing a severe flu-like illness that can develop into a potentially lethal complication.",
        "medicines": "Paracetamol 500mg (no NSAIDs), Oral rehydration solution, Intravenous fluids (severe cases)",
        "precautions": "Use mosquito repellent, Wear protective clothing, Use mosquito nets, Eliminate standing water, Seek immediate medical attention for warning signs",
        "severity": "severe",
        "category": "infectious"
      },
      {
        "name": "COVID-19 (Mild to Moderate)",
        "symptoms": "fever, dry cough, fatigue, loss of taste/smell, sore throat, headache, body ache",
        "description": "A highly contagious respiratory illness caused by the SARS-CoV-2 virus, ranging from mild to severe respiratory illness.",
        "medicines": "Paracetamol 500-1000mg, Ibuprofen 200-400mg, Paxlovid (if eligible), Molnupiravir (if eligible)",
        "precautions": "Self-isolate for recommended duration, Wear a high-quality mask around others, Monitor oxygen levels, Stay hydrated, Get vaccinated and boosted",
        "severity": "moderate",
        "category": "respiratory"
      }
]

with app.app_context():
    print("Populating database...")
    for data in diseases_data:
        # Check if exists
        exists = Disease.query.filter_by(name=data['name']).first()
        if not exists:
            disease = Disease(
                name=data['name'],
                symptoms=data['symptoms'],
                description=data['description'],
                medicines=data['medicines'],
                precautions=data['precautions'],
                severity=data['severity'],
                category=data['category']
            )
            db.session.add(disease)
            print(f"Added: {data['name']}")
        else:
             print(f"Skipped (exists): {data['name']}")
    
    db.session.commit()

    print("\nPopulating doctors...")
    for d_data in doctors_data:
        exists = Doctor.query.filter_by(email=d_data['email']).first()
        if not exists:
            doctor = Doctor(**d_data)
            db.session.add(doctor)
            print(f"Added Doctor: {d_data['name']}")
        else:
            print(f"Doctor exists: {d_data['name']}")
    
    db.session.commit()
    print("Database population complete!")
