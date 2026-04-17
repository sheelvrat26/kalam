#!/usr/bin/env python3
"""Kalam — Conversational scheme eligibility checker with Hinglish NLU pipeline."""

import json
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env"))

from google import genai
import anthropic
import openai
from engine.models import Profile
from engine.matcher import match_profile, match_and_format
from engine.field_impact import compute_field_impact, format_priority_hint, session_diagnostics
from interface.prompts import SYSTEM_PROMPT, EXPLANATION_PROMPT
from interface.nlu import extract_profile_fields

# Minimum fields before running the matcher has any value
MINIMUM_FIELDS = {"age", "gender", "urban_rural", "occupation"}


def get_client():
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY not set. Add it to .env")
    return genai.Client(api_key=api_key)


def _get_github_client():
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        return None
    return openai.OpenAI(base_url="https://models.github.ai/inference", api_key=token)


def _get_anthropic_client():
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        return None
    return anthropic.Anthropic(api_key=api_key)


def _github_chat(client, system_prompt, history):
    """Fallback: send conversation via GitHub Models."""
    messages = [{"role": "system", "content": system_prompt}]
    for msg in history:
        role = "user" if msg["role"] == "user" else "assistant"
        messages.append({"role": role, "content": msg["content"]})
    response = client.chat.completions.create(
        model="openai/gpt-4o-mini",
        messages=messages,
        max_tokens=600,
        temperature=0.7,
    )
    return response.choices[0].message.content


def _github_extract(client, prompt):
    """Fallback: single-shot extraction via GitHub Models."""
    response = client.chat.completions.create(
        model="openai/gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=300,
        temperature=0.1,
    )
    return response.choices[0].message.content


def _anthropic_chat(client, system_prompt, history):
    """Fallback: send conversation to Claude."""
    messages = []
    for msg in history:
        role = "user" if msg["role"] == "user" else "assistant"
        messages.append({"role": role, "content": msg["content"]})
    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        system=system_prompt,
        messages=messages,
        max_tokens=600,
        temperature=0.7,
    )
    return response.content[0].text


def _anthropic_extract(client, prompt):
    """Fallback: single-shot extraction via Claude."""
    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=300,
        temperature=0.1,
    )
    return response.content[0].text


def _fallback_chat(system_prompt, history):
    """Try GitHub Models, then Anthropic."""
    gh = _get_github_client()
    if gh:
        try:
            return _github_chat(gh, system_prompt, history)
        except Exception:
            pass
    anth = _get_anthropic_client()
    if anth:
        return _anthropic_chat(anth, system_prompt, history)
    raise RuntimeError("All LLM providers failed (Gemini, GitHub Models, Anthropic)")


def _fallback_extract(prompt):
    """Try GitHub Models, then Anthropic."""
    gh = _get_github_client()
    if gh:
        try:
            return _github_extract(gh, prompt)
        except Exception:
            pass
    anth = _get_anthropic_client()
    if anth:
        return _anthropic_extract(anth, prompt)
    raise RuntimeError("All LLM providers failed (Gemini, GitHub Models, Anthropic)")


def chat(client, system_prompt, history):
    """Gemini -> GitHub Models -> Anthropic."""
    try:
        contents = []
        for msg in history:
            role = "user" if msg["role"] == "user" else "model"
            contents.append(genai.types.Content(
                role=role,
                parts=[genai.types.Part(text=msg["content"])],
            ))
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=contents,
            config=genai.types.GenerateContentConfig(
                system_instruction=system_prompt,
                max_output_tokens=600,
                temperature=0.7,
            ),
        )
        return response.text
    except Exception:
        return _fallback_chat(system_prompt, history)


def _llm_extract(client, prompt):
    """Gemini -> GitHub Models -> Anthropic."""
    try:
        contents = [genai.types.Content(
            role="user",
            parts=[genai.types.Part(text=prompt)],
        )]
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=contents,
            config=genai.types.GenerateContentConfig(
                max_output_tokens=300,
                temperature=0.1,
            ),
        )
        return response.text
    except Exception:
        return _fallback_extract(prompt)


def apply_fields_to_profile(profile: Profile, fields: dict) -> Profile:
    """Update profile with extracted fields."""
    valid_fields = {f.name for f in profile.__dataclass_fields__.values()}
    for key, value in fields.items():
        if key in valid_fields and value is not None:
            setattr(profile, key, value)
    return profile


def explain_results(client, results_text, conversation_history):
    """Use Gemini to explain results in user's language."""
    history = [
        {"role": "user", "content": (
            f"Here is the conversation so far for language context:\n"
            f"{json.dumps(conversation_history[-4:], ensure_ascii=False)}\n\n"
            f"Here are the eligibility results to explain:\n\n{results_text}"
        )}
    ]
    return chat(client, EXPLANATION_PROMPT, history)


def _format_known_fields(fields):
    """Show what we've extracted so far in a compact format."""
    if not fields:
        return "None yet"
    return ", ".join(f"{k}={v}" for k, v in sorted(fields.items()))


def main():
    client = get_client()
    conversation = []
    all_fields = {}

    # LLM extraction function for Stage 3 of NLU pipeline
    def llm_fn(prompt):
        return _llm_extract(client, prompt)

    print("\n" + "=" * 60)
    print("  KALAM - Government Scheme Eligibility Checker")
    print("  Apni jaankari batayein, hum aapke liye schemes dhundhenge")
    print("=" * 60 + "\n")

    # Initial greeting — hardcoded to save an LLM call
    greeting = (
        "Namaste! Main Kalam hoon — aapko sarkari yojanaon mein eligible hain ya nahi, "
        "yeh pata lagane mein madad karunga.\n\n"
        "Shuru karte hain! Mujhe bataiye:\n"
        "1. Aapki umar kitni hai?\n"
        "2. Aap kahan rehte hain — gaon ya sheher?\n"
        "3. Aap kya kaam karte hain?"
    )
    print(f"Kalam: {greeting}\n")
    conversation.append({"role": "model", "content": greeting})

    ready_announced = False

    while True:
        try:
            user_input = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n\nDhanyavaad! Agar aur madad chahiye toh dubara aayein.")
            break

        if not user_input:
            continue

        if user_input.lower() in ("quit", "exit", "bye", "q"):
            # Print session diagnostics
            if all_fields:
                diag = session_diagnostics(all_fields)
                print(f"\n--- Session Summary ---")
                print(f"Fields collected: {diag['fields_collected_count']}")
                print(f"Fields missed: {diag['fields_missed_count']}")
                if diag['improvement_opportunities'][:3]:
                    print(f"Top missed opportunities:")
                    for opp in diag['improvement_opportunities'][:3]:
                        print(f"  - {opp['field']}: would help {len(opp['would_help'])} schemes")
            print("\nDhanyavaad! Agar aur madad chahiye toh dubara aayein.")
            break

        # Force check command
        if user_input.lower() in ("check", "results", "dikha do", "batao", "haan", "yes", "ha"):
            if user_input.lower() in ("haan", "yes", "ha") and not ready_announced:
                pass  # not a check command if we haven't announced readiness
            else:
                print("\n  Checking eligibility with available information...\n")
                profile = apply_fields_to_profile(Profile(), all_fields)
                results_text = match_and_format(profile)
                explanation = explain_results(client, results_text, conversation)
                print(f"Kalam: {explanation}\n")

                # Show what more info could help
                impact = compute_field_impact(all_fields)
                if impact["priority_fields"]:
                    top = impact["priority_fields"][0]
                    print(f"  [Tip: answering about '{top[0]}' could unlock {len(top[2])} more schemes]\n")

                print("(Aur jaankari dena chahein toh batayein, ya 'quit' type karein)\n")
                ready_announced = False
                continue

        # --- NLU Pipeline: extract fields from user input ---
        new_fields = extract_profile_fields(user_input, all_fields, llm_fn)
        all_fields.update(new_fields)

        if new_fields:
            print(f"\n  [Extracted: {', '.join(f'{k}={v}' for k, v in new_fields.items())}]")

        # --- Field impact analysis: what should we ask next? ---
        impact = compute_field_impact(all_fields)
        priority_hint = format_priority_hint(impact)

        # --- Conversational layer: ask follow-up questions ---
        conversation.append({"role": "user", "content": user_input})

        fields_summary = _format_known_fields(all_fields)

        context_msg = (
            f"[SYSTEM: Extracted fields: {fields_summary}\n\n"
            f"PRIORITY ANALYSIS:\n{priority_hint}]\n\n"
            f"User said: {user_input}"
        )

        messages = [{"role": "user", "content": "Start the conversation. Greet me and ask for my basic information."}]
        for msg in conversation[:-1]:
            messages.append(msg)
        messages.append({"role": "user", "content": context_msg})

        reply = chat(client, SYSTEM_PROMPT, messages)
        conversation.append({"role": "model", "content": reply})
        print(f"\nKalam: {reply}\n")

        # Check readiness
        current = impact["current_results"]
        has_minimum = MINIMUM_FIELDS.issubset(all_fields.keys())
        if has_minimum and not ready_announced:
            print(f"  [{current['eligible']} eligible, {current['likely']} likely, "
                  f"{current['insufficient']} need more info — type 'check' or keep adding details]\n")
            ready_announced = True


if __name__ == "__main__":
    main()
