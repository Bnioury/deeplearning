from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
from langchain_openai import ChatOpenAI
from typing import Literal
from ..state import MedicalState

def supervisor_node(state: MedicalState):
    """The supervisor decides the next step in the workflow."""
    # No LLM needed for supervisor logic - it's rule-based

    messages = state.get("messages", [])
    
    # If there are no messages, go to diagnostic agent
    if not messages:
        return {"next": "diagnostic_agent"}
    
    # If the physician treatment has been added, we can go to report agent
    if state.get("physician_treatment"):
        if state.get("next") != "FINISH":
            # Just making sure we only run report agent once
            if state.get("final_report"):
                 return {"next": "FINISH"}
            return {"next": "report_agent"}
            
    # Check question count. If >= 5, we should go to physician review.
    # But wait, we need the diagnostic agent to generate the interim care and summary first.
    if state.get("question_count", 0) >= 5 and state.get("interim_care"):
        if not state.get("physician_treatment"):
            return {"next": "physician_review"}

    # Default loop: return to diagnostic agent
    return {"next": "diagnostic_agent"}
