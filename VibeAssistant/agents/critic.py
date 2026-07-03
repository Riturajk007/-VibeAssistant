from .base import BaseAgent
from core.state import AssistantState

class CriticAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            system_instruction="You are the Critic Agent. Review the plan execution and context to formulate a clear, friendly, and concise final response to the user. Do not use JSON, just output the plain text response directly."
        )
        
    def generate_response(self, state: AssistantState) -> AssistantState:
        try:
            # Construct context from state safely
            plan_summary = ""
            if hasattr(state, 'current_plan') and state.current_plan:
                plan_summary = "\n".join([f"Step {s.step_id}: {s.description} -> Result: {s.result}" for s in state.current_plan])
            
            user_msg = "No message"
            if hasattr(state, 'messages') and state.messages:
                user_msg = state.messages[-1].content
                
            prefs = state.user_context.get('preferences', []) if hasattr(state, 'user_context') else []
            
            prompt = f"""
            User Request: {user_msg}
            
            Execution Results:
            {plan_summary}
            
            User Context (Preferences):
            {prefs}
            
            Generate a friendly, helpful final response to the user directly in plain text.
            """
            
            # Request plain text, completely bypassing JSON validation
            response_text = self.generate(prompt)
            
            if response_text and not response_text.startswith("Error:"):
                state.final_response = response_text.strip()
            else:
                state.final_response = "I processed your request, but I had trouble generating a final response. Let me know if you need anything else!"
                
        except Exception as e:
            print(f"CRITICAL Critic Error: {e}")
            state.final_response = "I hit an unexpected error while putting together my response, but I'm still here! How can I help?"
            
        return state
