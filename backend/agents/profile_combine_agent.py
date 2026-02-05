# backend/agents/profile_combine_agent.py
import os
from dotenv import load_dotenv
import openai
import json
from core import settings as core_settings

load_dotenv()
# Load OpenAI API key from environment
openai.api_key = os.getenv("OPENAI_API_KEY")

# Use the existing MongoDB connection
linkedin_collection = core_settings.mongo_db["linkedin_profiles"]
github_collection = core_settings.mongo_db["github_profiles"]
leetcode_collection = core_settings.mongo_db["leetcode_profiles"]

def profile_data_combiner(user_id: str):
    """
    Profile Data Combiner Agent
    - Fetches raw user data from various MongoDB collections.
    - Calls an LLM to enrich and structure the profile.
    - Returns a Python dictionary ready for the Designer Agent.
    """
    user_id = str(user_id)
    # 1. Fetch user data from MongoDB
    linkedin_data = linkedin_collection.find_one({"user_id": user_id}, {"_id": 0})
    github_data = github_collection.find_one({"user_id": user_id}, {"_id": 0})
    leetcode_data = leetcode_collection.find_one({"user_id": user_id}, {"_id": 0})

    # print(linkedin_data)
    # print(linkedin_collection.database.list_collection_names())

    # print(github_data)
    # print(leetcode_data)    

    raw_data = {
        "linkedin": linkedin_data.get("data") if linkedin_data else None,
        "github": github_data.get("data") if github_data else None,
        "leetcode": leetcode_data.get("data") if leetcode_data else None,
    }

    if not any(raw_data.values()):
        raise ValueError("No social media data found for this user. Please fetch it first.")

    # 2. System prompt to guide the LLM
    system_prompt = """
    You are the "Profile Data Combiner Agent". Your job is to take raw, structured data from different social media profiles (LinkedIn, GitHub, LeetCode) and synthesize them into a single, cohesive, and enriched professional profile.

    Your tasks are to:
    - Consolidate information, removing redundancy (e.g., use the name from LinkedIn as the primary name).
    - Infer skills, strengths, and a professional summary from the combined data.
    - Organize the output into a clean, structured JSON object.
    - Create new useful sections like "key_skills", "professional_summary", "career_goals", and "project_highlights".

    The final output must be a single, valid JSON object and nothing else.
    """

    user_prompt = f"Here is the raw user data:\n{json.dumps(raw_data, indent=2)}\n\nGenerate the enriched and structured JSON profile."

    # 3. Call OpenAI API
    response = openai.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        temperature=0.5,
        response_format={"type": "json_object"} # Use JSON mode for reliability
    )

    structured_profile_str = response.choices[0].message.content
    
    # 4. Return the structured profile as a Python dictionary
    try:
        return json.loads(structured_profile_str)
    except json.JSONDecodeError:
        raise ValueError("Failed to parse JSON response from OpenAI.")