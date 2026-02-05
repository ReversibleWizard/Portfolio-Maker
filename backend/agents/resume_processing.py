# agents/resume_processing.py
import os
import json
import logging
from core import settings as core_settings
from anthropic import Anthropic

# Import your new local file parser
from .file_parser import convert_pdf_to_markdown

logger = logging.getLogger(__name__)

# Initialize the parsing client (we no longer need the Gemini client here)
anthropic_client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
resumes_collection = core_settings.mongo_db["processed_resumes"]

def _parse_markdown_to_json(markdown_text: str) -> dict:
    """Uses Claude 3.5 Sonnet to parse Markdown into structured JSON."""
    system_prompt = """
    You are an expert resume parser. Your task is to extract structured information from the following resume text (in Markdown format) and return it as a single, valid JSON object.
    The JSON structure should contain keys like: "name", "summary", "skills", "experience", "education", and "projects".
    Return only the JSON object.
    """
    try:
        response = anthropic_client.messages.create(
            model="claude-3-5-sonnet-20240620",
            max_tokens=4096,
            system=system_prompt,
            messages=[{"role": "user", "content": markdown_text}]
        )
        return json.loads(response.content[0].text)
    except Exception as e:
        logger.error(f"Failed to parse markdown to JSON: {e}")
        raise RuntimeError(f"Error during JSON parsing: {e}")

def process_resume_synchronously(file_path: str, user_id: str) -> dict:
    """
    Orchestrates the synchronous resume processing pipeline using on-server conversion.
    """
    # Step 1: Convert the resume file to Markdown ON THE SERVER
    if file_path.lower().endswith('.pdf'):
        markdown = convert_pdf_to_markdown(file_path)
    else:
        # You can add handlers for .docx or other file types here
        raise ValueError("Unsupported file type. This version only handles PDF files.")

    # Step 2: Parse the Markdown to structured JSON using an LLM
    parsed_json = _parse_markdown_to_json(markdown)

    # Step 3: Prepare the final result document
    output_data = {
        "markdown": markdown,
        "json": parsed_json
    }
    
    # Step 4: Save the result to MongoDB
    resumes_collection.update_one(
        {"user_id": user_id, "source_file": os.path.basename(file_path)},
        {"$set": {
            "user_id": user_id,
            "source_file": os.path.basename(file_path),
            "output": output_data
        }},
        upsert=True
    )

    return output_data