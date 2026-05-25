# Medical Workflow

<cite>
**Referenced Files in This Document**
- [README.md](file://README.md)
- [backend/app/state.py](file://backend/app/state.py)
- [backend/app/graph.py](file://backend/app/graph.py)
- [backend/app/nodes/diagnostic_agent.py](file://backend/app/nodes/diagnostic_agent.py)
- [backend/app/nodes/physician_review.py](file://backend/app/nodes/physician_review.py)
- [backend/app/nodes/report_agent.py](file://backend/app/nodes/report_agent.py)
- [backend/app/nodes/supervisor.py](file://backend/app/nodes/supervisor.py)
- [backend/app/tools/care_tools.py](file://backend/app/tools/care_tools.py)
- [backend/app/tools/mcp_client.py](file://backend/app/tools/mcp_client.py)
- [backend/app/tools/patient_tools.py](file://backend/app/tools/patient_tools.py)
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
This document explains the medical consultation workflow and symptom analysis processes implemented in the multi-agent system. It covers the structured interview process, intelligent question generation, disease pattern recognition, risk factor assessment, state management, red flag detection, and integration of evidence-based recommendations via the MCP protocol. It also documents the human-in-the-loop integration patterns and provides practical examples of typical consultation scenarios.

## Project Structure
The system is organized into:
- Backend orchestration with LangGraph (state machine, nodes, tools)
- API layer exposing endpoints to start and resume consultations
- MCP server providing external medical guidelines and red flags
- Frontend application (not analyzed here) consuming the API

```mermaid
graph TB
subgraph "Backend"
API["FastAPI app.api"]
Graph["LangGraph workflow graph.py"]
State["State schema state.py"]
Supervisor["Supervisor node supervisor.py"]
DiagAgent["Diagnostic agent diagnostic_agent.py"]
Physician["Physician review physician_review.py"]
Report["Report agent report_agent.py"]
Tools["Tools<br/>care_tools.py<br/>mcp_client.py<br/>patient_tools.py"]
end
subgraph "MCP Server"
MCPServer["MCP server server.py"]
end
API --> Graph
Graph --> Supervisor
Supervisor --> DiagAgent
Supervisor --> Physician
Supervisor --> Report
DiagAgent --> Tools
Tools --> MCPServer
Physician --> Graph
Report --> Graph
```

**Diagram sources**
- [backend/app/api.py:1-168](file://backend/app/api.py#L1-L168)
- [backend/app/graph.py:1-52](file://backend/app/graph.py#L1-L52)
- [backend/app/state.py:1-21](file://backend/app/state.py#L1-L21)
- [backend/app/nodes/supervisor.py:1-32](file://backend/app/nodes/supervisor.py#L1-L32)
- [backend/app/nodes/diagnostic_agent.py:1-503](file://backend/app/nodes/diagnostic_agent.py#L1-L503)
- [backend/app/nodes/physician_review.py:1-18](file://backend/app/nodes/physician_review.py#L1-L18)
- [backend/app/nodes/report_agent.py:1-63](file://backend/app/nodes/report_agent.py#L1-L63)
- [backend/app/tools/care_tools.py:1-11](file://backend/app/tools/care_tools.py#L1-L11)
- [backend/app/tools/mcp_client.py:1-66](file://backend/app/tools/mcp_client.py#L1-L66)
- [backend/app/tools/patient_tools.py:1-13](file://backend/app/tools/patient_tools.py#L1-L13)
- [mcp_server/server.py:1-25](file://mcp_server/server.py#L1-L25)

**Section sources**
- [README.md:1-52](file://README.md#L1-L52)
- [backend/app/api.py:1-168](file://backend/app/api.py#L1-L168)
- [backend/app/graph.py:1-52](file://backend/app/graph.py#L1-L52)

## Core Components
- State schema defines conversation, routing, and analysis fields used across nodes.
- Supervisor node controls routing based on state transitions.
- Diagnostic agent manages the structured interview, intelligent question generation, disease pattern recognition, risk factor assessment, and interim care recommendations.
- Physician review node integrates human-in-the-loop feedback.
- Report agent generates a structured final report using analysis and physician input.
- Tools encapsulate patient questioning, interim care recording, and MCP-based guideline retrieval.
- API exposes endpoints to start sessions, resume consultations, and fetch state and reports.

**Section sources**
- [backend/app/state.py:5-21](file://backend/app/state.py#L5-L21)
- [backend/app/nodes/supervisor.py:6-31](file://backend/app/nodes/supervisor.py#L6-L31)
- [backend/app/nodes/diagnostic_agent.py:409-503](file://backend/app/nodes/diagnostic_agent.py#L409-L503)
- [backend/app/nodes/physician_review.py:4-18](file://backend/app/nodes/physician_review.py#L4-L18)
- [backend/app/nodes/report_agent.py:22-63](file://backend/app/nodes/report_agent.py#L22-L63)
- [backend/app/tools/patient_tools.py:3-13](file://backend/app/tools/patient_tools.py#L3-L13)
- [backend/app/tools/care_tools.py:3-11](file://backend/app/tools/care_tools.py#L3-L11)
- [backend/app/tools/mcp_client.py:29-66](file://backend/app/tools/mcp_client.py#L29-L66)
- [backend/app/api.py:42-168](file://backend/app/api.py#L42-L168)

## Architecture Overview
The system uses a state machine with four nodes orchestrated by a supervisor:
- START → Supervisor
- Supervisor routes to Diagnostic Agent initially and later to Physician Review and Report Agent based on state.
- Diagnostic Agent asks up to five targeted questions, detects disease patterns, assesses risk factors, and records interim care.
- Physician Review node waits for human-in-the-loop intervention and injects treatment into state.
- Report Agent generates a structured final report using analysis and physician treatment.

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "FastAPI API"
participant Graph as "LangGraph"
participant Supervisor as "Supervisor"
participant Diag as "Diagnostic Agent"
participant MCP as "MCP Server"
participant Physician as "Physician Review"
participant Report as "Report Agent"
Client->>API : POST /consultation/start
API->>Graph : Run with initial state
Graph->>Supervisor : START
Supervisor-->>Graph : route to Diagnostic Agent
Graph->>Diag : Run diagnostic_agent_node
Diag->>Diag : Ask question (tool)
Diag-->>Graph : Update state (messages, question_count)
Graph-->>Client : AI response (question)
loop Interview loop
Client->>API : POST /consultation/resume (patient message)
API->>Graph : Update state with HumanMessage
Graph->>Supervisor : Next
Supervisor-->>Graph : route to Diagnostic Agent
Graph->>Diag : Run diagnostic_agent_node
Diag->>MCP : get_medical_guidelines (async)
MCP-->>Diag : Guidelines and red flags
Diag-->>Graph : Update state (messages, question_count)
Graph-->>Client : AI response (question or recommendations)
end
Client->>API : POST /consultation/resume (physician_treatment)
API->>Graph : Update state with physician_treatment
Graph->>Supervisor : Next
Supervisor-->>Graph : route to Physician Review
Graph->>Physician : Run physician_review_node
Physician-->>Graph : Inject SystemMessage with treatment
Graph->>Supervisor : Next
Supervisor-->>Graph : route to Report Agent
Graph->>Report : Run report_agent_node
Report-->>Graph : Generate final_report
Graph-->>API : Final state
API-->>Client : Final report
```

**Diagram sources**
- [backend/app/api.py:42-168](file://backend/app/api.py#L42-L168)
- [backend/app/graph.py:18-51](file://backend/app/graph.py#L18-L51)
- [backend/app/nodes/supervisor.py:6-31](file://backend/app/nodes/supervisor.py#L6-L31)
- [backend/app/nodes/diagnostic_agent.py:409-503](file://backend/app/nodes/diagnostic_agent.py#L409-L503)
- [backend/app/nodes/physician_review.py:4-18](file://backend/app/nodes/physician_review.py#L4-L18)
- [backend/app/nodes/report_agent.py:22-63](file://backend/app/nodes/report_agent.py#L22-L63)
- [backend/app/tools/mcp_client.py:55-66](file://backend/app/tools/mcp_client.py#L55-L66)
- [mcp_server/server.py:6-22](file://mcp_server/server.py#L6-L22)

## Detailed Component Analysis

### State Management
The state schema tracks:
- messages: conversation history
- next: target node for routing
- question_count: interview progression
- interim_care: recommendations from diagnostic agent
- diagnostic_summary, physician_treatment, final_report: outputs
- symptoms_analysis, risk_factors: structured analysis
- disease_type, disease_confidence: disease prediction metrics

Routing is controlled by the supervisor based on state values and transitions.

**Section sources**
- [backend/app/state.py:5-21](file://backend/app/state.py#L5-L21)
- [backend/app/nodes/supervisor.py:6-31](file://backend/app/nodes/supervisor.py#L6-L31)
- [backend/app/graph.py:21-34](file://backend/app/graph.py#L21-L34)

### Supervisor Node
- Routes to Diagnostic Agent when no messages exist.
- Routes to Report Agent when physician_treatment is present and final_report is not yet generated.
- Routes to Physician Review when question_count reaches five and interim_care is available.
- Defaults back to Diagnostic Agent otherwise.

```mermaid
flowchart TD
Start(["Supervisor"]) --> CheckMessages["Any messages?"]
CheckMessages --> |No| ToDiag["Route to Diagnostic Agent"]
CheckMessages --> |Yes| CheckPhysician["physician_treatment set?"]
CheckPhysician --> |Yes| CheckFinal["final_report set?"]
CheckFinal --> |Yes| Finish["Route to FINISH"]
CheckFinal --> |No| ToReport["Route to Report Agent"]
CheckPhysician --> |No| CheckQCount["question_count >= 5 and interim_care?"]
CheckQCount --> |Yes| ToPhysician["Route to Physician Review"]
CheckQCount --> |No| ToDiag2["Route to Diagnostic Agent"]
```

**Diagram sources**
- [backend/app/nodes/supervisor.py:6-31](file://backend/app/nodes/supervisor.py#L6-L31)

**Section sources**
- [backend/app/nodes/supervisor.py:6-31](file://backend/app/nodes/supervisor.py#L6-L31)

### Diagnostic Agent
Responsibilities:
- Structured interview: asks up to five questions using a patient tool.
- Intelligent question generation: adapts questions based on detected symptoms and question_count.
- Disease pattern recognition: builds a profile from patient messages and computes confidence.
- Risk factor assessment: identifies exposure and comorbid risk indicators.
- Interim care recommendations: generates personalized recommendations based on disease type and symptoms.
- MCP integration: retrieves guidelines and red flags asynchronously.

Key behaviors:
- On first message, starts the interview with a broad question.
- For questions 1–4, selects context-aware questions based on detected symptoms.
- On question 5, performs analysis and returns recommendations, updating state fields.
- Uses a fallback path when LLM is unavailable, returning deterministic responses and state updates.

```mermaid
flowchart TD
Enter(["diagnostic_agent_node"]) --> Init["Load messages and question_count"]
Init --> QCount{"question_count == 0?"}
QCount --> |Yes| FirstQ["Ask opening question"]
QCount --> |No| QCountLT5{"question_count < 5?"}
QCountLT5 --> |Yes| IQ["Intelligent question based on last message and symptoms"]
QCountLT5 --> |No| Analyze["analyze_complete_case(messages)"]
Analyze --> GenRec["generate_personalized_recommendations(messages)"]
GenRec --> UpdateState["Update state: messages, question_count, interim_care,<br/>diagnostic_summary, symptoms_analysis, risk_factors,<br/>disease_type, disease_confidence"]
UpdateState --> Exit(["Return updates"])
IQ --> UpdateQ["Increment question_count"]
FirstQ --> UpdateQ
UpdateQ --> Exit
```

**Diagram sources**
- [backend/app/nodes/diagnostic_agent.py:409-503](file://backend/app/nodes/diagnostic_agent.py#L409-L503)

**Section sources**
- [backend/app/nodes/diagnostic_agent.py:14-142](file://backend/app/nodes/diagnostic_agent.py#L14-L142)
- [backend/app/nodes/diagnostic_agent.py:144-197](file://backend/app/nodes/diagnostic_agent.py#L144-L197)
- [backend/app/nodes/diagnostic_agent.py:199-283](file://backend/app/nodes/diagnostic_agent.py#L199-L283)
- [backend/app/nodes/diagnostic_agent.py:409-503](file://backend/app/nodes/diagnostic_agent.py#L409-L503)

### MCP Protocol Integration
- The diagnostic agent uses an async MCP tool to fetch guidelines and red flags for symptoms.
- The MCP server responds with evidence-based guidance and red flags tailored to the symptom.
- The diagnostic agent captures and appends the MCP response to the conversation.

```mermaid
sequenceDiagram
participant Diag as "Diagnostic Agent"
participant MCP as "MCP Client"
participant Server as "MCP Server"
Diag->>MCP : async_mcp_call(symptom)
MCP->>Server : get_medical_guidelines(symptom)
Server-->>MCP : Guidelines and red flags
MCP-->>Diag : Content text
Diag-->>Diag : Append ToolMessage with guidelines
```

**Diagram sources**
- [backend/app/nodes/diagnostic_agent.py:492-499](file://backend/app/nodes/diagnostic_agent.py#L492-L499)
- [backend/app/tools/mcp_client.py:55-66](file://backend/app/tools/mcp_client.py#L55-L66)
- [mcp_server/server.py:6-22](file://mcp_server/server.py#L6-L22)

**Section sources**
- [backend/app/tools/mcp_client.py:29-66](file://backend/app/tools/mcp_client.py#L29-L66)
- [mcp_server/server.py:6-22](file://mcp_server/server.py#L6-L22)

### Physician Review (Human-in-the-Loop)
- The graph interrupts before this node to await physician input.
- The API endpoint requires physician_treatment to resume; the state is updated with this field.
- The node acknowledges the treatment by injecting a SystemMessage into the conversation.

```mermaid
sequenceDiagram
participant API as "FastAPI API"
participant Graph as "LangGraph"
participant Physician as "Physician Review"
API->>Graph : aupdate_state({physician_treatment})
Graph->>Physician : Run physician_review_node
Physician-->>Graph : Inject SystemMessage with treatment
Graph-->>API : Resume workflow
```

**Diagram sources**
- [backend/app/api.py:80-102](file://backend/app/api.py#L80-L102)
- [backend/app/nodes/physician_review.py:4-18](file://backend/app/nodes/physician_review.py#L4-L18)

**Section sources**
- [backend/app/nodes/physician_review.py:4-18](file://backend/app/nodes/physician_review.py#L4-L18)
- [backend/app/api.py:80-102](file://backend/app/api.py#L80-L102)

### Report Agent
- Generates a structured final report using analysis results and physician treatment.
- Falls back to deterministic generation when LLM is unavailable, producing a professional-style report.

```mermaid
flowchart TD
Enter(["report_agent_node"]) --> Load["Load state fields"]
Load --> BuildCtx["Build context from interim_care and physician_treatment"]
BuildCtx --> GenReport["Generate professional report"]
GenReport --> UpdateState["Set final_report and append AI message"]
UpdateState --> Exit(["Return updates"])
```

**Diagram sources**
- [backend/app/nodes/report_agent.py:22-63](file://backend/app/nodes/report_agent.py#L22-L63)
- [backend/app/nodes/diagnostic_agent.py:285-395](file://backend/app/nodes/diagnostic_agent.py#L285-L395)

**Section sources**
- [backend/app/nodes/report_agent.py:22-63](file://backend/app/nodes/report_agent.py#L22-L63)
- [backend/app/nodes/diagnostic_agent.py:285-395](file://backend/app/nodes/diagnostic_agent.py#L285-L395)

### Tools
- ask_patient: marks a question for the patient; the actual interruption occurs in the graph logic.
- recommend_interim_care: records interim care recommendations.
- get_medical_guidelines: async MCP tool to retrieve guidelines and red flags.

**Section sources**
- [backend/app/tools/patient_tools.py:3-13](file://backend/app/tools/patient_tools.py#L3-L13)
- [backend/app/tools/care_tools.py:3-11](file://backend/app/tools/care_tools.py#L3-L11)
- [backend/app/tools/mcp_client.py:55-66](file://backend/app/tools/mcp_client.py#L55-L66)

### API Endpoints
- POST /consultation/start: initializes a session with a thread_id and returns the first AI response.
- POST /consultation/resume: resumes the session either for patient or physician input; validates physician_treatment when resuming from physician_review.
- GET /consultation/{thread_id}: returns current state including messages, question_count, and next step.
- GET /consultation/{thread_id}/report: returns the final report when available.

**Section sources**
- [backend/app/api.py:42-168](file://backend/app/api.py#L42-L168)

## Dependency Analysis
- Nodes depend on the state schema and tools.
- Diagnostic agent depends on MCP client and tools for patient interaction and interim care.
- API depends on LangGraph for stateful orchestration and on MCP server for guidelines.
- Supervisor is decoupled and only reads state values.

```mermaid
graph LR
API["api.py"] --> Graph["graph.py"]
Graph --> Supervisor["supervisor.py"]
Graph --> Diag["diagnostic_agent.py"]
Graph --> Physician["physician_review.py"]
Graph --> Report["report_agent.py"]
Diag --> Tools["tools/*"]
Tools --> MCP["mcp_client.py"]
MCP --> MCPServer["mcp_server/server.py"]
```

**Diagram sources**
- [backend/app/api.py:1-168](file://backend/app/api.py#L1-L168)
- [backend/app/graph.py:1-52](file://backend/app/graph.py#L1-L52)
- [backend/app/nodes/supervisor.py:1-32](file://backend/app/nodes/supervisor.py#L1-L32)
- [backend/app/nodes/diagnostic_agent.py:1-503](file://backend/app/nodes/diagnostic_agent.py#L1-L503)
- [backend/app/nodes/physician_review.py:1-18](file://backend/app/nodes/physician_review.py#L1-L18)
- [backend/app/nodes/report_agent.py:1-63](file://backend/app/nodes/report_agent.py#L1-L63)
- [backend/app/tools/mcp_client.py:1-66](file://backend/app/tools/mcp_client.py#L1-L66)
- [mcp_server/server.py:1-25](file://mcp_server/server.py#L1-L25)

**Section sources**
- [backend/app/api.py:1-168](file://backend/app/api.py#L1-L168)
- [backend/app/graph.py:1-52](file://backend/app/graph.py#L1-L52)

## Performance Considerations
- Asynchronous MCP calls prevent blocking during guideline retrieval.
- Fallback deterministic responses in diagnostic agent ensure continuity when LLM is unavailable.
- Memory saver checkpoints enable efficient state persistence and interruptions.
- Recommendations and analysis are computed incrementally to reduce overhead.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- MCP client not initialized: ensure the MCP server path is correct and the server is reachable; the API attempts to initialize on startup.
- Missing OPENAI_API_KEY: required for diagnostic agent fallback; define it in the environment.
- Missing physician_treatment when resuming from physician_review: the API enforces this requirement.
- Thread not found: verify thread_id correctness when fetching state or report.

**Section sources**
- [backend/app/api.py:28-40](file://backend/app/api.py#L28-L40)
- [backend/app/api.py:80-84](file://backend/app/api.py#L80-L84)
- [backend/app/api.py:127-133](file://backend/app/api.py#L127-L133)
- [backend/app/api.py:156-167](file://backend/app/api.py#L156-L167)

## Conclusion
The system implements a structured, state-driven medical consultation workflow with intelligent interviewing, disease pattern recognition, risk assessment, and human-in-the-loop integration. Evidence-based recommendations are surfaced via the MCP protocol, and a professional report is generated upon completion. The modular design allows for incremental enhancements while maintaining clear separation of concerns.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Typical Consultation Scenarios and Variations
- Scenario A: Upper respiratory infection
  - Initial presentation: cough, mild fever, fatigue.
  - Intelligent questions: timing, severity, associated symptoms.
  - MCP red flags: difficulty breathing, chest pain.
  - Interim care: rest, hydration, monitoring.
  - Physician review: confirm diagnosis, prescribe antibiotics if indicated.
  - Final report: structured summary and recommendations.

- Scenario B: Gastroenteritis
  - Initial presentation: nausea, vomiting, abdominal pain, diarrhea.
  - Intelligent questions: duration, severity, recent exposures.
  - MCP red flags: signs of dehydration, high fever, blood in stool.
  - Interim care: oral rehydration, bland diet.
  - Physician review: IV fluids if dehydrated.
  - Final report: monitoring and follow-up guidance.

- Scenario C: Headache with red flags
  - Initial presentation: severe headache, photophobia.
  - Intelligent questions: onset, triggers, neurological symptoms.
  - MCP red flags: thunderclap onset, neck stiffness.
  - Interim care: observation, avoid triggers.
  - Physician review: CT scan ordered.
  - Final report: urgent referral and discharge instructions.

[No sources needed since this section provides general guidance]