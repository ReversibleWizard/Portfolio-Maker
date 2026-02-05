# agents/code_generator_agent.py
import os
from dotenv import load_dotenv
import json
from openai import OpenAI

load_dotenv()
# Initialize the client at the module level using os.getenv, consistent with your other agents
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def generate_portfolio_code(profile_data: dict, design_instructions: dict, tech_stack: str = "html-css") -> dict:
    """
    Generates portfolio website code using an OpenAI model.

    Args:
        profile_data (dict): Combined user profile from the combiner agent.
        design_instructions (dict): Template/design details from the designer agent.
        tech_stack (str): The technology stack to be used (e.g., "html-css", "react").

    Returns:
        dict: A dictionary where keys are filenames (e.g., "index.html") and values are the code content.
    """
    system_prompt = f"""
    You are an expert coding agent that generates clean, production-ready code for a developer portfolio website based on provided data.
    - The target technology stack is: {tech_stack}.
    - Follow best practices, including responsive design, clean file structure, and commented code.
    - Your entire response must be a single, valid JSON object.
    - The JSON object should have a single top-level key: "code_files".
    - The value of "code_files" should be another object where each key is a filename (e.g., "index.html", "style.css") and the value is the complete code for that file as a string.
    - Example format: {{"code_files": {{"index.html": "<html>...", "style.css": "body {{...}}"}} }}
    """

    user_prompt = f"""
    Please generate the portfolio code based on the following details:

    --- USER PROFILE DATA ---
    {json.dumps(profile_data, indent=2)}

    --- DESIGN INSTRUCTIONS ---
    {json.dumps(design_instructions, indent=2)}
    """

    try:
        response = client.chat.completions.create(
            # Using a valid, powerful model. "gpt-5" is not yet available.
            model="gpt-5",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            # Enforce JSON output for reliability
            response_format={"type": "json_object"}
        )

        # Correctly parse the JSON content from the response string
        response_text = response.choices[0].message.content
        print("Raw LLM Response:", response_text)
        code_data = json.loads(response_text)
        print("Parsed Code Data:", code_data)
        
        # Safely extract the code files from the parsed JSON
        return code_data.get("code_files", {})

    except json.JSONDecodeError:
        print("\n\n======= RAW LLM OUTPUT (INVALID JSON) =======")
        print(response.choices[0].message.content)
        print("=============================================\n\n")

        raise ValueError("The LLM did not return valid JSON. Check console log above.")
    except Exception as e:
        raise RuntimeError(f"An error occurred while calling the OpenAI API: {e}")