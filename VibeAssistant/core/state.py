from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional

class Message(BaseModel):
    role: str # 'user', 'assistant', 'system'
    content: str

class PlanStep(BaseModel):
    step_id: int
    description: str
    tool_to_use: Optional[str] = None
    status: str = "pending" # 'pending', 'in_progress', 'completed', 'failed'
    result: Optional[str] = None

class AssistantState(BaseModel):
    messages: List[Message] = Field(default_factory=list)
    current_plan: List[PlanStep] = Field(default_factory=list)
    user_context: Dict[str, Any] = Field(default_factory=dict)
    final_response: Optional[str] = None
    routing_decision: Optional[str] = None

    def add_message(self, role: str, content: str):
        self.messages.append(Message(role=role, content=content))
