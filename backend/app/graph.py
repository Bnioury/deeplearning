from langgraph.graph import StateGraph, START, END
from .state import MedicalState
from .nodes.supervisor import supervisor_node
from .nodes.diagnostic_agent import diagnostic_agent_node
from .nodes.physician_review import physician_review_node
from .nodes.report_agent import report_agent_node

# Create the graph
workflow = StateGraph(MedicalState)

# Add nodes
workflow.add_node("supervisor", supervisor_node)
workflow.add_node("diagnostic_agent", diagnostic_agent_node)
workflow.add_node("physician_review", physician_review_node)
workflow.add_node("report_agent", report_agent_node)

# Add edges
workflow.add_edge(START, "supervisor")

# The supervisor routes to the next node based on state['next']
def supervisor_router(state: MedicalState):
    next_val = state.get("next", "FINISH") if isinstance(state, dict) else "FINISH"
    return next_val if next_val else "FINISH"

workflow.add_conditional_edges(
    "supervisor",
    supervisor_router,
    {
        "diagnostic_agent": "diagnostic_agent",
        "physician_review": "physician_review",
        "report_agent": "report_agent",
        "FINISH": END
    }
)

# After each agent, go back to the supervisor
workflow.add_edge("diagnostic_agent", "supervisor")
workflow.add_edge("physician_review", "supervisor")
workflow.add_edge("report_agent", "supervisor")

# Compile the graph
# We add an interrupt BEFORE the physician_review node.
# Also, we can add a sqlite saver if we want persistence.
from langgraph.checkpoint.memory import MemorySaver
memory = MemorySaver()

# Interrupt before physician_review to wait for the doctor's input
graph = workflow.compile(
    checkpointer=memory,
    interrupt_before=["physician_review"]
)
