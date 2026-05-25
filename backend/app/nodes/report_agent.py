from langchain_core.messages import AIMessage, SystemMessage
from langchain_openai import ChatOpenAI
from ..state import MedicalState
from .diagnostic_agent import generate_professional_report, analyze_complete_case, generate_personalized_recommendations
import os
from dotenv import load_dotenv

load_dotenv()

# LLM initialization moved inside the function
system_prompt = """You are a Medical Report Agent.
Your job is to generate a structured final report based on the clinical orientation workflow.
The report must include:
1. Patient summary (based on the conversation).
2. Interim care recommended by the diagnostic agent.
3. Physician's review and proposed treatment.
4. An explicit disclaimer: "Ce système ne remplace pas une consultation médicale."

Output the report in a clear, structured markdown format.
"""

def report_agent_node(state: MedicalState):
    try:
        from langchain_google_genai import ChatGoogleGenerativeAI
        gemini_api_key = os.getenv("GEMINI_API_KEY")
        if not gemini_api_key:
            raise ValueError("GEMINI_API_KEY not found in environment variables")
        llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash", temperature=0, google_api_key=gemini_api_key)
    except Exception:
        llm = None
        
    messages = state.get("messages", [])
    interim_care = state.get("interim_care", "None")
    physician_treatment = state.get("physician_treatment", "None")
    
    context = f"Interim Care: {interim_care}\nPhysician Treatment: {physician_treatment}\n"
    
    sys_msg = SystemMessage(content=system_prompt + "\n\nContext:\n" + context)
    
    if llm is None:
        # Rapport professionnel détaillé généré automatiquement
        messages = state.get("messages", [])
        interim_care = state.get("interim_care", "Non spécifié")
        physician_treatment = state.get("physician_treatment", "Non spécifié")
        
        analysis = analyze_complete_case(messages)
        symptoms = analysis["symptoms"]
        risks = analysis["risks"]
        
        # Générer un rapport professionnel
        professional_report = generate_professional_report(symptoms, risks, interim_care, physician_treatment, messages)
        
        return {
            "final_report": professional_report,
            "messages": [AIMessage(content="Rapport médical détaillé généré avec succès.")]
        }
    
    try:
        response = llm.invoke([sys_msg] + messages)
        return {
            "final_report": response.content,
            "messages": [response]
        }
    except Exception as e:
        # Fallback to local generation if LLM fails
        print(f"LLM invocation failed: {e}, using fallback")
        messages = state.get("messages", [])
        interim_care = state.get("interim_care", "Non spécifié")
        physician_treatment = state.get("physician_treatment", "Non spécifié")
        
        analysis = analyze_complete_case(messages)
        symptoms = analysis["symptoms"]
        risks = analysis["risks"]
        
        professional_report = generate_professional_report(symptoms, risks, interim_care, physician_treatment, messages)
        
        return {
            "final_report": professional_report,
            "messages": [AIMessage(content="Rapport médical détaillé généré avec succès (mode fallback).")]
        }