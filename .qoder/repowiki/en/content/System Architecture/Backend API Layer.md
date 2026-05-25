# Backend API Layer

<cite>
**Referenced Files in This Document**
- [api.py](file://backend/app/api.py)
- [graph.py](file://backend/app/graph.py)
- [state.py](file://backend/app/state.py)
- [supervisor.py](file://backend/app/nodes/supervisor.py)
- [diagnostic_agent.py](file://backend/app/nodes/diagnostic_agent.py)
- [physician_review.py](file://backend/app/nodes/physician_review.py)
- [report_agent.py](file://backend/app/nodes/report_agent.py)
- [care_tools.py](file://backend/app/tools/care_tools.py)
- [patient_tools.py](file://backend/app/tools/patient_tools.py)
- [mcp_client.py](file://backend/app/tools/mcp_client.py)
- [langgraph.json](file://backend/langgraph.json)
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
This document provides comprehensive API documentation for the FastAPI backend layer that orchestrates a multi-agent medical consultation workflow powered by LangGraph. It covers all HTTP endpoints, request/response schemas, authentication, error handling, and status codes. It also explains how the API coordinates between the frontend and the LangGraph workflow, including practical examples and integration patterns for client applications.

## Project Structure
The backend is organized around a FastAPI application that exposes REST endpoints and integrates with a LangGraph workflow composed of specialized nodes and tools. The key components are:
- FastAPI application and endpoint definitions
- LangGraph workflow definition and state model
- Nodes implementing the supervisor, diagnostic agent, physician review, and report agent
- Tools for patient interaction, interim care recommendations, and MCP-based medical guidelines
- Environment configuration and LangGraph runtime configuration

```mermaid
graph TB
subgraph "Backend"
API["FastAPI App<br/>Endpoints"]
Graph["LangGraph Workflow<br/>State + Nodes"]
State["MedicalState Schema"]
Tools["Tools<br/>ask_patient, recommend_interim_care,<br/>get_medical_guidelines"]
MCP["MCP Client<br/>Async Session"]
end
subgraph "External"
LLMs["OpenAI / Gemini"]
Frontend["Frontend App"]
end
Frontend --> API
API --> Graph
Graph --> State
Graph --> Tools
Tools --> MCP
Tools --> LLMs
```

**Diagram sources**
- [api.py:1-168](file://backend/app/api.py#L1-L168)
- [graph.py:1-52](file://backend/app/graph.py#L1-L52)
- [state.py:1-21](file://backend/app/state.py#L1-L21)
- [mcp_client.py:1-66](file://backend/app/tools/mcp_client.py#L1-L66)

**Section sources**
- [api.py:1-168](file://backend/app/api.py#L1-L168)
- [graph.py:1-52](file://backend/app/graph.py#L1-L52)
- [state.py:1-21](file://backend/app/state.py#L1-L21)
- [langgraph.json:1-8](file://backend/langgraph.json#L1-L8)

## Core Components
- FastAPI application with health check and four primary endpoints:
  - POST /sessions/start and POST /consultation/start
  - POST /consultation/resume
  - GET /consultation/{thread_id}
  - GET /consultation/{thread_id}/report
- LangGraph workflow with four nodes:
  - Supervisor routing decisions
  - Diagnostic agent asking questions and recommending interim care
  - Physician review node (human-in-the-loop)
  - Report agent generating the final report
- State model defining the conversation and workflow metadata
- Tools enabling patient interaction, interim care recommendations, and MCP-based guideline retrieval

**Section sources**
- [api.py:24-168](file://backend/app/api.py#L24-L168)
- [graph.py:1-52](file://backend/app/graph.py#L1-L52)
- [state.py:5-21](file://backend/app/state.py#L5-L21)

## Architecture Overview
The API acts as the bridge between the frontend and the LangGraph workflow. It initializes external integrations (MCP) on startup, manages conversation threads via thread IDs, and streams the workflow’s progression. The workflow is designed to pause before the physician review node to allow human-in-the-loop intervention.

```mermaid
sequenceDiagram
participant Client as "Client App"
participant API as "FastAPI"
participant Graph as "LangGraph"
participant Nodes as "Nodes"
participant Tools as "Tools"
participant MCP as "MCP Server"
Client->>API : POST /sessions/start
API->>Graph : astream(initial_state)
Graph->>Nodes : diagnostic_agent
Nodes->>Tools : ask_patient (tool)
Tools-->>Nodes : question prompt
Nodes-->>Graph : updated state (messages, question_count)
Graph-->>API : final_state (last AI message)
API-->>Client : {thread_id, status, response}
Client->>API : POST /consultation/resume
API->>Graph : aget_state(config)
alt waiting for physician
API->>Graph : aupdate_state(physician_treatment)
Graph->>Nodes : physician_review
Nodes-->>Graph : system message with treatment
Graph->>Nodes : report_agent
Nodes-->>Graph : final_report
Graph-->>API : final_state
API-->>Client : {status, response}
else waiting for patient
API->>Graph : aupdate_state(HumanMessage)
Graph->>Nodes : diagnostic_agent
Nodes-->>Graph : updated state
Graph-->>API : final_state
API-->>Client : {status, response}
end
Client->>API : GET /consultation/{thread_id}
API->>Graph : aget_state(config)
Graph-->>API : state values
API-->>Client : {status, question_count, interim_care, messages, next, final_report}
Client->>API : GET /consultation/{thread_id}/report
API->>Graph : aget_state(config)
Graph-->>API : state values
API-->>Client : {report}
```

**Diagram sources**
- [api.py:42-168](file://backend/app/api.py#L42-L168)
- [graph.py:42-52](file://backend/app/graph.py#L42-L52)
- [diagnostic_agent.py:409-503](file://backend/app/nodes/diagnostic_agent.py#L409-L503)
- [physician_review.py:4-18](file://backend/app/nodes/physician_review.py#L4-L18)
- [report_agent.py:22-63](file://backend/app/nodes/report_agent.py#L22-L63)
- [mcp_client.py:13-66](file://backend/app/tools/mcp_client.py#L13-L66)

## Detailed Component Analysis

### Endpoint Definitions and Behavior

#### POST /sessions/start and POST /consultation/start
- Purpose: Start a new consultation session and immediately run the workflow until it pauses (typically waiting for the next step).
- Request body:
  - initial_case: string describing the patient’s chief complaint or initial case description
- Response body:
  - thread_id: UUID string identifying the session
  - status: string indicating the session started
  - response: string containing the last AI message produced during the initial run
- Notes:
  - The workflow runs asynchronously and streams intermediate states until it pauses.
  - The response includes the initial AI message intended to guide the patient.

**Section sources**
- [api.py:42-70](file://backend/app/api.py#L42-L70)

#### POST /consultation/resume
- Purpose: Resume an existing session either after physician review or after patient input.
- Request body:
  - thread_id: string (required)
  - message: string (optional; required when resuming after patient input)
  - physician_treatment: string (optional; required when resuming after physician_review)
- Response body:
  - status: string indicating the action taken ("resumed_physician", "resumed_patient", or "no_action")
  - response: string containing the last AI message produced after resuming
- Behavior:
  - Retrieves current state; raises 404 if thread not found.
  - If the workflow is paused at physician_review:
    - Requires physician_treatment; updates state and resumes the workflow.
    - Proceeds to report_agent and returns the final report when available.
  - Otherwise, assumes the workflow is waiting for patient input:
    - Requires message; adds a HumanMessage and resumes the workflow.
- Error handling:
  - 400: Missing physician_treatment when resuming from physician_review
  - 404: Thread not found

**Section sources**
- [api.py:71-126](file://backend/app/api.py#L71-L126)

#### GET /consultation/{thread_id}
- Purpose: Retrieve the current consultation status and conversation context.
- Path parameter:
  - thread_id: string (required)
- Response body:
  - status: string ("active" or "waiting_physician")
  - question_count: integer representing the number of diagnostic questions asked
  - interim_care: string with interim care recommendations (if available)
  - messages: array of message objects with roles and content
  - next: string indicating the next node ("diagnostic_agent", "physician_review", "report_agent", or "FINISH")
  - final_report: string with the final report (if available)
- Behavior:
  - Converts internal messages to a readable format (patient, agent).
  - Detects whether the workflow is waiting for physician review based on state.next.
- Error handling:
  - 404: Thread not found

**Section sources**
- [api.py:127-154](file://backend/app/api.py#L127-L154)

#### GET /consultation/{thread_id}/report
- Purpose: Retrieve the final report generated by the report agent.
- Path parameter:
  - thread_id: string (required)
- Response body:
  - report: string containing the final report
- Error handling:
  - 404: Thread not found
  - 400: Report not generated yet

**Section sources**
- [api.py:156-168](file://backend/app/api.py#L156-L168)

### Authentication and Security
- Authentication: Not implemented in the API. No authentication middleware is present.
- Recommendations:
  - Add JWT or API key-based authentication.
  - Enforce HTTPS and rate limiting.
  - Validate and sanitize all inputs.

**Section sources**
- [api.py:14](file://backend/app/api.py#L14-L14)

### Request and Response Schemas
- Pydantic models define request schemas:
  - SessionStartRequest: initial_case (string)
  - ConsultationResumeRequest: thread_id (string), message (optional string), physician_treatment (optional string)
- Responses are JSON objects returned directly by the endpoints.

**Section sources**
- [api.py:16-23](file://backend/app/api.py#L16-L23)

### Error Handling and Status Codes
- 400 Bad Request:
  - Missing physician_treatment when resuming from physician_review
  - Report not generated yet when requesting /consultation/{thread_id}/report
- 404 Not Found:
  - Thread not found for resume, status, or report endpoints
- 200 OK:
  - Successful responses for all endpoints returning data

**Section sources**
- [api.py:78](file://backend/app/api.py#L78)
- [api.py:82-83](file://backend/app/api.py#L82-L83)
- [api.py:131](file://backend/app/api.py#L131)
- [api.py:160-161](file://backend/app/api.py#L160-L161)
- [api.py:164-165](file://backend/app/api.py#L164-L165)

### Integration with LangGraph Workflow
- State model:
  - messages: list of conversation messages
  - next: routing target ("diagnostic_agent", "physician_review", "report_agent", "FINISH")
  - question_count: integer
  - interim_care: string
  - diagnostic_summary: string
  - physician_treatment: string
  - final_report: string
  - symptoms_analysis: list
  - risk_factors: list
  - disease_type: string
  - disease_confidence: float
- Workflow:
  - Supervisor decides next node based on state and thresholds.
  - Diagnostic agent asks up to five questions, recommends interim care, and sets state for physician review.
  - Physician review node waits for human input (handled by API resume).
  - Report agent generates a structured final report.
- Interruption:
  - The graph is compiled with an interrupt before the physician_review node to enable human-in-the-loop.

```mermaid
flowchart TD
Start(["Start"]) --> Supervisor["Supervisor Node"]
Supervisor --> |diagnostic_agent| Diagnostic["Diagnostic Agent"]
Supervisor --> |physician_review| Physician["Physician Review"]
Supervisor --> |report_agent| Report["Report Agent"]
Supervisor --> |FINISH| End(["End"])
Diagnostic --> Supervisor
Physician --> Supervisor
Report --> Supervisor
```

**Diagram sources**
- [graph.py:17-40](file://backend/app/graph.py#L17-L40)
- [supervisor.py:6-32](file://backend/app/nodes/supervisor.py#L6-L32)
- [diagnostic_agent.py:409-503](file://backend/app/nodes/diagnostic_agent.py#L409-L503)
- [physician_review.py:4-18](file://backend/app/nodes/physician_review.py#L4-L18)
- [report_agent.py:22-63](file://backend/app/nodes/report_agent.py#L22-L63)

**Section sources**
- [state.py:5-21](file://backend/app/state.py#L5-L21)
- [graph.py:42-52](file://backend/app/graph.py#L42-L52)

### Tools and MCP Integration
- Tools:
  - ask_patient: prompts the next question to the patient
  - recommend_interim_care: records interim care recommendations
  - get_medical_guidelines: retrieves guidelines via MCP
- MCP client:
  - Initializes an async session to the MCP server
  - Provides an async tool wrapper for guideline retrieval

**Section sources**
- [patient_tools.py:1-13](file://backend/app/tools/patient_tools.py#L1-L13)
- [care_tools.py:1-11](file://backend/app/tools/care_tools.py#L1-L11)
- [mcp_client.py:13-66](file://backend/app/tools/mcp_client.py#L13-L66)

### Practical Examples and Integration Patterns

- Starting a new session:
  - Endpoint: POST /sessions/start
  - Example request body:
    - {"initial_case": "I have a fever and headache for two days"}
  - Example response:
    - {"thread_id": "<uuid>", "status": "started", "response": "Thank you for describing your symptoms. To better understand your condition, could you tell me more about the nature of your headache and any associated symptoms?"}

- Resuming after patient input:
  - Endpoint: POST /consultation/resume
  - Example request body:
    - {"thread_id": "<uuid>", "message": "I also have a dry cough and feel tired"}
  - Example response:
    - {"status": "resumed_patient", "response": "Based on your additional symptoms, I recommend resting and staying hydrated. Would you like me to provide more specific guidance?"}

- Resuming after physician review:
  - Endpoint: POST /consultation/resume
  - Example request body:
    - {"thread_id": "<uuid>", "physician_treatment": "Prescribed paracetamol and rest"}
  - Example response:
    - {"status": "resumed_physician", "response": "The physician has reviewed the case and prescribed paracetamol and rest. I will now generate a final report summarizing the consultation."}

- Checking consultation status:
  - Endpoint: GET /consultation/{thread_id}
  - Example response:
    - {"status": "active", "question_count": 3, "interim_care": "Rest and stay hydrated", "messages": [{"role": "patient", "content": "..."}, {"role": "agent", "content": "..."}], "next": "diagnostic_agent", "final_report": null}

- Retrieving final report:
  - Endpoint: GET /consultation/{thread_id}/report
  - Example response:
    - {"report": "# 🏥 RAPPORT MÉDICAL D'ORIENTATION CLINIQUE...\n..."}

- Client integration patterns:
  - Store thread_id from /sessions/start and reuse it for subsequent calls.
  - Poll /consultation/{thread_id} to track progress and readiness for physician review.
  - On receiving a "waiting_physician" status, collect physician_treatment and call /consultation/resume with physician_treatment.
  - After the workflow completes, call /consultation/{thread_id}/report to retrieve the final report.

**Section sources**
- [api.py:42-168](file://backend/app/api.py#L42-L168)

## Dependency Analysis
- External dependencies (selected):
  - langgraph, langchain-openai, langchain-core, langchain-google-genai
  - fastapi, uvicorn, pydantic
  - mcp, httpx, python-dotenv
- Runtime configuration:
  - LangGraph runtime configured via langgraph.json to load the compiled graph
- Startup/shutdown hooks:
  - MCP client initialized on startup and cleaned up on shutdown

```mermaid
graph LR
API["FastAPI"] --> Graph["LangGraph"]
Graph --> State["MedicalState"]
Graph --> Nodes["Nodes"]
Nodes --> Tools["Tools"]
Tools --> MCP["MCP Client"]
API --> Env[".env"]
```

**Diagram sources**
- [requirements.txt:1-11](file://backend/requirements.txt#L1-L11)
- [langgraph.json:1-8](file://backend/langgraph.json#L1-L8)
- [api.py:28-40](file://backend/app/api.py#L28-L40)

**Section sources**
- [requirements.txt:1-11](file://backend/requirements.txt#L1-L11)
- [langgraph.json:1-8](file://backend/langgraph.json#L1-L8)
- [api.py:28-40](file://backend/app/api.py#L28-L40)

## Performance Considerations
- Asynchronous streaming:
  - The workflow uses asynchronous streaming to process state transitions efficiently.
- Tool calls:
  - MCP tool calls are asynchronous; ensure the event loop is properly managed.
- Recommendations:
  - Use connection pooling for external LLM providers.
  - Implement caching for repeated guideline lookups.
  - Add pagination for long message histories if needed.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
- Thread not found:
  - Verify thread_id correctness and that the session was started successfully.
- Missing physician_treatment:
  - Ensure physician_treatment is provided when resuming after physician_review.
- Report not generated:
  - Confirm that the workflow reached the report_agent and that a final report exists in state.
- MCP client errors:
  - Confirm MCP server is reachable and the session is initialized during startup.
- Environment variables:
  - Ensure OPENAI_API_KEY and GEMINI_API_KEY are set appropriately.

**Section sources**
- [api.py:78](file://backend/app/api.py#L78)
- [api.py:82-83](file://backend/app/api.py#L82-L83)
- [api.py:131](file://backend/app/api.py#L131)
- [api.py:160-161](file://backend/app/api.py#L160-L161)
- [api.py:164-165](file://backend/app/api.py#L164-L165)
- [mcp_client.py:13-27](file://backend/app/tools/mcp_client.py#L13-L27)
- [README.md:13-23](file://README.md#L13-L23)

## Conclusion
The FastAPI backend provides a clear, state-driven interface for managing a multi-agent medical consultation workflow. It supports session lifecycle management, human-in-the-loop physician review, and structured report generation. Clients should integrate by storing thread_ids, polling status endpoints, and invoking resume actions with appropriate payloads. Future enhancements should focus on authentication, observability, and resilience.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### API Reference Summary
- POST /sessions/start
  - Request: initial_case (string)
  - Response: thread_id, status, response
- POST /consultation/resume
  - Request: thread_id (string), message (optional), physician_treatment (optional)
  - Response: status, response
- GET /consultation/{thread_id}
  - Response: status, question_count, interim_care, messages, next, final_report
- GET /consultation/{thread_id}/report
  - Response: report

**Section sources**
- [api.py:42-168](file://backend/app/api.py#L42-L168)