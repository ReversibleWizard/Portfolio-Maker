import os
from dotenv import load_dotenv
from pymongo import MongoClient
import google.generativeai as genai

load_dotenv()

# Setup Gemini Pro 2.5
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

# Mongo connection (already configured in settings)
from core import settings as core_settings
chat_collection = core_settings.mongo_db["chat_sessions"]

MODEL_NAME = "gemini-2.5-pro"

def handle_chat(user_id: str, user_message: str):
    """
    Chat agent using Gemini Pro 1.5 latest.
    Keeps history in MongoDB per user.
    """

    # Load existing session history (if any)
    session = chat_collection.find_one({"user_id": user_id})
    history = session.get("history", []) if session else []

    # Append user message to history
    history.append({"role": "user", "content": user_message})

    # Build input for Gemini
    prompt_parts = []
    for h in history:
        prompt_parts.append(f"{h['role'].capitalize()}: {h['content']}")

    prompt_text = "\n".join(prompt_parts)

    # Call Gemini
    model = genai.GenerativeModel(MODEL_NAME)
    response = model.generate_content(prompt_text)

    reply = response.text.strip()

    # Append agent response to history
    history.append({"role": "assistant", "content": reply})

    # Save back to Mongo
    chat_collection.update_one(
        {"user_id": user_id},
        {"$set": {"history": history}},
        upsert=True
    )

    return reply
