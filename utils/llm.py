import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)
else:
    print("Warning: GEMINI_API_KEY not found in environment variables.")

def call_gemini(prompt: str, system_instruction: str = None, model_name: str = None) -> str:
    """
    Calls the Gemini API with the given prompt and system instruction.
    Tries multiple models if model_name is not provided or fails.
    """
    MODELS_TO_TRY = ["gemini-2.5-flash", "models/gemini-2.5-flash", "gemini-1.5-flash", "gemini-1.5-pro", "gemini-pro"]
    if model_name:
        MODELS_TO_TRY = [model_name] + MODELS_TO_TRY

    for model in MODELS_TO_TRY:
        try:
            # print(f"Trying model: {model}") # Debug
            gen_model = genai.GenerativeModel(model_name=model, system_instruction=system_instruction)
            response = gen_model.generate_content(prompt)
            return response.text
        except Exception as e:
            last_error = e
            continue
    
    return f"Error calling Gemini API (tried {MODELS_TO_TRY}): {last_error}"
