# System Architecture

<cite>
**Referenced Files in This Document**
- [README.md](file://README.md)
- [backend/app/api.py](file://backend/app/api.py)
- [backend/app/graph.py](file://backend/app/graph.py)
- [backend/app/state.py](file://backend/app/state.py)
- [backend/app/nodes/supervisor.py](file://backend/app/nodes/supervisor.py)
- [backend/app/nodes/diagnostic_agent.py](file://backend/app/nodes/diagnostic_agent.py)
- [backend/app/nodes/physician_review.py](file://backend/app/nodes/physician_review.py)
- [backend/app/nodes/report_agent.py](file://backend/app/nodes/report_agent.py)
- [backend/app/tools/mcp_client.py](file://backend/app/tools/mcp_client.py)
- [backend/app/tools/patient_tools.py](file://backend/app/tools/patient_tools.py)
- [backend/app/tools/care_tools.py](file://backend/app/tools/care_tools.py)
- [backend/langgraph.json](file://backend/langgraph.json)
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
This document describes the architecture of the Multi-Agent Medical Diagnostic System, a FastAPI-powered backend orchestrating a LangGraph workflow with four specialized agents, a Streamlit frontend for user interaction, and an MCP-compliant medical guidelines service. The system follows a state-machine approach with a memory checkpoint system to support long-running, multi-turn conversations and human-in-the-loop reviews. It emphasizes modular tool architecture, robust state management, and clear API communication patterns.

## Project Structure
The system is organized into four primary modules:
- Backend (FastAPI + LangGraph): Orchestrates the workflow, manages state, and exposes REST endpoints.
- Frontend (Streamlit): Provides a conversational UI with retry logic and error handling.
- MCP Server: Supplies standardized medical guidelines via the MCP protocol.
- Shared Tools: Modular tools enabling agent actions (asking questions, recommending interim care, retrieving guidelines).

```mermaid
graph TB
subgraph "Backend"
API["FastAPI app<br/>REST endpoints"]
Graph["LangGraph workflow<br/>StateMachine"]
State["TypedDict state"]
Supervisor["Supervisor node"]
DiagAgent["Diagnostic agent node"]
DocReview["Physician review node"]
ReportAgent["Report agent node"]
Tools["Tools<br/>patient_tools, care_tools, mcp_client"]
end
subgraph "Frontend"
UI["Streamlit app<br/>UI screens"]
end
subgraph "MCP Server"
MCPServer["MCP medical guidelines server"]
end
UI --> API
API --> Graph
Graph --> Supervisor
Graph --> DiagAgent
Graph --> DocReview
Graph --> ReportAgent
DiagAgent --> Tools
Tools --> MCPServer
API --> UI
```

**Diagram sources**
- [backend/app/api.py:1-168](file://backend/app/api.py#L1-L168)
- [backend/app/graph.py:1-52](file://backend/app/graph.py#L1-L52)
- [backend/app/state.py:1-21](file://backend/app/state.py#L1-L21)
- [backend/app/nodes/supervisor.py:1-32](file://backend/app/nodes/supervisor.py#L1-L32)
- [backend/app/nodes/diagnostic_agent.py:1-503](file://backend/app/nodes/diagnostic_agent.py#L1-L503)
- [backend/app/nodes/physician_review.py:1-18](file://backend/app/nodes/physician_review.py#L1-L18)
- [backend/app/nodes/report_agent.py:1-63](file://backend/app/nodes/report_agent.py#L1-L63)
- [backend/app/tools/mcp_client.py:1-66](file://backend/app/tools/mcp_client.py#L1-L66)
- [backend/app/tools/patient_tools.py:1-13](file://backend/app/tools/patient_tools.py#L1-L13)
- [backend/app/tools/care_tools.py:1-11](file://backend/app/tools/care_tools.py#L1-L11)
- [frontend/app.py:1-270](file://frontend/app.py#L1-L270)
- [mcp_server/server.py:1-25](file://mcp_server/server.py#L1-L25)

**Section sources**
- [README.md:1-52](file://README.md#L1-L52)
- [backend/app/api.py:1-168](file://backend/app/api.py#L1-L168)
- [backend/app/graph.py:1-52](file://backend/app/graph.py#L1-L52)
- [backend/app/state.py:1-21](file://backend/app/state.py#L1-L21)
- [frontend/app.py:1-270](file://frontend/app.py#L1-L270)
- [mcp_server/server.py:1-25](file://mcp_server/server.py#L1-L25)

## Core Components
- FastAPI Backend
  - Exposes endpoints for session lifecycle, consultation state retrieval, and report generation.
  - Initializes and cleans up the MCP client during startup/shutdown.
  - Streams LangGraph state transitions and extracts the latest AI message for responses.

- LangGraph Workflow
  - State machine with four nodes: Supervisor, Diagnostic Agent, Physician Review, Report Agent.
  - Uses a MemorySaver checkpoint and interrupts before the Physician Review node to enable human-in-the-loop.

- State Management
  - TypedDict defines the shared state across nodes, including messages, routing hints, counts, and diagnostic metadata.

- Modular Tools
  - ask_patient: Signals the agent to pose a question; the workflow waits for a HumanMessage.
  - recommend_interim_care: Records interim care recommendations.
  - mcp_medical_guidelines: Async tool to fetch standardized guidelines from the MCP server.

- Streamlit Frontend
  - Manages session lifecycle, retries, and error handling.
  - Presents three screens: initial case intake, patient question loop, physician review, and final report.

- MCP Medical Guidelines Service
  - Provides symptom-specific guidelines and red flags via an MCP-compatible interface.

**Section sources**
- [backend/app/api.py:1-168](file://backend/app/api.py#L1-L168)
- [backend/app/graph.py:1-52](file://backend/app/graph.py#L1-L52)
- [backend/app/state.py:1-21](file://backend/app/state.py#L1-L21)
- [backend/app/nodes/diagnostic_agent.py:1-503](file://backend/app/nodes/diagnostic_agent.py#L1-L503)
- [backend/app/nodes/physician_review.py:1-18](file://backend/app/nodes/physician_review.py#L1-L18)
- [backend/app/nodes/report_agent.py:1-63](file://backend/app/nodes/report_agent.py#L1-L63)
- [backend/app/tools/patient_tools.py:1-13](file://backend/app/tools/patient_tools.py#L1-L13)
- [backend/app/tools/care_tools.py:1-11](file://backend/app/tools/care_tools.py#L1-L11)
- [backend/app/tools/mcp_client.py:1-66](file://backend/app/tools/mcp_client.py#L1-L66)
- [frontend/app.py:1-270](file://frontend/app.py#L1-L270)
- [mcp_server/server.py:1-25](file://mcp_server/server.py#L1-L25)

## Architecture Overview
The system integrates four main components through well-defined interfaces:
- API Layer: FastAPI translates HTTP requests into LangGraph operations and returns structured responses.
- Orchestration Layer: LangGraph runs the state machine, routing between agents and persisting state checkpoints.
- Agent Layer: Four specialized agents implement diagnostic reasoning, physician review, and report generation.
- Tooling Layer: Modular tools encapsulate actions and external integrations (MCP).
- Frontend Layer: Streamlit renders UI screens and communicates with the backend via REST.
- MCP Layer: External guidelines service supplies standardized medical knowledge.

```mermaid
graph TB
Client["Client Browser"]
Streamlit["Streamlit Frontend"]
FastAPI["FastAPI Backend"]
LangGraph["LangGraph Workflow"]
Agents["Agents<br/>Supervisor | Diagnostic | Physician Review | Report"]
Tools["Tools<br/>ask_patient | recommend_interim_care | mcp_medical_guidelines"]
MCP["MCP Guidelines Server"]
Client --> Streamlit
Streamlit --> FastAPI
FastAPI --> LangGraph
LangGraph --> Agents
Agents --> Tools
Tools --> MCP
FastAPI --> Streamlit
```

**Diagram sources**
- [backend/app/api.py:1-168](file://backend/app/api.py#L1-L168)
- [backend/app/graph.py:1-52](file://backend/app/graph.py#L1-L52)
- [backend/app/nodes/diagnostic_agent.py:1-503](file://backend/app/nodes/diagnostic_agent.py#L1-L503)
- [backend/app/tools/mcp_client.py:1-66](file://backend/app/tools/mcp_client.py#L1-L66)
- [frontend/app.py:1-270](file://frontend/app.py#L1-L270)
- [mcp_server/server.py:1-25](file://mcp_server/server.py#L1-L25)

## Detailed Component Analysis

### State Machine and Memory Checkpoint System
- State Definition
  - TypedDict aggregates messages, routing hints, counters, and diagnostic metadata.
- Routing Logic
  - Supervisor node determines the next step based on state: diagnostic_agent, physician_review, report_agent, or FINISH.
- Checkpointing and Interruption
  - MemorySaver persists state; interrupt_before is configured before physician_review to pause execution for human input.
- Streaming Execution
  - The API streams intermediate values to capture the latest AI message after each step.

```mermaid
flowchart TD
Start(["Start"]) --> Supervisor["Supervisor decides next node"]
Supervisor --> DA["Diagnostic Agent"]
Supervisor --> PR["Physician Review"]
Supervisor --> RA["Report Agent"]
DA --> Supervisor
PR --> Supervisor
RA --> Supervisor
Supervisor --> |Interrupt| PR
PR --> Finish(["FINISH"])
```

**Diagram sources**
- [backend/app/graph.py:1-52](file://backend/app/graph.py#L1-L52)
- [backend/app/nodes/supervisor.py:1-32](file://backend/app/nodes/supervisor.py#L1-L32)

**Section sources**
- [backend/app/state.py:1-21](file://backend/app/state.py#L1-L21)
- [backend/app/graph.py:1-52](file://backend/app/graph.py#L1-L52)
- [backend/app/nodes/supervisor.py:1-32](file://backend/app/nodes/supervisor.py#L1-L32)

### Diagnostic Agent Node
- Responsibilities
  - Ask up to five targeted questions based on symptom detection.
  - Use MCP guidelines tool to enrich reasoning.
  - Generate interim care recommendations after five questions.
- Tool Integration
  - Manages tool calls manually to avoid complex ToolNode overhead.
  - Handles async MCP calls via a structured async tool wrapper.
- Fallback Behavior
  - Falls back to deterministic responses when LLM initialization fails.

```mermaid
sequenceDiagram
participant UI as "Streamlit"
participant API as "FastAPI"
participant LG as "LangGraph"
participant DA as "Diagnostic Agent"
participant Tools as "Tools"
participant MCP as "MCP Server"
UI->>API : "POST /consultation/resume"
API->>LG : "astream(state)"
LG->>DA : "invoke(state)"
DA->>Tools : "ask_patient()"
DA->>Tools : "recommend_interim_care()"
DA->>Tools : "get_medical_guidelines(symptom)"
Tools->>MCP : "call_tool(get_medical_guidelines)"
MCP-->>Tools : "guidelines + red flags"
Tools-->>DA : "ToolMessage"
DA-->>LG : "updates + messages"
LG-->>API : "intermediate values"
API-->>UI : "AI response"
```

**Diagram sources**
- [backend/app/api.py:71-125](file://backend/app/api.py#L71-L125)
- [backend/app/nodes/diagnostic_agent.py:409-503](file://backend/app/nodes/diagnostic_agent.py#L409-L503)
- [backend/app/tools/mcp_client.py:55-66](file://backend/app/tools/mcp_client.py#L55-L66)
- [mcp_server/server.py:6-22](file://mcp_server/server.py#L6-L22)

**Section sources**
- [backend/app/nodes/diagnostic_agent.py:1-503](file://backend/app/nodes/diagnostic_agent.py#L1-L503)
- [backend/app/tools/patient_tools.py:1-13](file://backend/app/tools/patient_tools.py#L1-L13)
- [backend/app/tools/care_tools.py:1-11](file://backend/app/tools/care_tools.py#L1-L11)
- [backend/app/tools/mcp_client.py:1-66](file://backend/app/tools/mcp_client.py#L1-L66)

### Physician Review Node (Human-in-the-Loop)
- Purpose
  - Acts as a placeholder for human input; the graph interrupts here and resumes when physician_treatment is injected via the API.
- Behavior
  - Reads physician_treatment from state and records acknowledgment.

```mermaid
sequenceDiagram
participant API as "FastAPI"
participant LG as "LangGraph"
participant PR as "Physician Review"
participant UI as "Streamlit"
UI->>API : "POST /consultation/resume<br/>with physician_treatment"
API->>LG : "aupdate_state({physician_treatment})"
LG->>PR : "invoke(state)"
PR-->>LG : "acknowledgment message"
LG-->>API : "state updates"
API-->>UI : "AI response"
```

**Diagram sources**
- [backend/app/api.py:71-125](file://backend/app/api.py#L71-L125)
- [backend/app/nodes/physician_review.py:1-18](file://backend/app/nodes/physician_review.py#L1-L18)

**Section sources**
- [backend/app/nodes/physician_review.py:1-18](file://backend/app/nodes/physician_review.py#L1-L18)
- [backend/app/api.py:71-125](file://backend/app/api.py#L71-L125)

### Report Agent Node
- Responsibilities
  - Generate a structured, professional report using collected context (interim care, physician treatment).
- Fallback Behavior
  - Falls back to deterministic report generation when LLM initialization fails.

```mermaid
flowchart TD
Start(["Invoke Report Agent"]) --> Collect["Collect interim_care and physician_treatment"]
Collect --> LLMCheck{"LLM available?"}
LLMCheck --> |Yes| GenerateLLM["Generate report via LLM"]
LLMCheck --> |No| GenerateFallback["Generate structured report locally"]
GenerateLLM --> Save["Save final_report in state"]
GenerateFallback --> Save
Save --> End(["Return final_report"])
```

**Diagram sources**
- [backend/app/nodes/report_agent.py:1-63](file://backend/app/nodes/report_agent.py#L1-L63)

**Section sources**
- [backend/app/nodes/report_agent.py:1-63](file://backend/app/nodes/report_agent.py#L1-L63)

### API Communication Patterns
- Session Lifecycle
  - Start: Creates a thread_id, initializes state, and streams to the first pause.
  - Resume: Updates state based on user or physician input and resumes execution.
  - Retrieve: Returns current state, messages, and routing hints.
  - Report: Returns the finalized report when available.
- Error Handling
  - Explicit HTTP exceptions for missing threads and invalid states.
  - Robust message extraction supporting both LangChain message types and dict-like messages.

```mermaid
sequenceDiagram
participant UI as "Streamlit"
participant API as "FastAPI"
participant LG as "LangGraph"
UI->>API : "POST /sessions/start"
API->>LG : "astream(initial_state)"
LG-->>API : "intermediate values"
API-->>UI : "{thread_id, response}"
UI->>API : "POST /consultation/resume<br/>with message or physician_treatment"
API->>LG : "aget_state / aupdate_state / astream"
LG-->>API : "intermediate values"
API-->>UI : "{status, response}"
UI->>API : "GET /consultation/{thread_id}"
API->>LG : "aget_state"
LG-->>API : "state"
API-->>UI : "{status, messages, next, ...}"
UI->>API : "GET /consultation/{thread_id}/report"
API->>LG : "aget_state"
LG-->>API : "state"
API-->>UI : "{report}"
```

**Diagram sources**
- [backend/app/api.py:42-168](file://backend/app/api.py#L42-L168)

**Section sources**
- [backend/app/api.py:1-168](file://backend/app/api.py#L1-L168)

### Frontend Interaction Model
- Screens
  - Initial case intake: posts initial_case to start a session.
  - Question loop: displays chat history and sends patient replies.
  - Physician review: collects physician_treatment and triggers report generation.
  - Final report: retrieves and displays the generated report.
- Resilience
  - Retry logic and timeout handling for API calls.
  - Graceful error messaging and recovery prompts.

```mermaid
sequenceDiagram
participant UI as "Streamlit"
participant API as "FastAPI"
UI->>API : "GET / (health check)"
API-->>UI : "status : ok"
UI->>API : "POST /sessions/start"
API-->>UI : "{thread_id, response}"
loop While active
UI->>API : "GET /consultation/{thread_id}"
API-->>UI : "{status, messages, next}"
alt waiting for user
UI->>API : "POST /consultation/resume {message}"
API-->>UI : "{status, response}"
else waiting for physician
UI->>API : "POST /consultation/resume {physician_treatment}"
API-->>UI : "{status, response}"
end
end
UI->>API : "GET /consultation/{thread_id}/report"
API-->>UI : "{report}"
```

**Diagram sources**
- [frontend/app.py:1-270](file://frontend/app.py#L1-L270)
- [backend/app/api.py:127-168](file://backend/app/api.py#L127-L168)

**Section sources**
- [frontend/app.py:1-270](file://frontend/app.py#L1-L270)

### MCP Medical Guidelines Service
- Protocol
  - Implements an MCP-compatible tool get_medical_guidelines(symptom) returning guidelines and red flags.
- Integration
  - Backend initializes an MCP client pointing to the server script and exposes an async tool wrapper for agents.

```mermaid
sequenceDiagram
participant DA as "Diagnostic Agent"
participant MCPClient as "MCP Client"
participant MCPServer as "MCP Server"
DA->>MCPClient : "call_tool(get_medical_guidelines, {symptom})"
MCPClient->>MCPServer : "stdio transport"
MCPServer-->>MCPClient : "guidelines + red flags"
MCPClient-->>DA : "result"
```

**Diagram sources**
- [backend/app/tools/mcp_client.py:13-66](file://backend/app/tools/mcp_client.py#L13-L66)
- [mcp_server/server.py:6-22](file://mcp_server/server.py#L6-L22)

**Section sources**
- [backend/app/tools/mcp_client.py:1-66](file://backend/app/tools/mcp_client.py#L1-L66)
- [mcp_server/server.py:1-25](file://mcp_server/server.py#L1-L25)

## Dependency Analysis
- Internal Dependencies
  - API depends on LangGraph graph and state; nodes depend on tools and state.
  - Tools depend on MCP client; MCP client depends on MCP server.
- External Dependencies
  - Backend: langgraph, langchain-openai, langchain-google-genai, fastapi, uvicorn, mcp, httpx, python-dotenv.
  - Frontend: streamlit, requests, python-dotenv.
  - MCP Server: mcp, pydantic.

```mermaid
graph LR
subgraph "Backend"
A["FastAPI"]
B["LangGraph"]
C["State"]
D["Nodes"]
E["Tools"]
F["MCP Client"]
end
subgraph "Frontend"
G["Streamlit"]
end
subgraph "MCP Server"
H["MCP Server"]
end
G --> A
A --> B
B --> C
B --> D
D --> E
E --> F
F --> H
```

**Diagram sources**
- [backend/requirements.txt:1-11](file://backend/requirements.txt#L1-L11)
- [frontend/requirements.txt:1-4](file://frontend/requirements.txt#L1-L4)
- [mcp_server/requirements.txt:1-3](file://mcp_server/requirements.txt#L1-L3)

**Section sources**
- [backend/requirements.txt:1-11](file://backend/requirements.txt#L1-L11)
- [frontend/requirements.txt:1-4](file://frontend/requirements.txt#L1-L4)
- [mcp_server/requirements.txt:1-3](file://mcp_server/requirements.txt#L1-L3)

## Performance Considerations
- Streaming Execution
  - Using astream with stream_mode="values" allows incremental rendering and responsive UI updates.
- Checkpoint Persistence
  - MemorySaver provides in-memory persistence; for production, consider a durable checkpoint store to survive restarts.
- Tool Latency
  - MCP calls are asynchronous; ensure timeouts and retries to prevent UI stalls.
- LLM Initialization
  - Fallback logic avoids blocking the workflow if LLM keys are unavailable.
- Scalability
  - Stateless API endpoints scale horizontally behind a load balancer.
  - LangGraph instances can be scaled independently; ensure shared checkpoint storage for multi-instance deployments.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
- Backend Not Reachable
  - Verify API_URL in frontend matches backend port and that the backend is running.
- Session Not Found
  - Ensure thread_id exists; the API raises 404 when aget_state returns empty values.
- Missing Physician Treatment
  - Resuming from physician_review requires physician_treatment; the API raises 400 otherwise.
- Timeout or Connection Errors
  - Frontend implements retry logic; confirm network connectivity and server responsiveness.
- MCP Initialization Failure
  - Confirm the MCP server script path and that the MCP client is initialized during startup.

**Section sources**
- [backend/app/api.py:28-40](file://backend/app/api.py#L28-L40)
- [backend/app/api.py:76-78](file://backend/app/api.py#L76-L78)
- [backend/app/api.py:82-83](file://backend/app/api.py#L82-L83)
- [frontend/app.py:17-41](file://frontend/app.py#L17-L41)

## Conclusion
The Multi-Agent Medical Diagnostic System demonstrates a clean separation of concerns across the API, workflow engine, agents, tools, and UI. The state machine with memory checkpoints enables robust, multi-turn interactions and human-in-the-loop reviews. The modular tool architecture and MCP integration provide extensibility for additional capabilities. With appropriate checkpoint storage and production-grade deployment topologies, the system can scale to support concurrent sessions and reliable, responsive user experiences.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Deployment Topology
- Single-Host Development
  - Backend: FastAPI + Uvicorn on port 8000.
  - Frontend: Streamlit on default port.
  - MCP Server: Standalone process.
- Production Considerations
  - Load balancer for FastAPI replicas.
  - Shared checkpoint store for LangGraph persistence.
  - Containerization for all components with environment-specific .env files.

[No sources needed since this section provides general guidance]

### Environment Variables and Keys
- OPENAI_API_KEY: Required for diagnostic agent LLM.
- GEMINI_API_KEY: Required for report agent LLM.
- API_URL: Frontend target for backend API.

**Section sources**
- [README.md:13-25](file://README.md#L13-L25)
- [backend/app/nodes/report_agent.py:24-28](file://backend/app/nodes/report_agent.py#L24-L28)