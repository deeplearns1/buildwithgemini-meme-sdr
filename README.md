# 🚀 Ab Ovo Meme SDR Agent

**One-liner:** A conversational sales outreach agent that helps **Ab Ovo Inc.** ([www.abovoinc.com](https://www.abovoinc.com)) SDRs research prospective IT/Enterprise buyers by name and company, then generate witty, personalized 2-line LinkedIn DMs paired with custom AI-generated memes.

Ab Ovo Inc. works alongside enterprise partners like ServiceNow and Amazon to deliver all kinds of IT and engineering talent (Software Engineers, Cloud & DevOps, Cybersecurity, AI/ML, Data Engineers, Enterprise Systems, QA, and IT Leaders).

---

## 🌟 Key Features

* **Live Prospect & Company Research:** Combines live web search and Apollo.io API integration to fetch decision-maker titles, company news, tech stacks, and seniority levels.
* **Short, High-Conversion DMs:** Formulates 2-line informal yet professional outreach messages designed to get fast responses from busy engineering leaders.
* **Multimodal AI Meme Generation:** Synthesizes custom B2B meme graphics incorporating prospect/company context onto trending meme formats using Google's latest image generation models.
* **Interactive A2UI Card UI:** Renders rich card layouts natively in both the ADK Web Playground and the custom Cloud Run chat interface.
* **Campaign History & Analytics Audit:** Automatically logs outreach records and generated meme URLs to a central database.

---

## ☁️ Google Cloud Tools & Architecture

This project leverages a comprehensive suite of Google Cloud Platform (GCP) and Vertex AI services:

| Google Cloud Tool | Usage in Project |
| :--- | :--- |
| **Vertex AI Memory Bank** | Cross-session long-term memory persisting prospect outreach history, campaign style preferences, and successful meme formats across conversations. |
| **Firestore Native** | Managed NoSQL database storing curated B2B meme template catalogs (`meme_templates` collection) and outreach campaign logs (`outreach_campaigns` collection). |
| **Cloud Storage (GCS)** | Public asset bucket (`gs://abovo-meme-sdr-assets-...`) hosting generated meme PNG/JPEG images with public HTTPS URLs for web rendering. |
| **Vertex AI RAG Engine** | Retrieval-Augmented Generation grounding outreach messages on Ab Ovo's official IT talent capabilities and service offerings. |
| **Gemini 3.1 Flash Lite Image Generation** | Multimodal AI image generation model (`gemini-3.1-flash-lite-image` in global region) used to synthesize custom meme visuals on the fly. |
| **A2UI Protocol & Cloud Run** | Agent-to-User Interface (A2UI v0.8) card schemas served over an A2A FastAPI proxy deployed on **Google Cloud Run**. |
| **Vertex AI Agent Engine (Agent Runtime)** | Fully managed, serverless agent hosting environment running the ADK Python backend. |

---

## 🏗️ Project Architecture & Structure

```
ab-ovo-meme-sdr/
├── app/                         # Core ADK agent code
│   ├── agent.py                 # System instructions, A2UI callback, and agent orchestration
│   ├── tools.py                 # Firestore, Cloud Storage, Gemini image gen, Apollo & search tools
│   └── a2ui_utils.py            # A2UI card catalog schema manager
├── frontend/                    # Custom 8-bit retro arcade chat frontend
│   ├── main.py                  # FastAPI proxy server connecting browser to Agent Runtime via A2A
│   ├── Dockerfile               # Container definition for Cloud Run deployment
│   └── static/index.html        # Single-page chat interface with built-in A2UI card renderer
├── seed_firestore.py           # Firestore database seeder for meme templates
├── pyproject.toml               # Python dependencies and project settings
├── deployment_metadata.json     # Agent Runtime resource metadata
└── README.md                    # Project documentation
```

---

## 🚦 Quick Start & Local Development

### 1. Install Dependencies
```bash
uv pip install -r pyproject.toml
```

### 2. Seed Firestore Database
```bash
python seed_firestore.py
```

### 3. Run Local ADK Playground
```bash
uv run adk web . --host 127.0.0.1 --port 8081 --allow_origins '*' --reload_agents
```
Access the Playground at **[http://localhost:8081](http://localhost:8081)**.

### 4. Run Local 8-Bit Chat Frontend
```bash
cd frontend
export AGENT_ENGINE_RESOURCE_NAME="projects/<PROJECT_NUMBER>/locations/us-east1/reasoningEngines/<REASONING_ENGINE_ID>"
export AGENT_DIRECTORY="app"
export PORT=8080
uv run python main.py
```
Access the custom chat UI at **[http://localhost:8080](http://localhost:8080)**.

---

## 🚀 Deployment

### Deploy Agent Engine (Agent Runtime)
```bash
agents-cli deploy --project <PROJECT_ID> --region us-east1
```

### Deploy Frontend to Cloud Run
```bash
cd frontend
gcloud run deploy ab-ovo-meme-sdr-frontend \
  --source . \
  --region us-east1 \
  --allow-unauthenticated \
  --set-env-vars AGENT_ENGINE_RESOURCE_NAME="<REASONING_ENGINE_RESOURCE_NAME>",AGENT_DIRECTORY="app"
```

---

## 🧪 Sample Prompt

> *"Generate an outreach message and meme for Jane Doe, VP of Engineering at Amazon, highlighting Ab Ovo's full-spectrum IT staff augmentation services."*
