from langchain_core.tools import tool

@tool
def ask_patient(question: str) -> str:
    """Use this tool to ask a question to the patient.
    
    Args:
        question: The question to ask the patient.
    """
    # This tool simply acts as a marker. The agent uses it to formulate a question.
    # The actual interruption happens in the graph logic when a question is asked.
    return "Question asked. Waiting for patient response..."
