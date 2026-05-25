# Component Interactions

<cite>
**Referenced Files in This Document**
- [README.md](file://README.md)
- [backend/requirements.txt](file://backend/requirements.txt)
- [backend/app/state.py](file://backend/app/state.py)
- [backend/app/graph.py](file://backend/app/graph.py)
- [backend/app/nodes/supervisor.py](file://backend/app/nodes/supervisor.py)
- [backend/app/nodes/diagnostic_agent.py](file://backend/app/nodes/diagnostic_agent.py)
- [backend/app/nodes/physician_review.py](file://backend/app/nodes/physician_review.py)
- [backend/app/nodes/report_agent.py](file://backend/app/nodes/report_agent.py)
- [backend/app/api.py](file://backend/app/api.py)
- [backend/app/tools/patient_tools.py](file://backend/app/tools/patient_tools.py)
- [backend/app/tools/care_tools.py](file://backend/app/tools/care_tools.py)
- [backend/app/tools/mcp_client.py](file://backend/app/tools/mcp_client.py)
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
This document explains how the four main agent components collaborate to deliver a preliminary clinical orientation workflow. It focuses on how the supervisor orchestrates the workflow, how the diagnostic agent collects and analyzes symptoms, how the physician_review integrates human oversight, and how the report_agent generates professional documentation. It also documents the data flow, shared state mechanisms, and communication patterns among the agents during a typical consultation.

## Project Structure
The backend is organized around a LangGraph workflow with four primary nodes and a shared state schema. Tools integrate external capabilities (patient questions, interim care recommendations, and MCP-based medical guidelines). The API exposes endpoints to start, resume, and query consultations, and to retrieve the final report.

```mermaid
graph TB
subgraph "Backend"
API["FastAPI endpoints<br/>/sessions/start<br/>/consultation/resume<br/>/consultation/{thread_id}<br/>/consultation/{thread_id}/report"]
Graph["StateGraph workflow<br/>nodes + edges"]
State["Shared MedicalState"]
Tools["Tools<br/>ask_patient<br/>recommend_interim_care<br/>get_medical_guidelines"]
end
subgraph "Agents"
Supervisor["Supervisor node"]
DiagAgent["Diagnostic agent node"]
DocReview["Physician review node"]
ReportAgent["Report agent node"]
end
API --> Graph
Graph --> Supervisor
Supervisor --> DiagAgent
Supervisor --> DocReview
Supervisor --> ReportAgent
DiagAgent --> Tools
Graph --> State
API --> State
```

**Diagram sources**
- [backend/app/graph.py:1-52](file://backend/app/graph.py#L1-L52)
- [backend/app/state.py:1-21](file://backend/app/state.py#L1-L21)
- [backend/app/api.py:1-168](file://backend/app/api.py#L1-L168)
- [backend/app/tools/patient_tools.py:1-13](file://backend/app/tools/patient_tools.py#L1-L13)
- [backend/app/tools/care_tools.py:1-11](file://backend/app/tools/care_tools.py#L1-L11)
- [backend/app/tools/mcp_client.py:1-66](file://backend/app/tools/mcp_client.py#L1-L66)

**Section sources**
- [README.md:1-52](file://README.md#L1-L52)
- [backend/requirements.txt:1-11](file://backend/requirements.txt#L1-L11)

## Core Components
- Shared state schema defines the conversation messages, routing hints, counters, and collected artifacts (interim care, summaries, physician treatment, final report, and diagnostic metadata).
- The workflow is a directed graph with a supervisor node controlling routing and each agent node returning updates to the shared state.
- Human-in-the-loop is integrated by pausing before the physician review node, allowing an external actor to inject treatment information via the API.

Key responsibilities:
- Supervisor: Determines the next node based on state conditions (e.g., question count, presence of interim care, physician treatment, and whether the workflow should finish).
- Diagnostic agent: Asks up to five targeted questions, detects disease profiles, recommends interim care, and prepares diagnostic summaries.
- Physician review: Acknowledges physician-provided treatment injected into state and continues the workflow.
- Report agent: Generates a structured, professional report combining interim care, physician treatment, and a synthesized case summary.

**Section sources**
- [backend/app/state.py:5-21](file://backend/app/state.py#L5-L21)
- [backend/app/graph.py:1-52](file://backend/app/graph.py#L1-L52)
- [backend/app/nodes/supervisor.py:6-31](file://backend/app/nodes/supervisor.py#L6-L31)
- [backend/app/nodes/diagnostic_agent.py:409-503](file://backend/app/nodes/diagnostic_agent.py#L409-L503)
- [backend/app/nodes/physician_review.py:4-18](file://backend/app/nodes/physician_review.py#L4-L18)
- [backend/app/nodes/report_agent.py:22-63](file://backend/app/nodes/report_agent.py#L22-L63)

## Architecture Overview
The system uses a stateful workflow orchestrated by a supervisor node. Agents communicate by updating shared state keys. The API manages sessions, routes messages, and handles human-in-the-loop interruptions.

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "FastAPI"
participant Graph as "LangGraph"
participant Sup as "Supervisor"
participant Diag as "Diagnostic Agent"
participant Tools as "Tools"
participant Doc as "Physician Review"
participant Rep as "Report Agent"
Client->>API : POST /sessions/start
API->>Graph : Run with initial state
Graph->>Sup : START -> supervisor
Sup-->>Graph : route to diagnostic_agent
Graph->>Diag : diagnostic_agent_node(state)
Diag->>Tools : ask_patient(...)
Tools-->>Diag : tool message
Diag-->>Graph : updates (messages, question_count, interim_care, summaries)
Graph->>Sup : supervisor_node(state)
Sup-->>Graph : route to physician_review (when conditions met)
Graph->>Doc : physician_review_node(state)
Doc-->>Graph : updates (acknowledgement)
Graph->>Sup : supervisor_node(state)
Sup-->>Graph : route to report_agent (when conditions met)
Graph->>Rep : report_agent_node(state)
Rep-->>Graph : final_report
Graph-->>API : final state
API-->>Client : thread_id, status, response
```

**Diagram sources**
- [backend/app/api.py:42-69](file://backend/app/api.py#L42-L69)
- [backend/app/graph.py:18-51](file://backend/app/graph.py#L18-L51)
- [backend/app/nodes/supervisor.py:6-31](file://backend/app/nodes/supervisor.py#L6-L31)
- [backend/app/nodes/diagnostic_agent.py:409-503](file://backend/app/nodes/diagnostic_agent.py#L409-L503)
- [backend/app/nodes/physician_review.py:4-18](file://backend/app/nodes/physician_review.py#L4-L18)
- [backend/app/nodes/report_agent.py:22-63](file://backend/app/nodes/report_agent.py#L22-L63)

## Detailed Component Analysis

### Supervisor Node
The supervisor makes routing decisions based on the current state:
- Starts at diagnostic_agent when no messages exist.
- Routes to report_agent when physician treatment is present and the workflow has not finished.
- Routes to physician_review when the question count reaches five and interim care exists, but only if physician treatment is not already present.
- Defaults back to diagnostic_agent otherwise.

```mermaid
flowchart TD
Start(["State"]) --> HasMessages{"Has messages?"}
HasMessages --> |No| RouteDiag["Route to diagnostic_agent"]
HasMessages --> |Yes| HasPhysTreat{"Has physician_treatment?"}
HasPhysTreat --> |Yes| HasFinalReport{"Has final_report?"}
HasFinalReport --> |Yes| Finish["Route to FINISH"]
HasFinalReport --> |No| RouteRep["Route to report_agent"]
HasPhysTreat --> |No| QCount{"question_count >= 5?"}
QCount --> |No| RouteDiag
QCount --> |Yes| HasInterim{"Has interim_care?"}
HasInterim --> |No| RouteDiag
HasInterim --> |Yes| RouteDoc["Route to physician_review"]
```

**Diagram sources**
- [backend/app/nodes/supervisor.py:6-31](file://backend/app/nodes/supervisor.py#L6-L31)

**Section sources**
- [backend/app/nodes/supervisor.py:6-31](file://backend/app/nodes/supervisor.py#L6-L31)

### Diagnostic Agent
Responsibilities:
- Ask up to five targeted questions based on previous patient messages.
- Detect disease profiles and compute confidence scores.
- Generate personalized interim care recommendations.
- Prepare diagnostic summaries and symptom/risk factor analyses.

Key behaviors:
- Uses a fallback mechanism to avoid LLM dependency by generating intelligent responses based on message content and question count.
- On the fifth question, synthesizes a case, computes disease likelihood, and returns recommendations and summaries.
- Integrates tools for asking questions, recommending interim care, and retrieving medical guidelines via MCP.

```mermaid
flowchart TD
Enter(["diagnostic_agent_node(state)"]) --> Init["Compute question_count and messages"]
Init --> Count{"question_count == 0?"}
Count --> |Yes| FirstQ["Ask initial question"]
Count --> |No| MoreQ{"question_count < 5?"}
MoreQ --> |Yes| SmartQ["Generate intelligent question"]
MoreQ --> |No| Analyze["Analyze case and detect disease"]
Analyze --> GenRec["Generate personalized recommendations"]
GenRec --> ReturnInt["Return messages, question_count+1,<br/>interim_care, summaries"]
FirstQ --> ReturnQ["Return messages, question_count+1"]
SmartQ --> ReturnQ
ReturnInt --> Exit(["Updates state"])
ReturnQ --> Exit
```

**Diagram sources**
- [backend/app/nodes/diagnostic_agent.py:409-503](file://backend/app/nodes/diagnostic_agent.py#L409-L503)

**Section sources**
- [backend/app/nodes/diagnostic_agent.py:14-283](file://backend/app/nodes/diagnostic_agent.py#L14-L283)
- [backend/app/nodes/diagnostic_agent.py:409-503](file://backend/app/nodes/diagnostic_agent.py#L409-L503)
- [backend/app/tools/patient_tools.py:3-12](file://backend/app/tools/patient_tools.py#L3-L12)
- [backend/app/tools/care_tools.py:3-10](file://backend/app/tools/care_tools.py#L3-L10)
- [backend/app/tools/mcp_client.py:29-65](file://backend/app/tools/mcp_client.py#L29-L65)

### Physician Review
Responsibilities:
- Acts as a human-in-the-loop node that is interrupted before execution.
- On resume, reads physician treatment from state and acknowledges it.

Integration:
- The API injects physician treatment into state when resuming from this node, then streams the graph to completion.

```mermaid
sequenceDiagram
participant API as "API"
participant Graph as "LangGraph"
participant Doc as "Physician Review"
API->>Graph : aupdate_state({physician_treatment})
API->>Graph : astream(None, config)
Graph->>Doc : physician_review_node(state)
Doc-->>Graph : acknowledgment message
Graph-->>API : final state
```

**Diagram sources**
- [backend/app/nodes/physician_review.py:4-18](file://backend/app/nodes/physician_review.py#L4-L18)
- [backend/app/api.py:80-102](file://backend/app/api.py#L80-L102)

**Section sources**
- [backend/app/nodes/physician_review.py:4-18](file://backend/app/nodes/physician_review.py#L4-L18)
- [backend/app/api.py:80-102](file://backend/app/api.py#L80-L102)

### Report Agent
Responsibilities:
- Generate a structured, professional report combining:
  - Symptoms and risk factors extracted from the conversation
  - Interim care recommendations from the diagnostic agent
  - Physician treatment from state
- Output is stored in final_report for retrieval.

Fallback behavior:
- If the configured LLM is unavailable, it still generates a detailed report using internal helpers.

```mermaid
flowchart TD
Enter(["report_agent_node(state)"]) --> Load["Load messages, interim_care, physician_treatment"]
Load --> TryLLM{"LLM available?"}
TryLLM --> |No| Analyze["analyze_complete_case(messages)"]
Analyze --> GenReport["generate_professional_report(...)"]
GenReport --> Store["Store final_report and ack message"]
TryLLM --> |Yes| CallLLM["Invoke LLM with context"]
CallLLM --> Store
Store --> Exit(["Updates state"])
```

**Diagram sources**
- [backend/app/nodes/report_agent.py:22-63](file://backend/app/nodes/report_agent.py#L22-L63)
- [backend/app/nodes/diagnostic_agent.py:144-197](file://backend/app/nodes/diagnostic_agent.py#L144-L197)
- [backend/app/nodes/diagnostic_agent.py:285-395](file://backend/app/nodes/diagnostic_agent.py#L285-L395)

**Section sources**
- [backend/app/nodes/report_agent.py:22-63](file://backend/app/nodes/report_agent.py#L22-L63)
- [backend/app/nodes/diagnostic_agent.py:144-197](file://backend/app/nodes/diagnostic_agent.py#L144-L197)
- [backend/app/nodes/diagnostic_agent.py:285-395](file://backend/app/nodes/diagnostic_agent.py#L285-L395)

## Dependency Analysis
The workflow depends on:
- LangGraph for stateful orchestration and human-in-the-loop interruptions.
- Tools for external actions (asking questions, recommending care, retrieving guidelines).
- Environment configuration for API keys and optional MCP server.

```mermaid
graph LR
State["MedicalState"] --> Supervisor["Supervisor"]
State --> Diag["Diagnostic Agent"]
State --> Doc["Physician Review"]
State --> Report["Report Agent"]
Diag --> Tools["ask_patient / recommend_interim_care / get_medical_guidelines"]
API["FastAPI"] --> Graph["LangGraph"]
Graph --> State
API --> State
```

**Diagram sources**
- [backend/app/state.py:5-21](file://backend/app/state.py#L5-L21)
- [backend/app/graph.py:1-52](file://backend/app/graph.py#L1-L52)
- [backend/app/api.py:1-168](file://backend/app/api.py#L1-L168)
- [backend/app/tools/patient_tools.py:1-13](file://backend/app/tools/patient_tools.py#L1-L13)
- [backend/app/tools/care_tools.py:1-11](file://backend/app/tools/care_tools.py#L1-L11)
- [backend/app/tools/mcp_client.py:1-66](file://backend/app/tools/mcp_client.py#L1-L66)

**Section sources**
- [backend/app/graph.py:1-52](file://backend/app/graph.py#L1-L52)
- [backend/app/api.py:1-168](file://backend/app/api.py#L1-L168)
- [backend/app/tools/mcp_client.py:1-66](file://backend/app/tools/mcp_client.py#L1-L66)

## Performance Considerations
- State updates are minimal and focused; each agent writes only the keys it manages, reducing contention.
- The diagnostic agent’s fallback avoids LLM calls for early questions, reducing latency and cost.
- The supervisor’s routing is constant-time checks against state, minimizing overhead.
- Human-in-the-loop interruptions pause execution, avoiding unnecessary LLM calls while waiting for physician input.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Missing OPENAI_API_KEY or GEMINI_API_KEY: The diagnostic agent and report agent may fall back to deterministic responses. Ensure environment variables are set for desired LLM behavior.
- MCP client not initialized: The diagnostic agent’s guideline tool requires a running MCP server. The API attempts to initialize it on startup; verify the server path and logs.
- Thread not found: The API returns 404 when querying or resuming a non-existent thread ID.
- Resuming without physician treatment: The API requires physician_treatment when resuming from physician_review; otherwise it returns 400.
- No action taken: If resuming without a patient message and without physician treatment, the API returns “no_action”.

**Section sources**
- [backend/app/api.py:28-40](file://backend/app/api.py#L28-L40)
- [backend/app/api.py:71-125](file://backend/app/api.py#L71-L125)
- [backend/app/api.py:127-167](file://backend/app/api.py#L127-L167)
- [backend/app/tools/mcp_client.py:13-28](file://backend/app/tools/mcp_client.py#L13-L28)

## Conclusion
The four-agent system coordinates a preliminary clinical orientation workflow through a stateful LangGraph. The supervisor orchestrates routing based on state conditions, the diagnostic agent gathers and analyzes symptoms, the physician_review integrates human oversight, and the report_agent produces a professional summary. Shared state ensures consistent data flow across nodes, while the API enables interactive sessions and human-in-the-loop interventions.

[No sources needed since this section summarizes without analyzing specific files]