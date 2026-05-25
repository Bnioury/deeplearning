from mcp.server.fastmcp import FastMCP

# Create a FastMCP server
mcp = FastMCP("Medical Guidelines MCP")

@mcp.tool()
def get_medical_guidelines(symptom: str) -> str:
    """Get general medical guidelines and red flags for a specific symptom.
    
    Args:
        symptom: The main symptom to look up (e.g., 'cough', 'headache', 'fever').
    """
    symptom = symptom.lower()
    if "cough" in symptom or "respirator" in symptom:
        return "Guidelines: Recommend rest, hydration, and over-the-counter antitussives if needed. Red Flags: Difficulty breathing, chest pain, coughing up blood, high fever lasting > 3 days."
    elif "fever" in symptom:
        return "Guidelines: Stay hydrated, use antipyretics (paracetamol). Red Flags: Stiff neck, confusion, seizure, fever > 40°C (104°F) or lasting > 3 days."
    elif "headache" in symptom:
        return "Guidelines: Rest in a quiet dark room, hydration, standard pain relievers. Red Flags: Sudden severe onset (thunderclap), accompanied by neurological symptoms, neck stiffness."
    else:
        return f"Guidelines: Monitor the symptom '{symptom}' carefully. Ensure adequate rest and hydration. Red Flags: Sudden worsening, severe pain, loss of consciousness, or difficulty breathing."

if __name__ == "__main__":
    mcp.run()
