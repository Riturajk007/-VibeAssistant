from core.state import AssistantState
from core.orchestrator import VibeOrchestrator
import os

# We will let the user's .env handle the key. If it fails, our new robust agents should catch it gracefully!
from dotenv import load_dotenv
load_dotenv()

state = AssistantState()
state.add_message("user", "hey")

orchestrator = VibeOrchestrator()
result = orchestrator.process_request(state)

print(f"ROUTING DECISION: {result.routing_decision}")
print("--- PLAN ---")
for step in result.current_plan:
    print(f"STEP: {step.description} | TOOL: {step.tool_to_use} | RESULT: {step.result}")
print("------------")
print(f"FINAL RESPONSE: {result.final_response}")
