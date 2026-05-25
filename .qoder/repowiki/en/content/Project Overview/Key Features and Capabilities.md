# Key Features and Capabilities

<cite>
**Referenced Files in This Document**
- [README.md](file://README.md)
- [backend/app/graph.py](file://backend/app/graph.py)
- [backend/app/state.py](file://backend/app/state.py)
- [backend/app/nodes/supervisor.py](file://backend/app/nodes/supervisor.py)
- [backend/app/nodes/diagnostic_agent.py](file://backend/app/nodes/diagnostic_agent.py)
- [backend/app/nodes/physician_review.py](file://backend/app/nodes/physician_review.py)
- [backend/app/nodes/report_agent.py](file://backend/app/nodes/report_agent.py)
- [backend/app/tools/mcp_client.py](file://backend/app/tools/mcp_client.py)
- [backend/app/tools/care_tools.py](file://backend/app/tools/care_tools.py)
- [backend/app/tools/patient_tools.py](file://backend/app/tools/patient_tools.py)
- [backend/app/api.py](file://backend/app/api.py)
- [frontend/app.py](file://frontend/app.py)
- [mcp_server/server.py](file://mcp_server/server.py)
- [backend/langgraph.json](file://backend/langgraph.json)
</cite>

## Table of Contents
1. [Introduction](#introduction)
2. [Project Structure](#project-structure)
3. [Core Components](#core-components)
4. [Architecture Overview](#architecture-overview)
5. [Detailed Component Analysis](#detailed-component-analysis)
6. [Dependency Analysis](#dependency-analysis)
7. [Performance Considerations](#performance-considerations)
8. [Troubleshooting Guide](#troubleshooting-guide)
9. [Conclusion](#conclusion)

## Introduction
This section documents the Multi-Agent Medical Diagnostic System's key features and capabilities, focusing on the four-agent workflow: automated symptom collection, intelligent diagnostic reasoning, human-in-the-loop physician review, and professional report generation. It explains the MCP protocol integration for evidence-based medical recommendations, the interactive consultation process, state persistence across sessions, and structured medical documentation. The document also compares these capabilities with traditional healthcare workflows and highlights unique advantages enabled by AI and multi-agent collaboration.

## Project Structure
The system is organized into three primary layers:
- Backend: FastAPI + LangGraph orchestrating four specialized agents and state management
- Frontend: Streamlit application for interactive consultation and reporting
- MCP Server: Evidence-based medical guidelines provider via the MCP protocol

```mermaid
graph TB
subgraph "Frontend Layer"
FE_App["Streamlit App<br/>frontend/app.py"]
end
subgraph "Backend Layer"
API["FastAPI Server<br/>backend/app/api.py"]
Graph["Workflow Graph<br/>backend/app/graph.py"]
State["State Schema<br/>backend/app/state.py"]
Supervisor["Supervisor Node<br/>backend/app/nodes/supervisor.py"]
DiagAgent["Diagnostic Agent<br/>backend/app/nodes/diagnostic_agent.py"]
DocReview["Physician Review Node<br/>backend/app/nodes/physician_review.py"]
ReportAgent["Report Agent<br/>backend/app/nodes/report_agent.py"]
Tools["Tools<br/>backend/app/tools/*"]
end
subgraph "MCP Layer"
MCP_Server["MCP Server<br/>mcp_server/server.py"]
end
FE_App --> API
API --> Graph
Graph --> State
Graph --> Supervisor
Graph --> DiagAgent
Graph --> DocReview
Graph --> ReportAgent
DiagAgent --> Tools
Tools --> MCP_Server
```

**Diagram sources**
- [backend/app/graph.py:1-52](file://backend/app/graph.py#L1-L52)
- [backend/app/state.py:1-21](file://backend/app/state.py#L1-L21)
- [backend/app/nodes/supervisor.py:1-32](file://backend/app/nodes/supervisor.py#L1-L32)
- [backend/app/nodes/diagnostic_agent.py:1-503](file://backend/app/nodes/diagnostic_agent.py#L1-L503)
- [backend/app/nodes/physician_review.py:1-18](file://backend/app/nodes/physician_review.py#L1-L18)
- [backend/app/nodes/report_agent.py:1-63](file://backend/app/nodes/report_agent.py#L1-L63)
- [backend/app/tools/mcp_client.py:1-66](file://backend/app/tools/mcp_client.py#L1-L66)
- [mcp_server/server.py:1-25](file://mcp_server/server.py#L1-L25)

**Section sources**
- [README.md:8-11](file://README.md#L8-L11)
- [backend/langgraph.json:1-8](file://backend/langgraph.json#L1-L8)

## Core Components
The system centers on four specialized agents orchestrated by LangGraph, each responsible for a distinct phase of the clinical workflow:

- Supervisor: Orchestrates routing decisions based on state transitions and workflow progress
- Diagnostic Agent: Collects symptoms, asks targeted questions, performs disease detection, and generates interim care recommendations
- Physician Review: Human-in-the-loop node for physician validation and treatment input
- Report Agent: Generates a structured, professional medical report integrating all workflow outputs

State management maintains conversation history, question counts, interim care, diagnostic summaries, physician treatments, and final reports. The MCP protocol integrates evidence-based guidelines and red flags during diagnostic reasoning.

**Section sources**
- [backend/app/nodes/supervisor.py:6-32](file://backend/app/nodes/supervisor.py#L6-L32)
- [backend/app/nodes/diagnostic_agent.py:409-503](file://backend/app/nodes/diagnostic_agent.py#L409-L503)
- [backend/app/nodes/physician_review.py:4-18](file://backend/app/nodes/physician_review.py#L4-L18)
- [backend/app/nodes/report_agent.py:22-63](file://backend/app/nodes/report_agent.py#L22-L63)
- [backend/app/state.py:5-21](file://backend/app/state.py#L5-L21)

## Architecture Overview
The system implements a four-stage workflow with persistent state and human-in-the-loop intervention:

```mermaid
sequenceDiagram
participant User as "Patient"
participant Frontend as "Streamlit Frontend"
participant API as "FastAPI Backend"
participant Graph as "LangGraph Workflow"
participant Supervisor as "Supervisor Node"
participant DiagAgent as "Diagnostic Agent"
participant MCP as "MCP Server"
participant DocReview as "Physician Review"
participant ReportAgent as "Report Agent"
User->>Frontend : Start consultation
Frontend->>API : POST /sessions/start
API->>Graph : Initialize state and run
Graph->>DiagAgent : Ask first question
DiagAgent->>MCP : Request guidelines for symptom
MCP-->>DiagAgent : Guidelines and red flags
DiagAgent-->>Frontend : Display question
User->>Frontend : Provide answer
Frontend->>API : POST /consultation/resume
API->>Graph : Update state with answer
Graph->>Supervisor : Route based on state
Supervisor->>DiagAgent : Continue questioning (repeat)
DiagAgent-->>Frontend : Display interim care recommendation
Frontend->>API : POST /consultation/resume (with physician treatment)
API->>Graph : Update state with physician treatment
Graph->>DocReview : Human-in-the-loop intervention
DocReview-->>Frontend : Acknowledge physician input
Graph->>ReportAgent : Generate final report
ReportAgent-->>Frontend : Display structured report
```

**Diagram sources**
- [backend/app/api.py:42-125](file://backend/app/api.py#L42-L125)
- [backend/app/graph.py:8-52](file://backend/app/graph.py#L8-L52)
- [backend/app/nodes/diagnostic_agent.py:409-503](file://backend/app/nodes/diagnostic_agent.py#L409-L503)
- [backend/app/nodes/physician_review.py:4-18](file://backend/app/nodes/physician_review.py#L4-L18)
- [backend/app/nodes/report_agent.py:22-63](file://backend/app/nodes/report_agent.py#L22-L63)
- [backend/app/tools/mcp_client.py:29-66](file://backend/app/tools/mcp_client.py#L29-L66)
- [mcp_server/server.py:6-21](file://mcp_server/server.py#L6-L21)

## Detailed Component Analysis

### Four-Agent Workflow System
The workflow consists of four coordinated agents:

```mermaid
flowchart TD
Start(["Start"]) --> Supervisor["Supervisor Node"]
Supervisor --> |Route to diagnostic_agent| DiagAgent["Diagnostic Agent"]
DiagAgent --> |Ask questions| DiagAgent
DiagAgent --> |Generate interim care| Supervisor
Supervisor --> |Route to physician_review| DocReview["Physician Review"]
DocReview --> |Human-in-the-loop| Supervisor
Supervisor --> |Route to report_agent| ReportAgent["Report Agent"]
ReportAgent --> Finish(["Finish"])
```

**Diagram sources**
- [backend/app/graph.py:11-40](file://backend/app/graph.py#L11-L40)
- [backend/app/nodes/supervisor.py:6-32](file://backend/app/nodes/supervisor.py#L6-L32)

#### Automated Symptom Collection
The Diagnostic Agent performs intelligent symptom collection through:
- Targeted question sequences based on detected symptoms
- Disease type detection using keyword matching and confidence scoring
- Risk factor identification from patient narratives
- Structured symptom analysis for report generation

The agent uses a symptom keyword dictionary to tailor questions and responses, ensuring comprehensive data capture within five iterations.

**Section sources**
- [backend/app/nodes/diagnostic_agent.py:14-60](file://backend/app/nodes/diagnostic_agent.py#L14-L60)
- [backend/app/nodes/diagnostic_agent.py:61-142](file://backend/app/nodes/diagnostic_agent.py#L61-L142)
- [backend/app/nodes/diagnostic_agent.py:409-471](file://backend/app/nodes/diagnostic_agent.py#L409-L471)

#### Intelligent Diagnostic Reasoning
The Diagnostic Agent implements:
- Keyword-based disease profiling with confidence thresholds
- Symptom severity indicators and risk factor assessment
- Personalized recommendations based on detected disease type
- Evidence-based guideline integration via MCP protocol

Disease detection profiles include common conditions like influenza-like illness, upper respiratory viral infections, gastroenteritis, migraines, COVID-19, and pharyngitis, each with specific keyword sets and confidence calculations.

**Section sources**
- [backend/app/nodes/diagnostic_agent.py:76-142](file://backend/app/nodes/diagnostic_agent.py#L76-L142)
- [backend/app/nodes/diagnostic_agent.py:199-283](file://backend/app/nodes/diagnostic_agent.py#L199-L283)
- [backend/app/tools/mcp_client.py:29-66](file://backend/app/tools/mcp_client.py#L29-L66)
- [mcp_server/server.py:6-21](file://mcp_server/server.py#L6-L21)

#### Human-in-the-Loop Physician Review
The system implements a human-in-the-loop mechanism:
- Automatic interruption before the physician review node
- State-based routing that waits for physician treatment input
- Integration of physician-prescribed treatment into the workflow
- Structured acknowledgment of physician validation

This design ensures clinical oversight while maintaining automation efficiency.

**Section sources**
- [backend/app/graph.py:47-51](file://backend/app/graph.py#L47-L51)
- [backend/app/nodes/physician_review.py:4-18](file://backend/app/nodes/physician_review.py#L4-L18)
- [backend/app/api.py:80-102](file://backend/app/api.py#L80-L102)

#### Professional Report Generation
The Report Agent produces structured medical documentation:
- Comprehensive case summary with symptoms and risk factors
- Interim care recommendations from diagnostic agent
- Physician treatment and evaluation
- Evidence-based red flag warnings and follow-up guidance
- Legal disclaimers and emergency contact information

Reports are generated in a standardized markdown format suitable for clinical documentation and sharing.

**Section sources**
- [backend/app/nodes/report_agent.py:22-63](file://backend/app/nodes/report_agent.py#L22-L63)
- [backend/app/nodes/diagnostic_agent.py:285-395](file://backend/app/nodes/diagnostic_agent.py#L285-L395)

### MCP Protocol Integration
The system integrates evidence-based medical recommendations through the MCP protocol:

```mermaid
classDiagram
class MCP_Client {
+init_mcp_client(server_script_path)
+cleanup_mcp_client()
+get_medical_guidelines_tool(symptom)
+async_mcp_call(symptom)
+mcp_medical_guidelines
}
class MCP_Server {
+get_medical_guidelines(symptom)
+guidelines_for_respiratory
+guidelines_for_fever
+guidelines_for_headache
}
MCP_Client --> MCP_Server : "stdio transport"
```

**Diagram sources**
- [backend/app/tools/mcp_client.py:13-66](file://backend/app/tools/mcp_client.py#L13-L66)
- [mcp_server/server.py:6-21](file://mcp_server/server.py#L6-L21)

The MCP integration provides:
- Real-time access to evidence-based guidelines
- Red flag identification for critical symptoms
- Standardized medical recommendations
- Extensible protocol for future guideline additions

**Section sources**
- [backend/app/tools/mcp_client.py:13-66](file://backend/app/tools/mcp_client.py#L13-L66)
- [mcp_server/server.py:6-21](file://mcp_server/server.py#L6-L21)

### Interactive Consultation Process
The frontend enables seamless interaction through four distinct screens:

```mermaid
stateDiagram-v2
[*] --> Initial_Case_Entry
Initial_Case_Entry --> Questionnaire : Start Consultation
Questionnaire --> Questionnaire : Patient Answers
Questionnaire --> Physician_Review : Interim Care Recommended
Physician_Review --> Report_Generation : Physician Input
Report_Generation --> [*]
```

**Diagram sources**
- [frontend/app.py:59-270](file://frontend/app.py#L59-L270)

The consultation flow includes:
- Initial case description entry
- Interactive question-and-answer sessions
- Physician review and treatment validation
- Final report generation and display

**Section sources**
- [frontend/app.py:59-270](file://frontend/app.py#L59-L270)

### State Persistence Across Sessions
The system maintains state persistence through:
- Thread-based session identifiers
- MemorySaver checkpointing for workflow state
- Asynchronous state updates and retrieval
- Structured state schema with typed fields

```mermaid
erDiagram
MEDICAL_STATE {
list messages
literal next
int question_count
string interim_care
string diagnostic_summary
string physician_treatment
string final_report
list symptoms_analysis
list risk_factors
string disease_type
float disease_confidence
}
```

**Diagram sources**
- [backend/app/state.py:5-21](file://backend/app/state.py#L5-L21)

**Section sources**
- [backend/app/graph.py:44-51](file://backend/app/graph.py#L44-L51)
- [backend/app/api.py:75-154](file://backend/app/api.py#L75-L154)

### Structured Medical Documentation
The system produces comprehensive documentation:
- Professional medical report format with standardized sections
- Evidence-based recommendations with confidence indicators
- Risk factor documentation and red flag warnings
- Legal disclaimers and emergency contact information
- Historical conversation context for audit trails

**Section sources**
- [backend/app/nodes/diagnostic_agent.py:285-395](file://backend/app/nodes/diagnostic_agent.py#L285-L395)
- [backend/app/nodes/report_agent.py:22-63](file://backend/app/nodes/report_agent.py#L22-L63)

## Dependency Analysis
The system exhibits clear separation of concerns with minimal coupling:

```mermaid
graph TB
API["API Layer"] --> Graph["Graph Layer"]
Graph --> Nodes["Node Layer"]
Nodes --> Tools["Tool Layer"]
Tools --> MCP["MCP Protocol"]
subgraph "API Dependencies"
API --> State
API --> Graph
end
subgraph "Graph Dependencies"
Graph --> Supervisor
Graph --> DiagAgent
Graph --> DocReview
Graph --> ReportAgent
end
subgraph "Tool Dependencies"
DiagAgent --> MCP
DiagAgent --> CareTools
DiagAgent --> PatientTools
end
```

**Diagram sources**
- [backend/app/api.py:1-168](file://backend/app/api.py#L1-L168)
- [backend/app/graph.py:1-52](file://backend/app/graph.py#L1-L52)
- [backend/app/nodes/diagnostic_agent.py:1-503](file://backend/app/nodes/diagnostic_agent.py#L1-L503)

**Section sources**
- [backend/app/api.py:1-168](file://backend/app/api.py#L1-L168)
- [backend/app/graph.py:1-52](file://backend/app/graph.py#L1-L52)

## Performance Considerations
Key performance characteristics:
- Asynchronous processing for responsive user experience
- Minimal state overhead through typed dictionaries
- Efficient symptom detection using keyword matching
- MCP protocol caching for repeated guideline queries
- Streamlit frontend optimization for real-time updates

## Troubleshooting Guide
Common issues and resolutions:
- MCP initialization failures: Verify server script path and environment setup
- State persistence errors: Check thread_id validity and checkpoint configuration
- Frontend connectivity: Confirm API URL environment variable and backend status
- Timeout handling: Implement retry logic and connection pooling
- Tool execution failures: Validate tool availability and async context handling

**Section sources**
- [backend/app/api.py:28-40](file://backend/app/api.py#L28-L40)
- [frontend/app.py:17-41](file://frontend/app.py#L17-L41)
- [backend/app/tools/mcp_client.py:13-28](file://backend/app/tools/mcp_client.py#L13-L28)

## Conclusion
The Multi-Agent Medical Diagnostic System demonstrates significant advantages over traditional healthcare workflows through AI-driven automation, evidence-based recommendations, and structured documentation. The four-agent architecture enables efficient symptom collection, intelligent diagnostic reasoning, clinical oversight, and professional report generation. The MCP protocol integration ensures evidence-based guidance, while state persistence and human-in-the-loop mechanisms maintain safety and quality. These capabilities collectively represent a practical foundation for AI-assisted clinical orientation and preliminary diagnostics.