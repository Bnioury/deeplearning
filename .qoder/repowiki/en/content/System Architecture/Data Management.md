# Data Management

<cite>
**Referenced Files in This Document**
- [state.py](file://backend/app/state.py)
- [graph.py](file://backend/app/graph.py)
- [api.py](file://backend/app/api.py)
- [diagnostic_agent.py](file://backend/app/nodes/diagnostic_agent.py)
- [physician_review.py](file://backend/app/nodes/physician_review.py)
- [report_agent.py](file://backend/app/nodes/report_agent.py)
- [supervisor.py](file://backend/app/nodes/supervisor.py)
- [mcp_client.py](file://backend/app/tools/mcp_client.py)
- [care_tools.py](file://backend/app/tools/care_tools.py)
- [patient_tools.py](file://backend/app/tools/patient_tools.py)
- [server.py](file://mcp_server/server.py)
- [requirements.txt](file://backend/requirements.txt)
- [README.md](file://README.md)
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
This document explains the data management architecture of a multi-agent medical consultation system. It focuses on the typed state model, tool integration patterns, external service communication via the MCP protocol, data validation rules, and state persistence. It also documents the tool architecture for integrating external services such as MCP medical guidelines, patient information systems, and care coordination tools, along with data transformation patterns, error handling, and security considerations for handling sensitive medical data.

## Project Structure
The system is organized into:
- Backend API and orchestration (FastAPI + LangGraph)
- Nodes representing agents and supervisors
- Tools for external integrations (MCP client, care tools, patient tools)
- MCP server providing guideline services
- Frontend (Streamlit) for user interaction

```mermaid
graph TB
subgraph "Backend"
API["FastAPI app<br/>/api.py"]
Graph["StateGraph<br/>/graph.py"]
State["Typed State Model<br/>/state.py"]
Nodes["Agents & Supervisor<br/>nodes/*"]
Tools["Tools<br/>tools/*"]
end
subgraph "External Services"
MCP_Server["MCP Server<br/>mcp_server/server.py"]
end
API --> Graph
Graph --> State
Graph --> Nodes
Nodes --> Tools
Tools --> MCP_Server
```

**Diagram sources**
- [api.py:14-168](file://backend/app/api.py#L14-L168)
- [graph.py:1-52](file://backend/app/graph.py#L1-L52)
- [state.py:5-21](file://backend/app/state.py#L5-L21)
- [diagnostic_agent.py:409-503](file://backend/app/nodes/diagnostic_agent.py#L409-L503)
- [physician_review.py:4-18](file://backend/app/nodes/physician_review.py#L4-L18)
- [report_agent.py:22-63](file://backend/app/nodes/report_agent.py#L22-L63)
- [supervisor.py:6-32](file://backend/app/nodes/supervisor.py#L6-L32)
- [mcp_client.py:29-66](file://backend/app/tools/mcp_client.py#L29-L66)
- [server.py:6-22](file://mcp_server/server.py#L6-L22)

**Section sources**
- [README.md:8-11](file://README.md#L8-L11)
- [requirements.txt:1-11](file://backend/requirements.txt#L1-L11)

## Core Components
- Typed State Model: Defines the shared state shape used across agents and nodes.
- State Graph: Orchestrates transitions between agents and supervisors.
- Agents: Diagnostic, Physician Review, Report; each transforms state and interacts with tools.
- Tools: MCP client, care recommendations, and patient question tool.
- API Layer: Starts sessions, resumes consultations, and exposes state and reports.

Key responsibilities:
- State validation and normalization occur implicitly through typed keys and defaults.
- Persistence is enabled via a memory saver with interrupts for human-in-the-loop.
- External services are integrated via MCP tools with async execution and error propagation.

**Section sources**
- [state.py:5-21](file://backend/app/state.py#L5-L21)
- [graph.py:44-52](file://backend/app/graph.py#L44-L52)
- [api.py:42-126](file://backend/app/api.py#L42-L126)

## Architecture Overview
The system uses a state machine with four primary nodes:
- Supervisor: Decides next step based on state flags.
- Diagnostic Agent: Asks up to five questions, gathers symptoms, and recommends interim care.
- Physician Review: Human-in-the-loop node that captures physician treatment.
- Report Agent: Generates a structured final report.

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "FastAPI /api.py"
participant Graph as "StateGraph /graph.py"
participant Supervisor as "supervisor_node"
participant Diag as "diagnostic_agent_node"
participant MCP as "MCP Tool"
participant Doc as "physician_review_node"
participant Report as "report_agent_node"
Client->>API : POST /consultation/start
API->>Graph : start session with initial state
Graph->>Supervisor : evaluate next
Supervisor-->>Graph : "diagnostic_agent"
Graph->>Diag : run node
Diag->>MCP : get_medical_guidelines(symptom)
MCP-->>Diag : guidelines
Diag-->>Graph : state updates (messages, question_count, interim_care)
Graph->>Supervisor : evaluate next
Supervisor-->>Graph : "physician_review" (when conditions met)
Graph->>Doc : pause before node (interrupt)
Client->>API : POST /consultation/resume (with physician_treatment)
API->>Graph : update state with physician_treatment
Graph->>Report : generate final report
Report-->>API : final_report
API-->>Client : response
```

**Diagram sources**
- [api.py:42-126](file://backend/app/api.py#L42-L126)
- [graph.py:20-39](file://backend/app/graph.py#L20-L39)
- [supervisor.py:6-32](file://backend/app/nodes/supervisor.py#L6-L32)
- [diagnostic_agent.py:409-503](file://backend/app/nodes/diagnostic_agent.py#L409-L503)
- [mcp_client.py:55-66](file://backend/app/tools/mcp_client.py#L55-L66)
- [physician_review.py:4-18](file://backend/app/nodes/physician_review.py#L4-L18)
- [report_agent.py:22-63](file://backend/app/nodes/report_agent.py#L22-L63)

## Detailed Component Analysis

### Typed State Dictionary Structure
The MedicalState defines a TypedDict with:
- messages: Annotated list for accumulating conversation messages
- next: Literal routing target among diagnostic_agent, physician_review, report_agent, FINISH
- question_count: Integer counter for diagnostic questions
- interim_care: String for interim care recommendations
- diagnostic_summary: String summary of the case
- physician_treatment: String for physician’s treatment note
- final_report: String for the generated report
- symptoms_analysis: List of detected symptoms
- risk_factors: List of identified risk factors
- disease_type: String for the suspected disease
- disease_confidence: Float confidence score

Validation and defaults:
- Total=False allows partial updates; missing keys default to None unless otherwise handled.
- Routing uses a Literal union for deterministic transitions.
- Numeric and list fields are validated implicitly by usage; callers should ensure types align with expectations.

```mermaid
classDiagram
class MedicalState {
+list messages
+Literal next
+int question_count
+string interim_care
+string diagnostic_summary
+string physician_treatment
+string final_report
+list symptoms_analysis
+list risk_factors
+string disease_type
+float disease_confidence
}
```

**Diagram sources**
- [state.py:5-21](file://backend/app/state.py#L5-L21)

**Section sources**
- [state.py:5-21](file://backend/app/state.py#L5-L21)

### State Graph and Persistence
- StateGraph is compiled with MemorySaver for checkpointing.
- Interrupts are configured before the physician_review node to enable human-in-the-loop.
- The supervisor router reads state.next to route control flow deterministically.

Persistence mechanisms:
- MemorySaver checkpoints the state at each step.
- Thread IDs identify concurrent sessions.
- Interrupts pause execution to allow external updates (e.g., physician_treatment).

```mermaid
flowchart TD
Start(["Start"]) --> Supervisor["Supervisor Node"]
Supervisor --> Route{"Evaluate state.next"}
Route --> |diagnostic_agent| Diag["Diagnostic Agent"]
Route --> |physician_review| Doc["Physician Review (interrupt)"]
Route --> |report_agent| Report["Report Agent"]
Route --> |FINISH| End(["End"])
Diag --> Supervisor
Doc --> Supervisor
Report --> Supervisor
```

**Diagram sources**
- [graph.py:20-39](file://backend/app/graph.py#L20-L39)
- [supervisor.py:6-32](file://backend/app/nodes/supervisor.py#L6-L32)

**Section sources**
- [graph.py:44-52](file://backend/app/graph.py#L44-L52)
- [graph.py:20-39](file://backend/app/graph.py#L20-L39)

### Diagnostic Agent: Data Transformation and Tool Integration
Responsibilities:
- Ask up to five targeted questions based on symptom detection.
- Use MCP tool to retrieve guidelines and red flags for a symptom.
- Generate interim care recommendations and populate state fields.
- Transition to physician_review after sufficient data collection.

Key transformations:
- Symptom detection and keyword matching produce structured analysis.
- Confidence scoring selects a disease profile and influences recommendations.
- Recommendations are aggregated into a single interim_care string.

Tool integration:
- Uses ask_patient to prompt the user and capture responses.
- Uses recommend_interim_care to record interim care.
- Uses mcp_medical_guidelines (StructuredTool) to call MCP asynchronously.

```mermaid
sequenceDiagram
participant Diag as "diagnostic_agent_node"
participant MCP as "mcp_medical_guidelines"
participant Tools as "Tools"
participant State as "MedicalState"
Diag->>Tools : ask_patient(question)
Tools-->>Diag : "Question asked. Waiting for patient response..."
Diag->>MCP : call_tool("get_medical_guidelines", {symptom})
MCP-->>Diag : guidelines + red flags
Diag->>State : update messages, question_count, interim_care, summaries
Diag->>Tools : recommend_interim_care(recommendation)
Tools-->>Diag : "Interim care recorded"
```

**Diagram sources**
- [diagnostic_agent.py:409-503](file://backend/app/nodes/diagnostic_agent.py#L409-L503)
- [mcp_client.py:55-66](file://backend/app/tools/mcp_client.py#L55-L66)
- [patient_tools.py:3-13](file://backend/app/tools/patient_tools.py#L3-L13)
- [care_tools.py:3-11](file://backend/app/tools/care_tools.py#L3-L11)

**Section sources**
- [diagnostic_agent.py:14-284](file://backend/app/nodes/diagnostic_agent.py#L14-L284)
- [diagnostic_agent.py:409-503](file://backend/app/nodes/diagnostic_agent.py#L409-L503)
- [mcp_client.py:29-66](file://backend/app/tools/mcp_client.py#L29-L66)

### Physician Review: Human-in-the-Loop Integration
- Pauses execution before this node via interrupt configuration.
- On resume, expects physician_treatment to be provided via API.
- Captures the treatment into state and continues the workflow.

```mermaid
flowchart TD
A["Interrupt before physician_review"] --> B["Wait for API update_state with physician_treatment"]
B --> C["Resume graph to report_agent"]
```

**Diagram sources**
- [graph.py:47-51](file://backend/app/graph.py#L47-L51)
- [api.py:80-103](file://backend/app/api.py#L80-L103)
- [physician_review.py:4-18](file://backend/app/nodes/physician_review.py#L4-L18)

**Section sources**
- [graph.py:47-51](file://backend/app/graph.py#L47-L51)
- [api.py:80-103](file://backend/app/api.py#L80-L103)
- [physician_review.py:4-18](file://backend/app/nodes/physician_review.py#L4-L18)

### Report Agent: Final Report Generation
- Generates a structured report using either a local generator or an LLM (Gemini) if available.
- Reads interim_care and physician_treatment from state.
- Stores final_report in state for retrieval.

```mermaid
sequenceDiagram
participant Report as "report_agent_node"
participant State as "MedicalState"
participant LLM as "Gemini (optional)"
Report->>State : read interim_care, physician_treatment
alt LLM available
Report->>LLM : generate report
LLM-->>Report : markdown report
else Local generator
Report->>Report : generate_professional_report(...)
end
Report->>State : set final_report
```

**Diagram sources**
- [report_agent.py:22-63](file://backend/app/nodes/report_agent.py#L22-L63)

**Section sources**
- [report_agent.py:22-63](file://backend/app/nodes/report_agent.py#L22-L63)

### API Layer: Session Lifecycle and State Updates
Endpoints:
- POST /consultation/start: Initializes a new session with a UUID thread_id and runs the graph until it pauses.
- POST /consultation/resume: Resumes based on whether the graph is waiting for physician or patient input; updates state accordingly.
- GET /consultation/{thread_id}: Returns current state (including messages, next, and final_report).
- GET /consultation/{thread_id}/report: Returns the final_report when available.

Startup/shutdown:
- Initializes MCP client on startup using a resolved path to the MCP server script.
- Cleans up MCP resources on shutdown.

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "FastAPI"
participant Graph as "StateGraph"
participant State as "MedicalState"
Client->>API : POST /consultation/start
API->>Graph : run with initial_state
Graph-->>API : paused state
API-->>Client : {thread_id, response}
Client->>API : POST /consultation/resume (patient)
API->>Graph : update_state with HumanMessage
Graph-->>API : new paused state
API-->>Client : {status, response}
Client->>API : POST /consultation/resume (physician)
API->>Graph : update_state with physician_treatment
Graph-->>API : next phase
API-->>Client : {status, response}
```

**Diagram sources**
- [api.py:42-126](file://backend/app/api.py#L42-L126)
- [graph.py:44-52](file://backend/app/graph.py#L44-L52)

**Section sources**
- [api.py:28-40](file://backend/app/api.py#L28-L40)
- [api.py:42-126](file://backend/app/api.py#L42-L126)

### External Service Communication: MCP Integration
- MCP client initializes a session via stdio transport and registers a session.
- A structured tool wraps an async MCP call to retrieve guidelines for a symptom.
- The MCP server implements a tool endpoint returning guidelines and red flags.

```mermaid
sequenceDiagram
participant Diag as "diagnostic_agent_node"
participant MCP_Client as "mcp_client.py"
participant MCP_Server as "mcp_server/server.py"
Diag->>MCP_Client : StructuredTool.async_mcp_call(symptom)
MCP_Client->>MCP_Server : call_tool("get_medical_guidelines", {symptom})
MCP_Server-->>MCP_Client : guidelines + red flags
MCP_Client-->>Diag : result.content[0].text
```

**Diagram sources**
- [mcp_client.py:13-28](file://backend/app/tools/mcp_client.py#L13-L28)
- [mcp_client.py:55-66](file://backend/app/tools/mcp_client.py#L55-L66)
- [server.py:6-22](file://mcp_server/server.py#L6-L22)

**Section sources**
- [mcp_client.py:13-28](file://backend/app/tools/mcp_client.py#L13-L28)
- [mcp_client.py:55-66](file://backend/app/tools/mcp_client.py#L55-L66)
- [server.py:6-22](file://mcp_server/server.py#L6-L22)

### Data Validation Rules and Error Handling
Validation rules:
- TypedDict keys enforce presence of specific fields; defaults are handled by the caller.
- Routing uses a Literal union to prevent invalid next values.
- Numeric fields (question_count, disease_confidence) should be validated before use.

Error handling:
- MCP tool returns an error message if the session is not initialized.
- API validates presence of physician_treatment when resuming from physician_review.
- LLM availability is checked; falls back to local report generation if unavailable.

Security considerations:
- Environment variables for API keys are loaded from .env.
- No sensitive data is persisted beyond the in-memory checkpointer unless explicitly configured otherwise.
- MCP communication uses stdio transport; ensure secure process isolation.

**Section sources**
- [state.py:7-12](file://backend/app/state.py#L7-L12)
- [mcp_client.py:36-38](file://backend/app/tools/mcp_client.py#L36-L38)
- [api.py:82-83](file://backend/app/api.py#L82-L83)
- [report_agent.py:24-30](file://backend/app/nodes/report_agent.py#L24-L30)

## Dependency Analysis
External dependencies and integrations:
- LangGraph: StateGraph, MemorySaver, interrupts
- LangChain: Tools, Messages, LLM bindings
- MCP: ClientSession, stdio transport, FastMCP server
- FastAPI: API endpoints and lifecycle events
- Google Generative AI: Optional LLM for report generation

```mermaid
graph LR
API["FastAPI /api.py"] --> Graph["StateGraph /graph.py"]
Graph --> State["MedicalState /state.py"]
Graph --> Nodes["Nodes /nodes/*"]
Nodes --> Tools["Tools /tools/*"]
Tools --> MCP_Client["mcp_client.py"]
MCP_Client --> MCP_Server["mcp_server/server.py"]
API --> External["External Services"]
```

**Diagram sources**
- [requirements.txt:1-11](file://backend/requirements.txt#L1-L11)
- [api.py:14-168](file://backend/app/api.py#L14-L168)
- [graph.py:1-52](file://backend/app/graph.py#L1-L52)
- [state.py:5-21](file://backend/app/state.py#L5-L21)
- [mcp_client.py:1-66](file://backend/app/tools/mcp_client.py#L1-L66)
- [server.py:1-25](file://mcp_server/server.py#L1-L25)

**Section sources**
- [requirements.txt:1-11](file://backend/requirements.txt#L1-L11)

## Performance Considerations
- Asynchronous MCP calls avoid blocking the main event loop; ensure the tool is invoked via StructuredTool to preserve async semantics.
- MemorySaver checkpoints frequently; consider persistence backends for production workloads.
- Report generation can be expensive; fall back to local generation when LLM is unavailable.
- Symptom detection and confidence scoring are lightweight; keep keyword lists concise and avoid excessive regex operations.

## Troubleshooting Guide
Common issues and resolutions:
- MCP client not initialized: Ensure startup event runs and the MCP server path resolves correctly.
- Missing physician_treatment on resume: Provide physician_treatment when resuming from physician_review.
- LLM key missing: Set the Gemini API key in environment variables.
- State not found: Verify thread_id correctness and that the session was started.

**Section sources**
- [api.py:28-40](file://backend/app/api.py#L28-L40)
- [api.py:82-83](file://backend/app/api.py#L82-L83)
- [report_agent.py:24-30](file://backend/app/nodes/report_agent.py#L24-L30)

## Conclusion
The system employs a typed state model, a deterministic state graph, and asynchronous tool integrations to manage a multi-agent medical consultation workflow. MCP enables external guideline retrieval, while human-in-the-loop ensures physician oversight. State persistence and structured APIs support session continuity and reporting. Robust validation, error handling, and security practices protect sensitive data and maintain reliability.

## Appendices

### API Definitions
- POST /consultation/start
  - Request: initial_case (string)
  - Response: thread_id (string), status (string), response (string)
- POST /consultation/resume
  - Request: thread_id (string), message (optional string), physician_treatment (optional string)
  - Response: status (string), response (string)
- GET /consultation/{thread_id}
  - Response: status (string), question_count (int), interim_care (string), messages (list), next (string), final_report (string)
- GET /consultation/{thread_id}/report
  - Response: report (string)

**Section sources**
- [api.py:42-168](file://backend/app/api.py#L42-L168)