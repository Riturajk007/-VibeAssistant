import sqlite3
import json
from typing import List, Dict, Any
from pydantic import BaseModel
from .base import BaseAgent
from core.state import AssistantState

class PreferenceExtraction(BaseModel):
    extracted_preferences: List[str]

class MemoryAgent(BaseAgent):
    def __init__(self, db_path="data/memory.db"):
        super().__init__(
            system_instruction="You are the Memory Agent. Analyze conversations to extract user preferences, habits, and important facts to remember."
        )
        self.db_path = db_path
        self._init_db()
        
    def _init_db(self):
        import os
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute('''CREATE TABLE IF NOT EXISTS preferences
                     (id INTEGER PRIMARY KEY, preference TEXT)''')
        conn.commit()
        conn.close()

    def update_memory(self, state: AssistantState) -> AssistantState:
        user_message = state.messages[-1].content if state.messages else ""
        
        prompt = f"User said: {user_message}\n\nExtract any new, distinct preferences or facts about the user."
        response_text = self.generate(prompt, response_schema=PreferenceExtraction)
        
        try:
            from .base import extract_json
            clean_json = extract_json(response_text)
            prefs = PreferenceExtraction.model_validate_json(clean_json)
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            for p in prefs.extracted_preferences:
                c.execute("INSERT INTO preferences (preference) VALUES (?)", (p,))
            conn.commit()
            conn.close()
            state.user_context['recent_extracted'] = prefs.extracted_preferences
        except Exception as e:
            print(f"Memory parse error: {e}")
            print(f"Raw output: {response_text}")
            
        return state

    def get_all_preferences(self) -> List[str]:
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute("SELECT preference FROM preferences")
        rows = c.fetchall()
        conn.close()
        return [row[0] for row in rows]
