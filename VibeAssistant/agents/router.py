from typing import Literal
from pydantic import BaseModel, Field
from .base import BaseAgent
from core.state import AssistantState

class RouteDecision(BaseModel):
    route: Literal["direct_qa", "planning", "memory_update"] = Field(
        description="The route to take. direct_qa for simple questions, planning for actionable tasks/multi-step requests, memory_update if the user is just sharing a preference."
    )
    reasoning: str

class RouterAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            system_instruction="You are the Router Agent. Your job is to analyze the user's request and decide how to route it."
        )
        
    def route(self, state: AssistantState) -> AssistantState:
        # Construct full conversation history
        history = ""
        for msg in state.messages:
            history += f"{msg.role.upper()}: {msg.content}\n"
            
        prompt = f"Conversation History:\n{history}\nDetermine the best route for the latest user message."
        
        response_text = self.generate(prompt, response_schema=RouteDecision)
        
        try:
            from .base import extract_json
            clean_json = extract_json(response_text)
            decision = RouteDecision.model_validate_json(clean_json)
            state.routing_decision = decision.route
        except Exception as e:
            print(f"Router parse error: {e}")
            print(f"Raw output: {response_text}")
            state.routing_decision = "direct_qa" # Fallback
            
        return state
