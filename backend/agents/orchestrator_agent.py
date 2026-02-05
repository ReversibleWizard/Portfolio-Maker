# agents/orchestrator_agent.py
import requests
import json
from core import settings as core_settings

PROFILE_COMBINE_URL = "http://127.0.0.1:8000/api/agents/combine-profile/"
DESIGNER_URL        = "http://127.0.0.1:8000/api/agents/design-profile/"
CODING_URL          = "http://127.0.0.1:8000/api/agents/coding/"
REVIEW_URL          = "http://127.0.0.1:8000/api/agents/review/"

def call_agent(url, payload, auth_header, retries=3):
    headers = {"Authorization": auth_header}

    for _ in range(retries):
        response = requests.post(url, json=payload, headers=headers)
        if response.status_code == 200:
            return response.json()

        print("Agent returned:", response.status_code, response.text)

    raise RuntimeError(f"Agent failed after retries: {response.status_code} {response.text}")


def run_pipeline(user_id, template_choice, token):
    user_id = str(user_id)

    # 1️⃣ PROFILE COMBINER
    profile_data = call_agent(
        PROFILE_COMBINE_URL,
        {"user_id": user_id},
        token
    )

    # 2️⃣ DESIGNER
    design = call_agent(
        DESIGNER_URL,
        {"profile_data": profile_data, "template_choice": template_choice},
        token
    )

    # 3️⃣ CODE GENERATOR
    code = call_agent(
        CODING_URL,
        {"profile_data": profile_data, "design_instructions": design},
        token
    )

    # 4️⃣ REVIEW AGENT
    review = call_agent(
        REVIEW_URL,
        {"code_files": code},
        token
    )

    return {
        "profile": profile_data,
        "design": design,
        "code": code,
        "review": review
    }
