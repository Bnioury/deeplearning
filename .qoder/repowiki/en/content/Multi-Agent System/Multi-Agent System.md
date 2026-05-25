# Multi-Agent System

<cite>
**Referenced Files in This Document**
- [README.md](file://README.md)
- [backend/langgraph.json](file://backend/langgraph.json)
- [backend/app/graph.py](file://backend/app/graph.py)
- [backend/app/state.py](file://backend/app/state.py)
- [backend/app/nodes/supervisor.py](file://backend/app/nodes/supervisor.py)
- [backend/app/nodes/diagnostic_agent.py](file://backend/app/nodes/diagnostic_agent.py)
- [backend/app/nodes/physician_review.py](file://backend/app/nodes/physician_review.py)
- [backend/app/nodes/report_agent.py](file://backend/app/nodes/report_agent.py)
- [backend/app/tools/patient_tools.py](file://backend/app/tools/patient_tools.py)
- [backend/app/tools/care_tools.py](file://backend/app/tools/care_tools.py)
- [backend/app/tools/mcp_client.py](file://backend/app/tools/mcp_client.py)
- [mcp_server/server.py](file://mcp_server/server.py)
- [backend/app/api.py](file://backend/app/api.py)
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
This document explains the multi-agent system architecture and the implementation of four specialized agents designed for a preliminary clinical orientation workflow:
- Supervisor (orchestrator)
- Diagnostic Agent (symptom collector)
- Physician Review (human oversight)
- Report Agent (final documentation)

It covers each agent’s responsibilities, decision-making logic, tool integration patterns, interaction protocols, state transitions, conditional routing, and collaboration. It also documents configuration options, agent-specific parameters, return value formats, and common implementation challenges with practical solutions.

## Project Structure
The system is organized into a backend (FastAPI + LangGraph), a set of agent nodes, tools for external integrations, and an MCP server for medical guidelines. The frontend is separate and communicates with the backend via the API.

```mermaid
graph TB
subgraph "Backend"
API["FastAPI App<br/>app/api.py"]
Graph["LangGraph Workflow<br/>app/graph.py"]
State["State Schema<br/>app/state.py"]
Supervisor["Supervisor Node<br/>nodes/supervisor.py"]
Diag["Diagnostic Agent Node<br/>nodes/diagnostic_agent.py"]
DocRev["Physician Review Node<br/>nodes/physician_review.py"]
Report["Report Agent Node<br/>nodes/report_agent.py"]
Tools["Tools<br/>tools/*"]
MCP["MCP Server<br/>mcp_server/server.py"]
end
subgraph "Frontend"
UI["Streamlit App"]
end
UI --> API
API --> Graph
Graph --> Supervisor
Graph --> Diag
Graph --> DocRev
Graph --> Report
Diag --> Tools
Tools --> MCP
API -. "MCP init/shutdown" .-> MCP
```

**Diagram sources**
- [backend/app/api.py:28-40](file://backend/app/api.py#L28-L40)
- [backend/app/graph.py:1-52](file://backend/app/graph.py#L1-L52)
- [backend/app/state.py:5-21](file://backend/app/state.py#L5-L21)
- [backend/app/nodes/supervisor.py:6-32](file://backend/app/nodes/supervisor.py#L6-L32)
- [backend/app/nodes/diagnostic_agent.py:409-503](file://backend/app/nodes/diagnostic_agent.py#L409-L503)
- [backend/app/nodes/physician_review.py:4-18](file://backend/app/nodes/physician_review.py#L4-L18)
- [backend/app/nodes/report_agent.py:22-63](file://backend/app/nodes/report_agent.py#L22-L63)
- [backend/app/tools/mcp_client.py:13-66](file://backend/app/tools/mcp_client.py#L13-L66)
- [mcp_server/server.py:6-21](file://mcp_server/server.py#L6-L21)

**Section sources**
- [README.md:8-11](file://README.md#L8-L11)
- [backend/langgraph.json:1-8](file://backend/langgraph.json#L1-L8)

## Core Components
- State model: Defines the shared state keys used across agents, including messages, routing tokens, counts, and clinical fields.
- Workflow graph: Declares nodes and edges, with a supervisor router and human-in-the-loop interrupt before physician review.
- Agents:
  - Supervisor: Rule-based routing among diagnostic, physician review, report, and finish.
  - Diagnostic Agent: Symptom collection, disease profiling, interim care recommendations, and tool orchestration.
  - Physician Review: Human-in-the-loop acknowledgment of physician treatment.
  - Report Agent: Final structured report generation using state fields and helper functions.

**Section sources**
- [backend/app/state.py:5-21](file://backend/app/state.py#L5-L21)
- [backend/app/graph.py:9-52](file://backend/app/graph.py#L9-L52)
- [backend/app/nodes/supervisor.py:6-32](file://backend/app/nodes/supervisor.py#L6-L32)
- [backend/app/nodes/diagnostic_agent.py:409-503](file://backend/app/nodes/diagnostic_agent.py#L409-L503)
- [backend/app/nodes/physician_review.py:4-18](file://backend/app/nodes/physician_review.py#L4-L18)
- [backend/app/nodes/report_agent.py:22-63](file://backend/app/nodes/report_agent.py#L22-L63)

## Architecture Overview
The workflow is a cyclic pipeline:
- Start at Supervisor
- Route to Diagnostic Agent initially and subsequently based on state
- After 5 questions and analysis, route to Physician Review (interrupted)
- After physician input, route to Report Agent
- Finish when final report is produced

```mermaid
sequenceDiagram
participant UI as "Frontend"
participant API as "FastAPI"
participant Graph as "LangGraph"
participant Sup as "Supervisor"
participant DA as "Diagnostic Agent"
participant PR as "Physician Review"
participant RA as "Report Agent"
UI->>API : POST /sessions/start
API->>Graph : Run with initial state
Graph->>Sup : START
Sup-->>Graph : next=diagnostic_agent
Graph->>DA : Run node
DA-->>Graph : Updates (messages, question_count, interim_care, summaries)
Graph->>Sup : Next iteration
Sup-->>Graph : next=diagnostic_agent or physician_review or report_agent or FINISH
Graph->>DA : Loop back
Graph->>PR : Interrupt before node (await physician_treatment)
UI->>API : POST /consultation/resume (with physician_treatment)
API->>Graph : Update state and resume
Graph->>RA : Run node
RA-->>Graph : final_report
Graph->>Sup : Next iteration
Sup-->>Graph : next=FINISH
Graph-->>UI : Final state and report endpoint
```

**Diagram sources**
- [backend/app/graph.py:17-51](file://backend/app/graph.py#L17-L51)
- [backend/app/nodes/supervisor.py:6-32](file://backend/app/nodes/supervisor.py#L6-L32)
- [backend/app/nodes/diagnostic_agent.py:409-503](file://backend/app/nodes/diagnostic_agent.py#L409-L503)
- [backend/app/nodes/physician_review.py:4-18](file://backend/app/nodes/physician_review.py#L4-L18)
- [backend/app/nodes/report_agent.py:22-63](file://backend/app/nodes/report_agent.py#L22-L63)
- [backend/app/api.py:71-125](file://backend/app/api.py#L71-L125)

## Detailed Component Analysis

### Supervisor (Orchestrator)
Responsibilities:
- Decide the next agent based on state conditions:
  - Initial: route to Diagnostic Agent
  - If physician treatment exists and final report not yet produced: route to Report Agent
  - If question count reaches threshold and interim care exists: route to Physician Review
  - Otherwise: loop back to Diagnostic Agent

Decision logic:
- Reads state["next"] with a fallback to FINISH
- Checks presence of messages, physician_treatment, question_count, and interim_care

Return value format:
- Dictionary with key "next" set to one of the agent identifiers or FINISH

State transitions:
- From START to diagnostic_agent
- From diagnostic_agent to supervisor (loop)
- From physician_review to supervisor (loop)
- From report_agent to supervisor (loop)
- From supervisor to FINISH when final_report is present

**Section sources**
- [backend/app/nodes/supervisor.py:6-32](file://backend/app/nodes/supervisor.py#L6-L32)
- [backend/app/graph.py:21-34](file://backend/app/graph.py#L21-L34)

### Diagnostic Agent (Symptom Collector)
Responsibilities:
- Ask the patient exactly 5 successive questions to gather symptoms and history
- Use tools to collect medical guidelines and red flags
- After 5 questions, generate interim care recommendations and a diagnostic summary
- Do not provide a final diagnosis; emphasize AI limitations

Tool integration patterns:
- ask_patient: emits a tool call to prompt the next HumanMessage
- recommend_interim_care: records interim care and summary
- get_medical_guidelines (via MCP): async tool invoked manually to fetch guidelines

Processing logic:
- Intelligent question generation based on previous user messages and question_count
- Disease profiling and confidence calculation
- Personalized recommendations based on disease type
- State updates include messages, question_count, interim_care, diagnostic_summary, symptoms_analysis, risk_factors, disease_type, disease_confidence

Return value format:
- Dictionary updates to state keys:
  - messages: appended AIMessage with response
  - question_count: incremented after each question
  - interim_care, diagnostic_summary, symptoms_analysis, risk_factors, disease_type, disease_confidence: set after question loop

Conditional routing:
- After 5 questions, returns to supervisor with next=diagnostic_agent or physician_review depending on thresholds

**Section sources**
- [backend/app/nodes/diagnostic_agent.py:409-503](file://backend/app/nodes/diagnostic_agent.py#L409-L503)
- [backend/app/tools/patient_tools.py:3-13](file://backend/app/tools/patient_tools.py#L3-L13)
- [backend/app/tools/care_tools.py:3-11](file://backend/app/tools/care_tools.py#L3-L11)
- [backend/app/tools/mcp_client.py:55-66](file://backend/app/tools/mcp_client.py#L55-L66)

### Physician Review (Human Oversight)
Responsibilities:
- Human-in-the-loop node that waits for physician input
- Acknowledges physician treatment injected into state via API

Interaction protocol:
- Graph interrupts before executing this node
- On resume, reads state["physician_treatment"] and logs it as a SystemMessage

Return value format:
- Dictionary with key "messages" containing a SystemMessage summarizing physician review

**Section sources**
- [backend/app/nodes/physician_review.py:4-18](file://backend/app/nodes/physician_review.py#L4-L18)
- [backend/app/graph.py:47-51](file://backend/app/graph.py#L47-L51)
- [backend/app/api.py:80-102](file://backend/app/api.py#L80-L102)

### Report Agent (Final Documentation)
Responsibilities:
- Generate a structured final report using state fields
- Incorporate interim care, physician treatment, and a synthesized case summary

Tool integration patterns:
- Uses helper functions from diagnostic_agent module to analyze case and generate professional report
- Optionally uses a Gemini LLM if configured; otherwise falls back to deterministic generation

Return value format:
- Dictionary with key "final_report" set to the generated markdown report
- Appends a confirmation message to "messages"

**Section sources**
- [backend/app/nodes/report_agent.py:22-63](file://backend/app/nodes/report_agent.py#L22-L63)
- [backend/app/nodes/diagnostic_agent.py:144-197](file://backend/app/nodes/diagnostic_agent.py#L144-L197)
- [backend/app/nodes/diagnostic_agent.py:285-395](file://backend/app/nodes/diagnostic_agent.py#L285-L395)

### State Model and Routing
State schema:
- messages: list of conversation messages
- next: routing token with literal values
- question_count: integer counter for questions
- interim_care: string with interim care recommendations
- diagnostic_summary: string summary
- physician_treatment: string with physician-provided treatment
- final_report: string with final report
- symptoms_analysis: list of detected symptoms
- risk_factors: list of risk factors
- disease_type: string with probable disease
- disease_confidence: float confidence score

Routing:
- Conditional edges from supervisor based on state["next"] and thresholds
- Loopback edges after each agent back to supervisor

**Section sources**
- [backend/app/state.py:5-21](file://backend/app/state.py#L5-L21)
- [backend/app/graph.py:21-34](file://backend/app/graph.py#L21-L34)

### Tool Integrations and MCP Protocol
- ask_patient: tool to emit a question; actual user response is added as HumanMessage
- recommend_interim_care: records interim care and summary
- get_medical_guidelines: async MCP tool returning guidelines and red flags

MCP server:
- Provides a FastMCP endpoint with a get_medical_guidelines tool
- Responds with symptom-specific guidelines and red flags

**Section sources**
- [backend/app/tools/patient_tools.py:3-13](file://backend/app/tools/patient_tools.py#L3-L13)
- [backend/app/tools/care_tools.py:3-11](file://backend/app/tools/care_tools.py#L3-L11)
- [backend/app/tools/mcp_client.py:13-66](file://backend/app/tools/mcp_client.py#L13-L66)
- [mcp_server/server.py:6-21](file://mcp_server/server.py#L6-L21)

### API and Human-in-the-Loop
Endpoints:
- POST /sessions/start: initializes a new consultation thread and runs the graph until pause
- POST /consultation/resume: resumes the graph; if paused at physician_review, requires physician_treatment
- GET /consultation/{thread_id}: returns current state and next agent
- GET /consultation/{thread_id}/report: returns final_report when available

Human-in-the-loop:
- Graph is interrupted before physician_review
- Resume injects physician_treatment into state via API

**Section sources**
- [backend/app/api.py:42-168](file://backend/app/api.py#L42-L168)
- [backend/app/graph.py:47-51](file://backend/app/graph.py#L47-L51)

## Dependency Analysis
```mermaid
graph LR
State["MedicalState<br/>state.py"] --> Graph["Workflow<br/>graph.py"]
Graph --> Supervisor["supervisor.py"]
Graph --> Diag["diagnostic_agent.py"]
Graph --> DocRev["physician_review.py"]
Graph --> Report["report_agent.py"]
Diag --> PT["ask_patient<br/>patient_tools.py"]
Diag --> CT["recommend_interim_care<br/>care_tools.py"]
Diag --> MCPT["get_medical_guidelines<br/>mcp_client.py"]
MCPT --> MCP["MCP Server<br/>mcp_server/server.py"]
API["FastAPI<br/>api.py"] --> Graph
API --> MCP
```

**Diagram sources**
- [backend/app/state.py:5-21](file://backend/app/state.py#L5-L21)
- [backend/app/graph.py:1-52](file://backend/app/graph.py#L1-L52)
- [backend/app/nodes/diagnostic_agent.py:409-503](file://backend/app/nodes/diagnostic_agent.py#L409-L503)
- [backend/app/tools/patient_tools.py:3-13](file://backend/app/tools/patient_tools.py#L3-L13)
- [backend/app/tools/care_tools.py:3-11](file://backend/app/tools/care_tools.py#L3-L11)
- [backend/app/tools/mcp_client.py:55-66](file://backend/app/tools/mcp_client.py#L55-L66)
- [mcp_server/server.py:6-21](file://mcp_server/server.py#L6-L21)
- [backend/app/api.py:28-40](file://backend/app/api.py#L28-L40)

**Section sources**
- [backend/app/graph.py:1-6](file://backend/app/graph.py#L1-L6)
- [backend/app/nodes/diagnostic_agent.py:416-416](file://backend/app/nodes/diagnostic_agent.py#L416-L416)

## Performance Considerations
- Asynchronous MCP calls: The diagnostic agent handles the MCP tool asynchronously to avoid blocking the main loop.
- Fallback logic: When LLMs are unavailable, the system still progresses using deterministic logic for questions and recommendations.
- Memory checkpointing: The graph uses memory saver to support interruptions and resumptions efficiently.
- Tool invocation: Manual tool handling avoids overhead of a dedicated ToolNode while maintaining control over state updates.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and solutions:
- Missing OPENAI_API_KEY: Ensure environment variable is set; otherwise, some agents may fall back to deterministic behavior.
- MCP initialization failure: Verify the MCP server path and that the server is reachable; the API attempts to initialize it on startup.
- Human-in-the-loop not resuming: When paused at physician_review, the resume endpoint requires physician_treatment; otherwise, it raises an error.
- Report not generated: The report endpoint returns an error if final_report is not present in state.
- Tool not available: The MCP tool is exposed as an async StructuredTool; ensure the session is initialized and the server is running.

**Section sources**
- [backend/app/api.py:28-40](file://backend/app/api.py#L28-L40)
- [backend/app/api.py:80-102](file://backend/app/api.py#L80-L102)
- [backend/app/api.py:163-167](file://backend/app/api.py#L163-L167)
- [backend/app/tools/mcp_client.py:13-28](file://backend/app/tools/mcp_client.py#L13-L28)

## Conclusion
The multi-agent system orchestrates a preliminary clinical orientation workflow with clear roles and deterministic routing. The Supervisor ensures controlled progression, the Diagnostic Agent collects and analyzes symptoms, the Physician Review integrates human oversight, and the Report Agent produces a structured final document. Tool integrations, especially the MCP protocol, enrich the diagnostic process. The API supports human-in-the-loop interactions and stateful resumptions, enabling a robust and extensible architecture.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Agent Responsibilities Summary
- Supervisor: Rule-based routing among diagnostic, physician review, report, and finish.
- Diagnostic Agent: Symptom collection, disease profiling, interim care, and tool orchestration.
- Physician Review: Human-in-the-loop acknowledgment of physician treatment.
- Report Agent: Final structured report generation using state fields.

**Section sources**
- [backend/app/nodes/supervisor.py:6-32](file://backend/app/nodes/supervisor.py#L6-L32)
- [backend/app/nodes/diagnostic_agent.py:409-503](file://backend/app/nodes/diagnostic_agent.py#L409-L503)
- [backend/app/nodes/physician_review.py:4-18](file://backend/app/nodes/physician_review.py#L4-L18)
- [backend/app/nodes/report_agent.py:22-63](file://backend/app/nodes/report_agent.py#L22-L63)

### Configuration Options and Parameters
- Environment variables:
  - OPENAI_API_KEY: Required for LLMs used by agents.
  - GEMINI_API_KEY: Required for the Report Agent’s Gemini LLM fallback.
- MCP client initialization:
  - Path resolution for the MCP server script during startup.
- LangGraph:
  - MemorySaver for checkpointing.
  - Interrupt before physician_review to enable human-in-the-loop.

**Section sources**
- [README.md:20-23](file://README.md#L20-L23)
- [backend/app/api.py:28-40](file://backend/app/api.py#L28-L40)
- [backend/app/nodes/report_agent.py:24-30](file://backend/app/nodes/report_agent.py#L24-L30)
- [backend/app/graph.py:44-51](file://backend/app/graph.py#L44-L51)

### Return Value Formats
- Supervisor: {"next": ...}
- Diagnostic Agent: Updates to messages, question_count, interim_care, diagnostic_summary, symptoms_analysis, risk_factors, disease_type, disease_confidence
- Physician Review: {"messages": [SystemMessage(...)]}
- Report Agent: {"final_report": ..., "messages": [...]}

**Section sources**
- [backend/app/nodes/supervisor.py:14-22](file://backend/app/nodes/supervisor.py#L14-L22)
- [backend/app/nodes/diagnostic_agent.py:457-466](file://backend/app/nodes/diagnostic_agent.py#L457-L466)
- [backend/app/nodes/physician_review.py:16-18](file://backend/app/nodes/physician_review.py#L16-L18)
- [backend/app/nodes/report_agent.py:53-56](file://backend/app/nodes/report_agent.py#L53-L56)

### Example Workflows and State Transitions
- Initial consultation:
  - Start session, run graph until pause, receive AI question
  - Resume with patient response, loop back to supervisor
  - After 5 questions, route to physician_review (interrupted)
  - Resume with physician_treatment, route to report_agent, finish
- Conditional routing:
  - question_count >= 5 and interim_care present → physician_review
  - physician_treatment present → report_agent
  - Otherwise → diagnostic_agent

**Section sources**
- [backend/app/api.py:42-125](file://backend/app/api.py#L42-L125)
- [backend/app/nodes/supervisor.py:12-31](file://backend/app/nodes/supervisor.py#L12-L31)
- [backend/app/graph.py:21-34](file://backend/app/graph.py#L21-L34)