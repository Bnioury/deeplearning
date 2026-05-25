# Development Guide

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
- [backend/app/tools/care_tools.py](file://backend/app/tools/care_tools.py)
- [backend/app/tools/patient_tools.py](file://backend/app/tools/patient_tools.py)
- [backend/app/tools/mcp_client.py](file://backend/app/tools/mcp_client.py)
- [mcp_server/server.py](file://mcp_server/server.py)
- [frontend/app.py](file://frontend/app.py)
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
8. [Testing Strategies](#testing-strategies)
9. [Contribution Guidelines](#contribution-guidelines)
10. [Debugging and Development Best Practices](#debugging-and-development-best-practices)
11. [Version Control and Release Management](#version-control-and-release-management)
12. [Troubleshooting Guide](#troubleshooting-guide)
13. [Conclusion](#conclusion)

## Introduction
This guide documents the development workflow, architecture, and extension patterns for a multi-agent medical diagnostic system built with LangGraph, FastAPI, Streamlit, and the MCP protocol. It explains the LangGraph workflow design, agent implementation patterns, tool integration, testing strategies for multi-agent systems and APIs, frontend integration testing, and contribution practices. It also covers debugging techniques using LangGraph Studio, development best practices, and version control and release procedures.

## Project Structure
The repository is organized into three primary areas:
- backend: FastAPI service exposing a LangGraph-powered medical workflow, agent nodes, tools, and state definition
- frontend: Streamlit UI for end-to-end user interaction
- mcp_server: Standalone MCP server providing medical guidelines and red flags

```mermaid
graph TB
subgraph "Backend"
API["FastAPI app<br/>/api.py"]
Graph["LangGraph workflow<br/>/app/graph.py"]
State["State schema<br/>/app/state.py"]
Supervisor["Supervisor node<br/>/app/nodes/supervisor.py"]
Diag["Diagnostic agent<br/>/app/nodes/diagnostic_agent.py"]
DocRev["Physician review node<br/>/app/nodes/physician_review.py"]
Report["Report agent<br/>/app/nodes/report_agent.py"]
ToolsCare["Care tool<br/>/app/tools/care_tools.py"]
ToolsPatient["Patient tool<br/>/app/tools/patient_tools.py"]
MCPClient["MCP client<br/>/app/tools/mcp_client.py"]
end
subgraph "Frontend"
UI["Streamlit UI<br/>/frontend/app.py"]
end
subgraph "MCP Server"
MCPServer["MCP server<br/>/mcp_server/server.py"]
end
UI --> API
API --> Graph
Graph --> State
Graph --> Supervisor
Graph --> Diag
Graph --> DocRev
Graph --> Report
Diag --> ToolsCare
Diag --> ToolsPatient
Diag --> MCPClient
MCPClient --> MCPServer
```

**Diagram sources**
- [backend/app/api.py](file://backend/app/api.py)
- [backend/app/graph.py](file://backend/app/graph.py)
- [backend/app/state.py](file://backend/app/state.py)
- [backend/app/nodes/supervisor.py](file://backend/app/nodes/supervisor.py)
- [backend/app/nodes/diagnostic_agent.py](file://backend/app/nodes/diagnostic_agent.py)
- [backend/app/nodes/physician_review.py](file://backend/app/nodes/physician_review.py)
- [backend/app/nodes/report_agent.py](file://backend/app/nodes/report_agent.py)
- [backend/app/tools/care_tools.py](file://backend/app/tools/care_tools.py)
- [backend/app/tools/patient_tools.py](file://backend/app/tools/patient_tools.py)
- [backend/app/tools/mcp_client.py](file://backend/app/tools/mcp_client.py)
- [mcp_server/server.py](file://mcp_server/server.py)
- [frontend/app.py](file://frontend/app.py)

**Section sources**
- [README.md](file://README.md)
- [backend/langgraph.json](file://backend/langgraph.json)

## Core Components
- State model defines the shared conversation and workflow state for agents
- LangGraph workflow composes nodes and routing logic with interrupts for human-in-the-loop
- API endpoints orchestrate sessions, manage interruptions, and expose reports
- Agent nodes implement specialized behaviors: supervisor routing, diagnostic questioning and triage, physician review, and report generation
- Tools encapsulate external capabilities: asking questions, recommending interim care, and retrieving medical guidelines via MCP
- Frontend integrates with the API to drive the end-to-end user journey

Key implementation references:
- State schema: [backend/app/state.py](file://backend/app/state.py)
- Workflow composition and router: [backend/app/graph.py](file://backend/app/graph.py)
- API orchestration: [backend/app/api.py](file://backend/app/api.py)
- Agents and tools: [backend/app/nodes/diagnostic_agent.py](file://backend/app/nodes/diagnostic_agent.py), [backend/app/nodes/supervisor.py](file://backend/app/nodes/supervisor.py), [backend/app/nodes/physician_review.py](file://backend/app/nodes/physician_review.py), [backend/app/nodes/report_agent.py](file://backend/app/nodes/report_agent.py), [backend/app/tools/patient_tools.py](file://backend/app/tools/patient_tools.py), [backend/app/tools/care_tools.py](file://backend/app/tools/care_tools.py), [backend/app/tools/mcp_client.py](file://backend/app/tools/mcp_client.py)
- MCP server: [mcp_server/server.py](file://mcp_server/server.py)
- Frontend: [frontend/app.py](file://frontend/app.py)

**Section sources**
- [backend/app/state.py](file://backend/app/state.py)
- [backend/app/graph.py](file://backend/app/graph.py)
- [backend/app/api.py](file://backend/app/api.py)
- [backend/app/nodes/diagnostic_agent.py](file://backend/app/nodes/diagnostic_agent.py)
- [backend/app/nodes/supervisor.py](file://backend/app/nodes/supervisor.py)
- [backend/app/nodes/physician_review.py](file://backend/app/nodes/physician_review.py)
- [backend/app/nodes/report_agent.py](file://backend/app/nodes/report_agent.py)
- [backend/app/tools/patient_tools.py](file://backend/app/tools/patient_tools.py)
- [backend/app/tools/care_tools.py](file://backend/app/tools/care_tools.py)
- [backend/app/tools/mcp_client.py](file://backend/app/tools/mcp_client.py)
- [mcp_server/server.py](file://mcp_server/server.py)
- [frontend/app.py](file://frontend/app.py)

## Architecture Overview
The system follows a stateful, streaming LangGraph workflow orchestrated by FastAPI. The frontend drives the lifecycle through session creation, patient replies, physician intervention, and report retrieval.

```mermaid
sequenceDiagram
participant User as "User"
participant UI as "Streamlit UI"
participant API as "FastAPI"
participant Graph as "LangGraph"
participant Diag as "Diagnostic Agent"
participant Doc as "Physician Review"
participant Rep as "Report Agent"
User->>UI : "Start consultation"
UI->>API : "POST /sessions/start"
API->>Graph : "Run until pause"
Graph->>Diag : "Ask questions / gather info"
Diag-->>Graph : "State updates"
Graph-->>API : "Intermediate state"
API-->>UI : "AI response"
User->>UI : "Send reply"
UI->>API : "POST /consultation/resume"
API->>Graph : "Resume with HumanMessage"
Graph-->>Doc : "Interrupt before physician review"
API-->>UI : "Waiting for physician"
User->>UI : "Provide physician treatment"
UI->>API : "POST /consultation/resume with treatment"
API->>Graph : "Update state and resume"
Graph->>Rep : "Generate final report"
Rep-->>Graph : "Final report"
Graph-->>API : "Final state"
API-->>UI : "Report available"
```

**Diagram sources**
- [backend/app/api.py](file://backend/app/api.py)
- [backend/app/graph.py](file://backend/app/graph.py)
- [backend/app/nodes/diagnostic_agent.py](file://backend/app/nodes/diagnostic_agent.py)
- [backend/app/nodes/physician_review.py](file://backend/app/nodes/physician_review.py)
- [backend/app/nodes/report_agent.py](file://backend/app/nodes/report_agent.py)
- [frontend/app.py](file://frontend/app.py)

## Detailed Component Analysis

### LangGraph Workflow and State
- The workflow defines four nodes: supervisor, diagnostic agent, physician review, and report agent
- Routing is driven by the state’s next field and conditions such as question count and physician treatment presence
- The graph is compiled with memory checkpointing and an interrupt before the physician review node to enable human-in-the-loop

```mermaid
flowchart TD
Start(["START"]) --> Supervisor["Supervisor"]
Supervisor --> Route{"Route to?"}
Route --> |diagnostic_agent| Diag["Diagnostic Agent"]
Route --> |physician_review| Doc["Physician Review"]
Route --> |report_agent| Rep["Report Agent"]
Route --> |FINISH| End(["END"])
Diag --> Supervisor
Doc --> Supervisor
Rep --> End
```

**Diagram sources**
- [backend/app/graph.py](file://backend/app/graph.py)
- [backend/app/nodes/supervisor.py](file://backend/app/nodes/supervisor.py)
- [backend/app/nodes/physician_review.py](file://backend/app/nodes/physician_review.py)
- [backend/app/nodes/report_agent.py](file://backend/app/nodes/report_agent.py)

**Section sources**
- [backend/app/graph.py](file://backend/app/graph.py)
- [backend/app/state.py](file://backend/app/state.py)

### Diagnostic Agent Implementation
- Implements a multi-phase process: greeting, iterative questioning (up to five), triage, interim care recommendation, and preparation for report
- Uses pattern-based question generation and disease profiling heuristics
- Integrates tools for asking questions, recommending interim care, and fetching medical guidelines via MCP

```mermaid
flowchart TD
Enter(["Enter Diagnostic Agent"]) --> CountCheck{"Question count < 5?"}
CountCheck --> |Yes| GenQ["Generate intelligent question"]
GenQ --> UpdateCount["Increment question_count"]
UpdateCount --> ReturnQ["Return HumanMessage + increment"]
CountCheck --> |No| Analyze["Analyze case + profile disease"]
Analyze --> Rec["Generate personalized recommendations"]
Rec --> ReturnRec["Return AIMessage + state updates"]
```

**Diagram sources**
- [backend/app/nodes/diagnostic_agent.py](file://backend/app/nodes/diagnostic_agent.py)
- [backend/app/tools/patient_tools.py](file://backend/app/tools/patient_tools.py)
- [backend/app/tools/care_tools.py](file://backend/app/tools/care_tools.py)
- [backend/app/tools/mcp_client.py](file://backend/app/tools/mcp_client.py)

**Section sources**
- [backend/app/nodes/diagnostic_agent.py](file://backend/app/nodes/diagnostic_agent.py)
- [backend/app/tools/patient_tools.py](file://backend/app/tools/patient_tools.py)
- [backend/app/tools/care_tools.py](file://backend/app/tools/care_tools.py)
- [backend/app/tools/mcp_client.py](file://backend/app/tools/mcp_client.py)

### Physician Review Node (Human-in-the-Loop)
- Designed as an interruptible node; resumes when physician treatment is injected into state via API
- Acknowledges the physician’s input and continues the workflow

```mermaid
flowchart TD
Enter(["Enter Physician Review"]) --> ReadState["Read physician_treatment from state"]
ReadState --> Ack["Acknowledge treatment in messages"]
Ack --> Exit(["Exit node"])
```

**Diagram sources**
- [backend/app/nodes/physician_review.py](file://backend/app/nodes/physician_review.py)
- [backend/app/api.py](file://backend/app/api.py)

**Section sources**
- [backend/app/nodes/physician_review.py](file://backend/app/nodes/physician_review.py)
- [backend/app/api.py](file://backend/app/api.py)

### Report Agent
- Generates a structured final report using either a local generator or a Gemini LLM when configured
- Aggregates interim care, physician treatment, and case analysis

```mermaid
flowchart TD
Enter(["Enter Report Agent"]) --> LoadLLM{"Gemini available?"}
LoadLLM --> |Yes| UseLLM["Invoke Gemini to generate report"]
LoadLLM --> |No| LocalGen["Use local generator"]
UseLLM --> Save["Save final_report in state"]
LocalGen --> Save
Save --> Exit(["Exit node"])
```

**Diagram sources**
- [backend/app/nodes/report_agent.py](file://backend/app/nodes/report_agent.py)
- [backend/app/nodes/diagnostic_agent.py](file://backend/app/nodes/diagnostic_agent.py)

**Section sources**
- [backend/app/nodes/report_agent.py](file://backend/app/nodes/report_agent.py)
- [backend/app/nodes/diagnostic_agent.py](file://backend/app/nodes/diagnostic_agent.py)

### API Orchestration
- Provides endpoints to start consultations, resume with patient or physician inputs, fetch live state, and retrieve final reports
- Manages thread IDs, state updates, and streaming graph execution

```mermaid
sequenceDiagram
participant UI as "Streamlit UI"
participant API as "FastAPI"
participant Graph as "LangGraph"
UI->>API : "POST /sessions/start"
API->>Graph : "Run until pause"
Graph-->>API : "Final state"
API-->>UI : "{thread_id, response}"
UI->>API : "POST /consultation/resume (patient)"
API->>Graph : "Update state + stream"
Graph-->>API : "Updated state"
API-->>UI : "{status, response}"
UI->>API : "POST /consultation/resume (physician)"
API->>Graph : "Update state + stream"
Graph-->>API : "Final state"
API-->>UI : "{status, response}"
UI->>API : "GET /consultation/{thread_id}"
API-->>UI : "{status, messages, next, ...}"
UI->>API : "GET /consultation/{thread_id}/report"
API-->>UI : "{report}"
```

**Diagram sources**
- [backend/app/api.py](file://backend/app/api.py)
- [backend/app/graph.py](file://backend/app/graph.py)
- [frontend/app.py](file://frontend/app.py)

**Section sources**
- [backend/app/api.py](file://backend/app/api.py)
- [frontend/app.py](file://frontend/app.py)

### MCP Integration
- The MCP client initializes a session to the MCP server and exposes an async tool for retrieving medical guidelines
- The diagnostic agent uses this tool to enrich reasoning with external knowledge

```mermaid
sequenceDiagram
participant API as "FastAPI startup"
participant MCPClient as "MCP Client"
participant MCPServer as "MCP Server"
API->>MCPClient : "init_mcp_client(server.py)"
MCPClient->>MCPServer : "stdio initialize()"
MCPServer-->>MCPClient : "ready"
MCPClient-->>API : "session ready"
participant Diag as "Diagnostic Agent"
Diag->>MCPClient : "async_mcp_call(symptom)"
MCPClient->>MCPServer : "call_tool(get_medical_guidelines)"
MCPServer-->>MCPClient : "guidelines + red flags"
MCPClient-->>Diag : "content"
```

**Diagram sources**
- [backend/app/tools/mcp_client.py](file://backend/app/tools/mcp_client.py)
- [mcp_server/server.py](file://mcp_server/server.py)
- [backend/app/nodes/diagnostic_agent.py](file://backend/app/nodes/diagnostic_agent.py)

**Section sources**
- [backend/app/tools/mcp_client.py](file://backend/app/tools/mcp_client.py)
- [mcp_server/server.py](file://mcp_server/server.py)
- [backend/app/nodes/diagnostic_agent.py](file://backend/app/nodes/diagnostic_agent.py)

## Dependency Analysis
External libraries and their roles:
- LangGraph and LangChain: workflow engine, LLM bindings, and message handling
- FastAPI and Uvicorn: API server and ASGI runtime
- Streamlit: frontend UI
- MCP: cross-process tool protocol and server framework
- Google Generative AI: optional LLM for report generation
- Pydantic and python-dotenv: schema validation and environment loading

```mermaid
graph LR
Backend["Backend API"] --> LangGraph["langgraph"]
Backend --> LangChain["langchain-*"]
Backend --> FastAPI["fastapi"]
Backend --> Uvicorn["uvicorn"]
Backend --> MCP["mcp"]
Backend --> DotEnv["python-dotenv"]
Frontend["Frontend"] --> Streamlit["streamlit"]
Frontend --> Requests["requests"]
Frontend --> DotEnv
MCP_Server["MCP Server"] --> MCP
MCP_Server --> Pydantic["pydantic"]
```

**Diagram sources**
- [backend/requirements.txt](file://backend/requirements.txt)
- [frontend/requirements.txt](file://frontend/requirements.txt)
- [mcp_server/requirements.txt](file://mcp_server/requirements.txt)

**Section sources**
- [backend/requirements.txt](file://backend/requirements.txt)
- [frontend/requirements.txt](file://frontend/requirements.txt)
- [mcp_server/requirements.txt](file://mcp_server/requirements.txt)

## Performance Considerations
- Streaming graph execution: use async streaming modes to keep UI responsive during long-running steps
- Tool latency: MCP calls and LLM invocations can block; consider caching and timeouts
- State size: limit message accumulation; trim old messages when appropriate
- Interrupts: leverage interrupts to minimize unnecessary computation when waiting for human input
- Environment configuration: ensure API keys are loaded early at startup to avoid repeated initialization overhead

## Testing Strategies

### Multi-Agent System Testing
- Unit tests for agent logic:
  - Question generation and state transitions in the diagnostic agent
  - Disease profiling and confidence scoring
  - Report generation helpers
- Integration tests for workflow:
  - Full end-to-end sessions with deterministic inputs and expected state transitions
  - Interruption points and resume flows with physician treatment injection
- Stateful tests:
  - Verify thread continuity across resume calls
  - Validate final report generation and retrieval

### API Testing Methodologies
- Health checks and readiness: verify root endpoint and startup/shutdown hooks
- Session lifecycle:
  - Start session with initial case
  - Resume with patient replies
  - Resume with physician treatment
  - Retrieve live state and final report
- Error scenarios:
  - Missing thread ID, invalid physician treatment, timeouts, and connection errors
- Concurrency:
  - Simultaneous sessions with distinct thread IDs

### Frontend Integration Testing
- End-to-end UI flows:
  - Start consultation, iterate questions, submit physician treatment, and view report
- Resilience:
  - Network timeouts and connection errors
  - Empty or malformed responses
- State synchronization:
  - Chat history rendering and immediate feedback after resume actions

### Test Coverage Checklist
- Agent nodes: question logic, triage, tool usage, report helpers
- API endpoints: happy path, error handling, and edge cases
- Frontend screens: navigation, retries, and report display
- MCP integration: client initialization and tool invocation

## Contribution Guidelines
- Coding Standards
  - Use type hints consistently for state and function signatures
  - Keep nodes focused and single-responsibility
  - Encapsulate external integrations behind tools and clients
  - Prefer async/await for I/O-bound operations
- Branching and Commits
  - Feature branches per agent/tool addition
  - Atomic commits with clear messages
  - Include test coverage for new logic
- Pull Requests
  - Summarize changes and link related issues
  - Run linting and tests locally
  - Request reviews from maintainers

## Debugging and Development Best Practices
- LangGraph Studio
  - Load the backend folder and ensure the environment file is present
  - Studio reads the LangGraph JSON to render the workflow graph
- Local Development
  - Set environment variables for API keys before launching services
  - Use verbose logging around tool calls and state updates
- Observability
  - Track thread IDs and state snapshots at key transitions
  - Instrument API endpoints to capture request/response payloads
- Human-in-the-Loop
  - Validate interrupt points and resume flows
  - Ensure physician treatment is persisted and propagated correctly

**Section sources**
- [README.md](file://README.md)
- [backend/langgraph.json](file://backend/langgraph.json)

## Version Control and Release Management
- Version Control
  - Use semantic versioning for releases
  - Tag major milestones and keep a changelog
- Continuous Integration
  - Automate installation of dependencies and unit/integration tests
  - Validate API and frontend builds in CI
- Release Procedures
  - Freeze features before release candidate
  - Publish backend, frontend, and MCP server artifacts
  - Update documentation and run smoke tests across components

## Troubleshooting Guide
Common issues and resolutions:
- Missing API Keys
  - Ensure environment variables are set before starting services
- MCP Initialization Failures
  - Confirm the MCP server script path and that the server is reachable
- Timeout Errors
  - Increase timeouts in frontend and backend where appropriate
- Session Not Found
  - Verify thread IDs and that the graph is running with the correct configuration
- Report Retrieval Errors
  - Confirm the report exists in state before attempting retrieval

**Section sources**
- [backend/app/api.py](file://backend/app/api.py)
- [frontend/app.py](file://frontend/app.py)
- [backend/app/tools/mcp_client.py](file://backend/app/tools/mcp_client.py)

## Conclusion
This guide outlines the architecture, development practices, and operational procedures for extending and maintaining the multi-agent medical diagnostic system. By following the documented patterns for agents, tools, API design, and testing, contributors can reliably add new capabilities while preserving system stability and usability.