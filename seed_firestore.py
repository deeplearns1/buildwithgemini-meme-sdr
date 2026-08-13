import os
from google.cloud import firestore

# Hardcoded Project ID string (DO NOT use GOOGLE_CLOUD_PROJECT env var or google.auth.default project number)
PROJECT_ID = "qwiklabs-gcp-04-3581b8483536"

db = firestore.Client(project=PROJECT_ID)

MEME_TEMPLATES = [
    {
        "template_id": "drake_hotline",
        "name": "Drake Hotline Bling",
        "theme": "Legacy Hiring vs Ab Ovo IT Staff Augmentation",
        "description": "Top panel rejecting 6-month legacy IT hiring cycles; bottom panel approving instant top 1% IT engineering talent scaling with Ab Ovo.",
        "example_caption": "Top: 6 months of interviews to hire software & cloud engineers. Bottom: Ab Ovo onboarded verified senior IT talent in 48 hours.",
        "target_persona": "VP of Engineering, CIO, IT Director"
    },
    {
        "template_id": "distracted_bf",
        "name": "Distracted Boyfriend",
        "theme": "Switching to Ab Ovo Services",
        "description": "Guy looking back at Ab Ovo's flexible IT staffing across all engineering roles while walking with slow traditional recruiters.",
        "example_caption": "Guy: Enterprise Tech Lead. Girl: Slow recruitment agencies. Other Girl: Ab Ovo pre-vetted full-stack, cloud & IT specialists.",
        "target_persona": "CTO, Talent Acquisition Lead, IT Procurement"
    },
    {
        "template_id": "expanding_brain",
        "name": "Expanding Brain",
        "theme": "Enterprise & Gov IT Scaling",
        "description": "Four stages of scaling IT teams from contractor chaos to Ab Ovo full-spectrum IT staffing.",
        "example_caption": "Stage 1: Job board posting. Stage 2: Vendor overload. Stage 3: Dedicated IT staffing. Stage 4: Ab Ovo enterprise-grade full-spectrum IT & engineering augmentation.",
        "target_persona": "Government IT Manager, Enterprise Director"
    },
    {
        "template_id": "two_buttons",
        "name": "Two Buttons",
        "theme": "Gov & Enterprise Compliance",
        "description": "Sweating over choosing speed vs state/gov enterprise compliance.",
        "example_caption": "Button 1: Meet strict Gov/Enterprise security compliance. Button 2: Onboard specialized IT talent in 2 days. Sweating guy realizes Ab Ovo does both.",
        "target_persona": "Public Sector IT Chief, State Procurement Officer"
    }
]

def seed_database():
    print(f"Seeding Firestore database for project '{PROJECT_ID}'...")
    collection_ref = db.collection("meme_templates")
    
    for template in MEME_TEMPLATES:
        doc_ref = collection_ref.document(template["template_id"])
        doc_ref.set(template)
        print(f"  ✓ Seeded meme template: {template['name']} ({template['template_id']})")
        
    print("\n✅ Firestore seeding completed successfully!")

if __name__ == "__main__":
    seed_database()
