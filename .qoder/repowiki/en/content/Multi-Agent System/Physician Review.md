# Physician Review

<cite>
**Referenced Files in This Document**
- [physician_review.py](file://backend/app/nodes/physician_review.py)
- [graph.py](file://backend/app/graph.py)
- [state.py](file://backend/app/state.py)
- [supervisor.py](file://backend/app/nodes/supervisor.py)
- [diagnostic_agent.py](file://backend/app/nodes/diagnostic_agent.py)
- [report_agent.py](file://backend/app/nodes/report_agent.py)
- [api.py](file://backend/app/api.py)
- [care_tools.py](file://backend/app/tools/care_tools.py)
- [patient_tools.py](file://backend/app/tools/patient_tools.py)
- [mcp_client.py](file://backend/app/tools/mcp_client.py)
- [README.md](file://README.md)
- [requirements.txt](file://backend/requirements.txt)
- [langgraph.json](file://backend/langgraph.json)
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
This document explains the Physician Review agent that enables human-in-the-loop oversight in a medical consultation workflow. It covers how the system transitions from automated diagnosis to physician review, how treatment is validated and incorporated, and how the agent supports clinical decision-making. It also documents the review workflows, approval processes, integration with healthcare professionals, and the balance between AI automation and human oversight, including quality assurance and safety considerations.

## Project Structure
The backend orchestrates a multi-agent workflow using LangGraph. The workflow includes:
- Supervisor: Routes execution to the next agent based on state.
- Diagnostic Agent: Asks up to five questions, gathers symptoms, and recommends interim care.
- Physician Review: Human-in-the-loop node where physicians provide treatment recommendations.
- Report Agent: Generates a structured final report incorporating physician input.

```mermaid
graph TB
subgraph "Backend"
API["FastAPI (/consultation/* endpoints)"]
Graph["LangGraph Workflow"]
Supervisor["Supervisor Node"]
Diag["Diagnostic Agent Node"]
PhysReview["Physician Review Node"]
Report["Report Agent Node"]
State["MedicalState"]
end
API --> Graph
Graph --> Supervisor
Supervisor --> Diag
Supervisor --> PhysReview
Supervisor --> Report
Diag --> Supervisor
PhysReview --> Supervisor
Report --> Supervisor
Supervisor --> State
Diag --> State
PhysReview --> State
Report --> State
```

**Diagram sources**
- [graph.py:1-52](file://backend/app/graph.py#L1-L52)
- [api.py:1-168](file://backend/app/api.py#L1-L168)
- [state.py:1-21](file://backend/app/state.py#L1-L21)

**Section sources**
- [README.md:1-52](file://README.md#L1-L52)
- [requirements.txt:1-11](file://backend/requirements.txt#L1-L11)
- [langgraph.json:1-8](file://backend/langgraph.json#L1-L8)

## Core Components
- MedicalState: TypedDict defining shared state keys including messages, routing next, question_count, interim_care, diagnostic_summary, physician_treatment, final_report, and clinical metadata.
- Supervisor: Rule-based router deciding whether to continue diagnostic questioning, trigger physician review, or generate a report.
- Diagnostic Agent: Manages the conversation, asks targeted questions, detects disease type, computes confidence, and records interim care and summary.
- Physician Review: Human-in-the-loop node that acknowledges physician-provided treatment and logs it into the conversation.
- Report Agent: Builds a structured, professional report integrating interim care and physician treatment.
- API: Exposes endpoints to start and resume consultations, inject physician treatment, and fetch state and reports.

**Section sources**
- [state.py:1-21](file://backend/app/state.py#L1-L21)
- [supervisor.py:1-32](file://backend/app/nodes/supervisor.py#L1-L32)
- [diagnostic_agent.py:1-503](file://backend/app/nodes/diagnostic_agent.py#L1-L503)
- [physician_review.py:1-18](file://backend/app/nodes/physician_review.py#L1-L18)
- [report_agent.py:1-63](file://backend/app/nodes/report_agent.py#L1-L63)
- [api.py:1-168](file://backend/app/api.py#L1-L168)

## Architecture Overview
The workflow is compiled with an interrupt before the Physician Review node. The API manages sessions and resumes the graph when physician treatment is provided.

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "FastAPI"
participant Graph as "LangGraph"
participant Sup as "Supervisor"
participant Diag as "Diagnostic Agent"
participant Phys as "Physician Review"
participant Rep as "Report Agent"
Client->>API : POST /consultation/start
API->>Graph : compile(interrupt_before=["physician_review"]) + run
Graph->>Sup : route(next)
Sup->>Diag : next=diagnostic_agent
Diag-->>Sup : update state (messages, question_count, interim_care, summary)
Sup-->>Graph : route to supervisor
Graph-->>Client : paused at physician_review (interrupt)
Client->>API : POST /consultation/resume with physician_treatment
API->>Graph : update_state({physician_treatment})
Graph->>Phys : execute node
Phys-->>Graph : log physician treatment
Graph->>Sup : route(next)
Sup->>Rep : next=report_agent (if physician_treatment present)
Rep-->>API : final_report
API-->>Client : resumed_physician + latest AI response
```

**Diagram sources**
- [graph.py:42-51](file://backend/app/graph.py#L42-L51)
- [api.py:71-125](file://backend/app/api.py#L71-L125)
- [supervisor.py:16-31](file://backend/app/nodes/supervisor.py#L16-L31)
- [physician_review.py:4-18](file://backend/app/nodes/physician_review.py#L4-L18)
- [report_agent.py:22-63](file://backend/app/nodes/report_agent.py#L22-L63)

## Detailed Component Analysis

### Transition Criteria: Automated Diagnosis to Physician Review
The Supervisor evaluates state to decide the next step:
- If no messages exist, start the diagnostic agent.
- If physician_treatment exists and final_report is not yet generated, route to the report agent.
- If question_count reaches five and interim_care is available, and no physician_treatment is present, route to physician review.
- Otherwise, loop back to the diagnostic agent.

```mermaid
flowchart TD
Start(["Supervisor Evaluation"]) --> HasMessages{"Has messages?"}
HasMessages --> |No| ToDiag["Route to diagnostic_agent"]
HasMessages --> |Yes| HasTx{"Has physician_treatment?"}
HasTx --> |Yes| HasReport{"Has final_report?"}
HasReport --> |Yes| Finish["Route to FINISH"]
HasReport --> |No| ToReport["Route to report_agent"]
HasTx --> |No| QCount{"question_count >= 5?"}
QCount --> |No| ToDiag
QCount --> |Yes| HasInterim{"Has interim_care?"}
HasInterim --> |No| ToDiag
HasInterim --> |Yes| NoTxYet{"No physician_treatment?"}
NoTxYet --> |No| ToReport
NoTxYet --> |Yes| ToPhys["Route to physician_review"]
```

**Diagram sources**
- [supervisor.py:16-31](file://backend/app/nodes/supervisor.py#L16-L31)

**Section sources**
- [supervisor.py:1-32](file://backend/app/nodes/supervisor.py#L1-L32)
- [graph.py:25-34](file://backend/app/graph.py#L25-L34)

### Physician Review Node Behavior
- The node is intentionally placed under an interrupt in the graph to pause execution and await physician input.
- On resume, the node reads physician_treatment from state and logs a system acknowledgment message containing the treatment.
- The node does not modify treatment; it only records it into the conversation.

```mermaid
flowchart TD
Enter(["Enter physician_review_node"]) --> ReadState["Read state.physician_treatment"]
ReadState --> BuildMsg["Build SystemMessage acknowledging treatment"]
BuildMsg --> ReturnState["Return { messages: [SystemMessage] }"]
```

**Diagram sources**
- [physician_review.py:4-18](file://backend/app/nodes/physician_review.py#L4-L18)

**Section sources**
- [physician_review.py:1-18](file://backend/app/nodes/physician_review.py#L1-L18)
- [graph.py:48-51](file://backend/app/graph.py#L48-L51)

### Treatment Validation and Incorporation
- The API endpoint for resuming requires physician_treatment to be provided when the graph is paused at physician_review.
- Upon resume, the API injects the treatment into state and continues the graph.
- The Report Agent consumes physician_treatment to build the final report.

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "FastAPI"
participant Graph as "LangGraph"
participant Phys as "Physician Review"
participant Rep as "Report Agent"
Client->>API : POST /consultation/resume { physician_treatment }
API->>Graph : aupdate_state({ physician_treatment })
Graph->>Phys : execute node (acknowledge treatment)
Phys-->>Graph : { messages : [SystemMessage] }
Graph->>API : state updated
API-->>Client : resumed_physician
API->>Graph : continue execution
Graph->>Rep : next=report_agent
Rep-->>API : final_report
```

**Diagram sources**
- [api.py:80-102](file://backend/app/api.py#L80-L102)
- [physician_review.py:14-18](file://backend/app/nodes/physician_review.py#L14-L18)
- [report_agent.py:32-56](file://backend/app/nodes/report_agent.py#L32-L56)

**Section sources**
- [api.py:71-125](file://backend/app/api.py#L71-L125)
- [report_agent.py:22-63](file://backend/app/nodes/report_agent.py#L22-L63)

### Clinical Decision Support and Safety Considerations
- The Diagnostic Agent performs symptom detection, disease type inference with confidence, and generates personalized interim care recommendations.
- The Supervisor ensures physician review is triggered only after sufficient data collection and when appropriate.
- The Report Agent produces a structured professional report that includes physician treatment and explicit disclaimers, supporting safe handoffs.

```mermaid
classDiagram
class MedicalState {
+messages : list
+next : "diagnostic_agent"|"physician_review"|"report_agent"|"FINISH"
+question_count : int
+interim_care : str
+diagnostic_summary : str
+physician_treatment : str
+final_report : str
+symptoms_analysis : list
+risk_factors : list
+disease_type : str
+disease_confidence : float
}
class Supervisor {
+supervisor_node(state) dict
}
class DiagnosticAgent {
+diagnostic_agent_node(state) dict
+analyze_complete_case(messages) dict
+generate_personalized_recommendations(messages) str
+detect_disease_type(messages) dict
}
class PhysicianReview {
+physician_review_node(state) dict
}
class ReportAgent {
+report_agent_node(state) dict
+generate_professional_report(symptoms, risks, interim_care, physician_treatment, messages) str
}
MedicalState <.. Supervisor : "reads/writes"
MedicalState <.. DiagnosticAgent : "reads/writes"
MedicalState <.. PhysicianReview : "reads/writes"
MedicalState <.. ReportAgent : "reads/writes"
Supervisor --> DiagnosticAgent : "routes"
Supervisor --> PhysicianReview : "routes"
Supervisor --> ReportAgent : "routes"
```

**Diagram sources**
- [state.py:5-21](file://backend/app/state.py#L5-L21)
- [supervisor.py:6-31](file://backend/app/nodes/supervisor.py#L6-L31)
- [diagnostic_agent.py:409-503](file://backend/app/nodes/diagnostic_agent.py#L409-L503)
- [physician_review.py:4-18](file://backend/app/nodes/physician_review.py#L4-L18)
- [report_agent.py:22-63](file://backend/app/nodes/report_agent.py#L22-L63)

**Section sources**
- [diagnostic_agent.py:144-197](file://backend/app/nodes/diagnostic_agent.py#L144-L197)
- [diagnostic_agent.py:199-283](file://backend/app/nodes/diagnostic_agent.py#L199-L283)
- [diagnostic_agent.py:409-471](file://backend/app/nodes/diagnostic_agent.py#L409-L471)
- [report_agent.py:285-395](file://backend/app/nodes/report_agent.py#L285-L395)

### Tools and External Integrations
- ask_patient: Tool used by the Diagnostic Agent to ask questions; the actual interruption occurs at the graph level.
- recommend_interim_care: Tool used by the Diagnostic Agent to record interim care recommendations.
- get_medical_guidelines (via MCP): Asynchronous tool invoked by the Diagnostic Agent to retrieve guidelines and red flags.

```mermaid
graph LR
Diag["Diagnostic Agent"] --> Ask["ask_patient"]
Diag --> Care["recommend_interim_care"]
Diag --> MCP["get_medical_guidelines (MCP)"]
```

**Diagram sources**
- [diagnostic_agent.py:416-499](file://backend/app/nodes/diagnostic_agent.py#L416-L499)
- [patient_tools.py:1-13](file://backend/app/tools/patient_tools.py#L1-L13)
- [care_tools.py:1-11](file://backend/app/tools/care_tools.py#L1-L11)
- [mcp_client.py:55-65](file://backend/app/tools/mcp_client.py#L55-L65)

**Section sources**
- [patient_tools.py:1-13](file://backend/app/tools/patient_tools.py#L1-L13)
- [care_tools.py:1-11](file://backend/app/tools/care_tools.py#L1-L11)
- [mcp_client.py:1-66](file://backend/app/tools/mcp_client.py#L1-L66)

## Dependency Analysis
- The workflow depends on LangGraph for stateful orchestration and interrupts.
- The API depends on LangGraph’s async runtime and FastAPI for endpoints.
- The Diagnostic Agent depends on tools and MCP for clinical guidance.
- The Report Agent depends on the state values produced by earlier nodes.

```mermaid
graph TB
API["api.py"] --> Graph["graph.py"]
Graph --> Supervisor["nodes/supervisor.py"]
Graph --> Diag["nodes/diagnostic_agent.py"]
Graph --> Phys["nodes/physician_review.py"]
Graph --> Report["nodes/report_agent.py"]
Diag --> Tools["tools/*.py"]
Diag --> MCP["tools/mcp_client.py"]
API --> State["state.py"]
Graph --> State
Diag --> State
Phys --> State
Report --> State
```

**Diagram sources**
- [api.py:1-168](file://backend/app/api.py#L1-L168)
- [graph.py:1-52](file://backend/app/graph.py#L1-L52)
- [state.py:1-21](file://backend/app/state.py#L1-L21)

**Section sources**
- [graph.py:1-52](file://backend/app/graph.py#L1-L52)
- [api.py:1-168](file://backend/app/api.py#L1-L168)

## Performance Considerations
- Interruption model: Using interrupts avoids busy-waiting and allows efficient handoffs to physicians.
- Tool usage: The Diagnostic Agent uses tools judiciously; ensure MCP calls are asynchronous to prevent blocking.
- State updates: Keep state minimal and focused; only store necessary fields to reduce memory overhead.
- Streaming: The API streams state updates during execution to keep clients responsive.

## Troubleshooting Guide
- Missing physician_treatment on resume: The API enforces that physician_treatment must be provided when resuming from physician_review.
- Thread not found: The API returns a 404 if the thread_id is invalid.
- Report not generated: The API returns a 400 if attempting to fetch a report before it is produced.
- MCP initialization: The API attempts to initialize the MCP client on startup; failures are logged.

Common checks:
- Verify OPENAI_API_KEY and GEMINI_API_KEY environment variables for agents requiring LLMs.
- Confirm the MCP server path resolves correctly and the server is reachable.
- Ensure the graph is compiled with interrupt_before set to physician_review.

**Section sources**
- [api.py:80-125](file://backend/app/api.py#L80-L125)
- [api.py:127-167](file://backend/app/api.py#L127-L167)
- [README.md:13-23](file://README.md#L13-L23)
- [mcp_client.py:13-27](file://backend/app/tools/mcp_client.py#L13-L27)

## Conclusion
The Physician Review agent is a critical human-in-the-loop component that ensures clinical oversight in the automated consultation workflow. It integrates seamlessly with the Supervisor, Diagnostic Agent, and Report Agent, enabling safe transitions from AI-driven triage to physician-reviewed care. The API provides robust endpoints for session lifecycle management, while the Report Agent consolidates physician input into a structured, professional output. Together, these components balance automation with human expertise, maintain safety through structured workflows, and support quality assurance via explicit disclaimers and documented decision support.