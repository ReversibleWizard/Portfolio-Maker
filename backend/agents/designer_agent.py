# backend/agents/designer_agent.py
import os
from dotenv import load_dotenv
import json
from anthropic import Anthropic

load_dotenv()
# Initialize the client once when the module is loaded
client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

def extract_json(text: str) -> str:
    """Strip markdown code fences if present."""
    text = text.strip()

    if text.startswith("```"):
        # Remove leading ```
        text = text.split("```")[1]
        # Remove json language tag if exists
        text = text.lstrip("json").strip()
        # Remove trailing ```
        if "```" in text:
            text = text.split("```")[0].strip()

    return text

def generate_design_spec(profile_data: dict, template: str = "modern") -> dict:
    """
    Generates a portfolio design specification using an AI model.
    
    Args:
        profile_data: The combined user profile data.
        template: The name of the design template to use (e.g., 'modern', 'minimalist').

    Returns:
        A dictionary containing the design specification.
    """
    system_prompt = f"""
    You are a world-class portfolio website designer.
    Generate a detailed design specification in STRICT JSON.

    RULES:
    - Output ONLY pure JSON.
    - NO code blocks, NO markdown.
    - NO extra explanations.
    - Must parse successfully into json.loads().
    - If unsure, return {{}}

    Required Keys:
    - layout
    - color_palette
    - typography
    - sections (list)
    - overall_style_notes
    """

    user_prompt = f"Here is the user's profile data:\n{json.dumps(profile_data, indent=2)}"

    try:
        response = client.messages.create(
            # Using a more recent and powerful model, adjust if needed
            model="claude-sonnet-4-5",
            max_tokens=4096,
            system=system_prompt,
            messages=[
                {"role": "user", "content": user_prompt}
            ]
        )
        design_spec_str = response.content[0].text
        clean = extract_json(design_spec_str)
        print(response)
        print('--------------------------')
        print(clean)
        return json.loads(clean)
    except json.JSONDecodeError:
        raise ValueError("Failed to parse JSON design specification from the AI model.")
    except Exception as e:
        raise RuntimeError(f"An error occurred while calling the Anthropic API: {e}")