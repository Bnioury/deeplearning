# Supervisor Node

<cite>
**Referenced Files in This Document**
- [supervisor.py](file://backend/app/nodes/supervisor.py)
- [state.py](file://backend/app/state.py)
- [graph.py](file://backend/app/graph.py)
- [diagnostic_agent.py](file://backend/app/nodes/diagnostic_agent.py)
- [physician_review.py](file://backend/app/nodes/physician_review.py)
- [report_agent.py](file://backend/app/nodes/report_agent.py)
- [api.py](file://backend/app/api.py)
- [patient_tools.py](file://backend/app/tools/patient_tools.py)
- [care_tools.py](file://backend/app/tools/care_tools.py)
- [mcp_client.py](file://backend/app/tools/mcp_client.py)
- [server.py](file://mcp_server/server.py)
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
This document explains the Supervisor Node, the central orchestrator in the multi-agent medical workflow. It documents the rule-based decision logic that determines workflow progression based on the consultation state, including conditional routing patterns such as initial consultation entry, physician treatment completion detection, question count thresholds, and finalization criteria. It also covers integration with the MedicalState structure, coordination between agents, edge cases, state validation, and error handling.

## Project Structure
The Supervisor Node participates in a stateful, multi-agent graph composed of:
- A diagnostic agent that asks targeted questions and generates interim care recommendations
- A physician review node that integrates human-in-the-loop feedback
- A report agent that produces a structured final report
- An API layer that manages sessions, resumes, and state updates

```mermaid
graph TB
subgraph "State"
MS["MedicalState<br/>messages, next, question_count,<br/>interim_care, diagnostic_summary,<br/>physician_treatment, final_report,<br/>symptoms_analysis, risk_factors,<br/>disease_type, disease_confidence"]
end
subgraph "Graph"
SUP["Supervisor Node"]
DIAG["Diagnostic Agent"]
PHR["Physician Review"]
REP["Report Agent"]
end
subgraph "API"
API["FastAPI Endpoints"]
end
API --> SUP
SUP --> DIAG
DIAG --> SUP
SUP --> PHR
PHR --> SUP
SUP --> REP
REP --> SUP
SUP --> |"FINISH"| END["END"]
SUP ---|"Routing based on state"| MS
```

**Diagram sources**
- [graph.py:1-52](file://backend/app/graph.py#L1-L52)
- [state.py:5-21](file://backend/app/state.py#L5-L21)
- [supervisor.py:6-31](file://backend/app/nodes/supervisor.py#L6-L31)

**Section sources**
- [graph.py:1-52](file://backend/app/graph.py#L1-L52)
- [state.py:5-21](file://backend/app/state.py#L5-L21)

## Core Components
- Supervisor Node: Implements rule-based routing decisions based on MedicalState fields.
- MedicalState: TypedDict defining the shared state across agents and the supervisor.
- Graph: Defines nodes, edges, and conditional routing using a supervisor router.
- Agents: Diagnostic, Physician Review, and Report agents that update state.
- API: Manages session lifecycle, resumes, and state injection for human-in-the-loop.

Key responsibilities:
- Supervisor evaluates state and returns the next node identifier.
- Graph compiles the workflow and interrupts before physician review for human input.
- API injects physician treatment and resumes the graph.

**Section sources**
- [supervisor.py:6-31](file://backend/app/nodes/supervisor.py#L6-L31)
- [state.py:5-21](file://backend/app/state.py#L5-L21)
- [graph.py:18-34](file://backend/app/graph.py#L18-L34)

## Architecture Overview
The Supervisor Node sits at the center of the workflow, receiving control from the graph and deciding the next step. The graph is compiled with an interrupt before the physician review node to enable human-in-the-loop.

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "API"
participant Graph as "Compiled Graph"
participant Sup as "Supervisor Node"
participant Diag as "Diagnostic Agent"
participant PH as "Physician Review"
participant Rep as "Report Agent"
Client->>API : POST /consultation/start
API->>Graph : Run until pause
Graph->>Sup : Enter supervisor
Sup-->>Graph : next="diagnostic_agent"
Graph->>Diag : Execute diagnostic_agent_node
Diag-->>Graph : Update state (messages, question_count, interim_care)
Graph->>Sup : Enter supervisor
Sup-->>Graph : next="diagnostic_agent" (loop)
Graph->>Diag : Continue
Diag-->>Graph : After 5 questions, set interim_care
Graph->>Sup : Enter supervisor
Sup-->>Graph : next="physician_review" (when question_count>=5 and interim_care)
Graph->>PH : Pause before physician_review
Client->>API : POST /consultation/resume (with physician_treatment)
API->>Graph : Inject physician_treatment and resume
Graph->>Sup : Enter supervisor
Sup-->>Graph : next="report_agent" (when physician_treatment present)
Graph->>Rep : Execute report_agent_node
Rep-->>Graph : final_report
Graph->>Sup : Enter supervisor
Sup-->>Graph : next="FINISH" (after final_report)
```

**Diagram sources**
- [graph.py:48-51](file://backend/app/graph.py#L48-L51)
- [graph.py:21-23](file://backend/app/graph.py#L21-L23)
- [supervisor.py:12-31](file://backend/app/nodes/supervisor.py#L12-L31)
- [api.py:71-125](file://backend/app/api.py#L71-L125)

## Detailed Component Analysis

### Supervisor Node Decision Logic
The Supervisor Node performs rule-based routing without invoking an LLM. It inspects MedicalState fields to determine the next step.

Rules:
- Initial consultation entry: If there are no messages, route to the diagnostic agent.
- Physician treatment completion detection: If physician treatment exists and next is not FINISH, and final report is not already present, route to the report agent; otherwise, finish.
- Question count thresholds: If question count is at least 5 and interim care exists, and physician treatment is not present, route to physician review.
- Default loop: Otherwise, return to the diagnostic agent.

```mermaid
flowchart TD
Start(["Supervisor Entry"]) --> CheckMsgs["Any messages?"]
CheckMsgs --> |No| RouteDiag1["Route to diagnostic_agent"]
CheckMsgs --> |Yes| CheckPhys["physician_treatment present?"]
CheckPhys --> |Yes| CheckNext["next != FINISH?"]
CheckNext --> |No| RouteFinish["Route to FINISH"]
CheckNext --> |Yes| CheckFinal["final_report present?"]
CheckFinal --> |Yes| RouteFinish
CheckFinal --> |No| RouteRep["Route to report_agent"]
CheckPhys --> |No| CheckQ["question_count >= 5 AND interim_care present?"]
CheckQ --> |Yes| CheckPhys2["physician_treatment present?"]
CheckPhys2 --> |Yes| RouteDiag2["Route to diagnostic_agent"]
CheckPhys2 --> |No| RoutePhy["Route to physician_review"]
CheckQ --> |No| RouteDiag3["Route to diagnostic_agent"]
RouteDiag1 --> End(["Exit"])
RouteFinish --> End
RouteRep --> End
RoutePhy --> End
RouteDiag2 --> End
RouteDiag3 --> End
```

**Diagram sources**
- [supervisor.py:6-31](file://backend/app/nodes/supervisor.py#L6-L31)

**Section sources**
- [supervisor.py:6-31](file://backend/app/nodes/supervisor.py#L6-L31)

### Integration with MedicalState
The Supervisor Node reads and interprets the following fields:
- messages: Conversation history; absence indicates initial consultation.
- next: Current intended destination; supervisor router uses this to route.
- question_count: Number of questions asked by the diagnostic agent.
- interim_care: Generated interim care recommendation after 5 questions.
- physician_treatment: Physician’s input injected via API; triggers report generation.
- final_report: Final report produced by the report agent; triggers finish.
- symptoms_analysis, risk_factors, disease_type, disease_confidence: Additional metadata populated by the diagnostic agent.

```mermaid
classDiagram
class MedicalState {
+list messages
+Literal next
+int question_count
+string interim_care
+string diagnostic_summary
+string physician_treatment
+string final_report
+list symptoms_analysis
+list risk_factors
+string disease_type
+float disease_confidence
}
class SupervisorNode {
+supervisor_node(state) dict
}
SupervisorNode --> MedicalState : "reads fields"
```

**Diagram sources**
- [state.py:5-21](file://backend/app/state.py#L5-L21)
- [supervisor.py:6-31](file://backend/app/nodes/supervisor.py#L6-L31)

**Section sources**
- [state.py:5-21](file://backend/app/state.py#L5-L21)
- [supervisor.py:6-31](file://backend/app/nodes/supervisor.py#L6-L31)

### Conditional Routing Patterns
- Initial consultation entry: The supervisor routes to the diagnostic agent when messages are empty.
- Question count threshold: After 5 questions and interim care availability, the supervisor routes to physician review.
- Physician treatment completion: Once physician treatment is present, the supervisor routes to the report agent (ensuring it runs only once).
- Finalization: After the report agent sets final_report, the supervisor transitions to FINISH.

```mermaid
sequenceDiagram
participant Graph as "Graph"
participant Sup as "Supervisor"
participant Diag as "Diagnostic Agent"
participant PH as "Physician Review"
participant Rep as "Report Agent"
Graph->>Sup : state={messages=[], next=...}
Sup-->>Graph : next="diagnostic_agent"
Graph->>Diag : Execute
Diag-->>Graph : state.update({question_count, interim_care})
Graph->>Sup : state={question_count>=5, interim_care!=None}
Sup-->>Graph : next="physician_review"
Graph->>PH : Pause (interrupt)
Note over Graph,PH : Human-in-the-loop
Graph->>Sup : state={physician_treatment!=None}
Sup-->>Graph : next="report_agent"
Graph->>Rep : Execute
Rep-->>Graph : state.update({final_report})
Graph->>Sup : state={final_report!=None}
Sup-->>Graph : next="FINISH"
```

**Diagram sources**
- [supervisor.py:12-31](file://backend/app/nodes/supervisor.py#L12-L31)
- [graph.py:21-23](file://backend/app/graph.py#L21-L23)
- [graph.py:48-51](file://backend/app/graph.py#L48-L51)

**Section sources**
- [supervisor.py:12-31](file://backend/app/nodes/supervisor.py#L12-L31)
- [graph.py:21-23](file://backend/app/graph.py#L21-L23)
- [graph.py:48-51](file://backend/app/graph.py#L48-L51)

### Message Flow Control and Next-Step Determination
- The diagnostic agent increments question_count and sets interim_care after 5 questions.
- The supervisor checks these conditions to route to physician review.
- The API injects physician_treatment during resume, enabling the supervisor to route to the report agent.
- The report agent sets final_report, prompting the supervisor to finish.

```mermaid
sequenceDiagram
participant API as "API"
participant Graph as "Graph"
participant Sup as "Supervisor"
participant PH as "Physician Review"
participant Rep as "Report Agent"
API->>Graph : aupdate_state({physician_treatment})
Graph->>PH : Resume execution
PH-->>Graph : state.update({messages})
Graph->>Sup : state={physician_treatment!=None}
Sup-->>Graph : next="report_agent"
Graph->>Rep : Execute
Rep-->>Graph : state.update({final_report})
Graph->>Sup : state={final_report!=None}
Sup-->>Graph : next="FINISH"
```

**Diagram sources**
- [api.py:84-85](file://backend/app/api.py#L84-L85)
- [physician_review.py:14-18](file://backend/app/nodes/physician_review.py#L14-L18)
- [report_agent.py:53-56](file://backend/app/nodes/report_agent.py#L53-L56)
- [supervisor.py:16-22](file://backend/app/nodes/supervisor.py#L16-L22)

**Section sources**
- [api.py:84-85](file://backend/app/api.py#L84-L85)
- [physician_review.py:14-18](file://backend/app/nodes/physician_review.py#L14-L18)
- [report_agent.py:53-56](file://backend/app/nodes/report_agent.py#L53-L56)
- [supervisor.py:16-22](file://backend/app/nodes/supervisor.py#L16-L22)

### Edge Cases, State Validation, and Error Handling
- Empty messages: Routes to diagnostic agent to initiate consultation.
- Missing interim_care: Prevents premature routing to physician review; ensures diagnostic agent completes its synthesis.
- Duplicate report agent invocation: Guarded by checking final_report presence before routing.
- Missing physician_treatment: Prevents routing to report agent; requires human-in-the-loop.
- Missing next field: Supervisor router defaults to FINISH when next is absent or empty.
- API validation: Requires physician_treatment when resuming from physician review; otherwise raises an error.

```mermaid
flowchart TD
A["Empty messages?"] --> |Yes| R1["diagnostic_agent"]
A --> |No| B["physician_treatment present?"]
B --> |Yes| C["next != FINISH?"]
C --> |No| RF["FINISH"]
C --> |Yes| D["final_report present?"]
D --> |Yes| RF
D --> |No| RR["report_agent"]
B --> |No| E["question_count >= 5 AND interim_care present?"]
E --> |Yes| F["physician_treatment present?"]
F --> |Yes| RD["diagnostic_agent"]
F --> |No| RP["physician_review"]
E --> |No| RD
```

**Diagram sources**
- [supervisor.py:12-31](file://backend/app/nodes/supervisor.py#L12-L31)
- [graph.py:21-23](file://backend/app/graph.py#L21-L23)
- [api.py:82-83](file://backend/app/api.py#L82-L83)

**Section sources**
- [supervisor.py:12-31](file://backend/app/nodes/supervisor.py#L12-L31)
- [graph.py:21-23](file://backend/app/graph.py#L21-L23)
- [api.py:82-83](file://backend/app/api.py#L82-L83)

## Dependency Analysis
The Supervisor Node depends on MedicalState fields and the supervisor router in the graph. The diagnostic agent populates state fields that the supervisor consumes. The API injects physician_treatment, which the supervisor uses to route to the report agent.

```mermaid
graph LR
SUP["Supervisor Node"] --> MS["MedicalState"]
SUP --> SR["Supervisor Router"]
DIAG["Diagnostic Agent"] --> MS
API["API"] --> MS
PH["Physician Review"] --> MS
REP["Report Agent"] --> MS
```

**Diagram sources**
- [supervisor.py:6-31](file://backend/app/nodes/supervisor.py#L6-L31)
- [graph.py:21-23](file://backend/app/graph.py#L21-L23)
- [diagnostic_agent.py:457-466](file://backend/app/nodes/diagnostic_agent.py#L457-L466)
- [api.py:84-85](file://backend/app/api.py#L84-L85)
- [physician_review.py:14-18](file://backend/app/nodes/physician_review.py#L14-L18)
- [report_agent.py:53-56](file://backend/app/nodes/report_agent.py#L53-L56)

**Section sources**
- [supervisor.py:6-31](file://backend/app/nodes/supervisor.py#L6-L31)
- [graph.py:21-23](file://backend/app/graph.py#L21-L23)
- [diagnostic_agent.py:457-466](file://backend/app/nodes/diagnostic_agent.py#L457-L466)
- [api.py:84-85](file://backend/app/api.py#L84-L85)
- [physician_review.py:14-18](file://backend/app/nodes/physician_review.py#L14-L18)
- [report_agent.py:53-56](file://backend/app/nodes/report_agent.py#L53-L56)

## Performance Considerations
- Rule-based routing avoids LLM calls, reducing latency and cost.
- The supervisor operates in O(1) time relative to state size, as it only checks a fixed set of fields.
- Human-in-the-loop introduces asynchronous waits; ensure efficient API handling and minimal state churn during resume.

## Troubleshooting Guide
Common issues and resolutions:
- Workflow stuck in diagnostic agent: Verify question_count reaches 5 and interim_care is set by the diagnostic agent.
- Cannot route to physician review: Ensure interim_care is populated; the supervisor requires both question_count>=5 and interim_care.
- Cannot route to report agent: Ensure physician_treatment is injected via API resume; otherwise, the supervisor will not route to the report agent.
- Cannot finish: Ensure final_report is set by the report agent; the supervisor transitions to FINISH only after final_report is present.
- API errors: When resuming from physician review, ensure physician_treatment is provided; otherwise, the API raises an error.

Operational tips:
- Use the consultation endpoint to inspect current state and next destination.
- Confirm that the graph is interrupted before physician review for human-in-the-loop.

**Section sources**
- [api.py:82-83](file://backend/app/api.py#L82-L83)
- [api.py:127-154](file://backend/app/api.py#L127-L154)
- [graph.py:48-51](file://backend/app/graph.py#L48-L51)

## Conclusion
The Supervisor Node provides deterministic, rule-based orchestration for the multi-agent medical workflow. By leveraging MedicalState fields, it ensures correct progression from initial consultation through physician review to final report generation. Its design balances automation with human-in-the-loop capabilities, while maintaining clear state validation and error handling.