"""
Streamlit UI for FHIR Clinical Assistant.
Provides a chat interface for practitioners to query patient medical history.
"""

import sys
import os

# Add parent directory to path so we can import backend modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
import logging
from typing import Iterator

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Page configuration
st.set_page_config(
    page_title="FHIR Clinical Assistant",
    page_icon="🏥",
    layout="wide"
)

# Initialize session state
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "current_patient_id" not in st.session_state:
    st.session_state.current_patient_id = ""


def display_chat_history():
    """Display chat history in the UI."""
    for message in st.session_state.chat_history:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])


def add_to_chat_history(role: str, content: str):
    """Add a message to chat history."""
    st.session_state.chat_history.append({
        "role": role,
        "content": content
    })


def stream_response(response_iterator: Iterator[str]) -> str:
    """
    Stream response chunks to the UI.
    
    Args:
        response_iterator: Iterator yielding text chunks
        
    Returns:
        Complete response text
    """
    full_response = ""
    response_placeholder = st.empty()
    
    for chunk in response_iterator:
        full_response += chunk
        response_placeholder.markdown(full_response + "▌")
    
    response_placeholder.markdown(full_response)
    return full_response


def main():
    """Main Streamlit app."""
    
    # Header
    st.title("🏥 FHIR Clinical Assistant")
    st.markdown("*Read-only clinical documentation assistant powered by MCP and MedGemma*")
    
    # Sidebar
    with st.sidebar:
        st.header("Configuration")
        
        # Patient ID input
        patient_id = st.text_input(
            "Patient ID",
            value=st.session_state.current_patient_id,
            placeholder="Enter patient identifier",
            help="Enter the FHIR patient ID to query"
        )
        
        # Update current patient if changed
        if patient_id != st.session_state.current_patient_id:
            st.session_state.current_patient_id = patient_id
        
        st.divider()
        
        # Action buttons
        summarize_button = st.button(
            "📋 Summarize Past Medical History",
            type="primary",
            use_container_width=True,
            disabled=not patient_id
        )
        
        clear_button = st.button(
            "🗑️ Clear Chat History",
            use_container_width=True
        )
        
        if clear_button:
            st.session_state.chat_history = []
            st.rerun()
        
        st.divider()
        
        # Information
        st.markdown("### ℹ️ About")
        st.markdown("""
        This assistant:
        - Summarizes existing medical records
        - Uses read-only FHIR access via MCP
        - Does NOT diagnose or recommend treatment
        - Filters data to last 5 years
        - Strips PII from responses
        """)
        
        st.markdown("### ⚠️ Limitations")
        st.markdown("""
        - Read-only access
        - No real-time data updates
        - Limited to documented history
        - Not for clinical decision-making
        """)
    
    # Main chat area
    st.divider()
    
    # Display existing chat history
    display_chat_history()
    
    # Handle user chat input
    if prompt := st.chat_input("Ask a question about the patient's medical history..."):
        if not patient_id:
            st.error("Please enter a Patient ID first.")
        else:
            # Add user message to chat
            add_to_chat_history("user", prompt)
            with st.chat_message("user"):
                st.markdown(prompt)
            
            # Generate assistant response
            with st.chat_message("assistant"):
                from backend.agent import run_agent
                
                with st.spinner("Agent is working..."):
                     full_response = run_agent(
                        patient_id=patient_id,
                        question=prompt
                     )
                     st.markdown(full_response)
                
                # Add to history
                add_to_chat_history("assistant", full_response)

    # Handle summarize button click (legacy feature)
    if summarize_button and patient_id:
        # Add user query to chat
        user_query = f"Please summarize the past medical history for patient {patient_id}"
        add_to_chat_history("user", user_query)
        
        # Display user message
        with st.chat_message("user"):
            st.markdown(user_query)
        
        # Generate and display assistant response
        with st.chat_message("assistant"):
            try:
                with st.spinner("Agent is planning and retrieving data..."):
                    # Use the LangGraph agent
                    from backend.agent import run_agent
                    
                    # Run the agent (non-streaming for now)
                    full_response = run_agent(
                        patient_id=patient_id,
                        question=user_query
                    )
                    
                    st.markdown(full_response)
                
                # Add to chat history
                add_to_chat_history("assistant", full_response)
                
            except Exception as e:
                error_message = f"❌ **Error**: {str(e)}"
                st.error(error_message)
                add_to_chat_history("assistant", error_message)
                logger.error(f"Error generating summary: {str(e)}")
    
    # Footer
    st.divider()
    st.markdown(
        "<div style='text-align: center; color: gray; font-size: 0.8em;'>"
        "FHIR Clinical Assistant | For healthcare practitioners only | "
        "Not for diagnostic or treatment purposes"
        "</div>",
        unsafe_allow_html=True
    )


if __name__ == "__main__":
    main()
