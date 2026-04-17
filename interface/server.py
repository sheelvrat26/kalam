from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import sys
import os
import traceback

# Add kalam root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env"))

from interface.cli import (
    get_client,
    apply_fields_to_profile,
    chat,
    explain_results,
    _llm_extract,
)
from interface.nlu import extract_profile_fields
from engine.matcher import match_and_format
from engine.field_impact import compute_field_impact, format_priority_hint, session_diagnostics
from engine.models import Profile
from interface.prompts import SYSTEM_PROMPT

app = FastAPI(title="Kalam API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

MINIMUM_FIELDS = {"age", "gender", "urban_rural", "occupation"}

BASIC_FIELDS = {"age", "gender", "urban_rural", "occupation", "state", "annual_income", "marital_status", "caste_category"}


class Message(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    message: str
    history: List[Message]
    fields: Dict[str, Any]

class ChatResponse(BaseModel):
    reply: str
    history: List[Message]
    fields: Dict[str, Any]
    ready: bool
    results: Optional[str] = None
    new_fields: Optional[Dict[str, Any]] = None
    impact: Optional[Dict[str, Any]] = None

client = get_client()


def _llm_fn(prompt):
    return _llm_extract(client, prompt)


def _format_known_fields(fields):
    if not fields:
        return "None yet"
    return ", ".join(f"{k}={v}" for k, v in sorted(fields.items()))


@app.post("/api/chat", response_model=ChatResponse)
async def api_chat(req: ChatRequest):
    try:
        # Initialize chat — hardcoded greeting only, no LLM call
        if not req.history and not req.message:
            greeting = (
                "Namaste! Main **Kalam** hoon. Main aapke liye sahi sarkari yojanaein dhundh ke dunga.\n\n"
                "Apne baare mein bataiye — umar, gender, gaon ya sheher, state, kaam, income, "
                "shaadi-shuda ya nahi, category (General/OBC/SC/ST). Ek saath ya thoda thoda, jaisa aapko aasaan lage."
            )
            return ChatResponse(
                reply=greeting,
                history=[Message(role="model", content=greeting)],
                fields={},
                ready=False,
            )

        # --- Extract fields from user message via LLM ---
        all_fields = req.fields.copy()
        new_fields = {}

        if req.message:
            new_fields = extract_profile_fields(req.message, all_fields, _llm_fn)
            all_fields.update(new_fields)

        missing_basics = BASIC_FIELDS - set(all_fields.keys())

        # Recovery pass: if basic fields are still missing, re-scan the full
        # user-message history. Signals from earlier turns that the per-message
        # extractor missed (ambiguous phrasing, multi-field utterances) can get
        # caught here. Without this, a missed extraction is permanent and Kalam
        # keeps re-asking the same question.
        if missing_basics and req.history:
            prior_user_text = "\n".join(
                m.content for m in req.history if m.role == "user"
            ).strip()
            if prior_user_text:
                recovered = extract_profile_fields(prior_user_text, all_fields, _llm_fn)
                if recovered:
                    new_fields.update(recovered)
                    all_fields.update(recovered)
                    missing_basics = BASIC_FIELDS - set(all_fields.keys())

        have_basics = BASIC_FIELDS.issubset(all_fields.keys())
        is_ready = MINIMUM_FIELDS.issubset(all_fields.keys())

        # --- Generate reply via LLM ---
        results = None
        impact = compute_field_impact(all_fields)
        priority_hint = format_priority_hint(impact)
        fields_summary = _format_known_fields(all_fields)

        # Force results check
        if req.message and req.message.lower() in ("check", "results", "dikha do", "batao"):
            profile = apply_fields_to_profile(Profile(), all_fields)
            results_text = match_and_format(profile)
            updated_history = list(req.history)
            updated_history.append(Message(role="user", content=req.message))
            history_dicts = [m.model_dump() for m in updated_history]
            results = explain_results(client, results_text, history_dicts)
            reply = "Yeh rahe aapke results!"
            updated_history.append(Message(role="model", content=reply))
        else:
            # Build context for the LLM — full history, no truncation
            missing_str = ", ".join(sorted(missing_basics)) if missing_basics else "none"
            context_msg = (
                f"[SYSTEM: Extracted fields so far: {fields_summary}\n"
                f"Missing basic fields: {missing_str}\n"
                f"PRIORITY ANALYSIS:\n{priority_hint}]\n\n"
                f"User said: {req.message}"
            )

            conversation = [msg.model_dump() for msg in req.history]
            if req.message:
                conversation.append({"role": "user", "content": context_msg})

            reply = chat(client, SYSTEM_PROMPT, conversation)

            updated_history = list(req.history)
            if req.message:
                updated_history.append(Message(role="user", content=req.message))
            updated_history.append(Message(role="model", content=reply))

        # Slim impact for frontend
        impact_summary = {
            "current": impact["current_results"],
            "top_fields": [
                {"field": f, "score": s, "schemes": schemes, "question": q}
                for f, s, schemes, q in impact["priority_fields"][:5]
            ],
        } if impact.get("priority_fields") else None

        return ChatResponse(
            reply=reply,
            history=updated_history,
            fields=all_fields,
            ready=is_ready,
            results=results,
            new_fields=new_fields if new_fields else None,
            impact=impact_summary,
        )
    except Exception as e:
        traceback.print_exc()
        error_msg = str(e)
        if "503" in error_msg or "UNAVAILABLE" in error_msg:
            error_msg = "The AI service is temporarily overloaded. Please try again in a few seconds."
        elif "429" in error_msg or "RESOURCE_EXHAUSTED" in error_msg:
            error_msg = "Rate limit reached. Please wait a moment and try again."
        else:
            error_msg = f"Something went wrong: {error_msg}"
        return JSONResponse(
            status_code=503,
            content={"reply": error_msg, "history": [m.model_dump() for m in req.history], "fields": req.fields, "ready": False, "results": None}
        )


@app.post("/api/diagnostics")
async def api_diagnostics(req: ChatRequest):
    """Post-session diagnostics endpoint."""
    diag = session_diagnostics(req.fields)
    return diag


# Mount frontend
web_dir = os.path.join(os.path.dirname(__file__), "web")
os.makedirs(web_dir, exist_ok=True)
app.mount("/", StaticFiles(directory=web_dir, html=True), name="web")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("interface.server:app", host="0.0.0.0", port=8000, reload=True)
