from langchain_core.tools import tool

@tool
def recommend_interim_care(recommendation: str) -> str:
    """Use this tool to recommend interim care to the patient before the physician review.
    
    Args:
        recommendation: The interim care recommendation (e.g., 'Rest and hydrate').
    """
    return f"Interim care recorded: {recommendation}"
