# Troubleshooting and FAQ

<cite>
**Referenced Files in This Document**
- [README.md](file://README.md)
- [backend/langgraph.json](file://backend/langgraph.json)
- [backend/app/api.py](file://backend/app/api.py)
- [backend/app/graph.py](file://backend/app/graph.py)
- [backend/app/state.py](file://backend/app/state.py)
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
This document provides a comprehensive troubleshooting guide and FAQ for the Medical Multi-Agent Diagnostic System built with LangGraph, FastAPI, Streamlit, and MCP. It covers setup issues, runtime errors, integration failures, API connectivity problems, agent workflow issues, and frontend integration challenges. It also includes systematic debugging approaches using LangGraph Studio, log analysis techniques, performance profiling, and guidance on system limitations, compliance, and production capacity planning.

## Project Structure
The system comprises:
- Backend (FastAPI + LangGraph): Orchestrates a 4-node workflow (Supervisor, Diagnostic Agent, Physician Review, Report Agent).
- MCP Server: Provides medical guidelines via the MCP protocol.
- Frontend (Streamlit): A user interface for starting consultations, interacting with the diagnostic agent, and generating reports.
- Configuration: LangGraph Studio integration via a JSON manifest and environment variables.

```mermaid
graph TB
FE["Frontend (Streamlit)"] --> API["Backend API (FastAPI)"]
API --> GR["LangGraph Workflow"]
GR --> SUP["Supervisor Node"]
GR --> DA["Diagnostic Agent Node"]
GR --> PR["Physician Review Node"]
GR --> RA["Report Agent Node"]
DA --> MCPT["MCP Client Tool"]
MCPT --> MCP["MCP Server"]
RA --> ENV["Environment Variables<br/>OPENAI_API_KEY, GEMINI_API_KEY"]
```

**Diagram sources**
- [frontend/app.py:1-270](file://frontend/app.py#L1-L270)
- [backend/app/api.py:1-168](file://backend/app/api.py#L1-L168)
- [backend/app/graph.py:1-52](file://backend/app/graph.py#L1-L52)
- [backend/app/nodes/diagnostic_agent.py:1-503](file://backend/app/nodes/diagnostic_agent.py#L1-L503)
- [backend/app/nodes/physician_review.py:1-18](file://backend/app/nodes/physician_review.py#L1-L18)
- [backend/app/nodes/report_agent.py:1-63](file://backend/app/nodes/report_agent.py#L1-L63)
- [backend/app/tools/mcp_client.py:1-66](file://backend/app/tools/mcp_client.py#L1-L66)
- [mcp_server/server.py:1-25](file://mcp_server/server.py#L1-L25)

**Section sources**
- [README.md:1-52](file://README.md#L1-L52)
- [backend/langgraph.json:1-8](file://backend/langgraph.json#L1-L8)

## Core Components
- Supervisor: Routes workflow transitions based on state (diagnostic_agent, physician_review, report_agent, FINISH).
- Diagnostic Agent: Asks up to five questions, detects disease likelihood, recommends interim care, and prepares for physician review.
- Physician Review: Human-in-the-loop node that acknowledges physician treatment and resumes the workflow.
- Report Agent: Generates a structured final report using environment-configured LLM or deterministic generation.
- Tools: ask_patient, recommend_interim_care, and MCP medical guidelines integration.
- API: Starts sessions, resumes consultations, fetches state, and retrieves final reports.
- Frontend: Health checks, starts sessions, streams messages, collects user/physician inputs, and displays reports.

**Section sources**
- [backend/app/nodes/supervisor.py:1-32](file://backend/app/nodes/supervisor.py#L1-L32)
- [backend/app/nodes/diagnostic_agent.py:1-503](file://backend/app/nodes/diagnostic_agent.py#L1-L503)
- [backend/app/nodes/physician_review.py:1-18](file://backend/app/nodes/physician_review.py#L1-L18)
- [backend/app/nodes/report_agent.py:1-63](file://backend/app/nodes/report_agent.py#L1-L63)
- [backend/app/tools/patient_tools.py:1-13](file://backend/app/tools/patient_tools.py#L1-L13)
- [backend/app/tools/care_tools.py:1-11](file://backend/app/tools/care_tools.py#L1-L11)
- [backend/app/tools/mcp_client.py:1-66](file://backend/app/tools/mcp_client.py#L1-L66)
- [backend/app/api.py:1-168](file://backend/app/api.py#L1-L168)
- [frontend/app.py:1-270](file://frontend/app.py#L1-L270)

## Architecture Overview
The workflow is compiled with a memory-based checkpointer and interrupts before physician_review to enable human-in-the-loop. The API initializes the MCP client on startup and cleans it on shutdown. The frontend communicates with the backend via REST endpoints with retry and timeout logic.

```mermaid
sequenceDiagram
participant User as "User"
participant FE as "Frontend"
participant API as "FastAPI"
participant LG as "LangGraph"
participant DA as "Diagnostic Agent"
participant PR as "Physician Review"
participant RA as "Report Agent"
participant MCP as "MCP Server"
User->>FE : "Start consultation"
FE->>API : "POST /sessions/start"
API->>LG : "Run graph until pause"
LG->>DA : "Ask questions / interim care"
DA-->>LG : "State updates"
LG-->>API : "Paused at physician_review"
API-->>FE : "thread_id + response"
User->>FE : "Resume with patient reply"
FE->>API : "POST /consultation/resume (patient)"
API->>LG : "Resume graph"
LG->>PR : "Interrupt for physician input"
API-->>FE : "Paused for physician"
User->>FE : "Submit physician treatment"
FE->>API : "POST /consultation/resume (physician)"
API->>LG : "Resume graph"
LG->>RA : "Generate report"
RA-->>LG : "Final report"
LG-->>API : "Finish"
API-->>FE : "Report available"
```

**Diagram sources**
- [backend/app/api.py:42-125](file://backend/app/api.py#L42-L125)
- [backend/app/graph.py:48-51](file://backend/app/graph.py#L48-L51)
- [backend/app/nodes/diagnostic_agent.py:409-503](file://backend/app/nodes/diagnostic_agent.py#L409-L503)
- [backend/app/nodes/physician_review.py:4-18](file://backend/app/nodes/physician_review.py#L4-L18)
- [backend/app/nodes/report_agent.py:22-63](file://backend/app/nodes/report_agent.py#L22-L63)
- [backend/app/tools/mcp_client.py:13-27](file://backend/app/tools/mcp_client.py#L13-L27)
- [mcp_server/server.py:6-22](file://mcp_server/server.py#L6-L22)

## Detailed Component Analysis

### API Connectivity and Workflow Orchestration
Common issues:
- Missing environment variables (OPENAI_API_KEY, GEMINI_API_KEY).
- MCP client initialization failure.
- Graph pausing/resuming logic errors.
- Frontend timeouts and connection errors.

Resolution steps:
- Verify environment variables are loaded and accessible to the backend.
- Confirm MCP server path resolves correctly and the server is reachable.
- Ensure the frontend API_URL matches the backend host/port.
- Use health checks and retry logic to diagnose transient network issues.

**Section sources**
- [backend/app/api.py:28-40](file://backend/app/api.py#L28-L40)
- [backend/app/api.py:42-125](file://backend/app/api.py#L42-L125)
- [frontend/app.py:17-41](file://frontend/app.py#L17-L41)
- [backend/app/tools/mcp_client.py:13-27](file://backend/app/tools/mcp_client.py#L13-L27)

### Diagnostic Agent Logic and Tool Calls
Common issues:
- Tool invocation failures (ask_patient, recommend_interim_care, get_medical_guidelines).
- Deterministic vs LLM fallback behavior.
- Question count and state transitions.

Resolution steps:
- Validate tool signatures and ensure the MCP tool is available when required.
- Check that the agent’s internal logic increments question_count and triggers interim care after five questions.
- Inspect disease detection and recommendation generation for edge cases.

**Section sources**
- [backend/app/nodes/diagnostic_agent.py:409-503](file://backend/app/nodes/diagnostic_agent.py#L409-L503)
- [backend/app/tools/patient_tools.py:1-13](file://backend/app/tools/patient_tools.py#L1-L13)
- [backend/app/tools/care_tools.py:1-11](file://backend/app/tools/care_tools.py#L1-L11)
- [backend/app/tools/mcp_client.py:55-66](file://backend/app/tools/mcp_client.py#L55-L66)

### Human-in-the-Loop (Physician Review) and Report Generation
Common issues:
- Missing physician treatment when resuming from physician_review.
- Report generation requiring GEMINI_API_KEY.
- State not persisted or retrieved correctly.

Resolution steps:
- Ensure the frontend sends physician_treatment when resuming from physician_review.
- Set GEMINI_API_KEY for deterministic report generation.
- Verify graph state retrieval and next-node routing.

**Section sources**
- [backend/app/api.py:71-125](file://backend/app/api.py#L71-L125)
- [backend/app/nodes/physician_review.py:4-18](file://backend/app/nodes/physician_review.py#L4-L18)
- [backend/app/nodes/report_agent.py:22-63](file://backend/app/nodes/report_agent.py#L22-L63)

### Frontend Integration Challenges
Common issues:
- Timeout/connection errors to backend.
- Invalid server responses or missing thread_id.
- UI state synchronization (initial response, resume response).

Resolution steps:
- Confirm backend is running and reachable at API_URL.
- Validate retry logic and error messages in the frontend.
- Ensure thread_id is stored in session state and used consistently across pages.

**Section sources**
- [frontend/app.py:17-41](file://frontend/app.py#L17-L41)
- [frontend/app.py:43-96](file://frontend/app.py#L43-L96)
- [frontend/app.py:98-177](file://frontend/app.py#L98-L177)
- [frontend/app.py:178-230](file://frontend/app.py#L178-L230)
- [frontend/app.py:231-270](file://frontend/app.py#L231-L270)

### MCP Integration Failures
Common issues:
- MCP client not initialized.
- Asynchronous tool invocation mismatch.
- MCP server unreachable or misconfigured.

Resolution steps:
- Confirm startup event initializes MCP client with correct path.
- Use async tool wrapper for MCP calls.
- Verify MCP server runs and responds to tool requests.

**Section sources**
- [backend/app/api.py:28-40](file://backend/app/api.py#L28-L40)
- [backend/app/tools/mcp_client.py:13-27](file://backend/app/tools/mcp_client.py#L13-L27)
- [backend/app/tools/mcp_client.py:55-66](file://backend/app/tools/mcp_client.py#L55-L66)
- [mcp_server/server.py:1-25](file://mcp_server/server.py#L1-L25)

## Dependency Analysis
External dependencies and environment requirements:
- OPENAI_API_KEY for OpenAI-based agents.
- GEMINI_API_KEY for report generation.
- MCP server availability for medical guidelines.
- Network connectivity between frontend, backend, and MCP server.

```mermaid
graph LR
FE["Frontend"] --> API["FastAPI"]
API --> LG["LangGraph"]
LG --> Tools["Tools"]
Tools --> MCP["MCP Server"]
API --> Env["Environment Variables"]
Env --> OPENAI["OPENAI_API_KEY"]
Env --> GEMINI["GEMINI_API_KEY"]
```

**Diagram sources**
- [backend/requirements.txt:1-11](file://backend/requirements.txt#L1-L11)
- [backend/app/api.py:12](file://backend/app/api.py#L12)
- [backend/app/nodes/report_agent.py:24-30](file://backend/app/nodes/report_agent.py#L24-L30)
- [backend/app/tools/mcp_client.py:13-27](file://backend/app/tools/mcp_client.py#L13-L27)

**Section sources**
- [backend/requirements.txt:1-11](file://backend/requirements.txt#L1-L11)
- [backend/app/api.py:12](file://backend/app/api.py#L12)
- [backend/app/nodes/report_agent.py:24-30](file://backend/app/nodes/report_agent.py#L24-L30)

## Performance Considerations
- Optimize tool calls: Batch or cache MCP responses when feasible.
- Reduce LLM calls: Prefer deterministic logic for question loops and interim care summaries.
- Monitor resource usage: Track CPU, memory, and network utilization for backend and MCP server.
- Scale horizontally: Deploy backend behind a reverse proxy and scale workers as needed.
- Profiling: Use Python profiling tools to identify bottlenecks in agent logic and tool invocations.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide

### Setup and Environment Issues
Symptoms:
- Backend fails to start or logs initialization errors.
- Frontend shows “Backend not connected” warnings.
- Missing environment variables cause runtime exceptions.

Resolution steps:
- Export required environment variables (OPENAI_API_KEY, GEMINI_API_KEY).
- Verify .env is loaded by the backend and accessible to LangGraph Studio.
- Confirm MCP server path resolves correctly during startup.

**Section sources**
- [README.md:13-23](file://README.md#L13-L23)
- [backend/app/api.py:12](file://backend/app/api.py#L12)
- [backend/langgraph.json:6](file://backend/langgraph.json#L6)
- [backend/app/api.py:28-40](file://backend/app/api.py#L28-L40)

### API Connectivity Problems
Symptoms:
- Frontend timeouts or connection errors.
- Health checks failing.
- 404/400 responses from backend endpoints.

Resolution steps:
- Check API_URL in frontend matches backend port.
- Validate backend is running and listening on the expected port.
- Inspect request payloads and required fields (thread_id, message, physician_treatment).
- Enable retries and backoff in frontend requests.

**Section sources**
- [frontend/app.py:17-41](file://frontend/app.py#L17-L41)
- [backend/app/api.py:24-26](file://backend/app/api.py#L24-L26)
- [backend/app/api.py:71-125](file://backend/app/api.py#L71-L125)

### Agent Workflow Problems
Symptoms:
- Graph does not pause at physician_review.
- Missing interim care or diagnostic summary.
- Infinite question loops or premature finish.

Resolution steps:
- Verify supervisor routing logic and state transitions.
- Ensure question_count increments and triggers interim care after five questions.
- Confirm graph is compiled with interrupt_before set to physician_review.

**Section sources**
- [backend/app/nodes/supervisor.py:6-32](file://backend/app/nodes/supervisor.py#L6-L32)
- [backend/app/nodes/diagnostic_agent.py:435-471](file://backend/app/nodes/diagnostic_agent.py#L435-L471)
- [backend/app/graph.py:48-51](file://backend/app/graph.py#L48-L51)

### Frontend Integration Challenges
Symptoms:
- Initial response not displayed.
- UI stuck on “Processing” or “Generating”.
- Reports not loading after completion.

Resolution steps:
- Ensure thread_id is stored and passed across pages.
- Validate consultation status and next-node routing.
- Use explicit error messages for timeout/connection failures.

**Section sources**
- [frontend/app.py:43-96](file://frontend/app.py#L43-L96)
- [frontend/app.py:98-177](file://frontend/app.py#L98-L177)
- [frontend/app.py:178-230](file://frontend/app.py#L178-L230)
- [frontend/app.py:231-270](file://frontend/app.py#L231-L270)

### MCP Integration Failures
Symptoms:
- “MCP Client not initialized” errors.
- Asynchronous tool invocation errors.
- Empty or missing medical guidelines.

Resolution steps:
- Confirm MCP client initialization on startup.
- Use async tool wrapper for MCP calls.
- Verify MCP server is running and exposes the expected tool.

**Section sources**
- [backend/app/tools/mcp_client.py:13-27](file://backend/app/tools/mcp_client.py#L13-L27)
- [backend/app/tools/mcp_client.py:55-66](file://backend/app/tools/mcp_client.py#L55-L66)
- [mcp_server/server.py:6-22](file://mcp_server/server.py#L6-L22)

### Error Codes and Meanings
- 400 Bad Request: Missing required field (e.g., physician_treatment when resuming from physician_review).
- 404 Not Found: Thread not found for consultation queries.
- 5xx Internal Server Errors: LLM initialization failures, tool invocation errors, or unhandled exceptions.

Resolution steps:
- Validate request payloads and required fields.
- Inspect backend logs for stack traces.
- Implement centralized error handling and logging.

**Section sources**
- [backend/app/api.py:77-78](file://backend/app/api.py#L77-L78)
- [backend/app/api.py:82-83](file://backend/app/api.py#L82-L83)
- [backend/app/api.py:131-132](file://backend/app/api.py#L131-L132)
- [backend/app/nodes/report_agent.py:26-27](file://backend/app/nodes/report_agent.py#L26-L27)

### System Limitations and Compliance
- Disclaimer: The system is for preliminary orientation only and does not replace professional medical consultation.
- Data handling: Ensure PHI is not transmitted unless compliant with applicable regulations.
- Model safety: Configure rate limits and content filters for LLMs.

**Section sources**
- [README.md:5-7](file://README.md#L5-L7)
- [backend/app/nodes/report_agent.py:17](file://backend/app/nodes/report_agent.py#L17-L18)

### Frequently Asked Questions
Q: Why does the consultation not progress after five questions?
A: Ensure the Diagnostic Agent sets interim_care and increments question_count correctly, then routes to Supervisor.

Q: How do I provide physician treatment?
A: On the “Physician Review” screen, enter treatment details and submit to resume the workflow.

Q: Where do I get the final report?
A: After the workflow finishes, the report is available via the dedicated endpoint.

Q: How do I test the workflow in LangGraph Studio?
A: Install LangGraph Studio, open the backend folder, ensure .env is present with OPENAI_API_KEY, and Studio will load the graph from langgraph.json.

**Section sources**
- [backend/app/nodes/diagnostic_agent.py:442-466](file://backend/app/nodes/diagnostic_agent.py#L442-L466)
- [frontend/app.py:178-230](file://frontend/app.py#L178-L230)
- [backend/app/api.py:156-167](file://backend/app/api.py#L156-L167)
- [README.md:47-52](file://README.md#L47-L52)

### Debugging Approaches
- LangGraph Studio: Load the graph from backend/langgraph.json to visualize and debug state transitions.
- Logs: Enable verbose logging for FastAPI and LangGraph to trace events and tool calls.
- Frontend diagnostics: Use health checks and explicit error messages to isolate network issues.
- MCP tracing: Verify MCP server responses and tool availability.

**Section sources**
- [backend/langgraph.json:1-8](file://backend/langgraph.json#L1-L8)
- [backend/app/api.py:28-40](file://backend/app/api.py#L28-L40)
- [frontend/app.py:49-57](file://frontend/app.py#L49-L57)
- [mcp_server/server.py:23-25](file://mcp_server/server.py#L23-L25)

### Performance Optimization and Capacity Planning
- Optimize tool calls: Minimize MCP round-trips; cache results when appropriate.
- Reduce LLM usage: Use deterministic logic for routine steps; offload heavy tasks to background jobs.
- Monitoring: Track throughput, latency, and error rates; scale backend workers accordingly.
- Production readiness: Use a reverse proxy, containerization, and CI/CD pipelines for reliable deployments.

**Section sources**
- [backend/app/nodes/diagnostic_agent.py:418-471](file://backend/app/nodes/diagnostic_agent.py#L418-L471)
- [backend/app/nodes/report_agent.py:24-30](file://backend/app/nodes/report_agent.py#L24-L30)

## Conclusion
This guide consolidates actionable troubleshooting steps, error resolutions, and best practices for the Medical Multi-Agent Diagnostic System. By validating environment variables, ensuring MCP connectivity, following the workflow logic, and leveraging LangGraph Studio and frontend diagnostics, most issues can be resolved quickly. For production, focus on performance optimization, monitoring, and compliance with medical data handling standards.

## Appendices

### Appendix A: Endpoint Reference
- GET /: Health check
- POST /sessions/start: Start a new consultation
- POST /consultation/resume: Resume consultation (patient or physician)
- GET /consultation/{thread_id}: Fetch current state
- GET /consultation/{thread_id}/report: Retrieve final report

**Section sources**
- [backend/app/api.py:24-26](file://backend/app/api.py#L24-L26)
- [backend/app/api.py:42-69](file://backend/app/api.py#L42-L69)
- [backend/app/api.py:71-125](file://backend/app/api.py#L71-L125)
- [backend/app/api.py:127-154](file://backend/app/api.py#L127-L154)
- [backend/app/api.py:156-167](file://backend/app/api.py#L156-L167)