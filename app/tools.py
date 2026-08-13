import datetime
import io
import os
import uuid
from duckduckgo_search import DDGS
from google import genai
from google.adk.tools import ToolContext
from google.cloud import firestore, storage
from google.genai import types
from PIL import Image, ImageDraw

# Hardcoded Project ID string for Firestore and Cloud Storage
# (DO NOT use os.getenv("GOOGLE_CLOUD_PROJECT") or google.auth.default project number)
PROJECT_ID = "qwiklabs-gcp-04-3581b8483536"
BUCKET_NAME = "abovo-meme-sdr-assets-qwiklabs-gcp-04-3581b8483536"

db = firestore.Client(project=PROJECT_ID)
storage_client = storage.Client(project=PROJECT_ID)
genai_client = genai.Client(vertexai=True, project=PROJECT_ID, location="global")


def list_meme_templates() -> list[dict]:
    """Retrieves available meme templates from the Firestore database.

    Returns:
        A list of dictionaries representing meme templates, each containing
        template_id, name, theme, description, example_caption, and target_persona.
    """
    templates_ref = db.collection("meme_templates")
    docs = templates_ref.stream()
    templates = []
    for doc in docs:
        templates.append(doc.to_dict())
    return templates


def add_meme_template(
    template_id: str,
    name: str,
    theme: str,
    description: str,
    example_caption: str,
    target_persona: str,
) -> str:
    """Adds or updates a meme template format in the Firestore database.

    Args:
        template_id: Unique string identifier for the template (e.g., 'drake_hotline').
        name: Human-readable name of the meme template format.
        theme: Main theme or topic angle for the meme.
        description: Visual and narrative description of the meme layout.
        example_caption: Sample caption illustrating how to use the meme format.
        target_persona: Ideal buyer role or persona for this meme (e.g., 'CIO').

    Returns:
        A confirmation string indicating the meme template was saved.
    """
    doc_data = {
        "template_id": template_id,
        "name": name,
        "theme": theme,
        "description": description,
        "example_caption": example_caption,
        "target_persona": target_persona,
    }
    db.collection("meme_templates").document(template_id).set(doc_data)
    return f"Successfully saved meme template '{name}' ({template_id}) to Firestore."


def log_outreach_campaign(
    prospect_name: str,
    company_name: str,
    meme_template: str,
    message_text: str,
    meme_url: str = "",
) -> str:
    """Logs an outreach campaign effort sent to a prospect in the Firestore database.

    Args:
        prospect_name: Full name of the prospect.
        company_name: Name of the prospect's company.
        meme_template: ID or name of the meme template used.
        message_text: The outreach message text generated for the prospect.
        meme_url: Optional public URL of the generated meme image.

    Returns:
        A confirmation string with the logged campaign document ID.
    """
    timestamp = datetime.datetime.now(datetime.timezone.utc).isoformat()
    log_data = {
        "prospect_name": prospect_name,
        "company_name": company_name,
        "meme_template": meme_template,
        "message_text": message_text,
        "meme_url": meme_url,
        "timestamp": timestamp,
    }
    doc_ref = db.collection("outreach_campaigns").document()
    doc_ref.set(log_data)
    return f"Successfully logged outreach campaign for '{prospect_name}' at '{company_name}' (Doc ID: {doc_ref.id})."


def research_prospect_and_company(person_name: str, company_name: str) -> dict:
    """Performs live web research to find recent news, tech initiatives, and public details about a prospect and their company.

    Args:
        person_name: The full name of the prospect.
        company_name: The name of the company they work for.

    Returns:
        A dictionary containing live search result summaries for the person and company.
    """
    results = {"person_query": f"{person_name} {company_name}", "company_query": f"{company_name} IT engineering staffing digital transformation news", "snippets": []}
    
    try:
        ddgs = DDGS()
        company_results = ddgs.text(f"{company_name} IT digital transformation engineering software cloud", max_results=3)
        person_results = ddgs.text(f"{person_name} {company_name}", max_results=2)
        
        for item in company_results:
            results["snippets"].append({"source": item.get("title", ""), "body": item.get("body", "")})
        for item in person_results:
            results["snippets"].append({"source": item.get("title", ""), "body": item.get("body", "")})
    except Exception as e:
        results["snippets"].append({"source": "Search Error", "body": f"Search lookup failed: {str(e)}"})

    return results


def enrich_prospect_apollo(person_name: str, company_name: str) -> dict:
    """Enriches prospect data using Apollo.io API or structured profile match.

    Args:
        person_name: The name of the person to enrich.
        company_name: The company name.

    Returns:
        A dictionary containing enriched profile metrics (job title, senior executive level, company headcount tier, primary tech stack).
    """
    apollo_api_key = os.getenv("APOLLO_API_KEY")
    
    if apollo_api_key:
        import requests
        try:
            url = "https://api.apollo.io/v1/people/match"
            headers = {"Content-Type": "application/json", "Cache-Control": "no-cache"}
            payload = {
                "api_key": apollo_api_key,
                "first_name": person_name.split()[0] if person_name else "",
                "last_name": person_name.split()[-1] if len(person_name.split()) > 1 else "",
                "organization_name": company_name
            }
            res = requests.post(url, json=payload, headers=headers, timeout=5)
            if res.status_code == 200:
                data = res.json()
                person = data.get("person", {})
                return {
                    "source": "Apollo.io API (Live)",
                    "name": person.get("name", person_name),
                    "title": person.get("title", "IT / Engineering Leader"),
                    "company": company_name,
                    "linkedin_url": person.get("linkedin_url", ""),
                    "email": person.get("email", "contact@domain.com"),
                    "seniority": person.get("seniority", "Executive"),
                    "tech_stack": ["Software Engineering", "Cloud & DevOps", "Cybersecurity & AI", "Enterprise Systems"]
                }
        except Exception as e:
            pass

    # Fallback profile match if APOLLO_API_KEY is not configured yet
    return {
        "source": "Apollo.io Profile Match (Simulated - set APOLLO_API_KEY in .env for live API)",
        "name": person_name,
        "title": "Vice President / Director of IT & Engineering",
        "company": company_name,
        "seniority": "Senior Decision Maker",
        "company_tier": "Enterprise / Public Sector",
        "primary_tech_stack": ["Full-Stack Software Development", "Cloud Infrastructure & DevOps", "Cybersecurity", "Enterprise & Data Systems"],
        "recommended_pitch_angle": "Instant 48-hour IT staff augmentation across all engineering & technology roles vs 6-month legacy hiring"
    }



def generate_and_store_meme(template_id: str, top_text: str, bottom_text: str) -> dict:
    """Generates a visual meme image card with top and bottom captions overlaid, and uploads it to the public Cloud Storage bucket.

    Args:
        template_id: The ID or name of the meme template format (e.g., 'drake_hotline', 'distracted_bf').
        top_text: The caption or scenario for the top panel / rejection panel.
        bottom_text: The caption or scenario for the bottom panel / Ab Ovo approval panel.

    Returns:
        A dictionary containing template_id, generated meme_url (public HTTP link), and upload status.
    """
    # Create an image card canvas (800x600) with a dark stylish meme card background
    width, height = 800, 600
    img = Image.new("RGB", (width, height), color=(24, 28, 36))
    draw = ImageDraw.Draw(img)

    # Header Banner
    draw.rectangle([0, 0, width, 70], fill=(40, 44, 52))
    draw.text((30, 20), f"MEME TEMPLATE: {template_id.upper().replace('_', ' ')}", fill=(255, 215, 0))
    draw.text((500, 25), "AB OVO INC. IT STAFFING", fill=(180, 190, 200))

    # Top Panel (Rejection / Problem)
    draw.rectangle([30, 90, width - 30, 280], fill=(50, 30, 30), outline=(220, 80, 80), width=3)
    draw.text((50, 105), "❌ LEGACY RECRUITMENT / SLOW HIRING:", fill=(255, 120, 120))
    
    # Wrap top text
    words_top = top_text.split()
    top_lines = [" ".join(words_top[i:i+8]) for i in range(0, len(words_top), 8)]
    y_pos = 145
    for line in top_lines:
        draw.text((60, y_pos), line, fill=(240, 240, 240))
        y_pos += 30

    # Bottom Panel (Ab Ovo Solution / Approval)
    draw.rectangle([30, 310, width - 30, 500], fill=(30, 60, 40), outline=(80, 200, 120), width=3)
    draw.text((50, 325), "✅ AB OVO IT AUGMENTATION SOLUTION:", fill=(120, 255, 150))
    
    # Wrap bottom text
    words_bot = bottom_text.split()
    bot_lines = [" ".join(words_bot[i:i+8]) for i in range(0, len(words_bot), 8)]
    y_pos = 365
    for line in bot_lines:
        draw.text((60, y_pos), line, fill=(255, 255, 255))
        y_pos += 30

    # Footer
    draw.text((30, 530), "Ab Ovo Inc. | www.abovoinc.com | Enterprise & Gov IT Staff Augmentation", fill=(140, 150, 160))

    # Save image to in-memory bytes
    img_byte_arr = io.BytesIO()
    img.save(img_byte_arr, format="PNG")
    img_byte_arr.seek(0)

    filename = f"meme_{template_id}_{uuid.uuid4().hex[:8]}.png"

    # Upload to Cloud Storage
    bucket = storage_client.bucket(BUCKET_NAME)
    blob = bucket.blob(filename)
    blob.upload_from_file(img_byte_arr, content_type="image/png")

    public_url = f"https://storage.googleapis.com/{BUCKET_NAME}/{filename}"

    return {
        "status": "success",
        "template_id": template_id,
        "filename": filename,
        "public_meme_url": public_url,
        "top_caption": top_text,
        "bottom_caption": bottom_text
    }


def generate_ai_meme_image(
    prompt_description: str,
    tool_context: ToolContext,
) -> dict:
    """Generates an AI image for a meme or outreach campaign illustration using gemini-3.1-flash-lite-image in the global region.

    Saves the image as a session artifact for the Playground Artifacts panel, uploads the image bytes directly
    to public Cloud Storage, and returns its public https URL.

    Args:
        prompt_description: Detailed visual prompt description for the meme illustration.
        tool_context: ADK ToolContext injected automatically for saving session artifacts.

    Returns:
        A dictionary containing status, filename, and public_image_url.
    """
    full_prompt = f"A funny, high-quality corporate meme illustration for IT staff augmentation sales outreach: {prompt_description}"
    
    response = genai_client.models.generate_content(
        model="gemini-3.1-flash-lite-image",
        contents=full_prompt,
        config=types.GenerateContentConfig(
            response_modalities=["IMAGE"],
        ),
    )

    part = response.candidates[0].content.parts[0]
    image_bytes = part.inline_data.data
    mime_type = part.inline_data.mime_type or "image/jpeg"
    ext = "jpg" if "jpeg" in mime_type else "png"

    filename = f"ai_meme_{uuid.uuid4().hex[:8]}.{ext}"

    # 1. Save with tool_context.save_artifact so it shows up in Playground's Artifacts panel
    tool_context.save_artifact(filename=filename, artifact=part)

    # 2. Upload image bytes to public Cloud Storage bucket without writing to local file
    bucket = storage_client.bucket(BUCKET_NAME)
    blob = bucket.blob(filename)
    blob.upload_from_string(image_bytes, content_type=mime_type)

    public_url = f"https://storage.googleapis.com/{BUCKET_NAME}/{filename}"

    return {
        "status": "success",
        "filename": filename,
        "public_image_url": public_url,
        "prompt": prompt_description,
    }
