# agents/code_reviewer_agent.py
import os
from dotenv import load_dotenv
import json
from huggingface_hub import InferenceClient

load_dotenv()

# Initialize HuggingFace client
client = InferenceClient(token=os.getenv("HUGGING_FACE_HUB_TOKEN"))


def safe_json_parse(text: str) -> dict:
    """
    Attempts to parse an LLM JSON response.
    Cleans markdown fences and extracts pure JSON.
    Falls back to safe JSON if parsing fails.
    """

    # Remove markdown fences
    clean = (
        text.replace("```json", "")
            .replace("```", "")
            .strip()
    )

    # Attempt direct JSON parsing
    try:
        return json.loads(clean)
    except:
        # Try extracting JSON between first '{' and last '}'
        try:
            start = clean.index("{")
            end = clean.rindex("}") + 1
            candidate = clean[start:end]
            return json.loads(candidate)
        except:
            pass

    # Final fallback – pipeline must not break
    return {
        "issues": ["Failed to parse JSON output from model."],
        "improvements": [],
        "corrected_code": {},
        "raw_output": text
    }


def review_and_correct_code(code_files: dict, tech_stack: str = "html-css") -> dict:
    """
    Reviews and corrects code using a HuggingFace text-generation model.
    Always returns a safe JSON dictionary, never throws exceptions.
    """

    system_prompt = f"""
You are a world-class AI code reviewer.
Analyze the provided {tech_stack} code for bugs, issues, and improvements.

Return ONLY a JSON object with keys:
- "issues": list of strings
- "improvements": list of strings
- "corrected_code": object containing file-to-code mapping
"""

    user_prompt = f"Code files:\n{json.dumps(code_files, indent=2)}"

    try:
        hf_response = client.chat_completion(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            model="meta-llama/Llama-4-Scout-17B-16E-Instruct",
            max_tokens=4096,
        )

        # HuggingFace returns content differently depending on model
        if hasattr(hf_response, "choices"):
            text = hf_response.choices[0].message.content
        elif isinstance(hf_response, dict) and "generated_text" in hf_response:
            text = hf_response["generated_text"]
        elif isinstance(hf_response, list) and "generated_text" in hf_response[0]:
            text = hf_response[0]["generated_text"]
        else:
            text = str(hf_response)

        return safe_json_parse(text)

    except Exception as e:
        # HARD FAILSAFE – never break the pipeline
        return {
            "issues": [f"Model error: {str(e)}"],
            "improvements": [],
            "corrected_code": {},
            "raw_output": None
        }
