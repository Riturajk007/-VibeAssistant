import streamlit as st
from dotenv import load_dotenv
import os

from core.orchestrator import VibeOrchestrator
from core.state import AssistantState

# Load environment variables
load_dotenv()

st.set_page_config(page_title="VibeAssistant", page_icon="✨", layout="wide")

@st.cache_resource
def get_orchestrator():
    return VibeOrchestrator()

orchestrator = get_orchestrator()

st.title("✨ VibeAssistant - Daily Super Assistant")

# Initialize chat history
if "state" not in st.session_state:
    st.session_state.state = AssistantState()
    # Initial greeting
    st.session_state.state.add_message("assistant", "Hello! I'm VibeAssistant. How can I help you plan your day or manage tasks today?")

# Sidebar for memory and debug
with st.sidebar:
    st.header("🎮 Controls")
    if st.button("Clear Chat History"):
        st.session_state.state = AssistantState()
        st.session_state.state.add_message("assistant", "Hello! I'm VibeAssistant. How can I help you plan your day or manage tasks today?")
        st.rerun()
        
    st.divider()
    st.header("🧠 Agent Memory")
    if st.button("Refresh Memory"):
        st.session_state.state.user_context['preferences'] = orchestrator.memory.get_all_preferences()
        
    prefs = st.session_state.state.user_context.get('preferences', [])
    if prefs:
        for p in prefs:
            st.write(f"- {p}")
    else:
        st.write("No preferences learned yet.")
        
    st.divider()
    st.header("⚙️ Agent Status")
    st.write(f"Last Route: {st.session_state.state.routing_decision}")
    
    with st.expander("Last Execution Plan"):
        for step in st.session_state.state.current_plan:
            st.write(f"**Step {step.step_id}**: {step.description}")
            st.write(f"*Tool*: {step.tool_to_use} | *Status*: {step.status}")

# Display chat messages from history
for message in st.session_state.state.messages:
    with st.chat_message(message.role):
        st.markdown(message.content)

# React to user input
if prompt := st.chat_input("What would you like to do?"):
    # Display user message in chat message container
    st.chat_message("user").markdown(prompt)
    
    # Add user message to state
    st.session_state.state.add_message("user", prompt)
    
    with st.spinner("VibeAssistant is thinking..."):
        try:
            # Process the request through the orchestrator
            st.session_state.state = orchestrator.process_request(st.session_state.state)
            response = st.session_state.state.final_response
        except Exception as e:
            st.error(f"System Error: {e}")
            response = "I encountered an unexpected error while processing your request. Please try again or check the system configuration."
            st.session_state.state.final_response = response
        
        # Display assistant response in chat message container
        with st.chat_message("assistant"):
            st.markdown(response)
            
        # Add assistant response to state
        st.session_state.state.add_message("assistant", response)
        
        st.rerun()
