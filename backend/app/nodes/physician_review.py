from langchain_core.messages import SystemMessage
from ..state import MedicalState

def physician_review_node(state: MedicalState):
    """
    This is a Human-in-the-Loop node.
    The graph will be interrupted BEFORE this node executes.
    When the graph is resumed, the physician's input should be provided as a message or state update.
    """
    # In LangGraph, to do human-in-the-loop, we usually interrupt before the node.
    # The physician review will simply take the `physician_treatment` from the state (injected via API)
    # and acknowledge it.
    
    treatment = state.get("physician_treatment", "No specific treatment provided by physician.")
    
    return {
        "messages": [SystemMessage(content=f"Physician reviewed the case and added treatment: {treatment}")]
    }