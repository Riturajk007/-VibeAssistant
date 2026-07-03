from typing import List, Optional
from pydantic import BaseModel, Field
from .base import BaseAgent
from core.state import AssistantState, PlanStep

class PlanResponse(BaseModel):
    steps: List[PlanStep]

class PlannerAgent(BaseAgent):
    def __init__(self, mcp_client):
        super().__init__(
            system_instruction="You are the Planner Agent. Break down the user request into actionable steps. If no tool is needed for a step, leave tool_to_use null."
        )
        self.mcp_client = mcp_client
        
    def create_plan(self, state: AssistantState) -> AssistantState:
        # Construct full conversation history
        history = ""
        for msg in state.messages:
            history += f"{msg.role.upper()}: {msg.content}\n"
            
        # Get available tools dynamically
        tools = self.mcp_client.get_available_tools()
        tools_desc = "\n".join([f"- {t['name']}: {t['description']}" for t in tools])
        
        prompt = f"Available Tools:\n{tools_desc}\n\nConversation History:\n{history}\n\nCreate a sequence of steps to fulfill the user's latest request."
        
        response_text = self.generate(prompt, response_schema=PlanResponse)
        
        try:
            from .base import extract_json
            clean_json = extract_json(response_text)
            plan_data = PlanResponse.model_validate_json(clean_json)
            state.current_plan = plan_data.steps
        except Exception as e:
            print(f"Planner parse error: {e}")
            print(f"Raw output: {response_text}")
            # Fallback plan
            state.current_plan = [PlanStep(step_id=1, description="Respond to the user context directly.", status="pending")]
            
        return state
