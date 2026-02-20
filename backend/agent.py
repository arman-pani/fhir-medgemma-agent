import os
import json
import logging
from typing import TypedDict, Annotated, List, Dict, Any
from langgraph.graph import StateGraph, END
from langchain_community.chat_models import ChatOllama
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage, BaseMessage
from langchain_core.prompts import ChatPromptTemplate
from dotenv import load_dotenv

from backend.fhir_client import get_patient_manifest, FHIRClient

# Load env validation
load_dotenv()
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

OLLAMA_BASE_URL = os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434')
MEDGEMMA_MODEL = os.getenv('MEDGEMMA_MODEL', 'medgemma')

# --- State Definition ---
class AgentState(TypedDict):
    patient_id: str
    messages: List[BaseMessage]
    patient_fhir_manifest: Dict[str, Any]
    relevant_resource_types: List[str]
    tool_calls_to_execute: List[Dict[str, Any]]
    tool_output_summary: List[str]

# --- LLM Setup ---
llm = ChatOllama(
    base_url=OLLAMA_BASE_URL,
    model=MEDGEMMA_MODEL,
    temperature=0.0
)

# --- Nodes ---

def call_manifest_tool_node(state: AgentState):
    """Fetches available data types for the patient."""
    patient_id = state['patient_id']
    logger.info(f"Step 1: Fetching manifest for {patient_id}")
    manifest = get_patient_manifest(patient_id)
    return {"patient_fhir_manifest": manifest}

def identify_relevant_resource_types(state: AgentState):
    """Decides which resource types are relevant to the user question."""
    logger.info("Step 2: Identifying relevant resources")
    manifest = state.get('patient_fhir_manifest', {})
    user_question = state['messages'][-1].content
    
    available_resources = list(manifest.keys())
    
    if not available_resources:
        return {"relevant_resource_types": [], "tool_output_summary": ["No medical records found."]}

    prompt = f"""
    You are a medical assistant planning data retrieval.
    User Question: "{user_question}"
    
    Available Patient Data: {', '.join(available_resources)}
    
    Which of the available resource types are relevant to answer the question?
    Respond with ONLY a JSON list of strings. Example: ["Condition", "MedicationStatement"]
    If none are relevant or general question, return [].
    """
    
    response = llm.invoke(prompt)
    content = response.content.strip()
    
    # Simple cleanup for JSON parsing
    content = content.replace("```json", "").replace("```", "").strip()
    
    try:
        relevant = json.loads(content)
        if not isinstance(relevant, list):
            relevant = []
    except:
        logger.warning(f"Failed to parse resource list: {content}")
        # Fallback: keyword matching
        relevant = []
        for r in available_resources:
            if r in content:
                relevant.append(r)
                
    # Filter to only what's actually available
    relevant = [r for r in relevant if r in available_resources]
    logger.info(f"Identified relevant resources: {relevant}")
    return {"relevant_resource_types": relevant}

def execute_data_retrieval(state: AgentState):
    """Fetches actual data for selected resources and summarizes facts."""
    logger.info("Step 3: Executing retrieval")
    relevant_types = state.get('relevant_resource_types', [])
    patient_id = state['patient_id']
    user_question = state['messages'][-1].content
    
    fhir_client = FHIRClient()
    summaries = []
    
    for resource_type in relevant_types:
        try:
            logger.info(f"Fetching {resource_type}...")
            # Use search_resource (direct FHIR)
            data = fhir_client.search_resource(resource_type, {"patient": patient_id})
            
            if not data:
                continue
                
            # Summarize this specific resource context
            # We treat the raw data as "tool output"
            data_str = str(data)[:3000] # Truncate to avoid context overflow
            
            summary_prompt = f"""
            Analyze the following {resource_type} data for a patient.
            User Question: "{user_question}"
            
            Data:
            {data_str}
            
            Extract and list ONLY the facts relevant to the user's question. 
            Be concise. If nothing is relevant, say nothing.
            """
            
            summary_response = llm.invoke(summary_prompt)
            if summary_response.content.strip():
                summaries.append(f"Source {resource_type}:\n{summary_response.content}")
                
        except Exception as e:
            logger.error(f"Error fetching {resource_type}: {e}")
            
    return {"tool_output_summary": summaries}

def get_final_answer(state: AgentState):
    """Synthesizes the final answer."""
    logger.info("Step 4: generating final answer")
    summaries = state.get('tool_output_summary', [])
    user_question = state['messages'][-1].content
    
    if not summaries:
        context = "No relevant clinical data found in the records."
    else:
        context = "\n\n".join(summaries)
        
    prompt = f"""
    You are a clinical assistant. Answer the user question based strictly on the provided context.
    
    Context:
    {context}
    
    User Question: "{user_question}"
    
    Answer:
    """
    
    response = llm.invoke(prompt)
    return {"messages": [AIMessage(content=response.content)]}

# --- Graph Construction ---
workflow = StateGraph(AgentState)

workflow.add_node("manifest", call_manifest_tool_node)
workflow.add_node("plan", identify_relevant_resource_types)
workflow.add_node("retrieve", execute_data_retrieval)
workflow.add_node("answer", get_final_answer)

workflow.set_entry_point("manifest")

workflow.add_edge("manifest", "plan")
workflow.add_edge("plan", "retrieve")
workflow.add_edge("retrieve", "answer")
workflow.add_edge("answer", END)

medgemma_agent = workflow.compile()

def run_agent(patient_id: str, question: str):
    """Entry point to run the agent."""
    inputs = {
        "patient_id": patient_id,
        "messages": [HumanMessage(content=question)],
        "patient_fhir_manifest": {},
        "relevant_resource_types": [],
        "tool_output_summary": []
    }
    
    final_state = medgemma_agent.invoke(inputs)
    return final_state['messages'][-1].content
