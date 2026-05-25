# Backend API Reference

<cite>
**Referenced Files in This Document**
- [api.py](file://backend/app/api.py)
- [graph.py](file://backend/app/graph.py)
- [state.py](file://backend/app/state.py)
- [supervisor.py](file://backend/app/nodes/supervisor.py)
- [diagnostic_agent.py](file://backend/app/nodes/diagnostic_agent.py)
- [physician_review.py](file://backend/app/nodes/physician_review.py)
- [report_agent.py](file://backend/app/nodes/report_agent.py)
- [patient_tools.py](file://backend/app/tools/patient_tools.py)
- [care_tools.py](file://backend/app/tools/care_tools.py)
- [mcp_client.py](file://backend/app/tools/mcp_client.py)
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
This document provides a comprehensive API reference for the FastAPI backend of the Medical Diagnostic Consultation Management System. It covers all HTTP endpoints, request/response schemas, authentication methods, error handling, and operational patterns. The system orchestrates a multi-agent workflow using LangGraph to support preliminary clinical orientation, physician review, and report generation.

Key capabilities include:
- Starting a new consultation session with an initial case description
- Resuming an ongoing consultation with patient or physician-provided inputs
- Checking the current status and messages of a consultation
- Retrieving a finalized report when available

Security and healthcare data handling considerations are addressed, along with client integration guidelines and operational best practices.

## Project Structure
The backend is organized around a FastAPI application that exposes REST endpoints and integrates with a LangGraph workflow. Supporting modules encapsulate state, nodes, and tools.

```mermaid
graph TB
subgraph "Backend"
API["FastAPI app<br/>Endpoints"]
Graph["LangGraph Workflow"]
State["State Schema"]
Nodes["Nodes<br/>Supervisor, Diagnostic, Physician Review, Report"]
Tools["Tools<br/>Ask Patient, Interim Care, MCP Guidelines"]
end
API --> Graph
Graph --> State
Graph --> Nodes
Nodes --> Tools
```

**Diagram sources**
- [api.py:14-168](file://backend/app/api.py#L14-L168)
- [graph.py:1-52](file://backend/app/graph.py#L1-L52)
- [state.py:5-21](file://backend/app/state.py#L5-L21)

**Section sources**
- [api.py:14-168](file://backend/app/api.py#L14-L168)
- [graph.py:1-52](file://backend/app/graph.py#L1-L52)
- [state.py:5-21](file://backend/app/state.py#L5-L21)

## Core Components
- FastAPI application with endpoint definitions and lifecycle events
- LangGraph workflow orchestrating four nodes: Supervisor, Diagnostic Agent, Physician Review, and Report Agent
- State schema defining the conversation and workflow state fields
- Tools enabling patient questioning, interim care recommendations, and MCP-guideline retrieval

**Section sources**
- [api.py:14-168](file://backend/app/api.py#L14-L168)
- [graph.py:1-52](file://backend/app/graph.py#L1-L52)
- [state.py:5-21](file://backend/app/state.py#L5-L21)
- [patient_tools.py:3-13](file://backend/app/tools/patient_tools.py#L3-L13)
- [care_tools.py:3-11](file://backend/app/tools/care_tools.py#L3-L11)
- [mcp_client.py:29-66](file://backend/app/tools/mcp_client.py#L29-L66)

## Architecture Overview
The system uses a stateful workflow to manage consultations. The Supervisor routes execution to the Diagnostic Agent initially and later to Physician Review and Report Agent based on state transitions. The workflow is configured to interrupt before the Physician Review node, enabling human-in-the-loop updates.

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "FastAPI"
participant Graph as "LangGraph"
participant Nodes as "Nodes"
participant Tools as "Tools"
Client->>API : POST /sessions/start
API->>Graph : Initialize with thread_id and initial case
Graph->>Nodes : Start with Supervisor
Nodes->>Nodes : Route to Diagnostic Agent
Nodes->>Tools : Ask Patient (tool call)
Tools-->>Nodes : Question placeholder
Nodes-->>API : AI response with question
API-->>Client : {thread_id, status, response}
Client->>API : POST /consultation/resume
API->>Graph : Load state by thread_id
alt Waiting for Physician Review
API->>Graph : Update with physician_treatment
Graph->>Nodes : Route to Physician Review
Nodes-->>API : Acknowledgement
else Waiting for Patient Input
API->>Graph : Update with patient message
Graph->>Nodes : Continue Diagnostic Agent
end
Nodes-->>API : Final AI response
API-->>Client : {status, response}
Client->>API : GET /consultation/{thread_id}
API->>Graph : Retrieve state
Graph-->>API : Messages, next, counts
API-->>Client : {status, question_count, messages, next, final_report}
Client->>API : GET /consultation/{thread_id}/report
API->>Graph : Retrieve state
alt Report exists
API-->>Client : {report}
else Not ready
API-->>Client : 400 error
end
```

**Diagram sources**
- [api.py:42-168](file://backend/app/api.py#L42-L168)
- [graph.py:8-52](file://backend/app/graph.py#L8-L52)
- [supervisor.py:6-32](file://backend/app/nodes/supervisor.py#L6-L32)
- [diagnostic_agent.py:409-503](file://backend/app/nodes/diagnostic_agent.py#L409-L503)
- [physician_review.py:4-18](file://backend/app/nodes/physician_review.py#L4-L18)
- [report_agent.py:22-63](file://backend/app/nodes/report_agent.py#L22-L63)

## Detailed Component Analysis

### Endpoint Catalog

#### Health Check
- Method: GET
- Path: /
- Purpose: Basic service availability check
- Authentication: None
- Response: JSON with status field
- Example Request: curl http://localhost:8000/
- Example Response: {"status":"ok"}

**Section sources**
- [api.py:24-26](file://backend/app/api.py#L24-L26)

#### Session Start
- Methods: POST
- Paths:
  - /sessions/start
  - /consultation/start
- Purpose: Initialize a new consultation thread with an initial case description
- Authentication: None
- Request Body:
  - initial_case: string (required)
- Response Body:
  - thread_id: string (UUID)
  - status: string ("started")
  - response: string (initial AI message)
- Error Codes:
  - 200: Success
- Example Request:
  - POST /sessions/start
  - Content-Type: application/json
  - Body: {"initial_case":"Patient presents with fever and headache"}
- Example Response:
  - {"thread_id":"<uuid>","status":"started","response":"<initial AI message>"}

Notes:
- Both endpoints are aliases for the same operation
- The thread_id is generated server-side and must be persisted by the client

**Section sources**
- [api.py:42-69](file://backend/app/api.py#L42-L69)
- [api.py:16-18](file://backend/app/api.py#L16-L18)

#### Consultation Resume
- Method: POST
- Path: /consultation/resume
- Purpose: Resume an existing consultation with either a patient message or physician treatment
- Authentication: None
- Request Body:
  - thread_id: string (required)
  - message: string (optional)
  - physician_treatment: string (optional)
- Behavior:
  - If the workflow is waiting for physician review and physician_treatment is provided, the system updates state and resumes
  - If the workflow is waiting for patient input and message is provided, the system updates state and continues
  - If neither condition applies, returns no_action
- Response Body:
  - status: string ("resumed_physician", "resumed_patient", "no_action")
  - response: string (final AI message after resumption)
- Error Codes:
  - 400: Missing physician_treatment when resuming from physician_review
  - 404: Thread not found
  - 200: Success
- Example Requests:
  - Patient input: {"thread_id":"<uuid>","message":"I have a temperature of 39°C"}
  - Physician input: {"thread_id":"<uuid>","physician_treatment":"Prescribed paracetamol and rest"}
- Example Responses:
  - {"status":"resumed_physician","response":"<final AI message>"}
  - {"status":"resumed_patient","response":"<final AI message>"}
  - {"status":"no_action"}

Notes:
- The endpoint requires either message or physician_treatment depending on the current workflow state
- The response includes the latest AI message reflecting the action taken

**Section sources**
- [api.py:71-125](file://backend/app/api.py#L71-L125)
- [api.py:19-23](file://backend/app/api.py#L19-L23)

#### Status Check
- Method: GET
- Path: /consultation/{thread_id}
- Purpose: Retrieve the current status, messages, and metadata for a consultation
- Authentication: None
- Path Parameters:
  - thread_id: string (required)
- Response Body:
  - status: string ("active" or "waiting_physician")
  - question_count: integer
  - interim_care: string (nullable)
  - messages: array of objects
    - role: string ("patient" or "agent")
    - content: string
  - next: string ("diagnostic_agent", "physician_review", "report_agent", "FINISH")
  - final_report: string (nullable)
- Error Codes:
  - 404: Thread not found
  - 200: Success
- Example Response:
  - {"status":"active","question_count":3,"interim_care":"<recommendations>","messages":[{"role":"patient","content":"<message>"},{"role":"agent","content":"<question>"}],"next":"diagnostic_agent","final_report":null}

Notes:
- The messages array reflects readable roles derived from underlying message types
- The next field indicates the node the workflow will route to

**Section sources**
- [api.py:127-154](file://backend/app/api.py#L127-L154)

#### Report Retrieval
- Method: GET
- Path: /consultation/{thread_id}/report
- Purpose: Retrieve the finalized report for a completed consultation
- Authentication: None
- Path Parameters:
  - thread_id: string (required)
- Response Body:
  - report: string (final report content)
- Error Codes:
  - 404: Thread not found
  - 400: Report not generated yet
  - 200: Success
- Example Response:
  - {"report":"# 🏥 RAPPORT MÉDICAL D'ORIENTATION CLINIQUE\\n...<markdown content>..."}

Notes:
- The report is generated by the Report Agent and stored in state upon completion
- Accessing the report before completion returns an error

**Section sources**
- [api.py:156-167](file://backend/app/api.py#L156-L167)

### Data Models and Schemas

#### Request Models
- SessionStartRequest
  - initial_case: string (required)
- ConsultationResumeRequest
  - thread_id: string (required)
  - message: string (optional)
  - physician_treatment: string (optional)

#### Response Models
- StartResponse
  - thread_id: string
  - status: string
  - response: string
- ResumeResponse
  - status: string
  - response: string
- ConsultationStatusResponse
  - status: string
  - question_count: integer
  - interim_care: string
  - messages: array
  - next: string
  - final_report: string
- ReportResponse
  - report: string

**Section sources**
- [api.py:16-23](file://backend/app/api.py#L16-L23)
- [api.py:44-69](file://backend/app/api.py#L44-L69)
- [api.py:72-125](file://backend/app/api.py#L72-L125)
- [api.py:128-154](file://backend/app/api.py#L128-L154)
- [api.py:157-167](file://backend/app/api.py#L157-L167)

### Workflow and State Management

#### State Schema
The consultation state is represented by a typed dictionary containing:
- messages: list of messages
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

**Section sources**
- [state.py:5-21](file://backend/app/state.py#L5-L21)

#### Node Responsibilities
- Supervisor: Determines next node based on state and thresholds (e.g., question_count, presence of interim_care)
- Diagnostic Agent: Asks up to five questions, then recommends interim care and collects analysis
- Physician Review: Human-in-the-loop node acknowledging physician treatment
- Report Agent: Generates a structured final report using state data

**Section sources**
- [supervisor.py:6-32](file://backend/app/nodes/supervisor.py#L6-L32)
- [diagnostic_agent.py:409-503](file://backend/app/nodes/diagnostic_agent.py#L409-L503)
- [physician_review.py:4-18](file://backend/app/nodes/physician_review.py#L4-L18)
- [report_agent.py:22-63](file://backend/app/nodes/report_agent.py#L22-L63)

#### Tools
- ask_patient: Tool to mark a question for the patient
- recommend_interim_care: Tool to record interim care recommendations
- get_medical_guidelines: Tool to retrieve guidelines via MCP (async tool wrapper)

**Section sources**
- [patient_tools.py:3-13](file://backend/app/tools/patient_tools.py#L3-L13)
- [care_tools.py:3-11](file://backend/app/tools/care_tools.py#L3-L11)
- [mcp_client.py:29-66](file://backend/app/tools/mcp_client.py#L29-L66)

### Error Handling
- 404 Thread not found: Returned when retrieving status or report for a non-existent thread
- 400 Missing physician_treatment: Returned when attempting to resume from physician_review without providing physician_treatment
- 400 Report not generated yet: Returned when requesting a report before completion

**Section sources**
- [api.py:77-78](file://backend/app/api.py#L77-L78)
- [api.py:82-83](file://backend/app/api.py#L82-L83)
- [api.py:164-165](file://backend/app/api.py#L164-L165)

### Security and Healthcare Data Handling
- Authentication: No authentication is implemented in the current API. Clients should enforce secure transport and access controls.
- Data Protection: The system handles sensitive health information. Ensure HTTPS, input sanitization, and secure storage of thread identifiers and messages.
- Compliance: The system includes a disclaimer indicating it does not replace professional medical consultation. Ensure legal compliance and privacy policies are in place.

**Section sources**
- [README.md:5-7](file://README.md#L5-L7)

### Client Implementation Guidelines
- Persist thread_id: Store the thread_id returned by /sessions/start for subsequent operations
- Handle interruptions: When status indicates waiting_physician, collect physician_treatment and call /consultation/resume with physician_treatment
- Polling vs. Webhooks: Implement polling for status updates or integrate webhooks if available
- Rate Limiting: Apply client-side rate limiting to avoid overwhelming the server
- Error Recovery: Retry transient errors with exponential backoff and handle 404 gracefully by prompting the user to start a new session

**Section sources**
- [api.py:127-154](file://backend/app/api.py#L127-L154)

### Integration Patterns
- Initial Case Submission: POST /sessions/start with initial_case
- Iterative Interaction: POST /consultation/resume with either message (patient) or physician_treatment (physician)
- Status Monitoring: GET /consultation/{thread_id} to check progress and messages
- Report Retrieval: GET /consultation/{thread_id}/report after completion

**Section sources**
- [api.py:42-168](file://backend/app/api.py#L42-L168)

## Dependency Analysis
The API depends on LangGraph for orchestration and on external tools for specialized capabilities.

```mermaid
graph LR
API["api.py"] --> Graph["graph.py"]
Graph --> State["state.py"]
Graph --> Supervisor["nodes/supervisor.py"]
Graph --> Diagnostic["nodes/diagnostic_agent.py"]
Graph --> Physician["nodes/physician_review.py"]
Graph --> Report["nodes/report_agent.py"]
Diagnostic --> PatientTool["tools/patient_tools.py"]
Diagnostic --> CareTool["tools/care_tools.py"]
Diagnostic --> MCP["tools/mcp_client.py"]
```

**Diagram sources**
- [api.py:1-10](file://backend/app/api.py#L1-L10)
- [graph.py:1-7](file://backend/app/graph.py#L1-L7)
- [diagnostic_agent.py:1-12](file://backend/app/nodes/diagnostic_agent.py#L1-L12)
- [mcp_client.py:1-6](file://backend/app/tools/mcp_client.py#L1-L6)

**Section sources**
- [requirements.txt:1-11](file://backend/requirements.txt#L1-L11)
- [api.py:1-10](file://backend/app/api.py#L1-L10)
- [graph.py:1-7](file://backend/app/graph.py#L1-L7)

## Performance Considerations
- Streaming: The diagnostic agent uses streaming to process messages incrementally; clients should handle partial responses if applicable
- Concurrency: LangGraph supports asynchronous operations; ensure the server runs with adequate concurrency
- Caching: Consider caching static assets and reports where appropriate
- Monitoring: Implement logging and metrics for endpoint latency and error rates

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
- 404 Thread not found: Verify thread_id correctness and that the session was started successfully
- 400 Missing physician_treatment: Provide physician_treatment when resuming from physician_review
- 400 Report not generated yet: Ensure the workflow reached the Report Agent and that a final_report exists
- MCP Initialization: Confirm the MCP server is reachable and the path resolution is correct during startup

**Section sources**
- [api.py:77-78](file://backend/app/api.py#L77-L78)
- [api.py:82-83](file://backend/app/api.py#L82-L83)
- [api.py:164-165](file://backend/app/api.py#L164-L165)
- [api.py:28-40](file://backend/app/api.py#L28-L40)

## Conclusion
The FastAPI backend provides a robust foundation for managing medical consultation workflows with clear endpoints for session initiation, continuation, status monitoring, and report retrieval. The LangGraph integration enables flexible routing and human-in-the-loop capabilities. Clients should implement secure transport, proper error handling, and rate limiting while adhering to healthcare data protection standards.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### API Versioning
- Current API exposes endpoints without explicit versioning in the path. Consider adding a version prefix (e.g., /v1) in future iterations for backward compatibility.

[No sources needed since this section provides general guidance]

### Rate Limiting Considerations
- Implement client-side throttling and server-side limits to prevent abuse
- Use exponential backoff for retries on transient failures

[No sources needed since this section provides general guidance]

### Security Best Practices
- Enforce HTTPS in production
- Validate and sanitize all inputs
- Restrict access to authenticated endpoints as needed
- Audit logs for sensitive operations

[No sources needed since this section provides general guidance]