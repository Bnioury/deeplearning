from typing import TypedDict, Annotated, Literal, Optional
from typing_extensions import TypedDict as TypedDictExt
from langgraph.graph.message import add_messages

class MedicalState(TypedDict, total=False):
    messages: Annotated[list, add_messages]
    next: Literal[
        "diagnostic_agent",
        "physician_review",
        "report_agent",
        "FINISH"
    ]
    question_count: int
    interim_care: str
    diagnostic_summary: str
    physician_treatment: str
    final_report: str
    symptoms_analysis: list
    risk_factors: list
    disease_type: str
    disease_confidence: float