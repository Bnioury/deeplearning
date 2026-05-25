# Frontend Interface

<cite>
**Referenced Files in This Document**
- [frontend/app.py](file://frontend/app.py)
- [frontend/requirements.txt](file://frontend/requirements.txt)
- [backend/app/api.py](file://backend/app/api.py)
- [backend/app/graph.py](file://backend/app/graph.py)
- [backend/app/state.py](file://backend/app/state.py)
- [backend/app/nodes/diagnostic_agent.py](file://backend/app/nodes/diagnostic_agent.py)
- [backend/app/nodes/physician_review.py](file://backend/app/nodes/physician_review.py)
- [backend/app/nodes/report_agent.py](file://backend/app/nodes/report_agent.py)
- [backend/app/tools/patient_tools.py](file://backend/app/tools/patient_tools.py)
- [backend/app/tools/care_tools.py](file://backend/app/tools/care_tools.py)
- [backend/app/tools/mcp_client.py](file://backend/app/tools/mcp_client.py)
- [mcp_server/server.py](file://mcp_server/server.py)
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
This document describes the Streamlit frontend application for a medical consultation workflow. It covers the visual appearance, behavior, and user interaction flows across four screens: initial case entry, interactive questions, physician review, and final report generation. It documents session management, real-time conversation display, user input handling, and integration patterns with the backend FastAPI service. It also provides UX guidelines, accessibility considerations, customization options, cross-platform compatibility notes, performance optimization strategies for medical data presentation, and backend integration patterns.

## Project Structure
The frontend is a single-file Streamlit application that communicates with a FastAPI backend and optionally integrates with an MCP server for medical guidelines.

```mermaid
graph TB
subgraph "Frontend (Streamlit)"
FE_APP["frontend/app.py"]
FE_REQ["frontend/requirements.txt"]
end
subgraph "Backend (FastAPI)"
BE_API["backend/app/api.py"]
BE_GRAPH["backend/app/graph.py"]
BE_STATE["backend/app/state.py"]
BE_DIAGNODE["backend/app/nodes/diagnostic_agent.py"]
BE_PHYNODE["backend/app/nodes/physician_review.py"]
BE_REPNODE["backend/app/nodes/report_agent.py"]
BE_PATTOOLS["backend/app/tools/patient_tools.py"]
BE_CARETOOLS["backend/app/tools/care_tools.py"]
BE_MCPC["backend/app/tools/mcp_client.py"]
end
subgraph "MCP Server"
MCP_SRV["mcp_server/server.py"]
end
FE_APP --> BE_API
BE_API --> BE_GRAPH
BE_GRAPH --> BE_DIAGNODE
BE_GRAPH --> BE_PHYNODE
BE_GRAPH --> BE_REPNODE
BE_DIAGNODE --> BE_PATTOOLS
BE_DIAGNODE --> BE_CARETOOLS
BE_DIAGNODE --> BE_MCPC
BE_MCPC --> MCP_SRV
```

**Diagram sources**
- [frontend/app.py:1-270](file://frontend/app.py#L1-L270)
- [backend/app/api.py:1-168](file://backend/app/api.py#L1-L168)
- [backend/app/graph.py:1-52](file://backend/app/graph.py#L1-L52)
- [backend/app/state.py:1-21](file://backend/app/state.py#L1-L21)
- [backend/app/nodes/diagnostic_agent.py:1-503](file://backend/app/nodes/diagnostic_agent.py#L1-L503)
- [backend/app/nodes/physician_review.py:1-18](file://backend/app/nodes/physician_review.py#L1-L18)
- [backend/app/nodes/report_agent.py:1-63](file://backend/app/nodes/report_agent.py#L1-L63)
- [backend/app/tools/patient_tools.py:1-13](file://backend/app/tools/patient_tools.py#L1-L13)
- [backend/app/tools/care_tools.py:1-11](file://backend/app/tools/care_tools.py#L1-L11)
- [backend/app/tools/mcp_client.py:1-66](file://backend/app/tools/mcp_client.py#L1-L66)
- [mcp_server/server.py:1-25](file://mcp_server/server.py#L1-L25)

**Section sources**
- [frontend/app.py:1-270](file://frontend/app.py#L1-L270)
- [frontend/requirements.txt:1-4](file://frontend/requirements.txt#L1-L4)
- [README.md:1-52](file://README.md#L1-L52)

## Core Components
- Streamlit application entry point and routing logic
- Session management using Streamlit session state
- Real-time conversation display using chat messages
- User input handling for initial case, patient replies, and physician treatment
- API integration for session lifecycle and consultation state
- Responsive layout and status indicators

Key implementation patterns:
- Centralized page configuration and environment-driven API URL
- Retry logic and error handling for network calls
- Conditional rendering based on consultation status and next node
- Immediate UI updates with temporary state for smooth UX

**Section sources**
- [frontend/app.py:10-270](file://frontend/app.py#L10-L270)

## Architecture Overview
The frontend renders a guided medical consultation experience across four screens. It communicates with the backend to:
- Start a new consultation session and receive the initial AI response
- Poll for consultation state and render chat messages
- Submit patient replies or physician treatments
- Retrieve the final structured report

```mermaid
sequenceDiagram
participant U as "User"
participant FE as "Streamlit Frontend"
participant API as "FastAPI Backend"
participant GR as "LangGraph Workflow"
participant AG as "Diagnostic Agent"
participant PR as "Physician Review"
participant RA as "Report Agent"
U->>FE : "Enter initial case"
FE->>API : "POST /sessions/start"
API->>GR : "Run graph with initial case"
GR->>AG : "Ask questions / analyze"
AG-->>GR : "Messages, interim care"
GR-->>API : "Final state"
API-->>FE : "{thread_id, response}"
loop "Active consultation"
FE->>API : "GET /consultation/{thread_id}"
API-->>FE : "{status, messages, next}"
FE->>API : "POST /consultation/resume (patient reply)"
API->>GR : "Update state and run"
GR->>AG : "Next step"
AG-->>GR : "Messages"
GR-->>API : "Final state"
API-->>FE : "{response}"
end
note over FE,API : "Human-in-the-loop"
FE->>API : "POST /consultation/resume (physician treatment)"
API->>GR : "Update state and run"
GR->>PR : "Physician review"
PR-->>GR : "Acknowledge treatment"
GR-->>API : "Final state"
API-->>FE : "{response}"
note over FE,API : "Generate report"
FE->>API : "GET /consultation/{thread_id}/report"
API-->>FE : "{report}"
```

**Diagram sources**
- [frontend/app.py:60-270](file://frontend/app.py#L60-L270)
- [backend/app/api.py:42-168](file://backend/app/api.py#L42-L168)
- [backend/app/graph.py:8-52](file://backend/app/graph.py#L8-L52)
- [backend/app/nodes/diagnostic_agent.py:409-503](file://backend/app/nodes/diagnostic_agent.py#L409-L503)
- [backend/app/nodes/physician_review.py:4-18](file://backend/app/nodes/physician_review.py#L4-L18)
- [backend/app/nodes/report_agent.py:22-63](file://backend/app/nodes/report_agent.py#L22-L63)

## Detailed Component Analysis

### Streamlit Application (frontend/app.py)
- Page configuration and environment variables
- Health check for backend connectivity
- Session state management for thread_id and temporary UI state
- Four-screen UI flow:
  - Initial case entry
  - Interactive questions (chat UI)
  - Physician review (human-in-the-loop)
  - Final report display
- Real-time conversation rendering using chat messages
- User input handling with validation and immediate UI feedback
- API integration with retry logic and error handling

```mermaid
flowchart TD
Start(["App Start"]) --> Health["Health Check Backend"]
Health --> HasThread{"Has thread_id?"}
HasThread --> |No| Screen1["Screen 1: Initial Case Entry"]
Screen1 --> StartSession["POST /sessions/start"]
StartSession --> GotThread{"Got thread_id?"}
GotThread --> |Yes| SaveThread["Save thread_id in session_state"]
SaveThread --> Rerun["Rerun to show active screen"]
GotThread --> |No| Error1["Show error and stop"]
HasThread --> |Yes| Fetch["GET /consultation/{thread_id}"]
Fetch --> Status{"status"}
Status --> |active| Screen2["Screen 2: Questions"]
Status --> |waiting_physician| Screen3["Screen 3: Physician Review"]
Status --> |FINISH| Screen4["Screen 4: Final Report"]
Screen2 --> SubmitReply["POST /consultation/resume (patient reply)"]
SubmitReply --> Rerun
Screen3 --> SubmitPhysician["POST /consultation/resume (physician treatment)"]
SubmitPhysician --> Rerun
Screen4 --> GetReport["GET /consultation/{thread_id}/report"]
GetReport --> DisplayReport["Display structured report"]
```

**Diagram sources**
- [frontend/app.py:43-270](file://frontend/app.py#L43-L270)

**Section sources**
- [frontend/app.py:10-270](file://frontend/app.py#L10-L270)

### Session Management
- thread_id stored in st.session_state to persist across reruns
- Temporary state for initial_response and resume_response to manage UI updates
- Back button to reset thread_id and return to initial screen

```mermaid
stateDiagram-v2
[*] --> Idle
Idle --> Starting : "Start new session"
Starting --> Active : "thread_id set"
Active --> PhysicianReview : "status = waiting_physician"
PhysicianReview --> Reporting : "status = FINISH"
Reporting --> Idle : "Reset thread_id"
```

**Diagram sources**
- [frontend/app.py:43-96](file://frontend/app.py#L43-L96)
- [frontend/app/api.py:127-154](file://backend/app/api.py#L127-L154)

**Section sources**
- [frontend/app.py:43-96](file://frontend/app.py#L43-L96)

### Real-Time Conversation Display
- Uses st.chat_message for user and assistant roles
- Streams messages from backend consultation endpoint
- Displays initial AI response from start endpoint
- Shows resume AI response from resume endpoint

```mermaid
sequenceDiagram
participant FE as "Frontend"
participant API as "Backend"
FE->>API : "GET /consultation/{thread_id}"
API-->>FE : "{messages : [{role,content}, ...]}"
FE->>FE : "Render chat messages"
FE->>API : "POST /consultation/resume (patient reply)"
API-->>FE : "{response}"
FE->>FE : "Store resume_response and rerun"
```

**Diagram sources**
- [frontend/app.py:136-177](file://frontend/app.py#L136-L177)
- [backend/app/api.py:127-154](file://backend/app/api.py#L127-L154)

**Section sources**
- [frontend/app.py:122-177](file://frontend/app.py#L122-L177)

### User Input Handling
- Initial case text area with default placeholder
- Patient replies via st.chat_input with validation
- Physician treatment via text area with validation
- Immediate UI feedback with spinner during processing

```mermaid
flowchart TD
Input["User Input"] --> Validate{"Is input valid?"}
Validate --> |No| Warn["Show warning"]
Validate --> |Yes| Submit["POST /consultation/resume"]
Submit --> Spinner["Show spinner"]
Spinner --> Rerun["Rerun to refresh UI"]
```

**Diagram sources**
- [frontend/app.py:61-89](file://frontend/app.py#L61-L89)
- [frontend/app.py:147-176](file://frontend/app.py#L147-L176)
- [frontend/app.py:201-229](file://frontend/app.py#L201-L229)

**Section sources**
- [frontend/app.py:61-89](file://frontend/app.py#L61-L89)
- [frontend/app.py:147-176](file://frontend/app.py#L147-L176)
- [frontend/app.py:201-229](file://frontend/app.py#L201-L229)

### Backend Integration Patterns
- Environment-driven API_URL with default fallback
- Health check endpoint for readiness
- Session start endpoint returns thread_id and initial AI response
- Consultation resume endpoint handles both patient replies and physician treatments
- Consultation state endpoint returns normalized messages and status
- Report endpoint returns final structured report

```mermaid
classDiagram
class Frontend {
+start_session()
+poll_consultation()
+submit_reply()
+submit_physician_treatment()
+fetch_report()
}
class BackendAPI {
+health_check()
+start_session()
+resume_consultation()
+get_consultation()
+get_report()
}
class LangGraph {
+astream()
+aget_state()
+aupdate_state()
}
class Nodes {
+diagnostic_agent()
+physician_review()
+report_agent()
}
class Tools {
+ask_patient()
+recommend_interim_care()
+mcp_medical_guidelines()
}
Frontend --> BackendAPI : "HTTP calls"
BackendAPI --> LangGraph : "orchestration"
LangGraph --> Nodes : "execute"
Nodes --> Tools : "use"
```

**Diagram sources**
- [frontend/app.py:12-16](file://frontend/app.py#L12-L16)
- [backend/app/api.py:24-168](file://backend/app/api.py#L24-L168)
- [backend/app/graph.py:8-52](file://backend/app/graph.py#L8-L52)
- [backend/app/nodes/diagnostic_agent.py:409-503](file://backend/app/nodes/diagnostic_agent.py#L409-L503)
- [backend/app/nodes/physician_review.py:4-18](file://backend/app/nodes/physician_review.py#L4-L18)
- [backend/app/nodes/report_agent.py:22-63](file://backend/app/nodes/report_agent.py#L22-L63)
- [backend/app/tools/patient_tools.py:3-13](file://backend/app/tools/patient_tools.py#L3-L13)
- [backend/app/tools/care_tools.py:3-11](file://backend/app/tools/care_tools.py#L3-L11)
- [backend/app/tools/mcp_client.py:29-66](file://backend/app/tools/mcp_client.py#L29-L66)

**Section sources**
- [frontend/app.py:12-16](file://frontend/app.py#L12-L16)
- [backend/app/api.py:24-168](file://backend/app/api.py#L24-L168)

## Dependency Analysis
- Frontend depends on Streamlit, requests, and python-dotenv
- Backend depends on FastAPI, LangGraph, LangChain, and MCP client
- MCP server provides external guidelines via MCP protocol
- Frontend and backend communicate via REST endpoints

```mermaid
graph LR
FE["frontend/app.py"] --> REQ["requests"]
FE --> ENV["python-dotenv"]
BE["backend/app/api.py"] --> FASTAPI["fastapi"]
BE --> LANGGRAPH["langgraph"]
BE --> LANGCHAIN["langchain-core"]
BE --> MCP["mcp-client"]
MCP --> MCPSRV["mcp_server/server.py"]
```

**Diagram sources**
- [frontend/requirements.txt:1-4](file://frontend/requirements.txt#L1-L4)
- [backend/app/api.py:1-14](file://backend/app/api.py#L1-L14)
- [backend/app/tools/mcp_client.py:1-66](file://backend/app/tools/mcp_client.py#L1-L66)
- [mcp_server/server.py:1-25](file://mcp_server/server.py#L1-L25)

**Section sources**
- [frontend/requirements.txt:1-4](file://frontend/requirements.txt#L1-L4)
- [backend/app/api.py:1-14](file://backend/app/api.py#L1-L14)

## Performance Considerations
- Network timeouts and retries reduce UI blocking during slow backend responses
- Immediate UI updates with temporary state minimize perceived latency
- Spinner feedback improves user perception during processing
- Efficient polling via GET /consultation/{thread_id} avoids unnecessary reloads
- Structured report retrieval prevents large payload parsing overhead

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Backend not reachable: Verify API_URL and backend service status; health check indicates connectivity
- Timeout errors: Adjust REQUEST_TIMEOUT or backend responsiveness; frontend shows retry warnings
- Session not found: Ensure thread_id is present in session_state; reset and restart session
- Missing thread_id in responses: Validate backend response structure; handle gracefully
- Empty or invalid messages: Normalize messages from backend state; display fallback content

**Section sources**
- [frontend/app.py:17-41](file://frontend/app.py#L17-L41)
- [frontend/app.py:91-101](file://frontend/app.py#L91-L101)
- [backend/app/api.py:127-154](file://backend/app/api.py#L127-L154)

## Conclusion
The Streamlit frontend provides a clear, guided medical consultation experience with robust session management, real-time conversation display, and resilient API integration. Its modular structure and state-driven rendering enable smooth transitions across screens while maintaining usability and reliability. Integration with the backend’s LangGraph workflow ensures a coherent clinical decision-making pipeline, and optional MCP support enhances guideline-driven recommendations.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Usage Examples and Code Snippet Paths
- Starting a new consultation:
  - [frontend/app.py:62-89](file://frontend/app.py#L62-L89)
  - [backend/app/api.py:42-69](file://backend/app/api.py#L42-L69)
- Submitting patient replies:
  - [frontend/app.py:147-176](file://frontend/app.py#L147-L176)
  - [backend/app/api.py:71-125](file://backend/app/api.py#L71-L125)
- Physician review and report generation:
  - [frontend/app.py:203-229](file://frontend/app.py#L203-L229)
  - [backend/app/api.py:127-167](file://backend/app/api.py#L127-L167)
- Real-time conversation display:
  - [frontend/app.py:136-143](file://frontend/app.py#L136-L143)
  - [backend/app/api.py:127-154](file://backend/app/api.py#L127-L154)

### UX Guidelines and Accessibility
- Use clear headings and status indicators for each screen
- Provide back buttons to reset sessions
- Validate inputs and show actionable error messages
- Use spinner feedback during asynchronous operations
- Ensure sufficient contrast and readable fonts for medical content
- Offer keyboard navigation and focus management for chat inputs

[No sources needed since this section provides general guidance]

### Interface Customization Options
- Modify page title, icon, and layout in page configuration
- Adjust timeouts and retry delays for network resilience
- Customize default placeholders and prompts for initial case and replies
- Extend chat message rendering with custom styling or markdown support

**Section sources**
- [frontend/app.py:10](file://frontend/app.py#L10)
- [frontend/app.py:61](file://frontend/app.py#L61)
- [frontend/app.py:147](file://frontend/app.py#L147)
- [frontend/app.py:201](file://frontend/app.py#L201)

### Cross-Platform Compatibility
- Streamlit runs consistently across Windows, macOS, and Linux
- Ensure backend is reachable via API_URL from all target environments
- Test chat input behavior on mobile browsers and tablets

[No sources needed since this section provides general guidance]

### Backend Integration Notes
- Ensure OPENAI_API_KEY is configured for diagnostic agent capabilities
- Optionally configure GEMINI_API_KEY for report agent if desired
- Confirm MCP server availability for guideline tools

**Section sources**
- [README.md:13-16](file://README.md#L13-L16)
- [backend/app/nodes/report_agent.py:24-30](file://backend/app/nodes/report_agent.py#L24-L30)
- [backend/app/tools/mcp_client.py:13-27](file://backend/app/tools/mcp_client.py#L13-L27)