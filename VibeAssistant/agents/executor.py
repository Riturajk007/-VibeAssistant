from typing import Dict, Any
from pydantic import BaseModel
from .base import BaseAgent
from core.state import AssistantState
from core.mcp_client import MCPClientManager

class ToolCallRequest(BaseModel):
    arguments: Dict[str, Any]

class ExecutorAgent(BaseAgent):
    def __init__(self, mcp_client: MCPClientManager):
        super().__init__(
            system_instruction="You are the Executor Agent. Given a tool name and the context, output the JSON arguments required to run the tool."
        )
        self.mcp_client = mcp_client
        
    def execute_plan(self, state: AssistantState) -> AssistantState:
        try:
            if not hasattr(state, 'current_plan') or not state.current_plan:
                return state
                
            for step in state.current_plan:
                if step.status == "completed":
                    continue
                    
                step.status = "in_progress"
                
                try:
                    if step.tool_to_use:
                        # Attempt to generate tool arguments
                        prompt = f"Step: {step.description}\nTool: {step.tool_to_use}\n\nProvide the arguments needed for this tool."
                        
                        try:
                            response_text = self.generate(prompt, response_schema=ToolCallRequest)
                            from .base import extract_json
                            clean_json = extract_json(response_text)
                            args_data = ToolCallRequest.model_validate_json(clean_json)
                            arguments = args_data.arguments
                        except Exception as e:
                            print(f"Executor LLM/Parse error for tool '{step.tool_to_use}': {e}")
                            arguments = {} # Fallback to empty arguments if parsing fails
                            
                        # Attempt to execute the tool
                        try:
                            result = self.mcp_client.execute_tool(step.tool_to_use, arguments)
                            step.result = result
                            step.status = "completed"
                        except Exception as mcp_err:
                            print(f"MCP Tool Execution error: {mcp_err}")
                            step.result = f"Tool '{step.tool_to_use}' failed to run correctly."
                            step.status = "failed"
                    else:
                        # Internal reasoning step
                        prompt = f"Perform this step based on context: {step.description}"
                        try:
                            step.result = self.generate(prompt)
                            step.status = "completed"
                        except Exception as e:
                            print(f"Executor reasoning error: {e}")
                            step.result = "Failed to process internal step."
                            step.status = "failed"
                except Exception as step_err:
                    print(f"Unhandled error in step execution: {step_err}")
                    step.result = "Step failed due to an unexpected system error."
                    step.status = "failed"
                    
        except Exception as global_err:
            print(f"CRITICAL Executor Error: {global_err}")
            # Do not crash, just return the state so Critic can respond gracefully.
            
        return state
