from core.state import AssistantState
from core.mcp_client import MCPClientManager
from agents.router import RouterAgent
from agents.planner import PlannerAgent
from agents.executor import ExecutorAgent
from agents.memory import MemoryAgent
from agents.critic import CriticAgent

class VibeOrchestrator:
    def __init__(self):
        self.mcp_client = MCPClientManager()
        self.router = RouterAgent()
        self.planner = PlannerAgent(self.mcp_client)
        self.executor = ExecutorAgent(self.mcp_client)
        self.memory = MemoryAgent()
        self.critic = CriticAgent()
        
    def process_request(self, state: AssistantState) -> AssistantState:
        # Load global context (preferences)
        state.user_context['preferences'] = self.memory.get_all_preferences()
        
        # 1. Update Memory asynchronously or at start
        state = self.memory.update_memory(state)
        
        # 2. Route Request
        state = self.router.route(state)
        
        if state.routing_decision in ["planning", "direct_qa"]:
            # Even for direct_qa, planning a single step helps use tools if necessary.
            # 3. Plan
            state = self.planner.create_plan(state)
            
            # 4. Execute
            state = self.executor.execute_plan(state)
            
            # 5. Critic (Final Output Generation)
            state = self.critic.generate_response(state)
            
        elif state.routing_decision == "memory_update":
            state.final_response = "Got it, I'll remember that!"
        
        else:
            state.final_response = "I'm not sure how to handle that."
            
        return state
