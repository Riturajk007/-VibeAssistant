import os
import json
from google import genai
from google.genai import types
from pydantic import BaseModel
import re

def extract_json(text: str) -> str:
    """Extracts JSON string from markdown code blocks if present."""
    match = re.search(r"```(?:json)?(.*?)```", text, re.DOTALL)
    if match:
        return match.group(1).strip()
    return text.strip()

class BaseAgent:
    def __init__(self, system_instruction: str):
        self.api_key = os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            # We'll mock the client or expect it to be set later
            pass
        self.client = genai.Client(api_key=self.api_key) if self.api_key else None
        self.system_instruction = system_instruction
        self.model_name = "gemini-2.5-flash" # Use flash for speed, pro for complex reasoning

    def generate(self, prompt: str, response_schema: type[BaseModel] = None, tools=None) -> str:
        """Generates a response from the LLM."""
        if not self.client:
            return "Error: GEMINI_API_KEY not set."
            
        config = types.GenerateContentConfig(
            system_instruction=self.system_instruction,
            temperature=0.2,
        )
        
        if response_schema:
            config.response_mime_type = "application/json"
            config.response_schema = response_schema
            
        if tools:
            config.tools = tools
            
        response = self.client.models.generate_content(
            model=self.model_name,
            contents=prompt,
            config=config
        )
        
        return response.text
