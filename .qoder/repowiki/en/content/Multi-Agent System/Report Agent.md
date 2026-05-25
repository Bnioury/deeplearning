# Report Agent

<cite>
**Referenced Files in This Document**
- [report_agent.py](file://backend/app/nodes/report_agent.py)
- [diagnostic_agent.py](file://backend/app/nodes/diagnostic_agent.py)
- [physician_review.py](file://backend/app/nodes/physician_review.py)
- [supervisor.py](file://backend/app/nodes/supervisor.py)
- [graph.py](file://backend/app/graph.py)
- [state.py](file://backend/app/state.py)
- [api.py](file://backend/app/api.py)
- [mcp_client.py](file://backend/app/tools/mcp_client.py)
- [care_tools.py](file://backend/app/tools/care_tools.py)
- [patient_tools.py](file://backend/app/tools/patient_tools.py)
- [server.py](file://mcp_server/server.py)
- [README.md](file://README.md)
- [requirements.txt](file://backend/requirements.txt)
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
This document explains the Report Agent responsible for generating professional medical documentation within a multi-agent clinical orientation workflow. It covers the report generation process, structured documentation formats, legal/disclaimer inclusion, integration with consultation data and physician treatment recommendations, and the final care plan. It also documents customization options, quality assurance checks, and distribution mechanisms for delivering medical reports while maintaining documentation standards and regulatory compliance.

## Project Structure
The backend orchestrates four agents (Supervisor, Diagnostic, Physician Review, Report) using LangGraph. The Report Agent consumes prior outputs (interim care and physician treatment) to produce a final, structured, and legally compliant report. The API exposes endpoints to start and resume consultations, and to retrieve the final report.

```mermaid
graph TB
subgraph "Backend"
API["FastAPI Endpoints<br/>/consultation/start<br/>/consultation/resume<br/>/consultation/{thread_id}<br/>/consultation/{thread_id}/report"]
Graph["LangGraph Workflow<br/>State + Nodes"]
Supervisor["Supervisor Node"]
Diagnostic["Diagnostic Agent Node"]
Physician["Physician Review Node"]
Report["Report Agent Node"]
State["MedicalState Schema"]
end
subgraph "Tools"
MCP["MCP Client + Server"]
CareTool["Interim Care Tool"]
PatientTool["Ask Patient Tool"]
end
API --> Graph
Graph --> Supervisor
Supervisor --> Diagnostic
Supervisor --> Physician
Supervisor --> Report
Diagnostic --> CareTool
Diagnostic --> MCP
Diagnostic --> PatientTool
Physician --> Report
Report --> API
Graph --> State
```

**Diagram sources**
- [graph.py:1-52](file://backend/app/graph.py#L1-L52)
- [api.py:1-168](file://backend/app/api.py#L1-L168)
- [state.py:1-21](file://backend/app/state.py#L1-L21)
- [mcp_client.py:1-66](file://backend/app/tools/mcp_client.py#L1-L66)
- [care_tools.py:1-11](file://backend/app/tools/care_tools.py#L1-L11)
- [patient_tools.py:1-13](file://backend/app/tools/patient_tools.py#L1-L13)

**Section sources**
- [README.md:1-52](file://README.md#L1-L52)
- [requirements.txt:1-11](file://backend/requirements.txt#L1-L11)

## Core Components
- Report Agent: Generates a structured, professional medical report integrating interim care and physician treatment, with a mandatory legal disclaimer.
- Diagnostic Agent: Collects patient symptoms, detects disease type, generates personalized recommendations, and produces interim care guidance.
- Physician Review Node: Human-in-the-loop step where a physician adds treatment recommendations.
- Supervisor Node: Routes workflow based on state transitions and thresholds (e.g., question count, presence of interim care and physician treatment).
- State Schema: Defines shared state keys used across agents (messages, next, question_count, interim_care, physician_treatment, final_report, etc.).

Key responsibilities:
- Integrate consultation data (messages, symptoms, risks, disease type, confidence).
- Incorporate interim care recommendations and physician treatment.
- Produce a standardized markdown report with sections for identification, symptoms, risks, interim care, physician review, history, conclusion, warning signs, emergency contacts, and legal disclaimer.
- Ensure compliance with legal disclaimers and regulatory expectations.

**Section sources**
- [report_agent.py:10-63](file://backend/app/nodes/report_agent.py#L10-L63)
- [diagnostic_agent.py:144-197](file://backend/app/nodes/diagnostic_agent.py#L144-L197)
- [diagnostic_agent.py:285-395](file://backend/app/nodes/diagnostic_agent.py#L285-L395)
- [physician_review.py:4-18](file://backend/app/nodes/physician_review.py#L4-L18)
- [supervisor.py:6-32](file://backend/app/nodes/supervisor.py#L6-L32)
- [state.py:5-21](file://backend/app/state.py#L5-L21)

## Architecture Overview
The workflow is a state machine orchestrated by LangGraph. The Supervisor determines routing; the Diagnostic Agent gathers data and provides interim care; the Physician Review node captures physician treatment; finally, the Report Agent composes the deliverable report.

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "FastAPI"
participant Graph as "LangGraph"
participant Supervisor as "Supervisor"
participant Diag as "Diagnostic Agent"
participant MCP as "MCP Server"
participant Doc as "Report Agent"
Client->>API : POST /consultation/start
API->>Graph : Run workflow
Graph->>Supervisor : Route next
Supervisor-->>Graph : "diagnostic_agent"
Graph->>Diag : Execute diagnostic_agent_node
Diag->>MCP : get_medical_guidelines (async)
MCP-->>Diag : Guidelines + red flags
Diag-->>Graph : interim_care, diagnostic_summary, symptoms, risks, disease_type, confidence
Graph->>Supervisor : Route next
Supervisor-->>Graph : "physician_review" (when threshold met)
Graph->>Doc : Execute report_agent_node
Doc-->>Graph : final_report
Graph-->>API : Final state
API-->>Client : AI response and/or report availability
```

**Diagram sources**
- [graph.py:17-39](file://backend/app/graph.py#L17-L39)
- [diagnostic_agent.py:409-503](file://backend/app/nodes/diagnostic_agent.py#L409-L503)
- [mcp_client.py:55-65](file://backend/app/tools/mcp_client.py#L55-L65)
- [report_agent.py:22-63](file://backend/app/nodes/report_agent.py#L22-L63)

## Detailed Component Analysis

### Report Agent
The Report Agent constructs a structured, professional report using:
- Interim care recommendations produced by the Diagnostic Agent.
- Physician treatment recommendations injected during the Human-in-the-Loop step.
- Consultation history and analysis (symptoms, risks, disease type, confidence).

It supports two execution modes:
- Fallback mode: Uses internal analysis and report generation functions to build a markdown report.
- LLM-assisted mode: Uses a Gemini model to refine the report when available.

Legal and disclaimer requirements:
- Explicit legal disclaimer included in the report body.
- Disclaimer text is part of the system prompt and integrated into the final report.

Quality assurance:
- Validates presence of required context (interim care, physician treatment).
- Ensures markdown formatting and section completeness.
- Maintains consistent structure across reports.

```mermaid
flowchart TD
Start(["Enter report_agent_node"]) --> CheckLLM["Check Gemini availability"]
CheckLLM --> |Available| BuildPrompt["Build system prompt + context"]
BuildPrompt --> InvokeLLM["Invoke Gemini model"]
InvokeLLM --> ReturnLLM["Return final_report + messages"]
CheckLLM --> |Unavailable| AnalyzeCase["analyze_complete_case(messages)"]
AnalyzeCase --> GenReport["generate_professional_report(...)"]
GenReport --> ReturnFallback["Return final_report + AI acknowledgment"]
ReturnLLM --> End(["Exit"])
ReturnFallback --> End
```

**Diagram sources**
- [report_agent.py:22-63](file://backend/app/nodes/report_agent.py#L22-L63)
- [diagnostic_agent.py:144-197](file://backend/app/nodes/diagnostic_agent.py#L144-L197)
- [diagnostic_agent.py:285-395](file://backend/app/nodes/diagnostic_agent.py#L285-L395)

**Section sources**
- [report_agent.py:10-63](file://backend/app/nodes/report_agent.py#L10-L63)
- [diagnostic_agent.py:144-197](file://backend/app/nodes/diagnostic_agent.py#L144-L197)
- [diagnostic_agent.py:285-395](file://backend/app/nodes/diagnostic_agent.py#L285-L395)

### Diagnostic Agent (Context Provider)
The Diagnostic Agent:
- Asks targeted questions to collect symptoms and history.
- Detects disease type and confidence.
- Generates personalized recommendations (interim care).
- Produces structured analysis (symptoms, risks, disease type, confidence).

These outputs feed the Report Agent and the Human-in-the-Loop step.

```mermaid
flowchart TD
Start(["Start diagnostic_agent_node"]) --> QCount["Read question_count"]
QCount --> QCountCheck{"q < 5?"}
QCountCheck --> |Yes| AskQ["Generate intelligent question"]
AskQ --> UpdateQ["Increment question_count"]
UpdateQ --> End(["Exit"])
QCountCheck --> |No| Analyze["analyze_complete_case(messages)"]
Analyze --> Rec["generate_personalized_recommendations(messages)"]
Rec --> SetOutputs["Set interim_care, diagnostic_summary,<br/>symptoms_analysis, risk_factors,<br/>disease_type, disease_confidence"]
SetOutputs --> End
```

**Diagram sources**
- [diagnostic_agent.py:14-60](file://backend/app/nodes/diagnostic_agent.py#L14-L60)
- [diagnostic_agent.py:144-197](file://backend/app/nodes/diagnostic_agent.py#L144-L197)
- [diagnostic_agent.py:199-283](file://backend/app/nodes/diagnostic_agent.py#L199-L283)
- [diagnostic_agent.py:409-503](file://backend/app/nodes/diagnostic_agent.py#L409-L503)

**Section sources**
- [diagnostic_agent.py:144-197](file://backend/app/nodes/diagnostic_agent.py#L144-L197)
- [diagnostic_agent.py:199-283](file://backend/app/nodes/diagnostic_agent.py#L199-L283)
- [diagnostic_agent.py:409-503](file://backend/app/nodes/diagnostic_agent.py#L409-L503)

### Physician Review Node (Human-in-the-Loop)
The Human-in-the-Loop step interrupts the workflow before the Report Agent. The physician’s treatment recommendation is injected into state and acknowledged by the node.

```mermaid
sequenceDiagram
participant Graph as "LangGraph"
participant Physician as "Physician"
participant API as "FastAPI"
participant Review as "Physician Review Node"
Graph->>Review : Interrupt before node
Note over Graph : Waiting for physician_treatment
Physician->>API : Resume with physician_treatment
API->>Graph : Update state with physician_treatment
Graph->>Review : Execute node
Review-->>Graph : Acknowledge treatment
```

**Diagram sources**
- [graph.py:47-51](file://backend/app/graph.py#L47-L51)
- [api.py:71-125](file://backend/app/api.py#L71-L125)
- [physician_review.py:4-18](file://backend/app/nodes/physician_review.py#L4-L18)

**Section sources**
- [graph.py:47-51](file://backend/app/graph.py#L47-L51)
- [api.py:71-125](file://backend/app/api.py#L71-L125)
- [physician_review.py:4-18](file://backend/app/nodes/physician_review.py#L4-L18)

### Supervisor Routing Logic
Routing decisions are rule-based:
- Start with Diagnostic Agent when no messages exist.
- Proceed to Report Agent when physician treatment exists and final_report is not yet generated.
- Route to Physician Review when question_count reaches threshold and interim care is present.
- Otherwise, loop back to Diagnostic Agent.

```mermaid
flowchart TD
Start(["Supervisor"]) --> HasMessages{"Has messages?"}
HasMessages --> |No| ToDiag["next = diagnostic_agent"]
HasMessages --> |Yes| HasPhysTreat{"physician_treatment set?"}
HasPhysTreat --> |Yes| HasFinal{"final_report set?"}
HasFinal --> |Yes| Finish["next = FINISH"]
HasFinal --> |No| ToReport["next = report_agent"]
HasPhysTreat --> |No| Threshold{"question_count >= 5<br/>and interim_care present?"}
Threshold --> |Yes| ToPhysician["next = physician_review"]
Threshold --> |No| ToDiag2["next = diagnostic_agent"]
```

**Diagram sources**
- [supervisor.py:6-32](file://backend/app/nodes/supervisor.py#L6-L32)

**Section sources**
- [supervisor.py:6-32](file://backend/app/nodes/supervisor.py#L6-L32)

### State Schema and Data Flow
The shared state defines keys used across agents:
- messages: Conversation history.
- next: Target node for routing.
- question_count: Number of diagnostic questions asked.
- interim_care: Recommendations from Diagnostic Agent.
- diagnostic_summary, symptoms_analysis, risk_factors, disease_type, disease_confidence: Diagnostic outputs.
- physician_treatment: Physician’s treatment recommendation.
- final_report: Final report generated by Report Agent.

```mermaid
classDiagram
class MedicalState {
+messages[]
+Literal~next~
+int question_count
+string interim_care
+string diagnostic_summary
+string physician_treatment
+string final_report
+symptoms_analysis[]
+risk_factors[]
+string disease_type
+float disease_confidence
}
```

**Diagram sources**
- [state.py:5-21](file://backend/app/state.py#L5-L21)

**Section sources**
- [state.py:5-21](file://backend/app/state.py#L5-L21)

### API Integration and Report Retrieval
Endpoints:
- Start consultation: Initializes a new thread and runs the workflow until pause.
- Resume consultation: Adds patient or physician input and resumes execution.
- Get consultation: Returns current state (including interim_care, messages, next, and final_report).
- Get report: Returns the final_report when available.

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "FastAPI"
participant Graph as "LangGraph"
Client->>API : GET /consultation/{thread_id}/report
API->>Graph : aget_state(config)
Graph-->>API : State values
API-->>Client : {report : final_report}
```

**Diagram sources**
- [api.py:156-168](file://backend/app/api.py#L156-L168)

**Section sources**
- [api.py:42-69](file://backend/app/api.py#L42-L69)
- [api.py:71-125](file://backend/app/api.py#L71-L125)
- [api.py:127-154](file://backend/app/api.py#L127-L154)
- [api.py:156-168](file://backend/app/api.py#L156-L168)

### Tools and MCP Integration
- Interim care tool: Records interim care recommendations.
- Ask patient tool: Signals a diagnostic question.
- MCP client: Connects to the MCP server to fetch medical guidelines and red flags asynchronously.
- MCP server: Provides curated guidelines and red flags per symptom.

```mermaid
graph LR
Diag["Diagnostic Agent"] --> Care["Interim Care Tool"]
Diag --> Ask["Ask Patient Tool"]
Diag --> MCPClient["MCP Client"]
MCPClient --> MCP["MCP Server"]
MCP --> MCPClient
```

**Diagram sources**
- [diagnostic_agent.py:416-417](file://backend/app/nodes/diagnostic_agent.py#L416-L417)
- [care_tools.py:3-10](file://backend/app/tools/care_tools.py#L3-L10)
- [patient_tools.py:3-12](file://backend/app/tools/patient_tools.py#L3-L12)
- [mcp_client.py:13-24](file://backend/app/tools/mcp_client.py#L13-L24)
- [server.py:6-22](file://mcp_server/server.py#L6-L22)

**Section sources**
- [care_tools.py:3-10](file://backend/app/tools/care_tools.py#L3-L10)
- [patient_tools.py:3-12](file://backend/app/tools/patient_tools.py#L3-L12)
- [mcp_client.py:13-24](file://backend/app/tools/mcp_client.py#L13-L24)
- [server.py:6-22](file://mcp_server/server.py#L6-L22)

## Dependency Analysis
- Report Agent depends on:
  - Diagnostic analysis outputs (symptoms, risks, disease type, confidence).
  - Interim care and physician treatment from state.
  - Internal report generation function for fallback mode.
- Diagnostic Agent depends on:
  - Symptom detection and disease classification.
  - Personalized recommendations engine.
  - MCP client for guidelines and red flags.
- Supervisor depends on state keys to route appropriately.
- API depends on LangGraph to manage state and interruptions.

```mermaid
graph TB
Report["Report Agent"] --> State["MedicalState"]
Report --> Diag["Diagnostic Agent"]
Diag --> MCP["MCP Client"]
Diag --> Tools["Care Tools + Patient Tools"]
Supervisor["Supervisor"] --> State
API["FastAPI"] --> Graph["LangGraph"]
Graph --> Supervisor
Graph --> Diag
Graph --> Report
```

**Diagram sources**
- [report_agent.py:32-36](file://backend/app/nodes/report_agent.py#L32-L36)
- [diagnostic_agent.py:416-417](file://backend/app/nodes/diagnostic_agent.py#L416-L417)
- [mcp_client.py:55-65](file://backend/app/tools/mcp_client.py#L55-L65)
- [graph.py:17-39](file://backend/app/graph.py#L17-L39)
- [api.py:71-125](file://backend/app/api.py#L71-L125)

**Section sources**
- [report_agent.py:32-36](file://backend/app/nodes/report_agent.py#L32-L36)
- [diagnostic_agent.py:416-417](file://backend/app/nodes/diagnostic_agent.py#L416-L417)
- [graph.py:17-39](file://backend/app/graph.py#L17-L39)
- [api.py:71-125](file://backend/app/api.py#L71-L125)

## Performance Considerations
- LLM availability: The Report Agent gracefully falls back to internal analysis and report generation when a Gemini key is unavailable.
- Asynchronous MCP calls: The MCP client uses async calls to avoid blocking the diagnostic agent.
- State streaming: The API streams state updates to keep clients informed without polling.
- Memory checkpointing: LangGraph memory saver enables efficient state persistence and resumption.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Missing GEMINI_API_KEY: The Report Agent raises an error if the key is missing; ensure environment variables are configured.
- Missing physician_treatment when resuming: The API requires physician_treatment to resume from the Physician Review step; otherwise, it returns a 400 error.
- Report not generated: The report endpoint returns a 400 error if final_report is not present in state.
- MCP initialization failure: The API attempts to initialize the MCP client on startup; failures are logged and can prevent guideline retrieval.

**Section sources**
- [report_agent.py:24-30](file://backend/app/nodes/report_agent.py#L24-L30)
- [api.py:82-85](file://backend/app/api.py#L82-L85)
- [api.py:163-167](file://backend/app/api.py#L163-L167)
- [api.py:28-40](file://backend/app/api.py#L28-L40)

## Conclusion
The Report Agent plays a central role in transforming raw consultation data and physician input into a structured, legally compliant, and deliverable medical report. Its integration with the Diagnostic Agent, Human-in-the-Loop Physician Review, and the LangGraph workflow ensures high-quality documentation standards, regulatory alignment, and a smooth user experience across the clinical orientation process.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Report Template Structure
The Report Agent produces a markdown report with the following sections:
- Identification of the case
- Main symptoms detected
- Risk factors identified
- Interim care recommended by the AI
- Physician review and proposed treatment
- Consultation history
- Conclusion and orientation
- Warning signs to watch
- Emergency contacts
- Legal disclaimer

Formatting standards:
- Consistent markdown headings and bullet lists.
- Explicit legal disclaimer included in the report body.
- Sections are populated from state and analysis outputs.

**Section sources**
- [diagnostic_agent.py:285-395](file://backend/app/nodes/diagnostic_agent.py#L285-L395)
- [report_agent.py:17](file://backend/app/nodes/report_agent.py#L17)

### Quality Assurance Checks
- Mandatory presence of interim_care and physician_treatment before generating the report.
- Validation of markdown structure and section completeness.
- Legal disclaimer inclusion enforced by the system prompt and report generator.

**Section sources**
- [report_agent.py:32-36](file://backend/app/nodes/report_agent.py#L32-L36)
- [diagnostic_agent.py:285-395](file://backend/app/nodes/diagnostic_agent.py#L285-L395)

### Distribution Mechanisms
- Retrieve the final report via the API endpoint for a given thread ID.
- The API returns the final_report when available, enabling downstream systems to distribute or store the document.

**Section sources**
- [api.py:156-168](file://backend/app/api.py#L156-L168)