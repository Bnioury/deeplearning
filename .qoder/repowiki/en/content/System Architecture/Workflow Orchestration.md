# Workflow Orchestration

<cite>
**Referenced Files in This Document**
- [README.md](file://README.md)
- [backend/langgraph.json](file://backend/langgraph.json)
- [backend/requirements.txt](file://backend/requirements.txt)
- [backend/app/state.py](file://backend/app/state.py)
- [backend/app/graph.py](file://backend/app/graph.py)
- [backend/app/nodes/supervisor.py](file://backend/app/nodes/supervisor.py)
- [backend/app/nodes/diagnostic_agent.py](file://backend/app/nodes/diagnostic_agent.py)
- [backend/app/nodes/physician_review.py](file://backend/app/nodes/physician_review.py)
- [backend/app/nodes/report_agent.py](file://backend/app/nodes/report_agent.py)
- [backend/app/tools/patient_tools.py](file://backend/app/tools/patient_tools.py)
- [backend/app/tools/care_tools.py](file://backend/app/tools/care_tools.py)
- [backend/app/tools/mcp_client.py](file://backend/app/tools/mcp_client.py)
- [backend/app/api.py](file://backend/app/api.py)
- [mcp_server/server.py](file://mcp_server/server.py)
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
This document explains the LangGraph workflow orchestration system designed for a preliminary clinical orientation consultation. It covers the StateGraph implementation with four main nodes: supervisor, diagnostic_agent, physician_review, and report_agent. It documents the state machine architecture, conditional routing logic, and the memory checkpoint system. It also explains how the supervisor node controls workflow progression through the conditional_edges system, the interrupt mechanism before physician_review for human-in-the-loop integration, and illustrates state transitions with diagrams and flowcharts. Finally, it provides examples of state mutations during a typical consultation.

## Project Structure
The system is organized into a backend service (FastAPI + LangGraph), a dedicated MCP server for medical guidelines, and a separate frontend (not covered here). The backend orchestrates the multi-agent workflow and exposes REST endpoints to start, resume, and query consultations.

```mermaid
graph TB
subgraph "Backend"
API["FastAPI app<br/>/api.py"]
Graph["StateGraph<br/>/app/graph.py"]
State["State Schema<br/>/app/state.py"]
Supervisor["Supervisor Node<br/>/app/nodes/supervisor.py"]
Diag["Diagnostic Agent<br/>/app/nodes/diagnostic_agent.py"]
DocRev["Physician Review Node<br/>/app/nodes/physician_review.py"]
Report["Report Agent<br/>/app/nodes/report_agent.py"]
Tools["Tools<br/>/app/tools/*"]
end
subgraph "External"
MCP["MCP Server<br/>/mcp_server/server.py"]
end
API --> Graph
Graph --> State
Graph --> Supervisor
Graph --> Diag
Graph --> DocRev
Graph --> Report
Diag --> Tools
Tools --> MCP
```

**Diagram sources**
- [backend/app/api.py:1-168](file://backend/app/api.py#L1-L168)
- [backend/app/graph.py:1-52](file://backend/app/graph.py#L1-L52)
- [backend/app/state.py:1-21](file://backend/app/state.py#L1-L21)
- [backend/app/nodes/supervisor.py:1-32](file://backend/app/nodes/supervisor.py#L1-L32)
- [backend/app/nodes/diagnostic_agent.py:1-503](file://backend/app/nodes/diagnostic_agent.py#L1-L503)
- [backend/app/nodes/physician_review.py:1-18](file://backend/app/nodes/physician_review.py#L1-L18)
- [backend/app/nodes/report_agent.py:1-63](file://backend/app/nodes/report_agent.py#L1-L63)
- [backend/app/tools/patient_tools.py:1-13](file://backend/app/tools/patient_tools.py#L1-L13)
- [backend/app/tools/care_tools.py:1-11](file://backend/app/tools/care_tools.py#L1-L11)
- [backend/app/tools/mcp_client.py:1-66](file://backend/app/tools/mcp_client.py#L1-L66)
- [mcp_server/server.py:1-25](file://mcp_server/server.py#L1-L25)

**Section sources**
- [README.md:1-52](file://README.md#L1-L52)
- [backend/requirements.txt:1-11](file://backend/requirements.txt#L1-L11)
- [backend/langgraph.json:1-8](file://backend/langgraph.json#L1-L8)

## Core Components
- State schema defines the shared state across nodes, including messages, routing field next, counters, and diagnostic/clinical fields.
- StateGraph defines nodes and edges, with a supervisor router controlling transitions.
- Nodes implement specialized logic: diagnostic_agent asks questions and generates interim care, physician_review integrates human input, report_agent synthesizes a final report.
- Tools enable the diagnostic_agent to ask questions, recommend interim care, and fetch medical guidelines via MCP.
- API endpoints manage session lifecycle, interruptions, and state inspection.

**Section sources**
- [backend/app/state.py:5-21](file://backend/app/state.py#L5-L21)
- [backend/app/graph.py:1-52](file://backend/app/graph.py#L1-L52)
- [backend/app/nodes/supervisor.py:6-32](file://backend/app/nodes/supervisor.py#L6-L32)
- [backend/app/nodes/diagnostic_agent.py:409-503](file://backend/app/nodes/diagnostic_agent.py#L409-L503)
- [backend/app/nodes/physician_review.py:4-18](file://backend/app/nodes/physician_review.py#L4-L18)
- [backend/app/nodes/report_agent.py:22-63](file://backend/app/nodes/report_agent.py#L22-L63)
- [backend/app/tools/patient_tools.py:3-13](file://backend/app/tools/patient_tools.py#L3-L13)
- [backend/app/tools/care_tools.py:3-11](file://backend/app/tools/care_tools.py#L3-L11)
- [backend/app/tools/mcp_client.py:29-66](file://backend/app/tools/mcp_client.py#L29-L66)
- [backend/app/api.py:42-168](file://backend/app/api.py#L42-L168)

## Architecture Overview
The workflow is a state machine driven by a supervisor-controlled router. Agents operate iteratively, updating state fields that influence routing decisions. The graph is compiled with a memory checkpoint and an interrupt before physician_review to support human-in-the-loop.

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "FastAPI API"
participant Graph as "Compiled StateGraph"
participant Supervisor as "Supervisor Node"
participant Diag as "Diagnostic Agent"
participant Doc as "Physician Review"
participant Report as "Report Agent"
Client->>API : POST /consultation/start
API->>Graph : astream(initial_state)
Graph->>Supervisor : route(next)
Supervisor-->>Graph : next="diagnostic_agent"
Graph->>Diag : run with state
Diag-->>Graph : updates (messages, question_count,<br/>interim_care, diagnostics)
Graph->>Supervisor : route(next)
Supervisor-->>Graph : next depends on thresholds
alt question_count >= 5 and interim_care present
Supervisor-->>Graph : next="physician_review"
Graph->>Doc : interrupt before node
Client->>API : POST /consultation/resume with physician_treatment
API->>Graph : aupdate_state({physician_treatment})
Graph->>Doc : run with state
Doc-->>Graph : acknowledgment message
Graph->>Supervisor : route(next)
Supervisor-->>Graph : next="report_agent"
Graph->>Report : run with state
Report-->>Graph : final_report
Graph->>Supervisor : route(next)
Supervisor-->>Graph : next="FINISH"
else continue diagnostic loop
Supervisor-->>Graph : next="diagnostic_agent"
end
```

**Diagram sources**
- [backend/app/graph.py:20-34](file://backend/app/graph.py#L20-L34)
- [backend/app/nodes/supervisor.py:6-32](file://backend/app/nodes/supervisor.py#L6-L32)
- [backend/app/nodes/diagnostic_agent.py:409-503](file://backend/app/nodes/diagnostic_agent.py#L409-L503)
- [backend/app/nodes/physician_review.py:4-18](file://backend/app/nodes/physician_review.py#L4-L18)
- [backend/app/nodes/report_agent.py:22-63](file://backend/app/nodes/report_agent.py#L22-L63)
- [backend/app/api.py:71-125](file://backend/app/api.py#L71-L125)

## Detailed Component Analysis

### State Machine and Routing Logic
- State fields include messages, next, question_count, interim_care, diagnostic_summary, physician_treatment, final_report, symptoms_analysis, risk_factors, disease_type, disease_confidence.
- The supervisor router reads state.next and defaults to FINISH if absent. It drives transitions among diagnostic_agent, physician_review, report_agent, and FINISH.
- Edges connect supervisor to each target node and loop back to supervisor after each agent completes.

```mermaid
flowchart TD
Start(["Supervisor Router"]) --> CheckNext["Read state.next"]
CheckNext --> NextSet{"next set?"}
NextSet --> |No| DefaultFinish["Default to FINISH"]
NextSet --> |Yes| HasVal["Has value?"]
HasVal --> |Empty| DefaultFinish
HasVal --> |Value| Switch["Switch on next"]
Switch --> DA["diagnostic_agent"]
Switch --> PR["physician_review"]
Switch --> RA["report_agent"]
Switch --> FIN["FINISH"]
DA --> LoopBack["Edge back to Supervisor"]
PR --> LoopBack
RA --> LoopBack
```

**Diagram sources**
- [backend/app/graph.py:20-34](file://backend/app/graph.py#L20-L34)
- [backend/app/state.py:7-12](file://backend/app/state.py#L7-L12)

**Section sources**
- [backend/app/state.py:5-21](file://backend/app/state.py#L5-L21)
- [backend/app/graph.py:20-39](file://backend/app/graph.py#L20-L39)

### Supervisor Node
- Decision logic:
  - If no messages, route to diagnostic_agent.
  - If physician_treatment exists, route to report_agent (only once) and finish after final_report.
  - If question_count >= 5 and interim_care exists, route to physician_review if no physician_treatment yet.
  - Otherwise, default back to diagnostic_agent.

```mermaid
flowchart TD
S(["Supervisor Node"]) --> NoMsg{"messages empty?"}
NoMsg --> |Yes| RouteDA["next=diagnostic_agent"]
NoMsg --> |No| HasTx{"physician_treatment exists?"}
HasTx --> |Yes| FinalCheck{"final_report exists?"}
FinalCheck --> |Yes| Finish["next=FINISH"]
FinalCheck --> |No| RouteRA["next=report_agent"]
HasTx --> |No| QCount{"question_count >= 5?"}
QCount --> |No| RouteDA
QCount --> |Yes| HasIC{"interim_care exists?"}
HasIC --> |No| RouteDA
HasIC --> |Yes| HasTx2{"physician_treatment exists?"}
HasTx2 --> |Yes| RouteDA
HasTx2 --> |No| RoutePR["next=physician_review"]
```

**Diagram sources**
- [backend/app/nodes/supervisor.py:6-32](file://backend/app/nodes/supervisor.py#L6-L32)

**Section sources**
- [backend/app/nodes/supervisor.py:6-32](file://backend/app/nodes/supervisor.py#L6-L32)

### Diagnostic Agent
- Iterative questioning: asks one question per turn until reaching a fixed count.
- Intelligent question generation based on detected symptoms and previous answers.
- After sufficient questions, computes a case analysis, detects disease type and confidence, and recommends interim care.
- Uses tools:
  - ask_patient: marks a question for the patient.
  - recommend_interim_care: records interim care and summary.
  - get_medical_guidelines (via MCP): retrieves guidelines and red flags.

```mermaid
flowchart TD
D(["Diagnostic Agent"]) --> Init["Init state fields"]
Init --> QC{"question_count < threshold?"}
QC --> |Yes| IQ["Intelligent Question Generation"]
IQ --> Ask["Tool: ask_patient"]
Ask --> IncQC["Increment question_count"]
IncQC --> D
QC --> |No| Analyze["Analyze Case<br/>Detect Disease Type<br/>Generate Recommendations"]
Analyze --> Rec["Tool: recommend_interim_care"]
Rec --> Update["Update state:<br/>messages, question_count,<br/>interim_care, diagnostic_summary,<br/>symptoms_analysis, risk_factors,<br/>disease_type, disease_confidence"]
Update --> D
```

**Diagram sources**
- [backend/app/nodes/diagnostic_agent.py:409-503](file://backend/app/nodes/diagnostic_agent.py#L409-L503)
- [backend/app/tools/patient_tools.py:3-13](file://backend/app/tools/patient_tools.py#L3-L13)
- [backend/app/tools/care_tools.py:3-11](file://backend/app/tools/care_tools.py#L3-L11)
- [backend/app/tools/mcp_client.py:29-66](file://backend/app/tools/mcp_client.py#L29-L66)

**Section sources**
- [backend/app/nodes/diagnostic_agent.py:14-503](file://backend/app/nodes/diagnostic_agent.py#L14-L503)
- [backend/app/tools/patient_tools.py:3-13](file://backend/app/tools/patient_tools.py#L3-L13)
- [backend/app/tools/care_tools.py:3-11](file://backend/app/tools/care_tools.py#L3-L11)
- [backend/app/tools/mcp_client.py:29-66](file://backend/app/tools/mcp_client.py#L29-L66)

### Physician Review (Human-in-the-Loop)
- The graph is compiled with an interrupt before physician_review.
- On resume, the API endpoint accepts physician_treatment and updates state, then continues execution.
- The node acknowledges the treatment by adding a system message to the conversation.

```mermaid
sequenceDiagram
participant API as "API"
participant Graph as "StateGraph"
participant Doc as "Physician Review Node"
API->>Graph : aupdate_state({physician_treatment})
Graph->>Doc : run with state
Doc-->>Graph : messages with acknowledgment
Graph-->>API : final_state
```

**Diagram sources**
- [backend/app/graph.py:48-51](file://backend/app/graph.py#L48-L51)
- [backend/app/nodes/physician_review.py:4-18](file://backend/app/nodes/physician_review.py#L4-L18)
- [backend/app/api.py:80-102](file://backend/app/api.py#L80-L102)

**Section sources**
- [backend/app/nodes/physician_review.py:4-18](file://backend/app/nodes/physician_review.py#L4-L18)
- [backend/app/api.py:71-125](file://backend/app/api.py#L71-L125)

### Report Agent
- Generates a structured final report using state fields: interim_care, physician_treatment, and analyzed case details.
- Falls back to a deterministic generator if external LLM is unavailable.

```mermaid
flowchart TD
R(["Report Agent"]) --> CheckLLM{"LLM available?"}
CheckLLM --> |No| Gen["Generate Professional Report (Deterministic)"]
Gen --> Save["Save final_report and ack message"]
CheckLLM --> |Yes| Invoke["Invoke LLM with context"]
Invoke --> Save
Save --> R
```

**Diagram sources**
- [backend/app/nodes/report_agent.py:22-63](file://backend/app/nodes/report_agent.py#L22-L63)

**Section sources**
- [backend/app/nodes/report_agent.py:22-63](file://backend/app/nodes/report_agent.py#L22-L63)

### State Mutations During a Typical Consultation
Below is a representative sequence of state mutations across nodes and transitions:

- Initial state: messages with initial case, question_count = 0.
- After diagnostic_agent iteration 1: messages updated with AI question, question_count = 1.
- After diagnostic_agent iteration 5: messages updated with synthesized recommendations, question_count = 6, interim_care populated, diagnostic_summary, symptoms_analysis, risk_factors, disease_type, disease_confidence updated.
- Supervisor routes to physician_review; graph interrupts.
- On resume: physician_treatment injected; messages updated with acknowledgment.
- Supervisor routes to report_agent; report_agent writes final_report.
- Supervisor routes to FINISH.

```mermaid
stateDiagram-v2
[*] --> Supervisor
Supervisor --> DiagnosticAgent : "next=diagnostic_agent"
DiagnosticAgent --> Supervisor : "loop back"
Supervisor --> PhysicianReview : "next=physician_review"
PhysicianReview --> Supervisor : "acknowledgment"
Supervisor --> ReportAgent : "next=report_agent"
ReportAgent --> Supervisor : "acknowledgment"
Supervisor --> FINISH : "next=FINISH"
```

**Diagram sources**
- [backend/app/graph.py:18-39](file://backend/app/graph.py#L18-L39)
- [backend/app/nodes/supervisor.py:6-32](file://backend/app/nodes/supervisor.py#L6-L32)
- [backend/app/nodes/physician_review.py:4-18](file://backend/app/nodes/physician_review.py#L4-L18)
- [backend/app/nodes/report_agent.py:22-63](file://backend/app/nodes/report_agent.py#L22-L63)

**Section sources**
- [backend/app/nodes/diagnostic_agent.py:409-503](file://backend/app/nodes/diagnostic_agent.py#L409-L503)
- [backend/app/nodes/supervisor.py:6-32](file://backend/app/nodes/supervisor.py#L6-L32)
- [backend/app/nodes/physician_review.py:4-18](file://backend/app/nodes/physician_review.py#L4-L18)
- [backend/app/nodes/report_agent.py:22-63](file://backend/app/nodes/report_agent.py#L22-L63)

## Dependency Analysis
- LangGraph orchestrates nodes and edges; MemorySaver persists state; interrupt_before targets physician_review.
- Diagnostic agent depends on tools and MCP for medical guidelines.
- API manages session threads, state inspection, and human-in-the-loop updates.

```mermaid
graph LR
State["State Schema"] --> Graph["StateGraph"]
Graph --> Supervisor
Graph --> Diag
Graph --> DocRev
Graph --> Report
Diag --> Tools
Tools --> MCP["MCP Server"]
API --> Graph
```

**Diagram sources**
- [backend/app/graph.py:1-52](file://backend/app/graph.py#L1-L52)
- [backend/app/state.py:1-21](file://backend/app/state.py#L1-L21)
- [backend/app/nodes/diagnostic_agent.py:1-503](file://backend/app/nodes/diagnostic_agent.py#L1-L503)
- [backend/app/tools/mcp_client.py:1-66](file://backend/app/tools/mcp_client.py#L1-L66)
- [mcp_server/server.py:1-25](file://mcp_server/server.py#L1-L25)
- [backend/app/api.py:1-168](file://backend/app/api.py#L1-L168)

**Section sources**
- [backend/app/graph.py:42-51](file://backend/app/graph.py#L42-L51)
- [backend/app/api.py:71-125](file://backend/app/api.py#L71-L125)

## Performance Considerations
- Asynchronous tool invocation: diagnostic_agent handles tool calls asynchronously to avoid blocking the main loop.
- Fallback logic: when external LLMs are unavailable, deterministic report generation ensures continuity.
- Memory checkpointing: MemorySaver enables efficient state persistence and resumption without recomputation.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
- Missing OPENAI_API_KEY or GEMINI_API_KEY: API endpoints may fall back to deterministic logic; verify environment variables.
- MCP initialization errors: ensure the MCP server path resolves correctly and the server is reachable.
- Thread not found: API returns 404 when querying or resuming a non-existent thread.
- Resuming from physician_review requires physician_treatment; otherwise, API returns 400.
- If the graph appears stuck, inspect current state via GET /consultation/{thread_id} to confirm next field and messages.

**Section sources**
- [backend/app/api.py:28-40](file://backend/app/api.py#L28-L40)
- [backend/app/api.py:71-125](file://backend/app/api.py#L71-L125)
- [backend/app/api.py:127-168](file://backend/app/api.py#L127-L168)

## Conclusion
The LangGraph workflow orchestrates a clinical orientation consultation through a clear state machine with four nodes. The supervisor node governs routing based on state thresholds, while the diagnostic_agent gathers and analyzes patient information. The interrupt mechanism before physician_review enables human-in-the-loop integration, and the report_agent produces a structured final report. The system’s design balances automation with human oversight, ensuring safety and transparency.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### API Endpoints Overview
- POST /consultation/start: Starts a new consultation and returns thread_id and initial AI response.
- POST /consultation/resume: Resumes the workflow; injects physician_treatment or patient message depending on state.
- GET /consultation/{thread_id}: Returns current state, including next, messages, and final_report availability.
- GET /consultation/{thread_id}/report: Returns the final report when available.

**Section sources**
- [backend/app/api.py:42-168](file://backend/app/api.py#L42-L168)