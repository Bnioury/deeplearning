# Project Overview

<cite>
**Referenced Files in This Document**
- [README.md](file://README.md)
- [backend/langgraph.json](file://backend/langgraph.json)
- [backend/app/graph.py](file://backend/app/graph.py)
- [backend/app/state.py](file://backend/app/state.py)
- [backend/app/api.py](file://backend/app/api.py)
- [backend/app/nodes/supervisor.py](file://backend/app/nodes/supervisor.py)
- [backend/app/nodes/diagnostic_agent.py](file://backend/app/nodes/diagnostic_agent.py)
- [backend/app/nodes/physician_review.py](file://backend/app/nodes/physician_review.py)
- [backend/app/nodes/report_agent.py](file://backend/app/nodes/report_agent.py)
- [backend/app/tools/mcp_client.py](file://backend/app/tools/mcp_client.py)
- [backend/app/tools/care_tools.py](file://backend/app/tools/care_tools.py)
- [backend/app/tools/patient_tools.py](file://backend/app/tools/patient_tools.py)
- [frontend/app.py](file://frontend/app.py)
- [mcp_server/server.py](file://mcp_server/server.py)
- [backend/requirements.txt](file://backend/requirements.txt)
- [frontend/requirements.txt](file://frontend/requirements.txt)
- [mcp_server/requirements.txt](file://mcp_server/requirements.txt)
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
10. [Appendices](#appendices)

## Introduction
This project is an academic exercise implementing a preliminary clinical orientation workflow using LangGraph, FastAPI, Streamlit, and the Model Context Protocol (MCP). It simulates a multi-agent medical consultation process that gathers patient symptoms, asks targeted questions, provides interim care recommendations, integrates medical guidelines via MCP, and produces a structured final report. The system emphasizes educational value and does not replace professional medical care. Users are reminded that the output is for informational and orientation purposes only.

Key academic goals:
- Demonstrate orchestration of multiple specialized agents using LangGraph.
- Integrate external medical knowledge via MCP for red flags and general guidance.
- Provide a user-friendly web interface using Streamlit for end-to-end simulation.
- Implement a human-in-the-loop review stage prior to report generation.

Disclaimer requirement:
- The system explicitly states it does not replace a medical consultation and provides no definitive diagnosis.

**Section sources**
- [README.md:1-7](file://README.md#L1-L7)

## Project Structure
The repository is organized into three primary subsystems:
- Backend: FastAPI application exposing REST endpoints, LangGraph workflow orchestration, agent nodes, state management, and tools.
- Frontend: Streamlit web application for user interaction and session lifecycle.
- MCP Server: Standalone service providing medical guidelines and red flags via MCP protocol.

```mermaid
graph TB
subgraph "Backend"
API["FastAPI app<br/>REST endpoints"]
Graph["LangGraph workflow<br/>State transitions"]
State["State schema<br/>MedicalState"]
Nodes["Agent nodes<br/>Supervisor, Diagnostic, PhysicianReview, Report"]
Tools["Tools<br/>MCP client, care tools, patient tools"]
end
subgraph "Frontend"
UI["Streamlit app<br/>User interface"]
end
subgraph "MCP Server"
MCP["MCP server<br/>Medical guidelines"]
end
UI --> API
API --> Graph
Graph --> Nodes
Nodes --> Tools
Tools --> MCP
```

**Diagram sources**
- [backend/app/api.py:14-168](file://backend/app/api.py#L14-L168)
- [backend/app/graph.py:1-52](file://backend/app/graph.py#L1-L52)
- [backend/app/state.py:5-21](file://backend/app/state.py#L5-L21)
- [frontend/app.py:10-270](file://frontend/app.py#L10-L270)
- [mcp_server/server.py:1-25](file://mcp_server/server.py#L1-L25)

**Section sources**
- [README.md:8-11](file://README.md#L8-L11)
- [backend/langgraph.json:1-8](file://backend/langgraph.json#L1-L8)

## Core Components
- LangGraph workflow: Defines a four-agent pipeline (Supervisor, Diagnostic, PhysicianReview, Report) with state-driven routing and an interrupt before the physician review.
- State schema: Encapsulates conversation messages, routing decisions, and clinical metadata (e.g., question count, interim care, diagnostic summary, final report).
- FastAPI backend: Exposes endpoints to start sessions, resume consultations, fetch state, and retrieve reports. Manages MCP client lifecycle and integrates human-in-the-loop.
- MCP integration: Provides medical guidelines and red flags to the diagnostic agent during symptom evaluation.
- Streamlit frontend: Guides users through four screens: initial case entry, interactive questioning, physician review, and final report display.

**Section sources**
- [backend/app/graph.py:1-52](file://backend/app/graph.py#L1-L52)
- [backend/app/state.py:5-21](file://backend/app/state.py#L5-L21)
- [backend/app/api.py:42-168](file://backend/app/api.py#L42-L168)
- [backend/app/tools/mcp_client.py:13-66](file://backend/app/tools/mcp_client.py#L13-L66)
- [frontend/app.py:17-270](file://frontend/app.py#L17-L270)

## Architecture Overview
The system follows a clear separation of concerns:
- Frontend handles user input and displays state transitions across four screens.
- Backend manages conversation threads, agent orchestration, and state persistence.
- MCP server supplies standardized medical guidance and red flags.

```mermaid
sequenceDiagram
participant User as "User"
participant UI as "Streamlit Frontend"
participant API as "FastAPI Backend"
participant Graph as "LangGraph Workflow"
participant Diag as "Diagnostic Agent"
participant MCP as "MCP Server"
User->>UI : Enter initial case
UI->>API : POST /sessions/start
API->>Graph : Run until pause (before physician review)
Graph->>Diag : Execute diagnostic steps
Diag->>MCP : Request guidelines for symptom
MCP-->>Diag : Guidelines and red flags
Diag-->>Graph : Updated state (questions, interim care)
Graph-->>API : Paused state (waiting for physician)
API-->>UI : Status "waiting_physician"
User->>UI : Provide physician treatment
UI->>API : POST /consultation/resume (with treatment)
API->>Graph : Resume and run report agent
Graph-->>API : Final state with report
API-->>UI : Status "FINISH"
UI->>API : GET /consultation/{thread_id}/report
API-->>UI : Final report
```

**Diagram sources**
- [frontend/app.py:60-270](file://frontend/app.py#L60-L270)
- [backend/app/api.py:42-168](file://backend/app/api.py#L42-L168)
- [backend/app/graph.py:18-51](file://backend/app/graph.py#L18-L51)
- [backend/app/nodes/diagnostic_agent.py:397-503](file://backend/app/nodes/diagnostic_agent.py#L397-L503)
- [backend/app/tools/mcp_client.py:55-66](file://backend/app/tools/mcp_client.py#L55-L66)
- [mcp_server/server.py:6-22](file://mcp_server/server.py#L6-L22)

## Detailed Component Analysis

### LangGraph Workflow and State
- The workflow defines four named nodes and uses a shared state schema to coordinate transitions.
- Routing is controlled by the Supervisor node, which evaluates state and directs the flow toward the Diagnostic agent, PhysicianReview, Report agent, or FINISH.
- The graph is compiled with a memory saver and interrupts before the PhysicianReview node to enable human-in-the-loop.

```mermaid
flowchart TD
Start(["START"]) --> Supervisor["Supervisor node"]
Supervisor --> |diagnostic_agent| Diagnostic["Diagnostic agent"]
Supervisor --> |physician_review| Physician["PhysicianReview node"]
Supervisor --> |report_agent| Report["Report agent"]
Supervisor --> |FINISH| End(["END"])
Diagnostic --> Supervisor
Physician --> Supervisor
Report --> Supervisor
```

**Diagram sources**
- [backend/app/graph.py:11-39](file://backend/app/graph.py#L11-L39)
- [backend/app/nodes/supervisor.py:6-32](file://backend/app/nodes/supervisor.py#L6-L32)

**Section sources**
- [backend/app/graph.py:1-52](file://backend/app/graph.py#L1-L52)
- [backend/app/state.py:5-21](file://backend/app/state.py#L5-L21)

### Diagnostic Agent
- Asks up to five targeted questions based on symptom detection and previous answers.
- After five questions, generates personalized interim care recommendations and a diagnostic summary.
- Integrates MCP medical guidelines to surface red flags and general guidance during symptom evaluation.
- Uses tools to ask questions, record interim care, and fetch guidelines.

```mermaid
flowchart TD
A["Start diagnostic step"] --> B["Analyze last patient message"]
B --> C{"Question count < 5?"}
C --> |Yes| D["Generate intelligent question"]
C --> |No| E["Analyze case and generate recommendations"]
D --> F["Update question_count and return"]
E --> G["Set interim_care, diagnostic_summary,<br/>symptoms_analysis, risk_factors,<br/>disease_type, disease_confidence"]
F --> H["Wait for patient response"]
G --> H
```

**Diagram sources**
- [backend/app/nodes/diagnostic_agent.py:14-60](file://backend/app/nodes/diagnostic_agent.py#L14-L60)
- [backend/app/nodes/diagnostic_agent.py:409-503](file://backend/app/nodes/diagnostic_agent.py#L409-L503)
- [backend/app/tools/patient_tools.py:3-13](file://backend/app/tools/patient_tools.py#L3-L13)
- [backend/app/tools/care_tools.py:3-11](file://backend/app/tools/care_tools.py#L3-L11)
- [backend/app/tools/mcp_client.py:55-66](file://backend/app/tools/mcp_client.py#L55-L66)

**Section sources**
- [backend/app/nodes/diagnostic_agent.py:397-503](file://backend/app/nodes/diagnostic_agent.py#L397-L503)

### Physician Review Node
- Acts as a human-in-the-loop gate. The workflow interrupts here and waits for physician treatment input injected via the API.
- On resume, acknowledges the physician’s treatment and continues to the Report agent.

```mermaid
flowchart TD
A["Interrupted before PhysicianReview"] --> B["API receives physician_treatment"]
B --> C["Update state with physician_treatment"]
C --> D["Resume graph execution"]
D --> E["PhysicianReview node sets acknowledgment message"]
E --> F["Return to Supervisor"]
```

**Diagram sources**
- [backend/app/nodes/physician_review.py:4-18](file://backend/app/nodes/physician_review.py#L4-L18)
- [backend/app/api.py:71-125](file://backend/app/api.py#L71-L125)

**Section sources**
- [backend/app/nodes/physician_review.py:1-18](file://backend/app/nodes/physician_review.py#L1-L18)

### Report Agent
- Generates a structured, professional report combining interim care, physician review, and a concise conclusion.
- Falls back to a deterministic report generator if the Gemini LLM key is unavailable.

```mermaid
flowchart TD
A["Run report agent"] --> B{"LLM available?"}
B --> |Yes| C["Invoke Gemini LLM with context"]
B --> |No| D["Build structured report from analysis"]
C --> E["Store final_report and acknowledgment"]
D --> E
```

**Diagram sources**
- [backend/app/nodes/report_agent.py:22-63](file://backend/app/nodes/report_agent.py#L22-L63)

**Section sources**
- [backend/app/nodes/report_agent.py:10-63](file://backend/app/nodes/report_agent.py#L10-L63)

### MCP Medical Guidelines Integration
- The MCP client initializes a session with the MCP server and exposes an async tool to fetch guidelines for a given symptom.
- The diagnostic agent uses this tool to enrich its recommendations with standardized red flags and guidance.

```mermaid
sequenceDiagram
participant Diag as "Diagnostic Agent"
participant MCPClient as "MCP Client"
participant MCPServer as "MCP Server"
Diag->>MCPClient : Call get_medical_guidelines(symptom)
MCPClient->>MCPServer : Tool invocation
MCPServer-->>MCPClient : Guidelines and red flags
MCPClient-->>Diag : Text content
```

**Diagram sources**
- [backend/app/tools/mcp_client.py:13-28](file://backend/app/tools/mcp_client.py#L13-L28)
- [backend/app/tools/mcp_client.py:55-66](file://backend/app/tools/mcp_client.py#L55-L66)
- [mcp_server/server.py:6-22](file://mcp_server/server.py#L6-L22)

**Section sources**
- [backend/app/tools/mcp_client.py:1-66](file://backend/app/tools/mcp_client.py#L1-L66)
- [mcp_server/server.py:1-25](file://mcp_server/server.py#L1-L25)

### Web Interface (Streamlit)
- Four-screen flow:
  1) Initial case entry and session start.
  2) Interactive questioning while the agent collects symptoms.
  3) Human-in-the-loop physician review with treatment input.
  4) Final report retrieval and display.
- Robust error handling and retry logic for API calls.

```mermaid
flowchart TD
A["Screen 1: Initial case"] --> B["POST /sessions/start"]
B --> C["Status: active"]
C --> D["Screen 2: Questions"]
D --> E{"Next step?"}
E --> |More questions| D
E --> |Interim care ready| F["Status: waiting_physician"]
F --> G["Screen 3: Physician review"]
G --> H["POST /consultation/resume (treatment)"]
H --> I["Status: FINISH"]
I --> J["Screen 4: Final report"]
```

**Diagram sources**
- [frontend/app.py:59-270](file://frontend/app.py#L59-L270)

**Section sources**
- [frontend/app.py:17-270](file://frontend/app.py#L17-L270)

## Dependency Analysis
- Backend depends on LangGraph for workflow orchestration, LangChain for LLM integration and tools, FastAPI for REST APIs, and MCP for external guidelines.
- Frontend depends on Streamlit and Requests for UI and HTTP communication.
- MCP server provides a standalone tool implementation compatible with the MCP client.

```mermaid
graph LR
UI["Streamlit Frontend"] --> API["FastAPI Backend"]
API --> LG["LangGraph"]
API --> LC["LangChain"]
API --> MCP["MCP Client"]
MCP --> MCPS["MCP Server"]
API --> FS["Filesystem<br/>langgraph.json"]
```

**Diagram sources**
- [backend/requirements.txt:1-11](file://backend/requirements.txt#L1-L11)
- [frontend/requirements.txt:1-4](file://frontend/requirements.txt#L1-L4)
- [mcp_server/requirements.txt:1-3](file://mcp_server/requirements.txt#L1-L3)
- [backend/langgraph.json:1-8](file://backend/langgraph.json#L1-L8)

**Section sources**
- [backend/requirements.txt:1-11](file://backend/requirements.txt#L1-L11)
- [frontend/requirements.txt:1-4](file://frontend/requirements.txt#L1-L4)
- [mcp_server/requirements.txt:1-3](file://mcp_server/requirements.txt#L1-L3)

## Performance Considerations
- Asynchronous streaming: The backend streams graph updates to the UI, reducing latency and enabling responsive interactions.
- Memory saver: The graph uses an in-memory checkpoint to maintain state across resumes, balancing simplicity and performance.
- Tool execution: MCP calls are asynchronous; ensure the MCP server remains responsive to avoid delays.
- Frontend retries: The Streamlit app retries failed API calls with timeouts to improve reliability.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Backend not reachable: Verify the backend is running on the configured port and environment variables are loaded.
- MCP initialization failure: Confirm the MCP server path resolves correctly and the MCP client can spawn the server process.
- Missing LLM keys: The report agent requires a Gemini API key; ensure the environment variable is set.
- Timeout errors: Increase timeouts or reduce concurrent operations if the system becomes slow.
- Session not found: Ensure the thread ID is preserved in the frontend session state.

**Section sources**
- [frontend/app.py:17-41](file://frontend/app.py#L17-L41)
- [backend/app/api.py:28-40](file://backend/app/api.py#L28-L40)
- [backend/app/nodes/report_agent.py:24-30](file://backend/app/nodes/report_agent.py#L24-L30)

## Conclusion
This academic project demonstrates a practical multi-agent medical consultation workflow integrating LangGraph, FastAPI, Streamlit, and MCP. It simulates a preliminary clinical orientation process with structured questioning, interim care recommendations, physician review, and a final report. The system is designed for learning and experimentation, emphasizing responsible use and clear disclaimers.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices
- Academic disclaimer: The system does not replace professional medical care and provides no definitive diagnosis.
- Environment variables: Ensure OPENAI_API_KEY and GEMINI_API_KEY are configured for optimal agent behavior.
- Running the system: Follow the installation and launch steps outlined in the repository’s README.

**Section sources**
- [README.md:5-7](file://README.md#L5-L7)
- [README.md:17-52](file://README.md#L17-L52)