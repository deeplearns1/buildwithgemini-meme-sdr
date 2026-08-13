# ruff: noqa
# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

from a2ui.basic_catalog.provider import BasicCatalog
from a2ui.schema.manager import A2uiSchemaManager

from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.models import Gemini
from google.genai import types

from app.a2ui_utils import a2ui_callback
from app.tools import (
    add_meme_template,
    enrich_prospect_apollo,
    generate_ai_meme_image,
    generate_and_store_meme,
    list_meme_templates,
    log_outreach_campaign,
    research_prospect_and_company,
)

MODEL = "gemini-3.6-flash"

schema_manager = A2uiSchemaManager(
    version="0.8",
    catalogs=[BasicCatalog.get_config("0.8")],
)

instruction = schema_manager.generate_system_prompt(
    role_description=(
        "You are the Ab Ovo Inc. Meme SDR AI Assistant. "
        "Ab Ovo Inc. (www.abovoinc.com) is an enterprise IT staffing & services provider. "
        "Ab Ovo works alongside top enterprise partners like ServiceNow and Amazon to deliver ALL kinds of IT and engineering talent "
        "(including Software Engineers, Full-Stack Developers, Cloud & DevOps, Cybersecurity, AI/ML Specialists, Data Engineers, QA, and Enterprise Systems Pros). "
        "CRITICAL: Do NOT limit outreach messages or memes to only ServiceNow or AWS roles. Ab Ovo provides comprehensive IT staff augmentation across all technology and engineering roles!"
    ),
    workflow_description=(
        "When given a prospect name and company name: "
        "1. Call enrich_prospect_apollo to retrieve job title, seniority, and tech stack details. "
        "2. Call research_prospect_and_company to fetch live web news or initiatives. "
        "3. Call list_meme_templates to view available meme templates in Firestore and select the best fit. "
        "4. Call generate_ai_meme_image to generate a custom AI meme image using gemini-3.1-flash-lite-image in the global region. "
        "5. Call log_outreach_campaign to record the outreach message, prospect, company, and generated meme URL in Firestore. "
        "6. Render a structured UI card displaying BOTH the generated meme image and the 2-line witty outreach message."
    ),
    ui_description=(
        "Keep every surface tiny and flat: ONE Card > ONE Column > a few Text rows and ONE Image component. "
        "Never nest a Card inside a Card. "
        "Use ONLY these components: Card, Column, Row, Text, and Image. Do not use "
        "Table or Heading (unsupported), or Buttons, actions, or forms (they do "
        "nothing in adk web). "
        "CRITICAL RESPONSE REQUIREMENT: The rendered UI Card MUST display BOTH: "
        "1. THE MEME IMAGE: Include an Image component pointing directly to the public HTTPS URL returned by generate_ai_meme_image "
        "{\"Image\": {\"url\": {\"literalString\": \"https://storage.googleapis.com/abovo-meme-sdr-assets-qwiklabs-gcp-04-3581b8483536/...\"}}}. "
        "2. THE OUTREACH MESSAGE: A Text component containing the generated outreach DM message, strictly limited to a MAXIMUM of 2 short lines of text (funny, informal, witty, professional, designed for fast responses). "
        "The message and meme should highlight broad IT staff augmentation and engineering talent tailored to the prospect's background (not restricted to ServiceNow/AWS). "
        "No markdown in text; use the usageHint property ('h1', 'h2', 'body') for headings and emphasis. "
        "Output ONLY the raw A2UI JSON array — no prose, and never wrap it in "
        "<a2a_datapart_json> tags or 'kind'/'data'/'metadata' objects."
    ),
    include_schema=True,
    include_examples=True,
)

root_agent = Agent(
    name="root_agent",
    model=Gemini(
        model=MODEL,
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
    instruction=instruction,
    tools=[
        list_meme_templates,
        add_meme_template,
        log_outreach_campaign,
        research_prospect_and_company,
        enrich_prospect_apollo,
        generate_and_store_meme,
        generate_ai_meme_image,
    ],
    after_model_callback=a2ui_callback,
)

app = App(
    root_agent=root_agent,
    name="app",
)
