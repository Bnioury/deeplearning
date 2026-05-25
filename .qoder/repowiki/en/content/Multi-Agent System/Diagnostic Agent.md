# Diagnostic Agent

<cite>
**Referenced Files in This Document**
- [diagnostic_agent.py](file://backend/app/nodes/diagnostic_agent.py)
- [mcp_client.py](file://backend/app/tools/mcp_client.py)
- [state.py](file://backend/app/state.py)
- [graph.py](file://backend/app/graph.py)
- [care_tools.py](file://backend/app/tools/care_tools.py)
- [patient_tools.py](file://backend/app/tools/patient_tools.py)
- [physician_review.py](file://backend/app/nodes/physician_review.py)
- [report_agent.py](file://backend/app/nodes/report_agent.py)
- [supervisor.py](file://backend/app/nodes/supervisor.py)
- [api.py](file://backend/app/api.py)
- [server.py](file://mcp_server/server.py)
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
This document explains the Diagnostic Agent responsible for collecting and analyzing patient symptoms during an interactive consultation. It covers the conversational flow, question generation logic, symptom pattern recognition, response formatting, integration with external medical guidelines via the MCP protocol, risk assessment, care recommendations, interim care summaries, and conversation state management. The system is part of a multi-agent workflow orchestrated by LangGraph and exposed via a FastAPI backend.

## Project Structure
The backend is organized around a LangGraph workflow with four primary nodes:
- Supervisor: orchestrates routing between diagnostic, physician review, and report agents.
- Diagnostic Agent: asks targeted questions, detects diseases, generates interim care recommendations, and maintains consultation context.
- Physician Review: human-in-the-loop node where a physician adds treatment details.
- Report Agent: produces a structured final report combining diagnostic insights, interim care, and physician treatment.

External integration:
- MCP Client: connects to a local MCP server to fetch medical guidelines and red flags.
- MCP Server: provides curated medical guidance for specific symptoms.

```mermaid
graph TB
subgraph "Backend"
API["FastAPI API<br/>/sessions/start, /consultation/resume, /consultation/{thread_id}"]
Graph["LangGraph Workflow"]
Supervisor["Supervisor Node"]
DiagAgent["Diagnostic Agent Node"]
DocReview["Physician Review Node"]
ReportAgent["Report Agent Node"]
MCPClient["MCP Client"]
MCPServer["MCP Server"]
end
API --> Graph
Graph --> Supervisor
Supervisor --> DiagAgent
DiagAgent --> MCPClient
MCPClient --> MCPServer
DiagAgent --> DocReview
DocReview --> ReportAgent
ReportAgent --> Supervisor
Supervisor --> Graph
```

**Diagram sources**
- [graph.py:1-52](file://backend/app/graph.py#L1-L52)
- [api.py:1-168](file://backend/app/api.py#L1-L168)
- [mcp_client.py:1-66](file://backend/app/tools/mcp_client.py#L1-L66)
- [server.py:1-25](file://mcp_server/server.py#L1-L25)

**Section sources**
- [README.md:8-11](file://README.md#L8-L11)
- [graph.py:1-52](file://backend/app/graph.py#L1-L52)
- [api.py:1-168](file://backend/app/api.py#L1-L168)

## Core Components
- Diagnostic Agent: Implements the interactive consultation flow, adaptive questioning, symptom detection, disease profiling, personalized recommendations, and interim care summary generation.
- MCP Client: Manages the MCP connection and exposes an async tool to query the MCP server for medical guidelines and red flags.
- State Management: Defines the shared state schema used across nodes to maintain conversation context, question count, interim care, and diagnostic outcomes.
- Workflow Orchestration: LangGraph nodes and edges route control between diagnostic, physician review, and report stages, with interrupts for human-in-the-loop.
- Tools: Patient question tool, interim care recommendation tool, and MCP guideline tool integrate with the agent’s capabilities.

**Section sources**
- [diagnostic_agent.py:14-503](file://backend/app/nodes/diagnostic_agent.py#L14-L503)
- [mcp_client.py:13-66](file://backend/app/tools/mcp_client.py#L13-L66)
- [state.py:5-21](file://backend/app/state.py#L5-L21)
- [graph.py:1-52](file://backend/app/graph.py#L1-L52)
- [care_tools.py:1-11](file://backend/app/tools/care_tools.py#L1-L11)
- [patient_tools.py:1-13](file://backend/app/tools/patient_tools.py#L1-L13)

## Architecture Overview
The Diagnostic Agent participates in a multi-agent pipeline:
- The Supervisor decides whether to route to the Diagnostic Agent, Physician Review, Report Agent, or Finish.
- The Diagnostic Agent asks up to five questions, then generates interim care recommendations and a preliminary diagnostic summary.
- The MCP Client queries the MCP Server for medical guidelines and red flags, enriching the agent’s knowledge.
- The Physician Review node captures physician-provided treatment details.
- The Report Agent composes a structured final report integrating all components.

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "FastAPI API"
participant Graph as "LangGraph"
participant Supervisor as "Supervisor"
participant Diag as "Diagnostic Agent"
participant MCP as "MCP Client"
participant Server as "MCP Server"
participant Doc as "Physician Review"
participant Report as "Report Agent"
Client->>API : POST /sessions/start
API->>Graph : Run workflow
Graph->>Supervisor : Initial state
Supervisor->>Diag : Route to diagnostic_agent
Diag->>Diag : Ask question N (tool : ask_patient)
Diag-->>Client : Agent response with question
Client->>API : POST /consultation/resume (patient message)
API->>Graph : Update state with HumanMessage
Graph->>Supervisor : Next iteration
Supervisor->>Diag : Continue until N=5
Diag->>Diag : Analyze case, detect disease, generate recommendations
Diag->>MCP : get_medical_guidelines (async)
MCP->>Server : Call tool
Server-->>MCP : Guidelines and red flags
MCP-->>Diag : Guidelines content
Diag-->>Client : Interim care summary
API->>Graph : Resume workflow
Graph->>Supervisor : Update state
Supervisor->>Doc : Route to physician_review
Doc-->>API : Inject physician_treatment
API->>Graph : Resume workflow
Graph->>Report : Route to report_agent
Report-->>API : Final structured report
```

**Diagram sources**
- [api.py:42-126](file://backend/app/api.py#L42-L126)
- [graph.py:20-34](file://backend/app/graph.py#L20-L34)
- [diagnostic_agent.py:409-503](file://backend/app/nodes/diagnostic_agent.py#L409-L503)
- [mcp_client.py:13-66](file://backend/app/tools/mcp_client.py#L13-L66)
- [server.py:6-22](file://mcp_server/server.py#L6-L22)
- [physician_review.py:4-18](file://backend/app/nodes/physician_review.py#L4-L18)
- [report_agent.py:22-63](file://backend/app/nodes/report_agent.py#L22-L63)

## Detailed Component Analysis

### Diagnostic Agent: Interactive Consultation and Symptom Analysis
The Diagnostic Agent manages a five-question interview, adaptive questioning, and post-interview analysis and recommendations.

Key responsibilities:
- Adaptive questioning: Generates context-aware questions based on previous user messages and question count.
- Symptom detection: Identifies symptom categories from user input.
- Disease profiling: Matches detected symptoms to predefined profiles and computes confidence scores.
- Recommendations: Produces personalized interim care recommendations based on disease type and symptoms.
- Interim care summary: Aggregates analysis into a structured summary for downstream reporting.
- MCP integration: Calls the MCP tool to retrieve guidelines and red flags for a given symptom.

```mermaid
flowchart TD
Start(["Start Diagnostic Agent"]) --> CheckCount{"Question Count < 5?"}
CheckCount --> |Yes| DetectSymptoms["Detect Symptoms in Last Message"]
DetectSymptoms --> GenQ["Generate Intelligent Question"]
GenQ --> UpdateQC["Increment Question Count"]
UpdateQC --> EndAsk(["Return Question"])
CheckCount --> |No| Analyze["Analyze Complete Case"]
Analyze --> DetectDisease["Detect Disease Type and Confidence"]
DetectDisease --> GenRec["Generate Personalized Recommendations"]
GenRec --> MCP["Call MCP Guidelines (async)"]
MCP --> Summarize["Summarize into Interim Care"]
Summarize --> End(["Return Recommendations + State Updates"])
```

**Diagram sources**
- [diagnostic_agent.py:14-60](file://backend/app/nodes/diagnostic_agent.py#L14-L60)
- [diagnostic_agent.py:61-142](file://backend/app/nodes/diagnostic_agent.py#L61-L142)
- [diagnostic_agent.py:144-197](file://backend/app/nodes/diagnostic_agent.py#L144-L197)
- [diagnostic_agent.py:199-283](file://backend/app/nodes/diagnostic_agent.py#L199-L283)
- [diagnostic_agent.py:409-503](file://backend/app/nodes/diagnostic_agent.py#L409-L503)

Conversation state management:
- Maintains question_count and messages.
- Updates interim_care, diagnostic_summary, symptoms_analysis, risk_factors, disease_type, and disease_confidence upon reaching the fifth question.

Response formatting:
- Uses AIMessage for agent responses.
- Returns structured updates to the workflow state for downstream consumption.

Risk assessment and care recommendations:
- Risk factors derived from user input (e.g., exposure, chronic conditions).
- Recommendations tailored to disease profiles and symptoms, with general advice appended.

Adaptive questioning strategies:
- First question: open-ended to collect main symptoms.
- Subsequent questions: target specific symptom characteristics based on detected categories.
- Fifth question: triggers analysis and recommendations.

Integration with MCP:
- Asks the MCP tool for guidelines and red flags relevant to the current symptom context.

**Section sources**
- [diagnostic_agent.py:14-60](file://backend/app/nodes/diagnostic_agent.py#L14-L60)
- [diagnostic_agent.py:61-142](file://backend/app/nodes/diagnostic_agent.py#L61-L142)
- [diagnostic_agent.py:144-197](file://backend/app/nodes/diagnostic_agent.py#L144-L197)
- [diagnostic_agent.py:199-283](file://backend/app/nodes/diagnostic_agent.py#L199-L283)
- [diagnostic_agent.py:409-503](file://backend/app/nodes/diagnostic_agent.py#L409-L503)

### MCP Protocol Integration
The MCP Client initializes a session with the MCP server and exposes an async tool to query guidelines. The server responds with curated guidance and red flags for a given symptom.

```mermaid
sequenceDiagram
participant Diag as "Diagnostic Agent"
participant MCPClient as "MCP Client"
participant MCP as "MCP Session"
participant Server as "MCP Server"
Diag->>MCPClient : async_mcp_call(symptom)
MCPClient->>MCP : call_tool("get_medical_guidelines", {symptom})
MCP->>Server : get_medical_guidelines(symptom)
Server-->>MCP : Guidelines and red flags
MCP-->>MCPClient : Content text
MCPClient-->>Diag : Guidelines content
```

**Diagram sources**
- [mcp_client.py:55-66](file://backend/app/tools/mcp_client.py#L55-L66)
- [server.py:6-22](file://mcp_server/server.py#L6-L22)

**Section sources**
- [mcp_client.py:13-66](file://backend/app/tools/mcp_client.py#L13-L66)
- [server.py:6-22](file://mcp_server/server.py#L6-L22)

### State Management and Conversation Context
The shared state schema defines fields for messages, routing decisions, and diagnostic outcomes. Nodes update and read from this state to maintain continuity across the workflow.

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
```

**Diagram sources**
- [state.py:5-21](file://backend/app/state.py#L5-L21)

**Section sources**
- [state.py:5-21](file://backend/app/state.py#L5-L21)

### Workflow Orchestration and Routing
The Supervisor node determines the next step based on state:
- Starts with diagnostic_agent when no messages exist.
- Routes to physician_review when question_count reaches five and interim_care is present.
- Routes to report_agent when physician_treatment is available.
- Loops back to diagnostic_agent otherwise.

```mermaid
flowchart TD
Start(["Supervisor"]) --> CheckMsgs{"Has messages?"}
CheckMsgs --> |No| GoDiag["Go to diagnostic_agent"]
CheckMsgs --> |Yes| CheckTx{"Has physician_treatment?"}
CheckTx --> |Yes| CheckFinal{"Has final_report?"}
CheckFinal --> |Yes| Finish["Finish"]
CheckFinal --> |No| GoReport["Go to report_agent"]
CheckTx --> |No| CheckQC{"question_count >= 5 and interim_care?"}
CheckQC --> |Yes| GoDoc["Go to physician_review"]
CheckQC --> |No| GoDiag
```

**Diagram sources**
- [supervisor.py:6-32](file://backend/app/nodes/supervisor.py#L6-L32)
- [graph.py:20-34](file://backend/app/graph.py#L20-L34)

**Section sources**
- [supervisor.py:6-32](file://backend/app/nodes/supervisor.py#L6-L32)
- [graph.py:1-52](file://backend/app/graph.py#L1-L52)

### Tools and Utilities
- ask_patient: A tool marker indicating the agent should ask a question; the actual interruption occurs in the graph logic.
- recommend_interim_care: Records interim care recommendations produced by the Diagnostic Agent.
- MCP guideline tool: Async tool exposing get_medical_guidelines via MCP.

**Section sources**
- [patient_tools.py:1-13](file://backend/app/tools/patient_tools.py#L1-L13)
- [care_tools.py:1-11](file://backend/app/tools/care_tools.py#L1-L11)
- [mcp_client.py:61-66](file://backend/app/tools/mcp_client.py#L61-L66)

### API Integration and Human-in-the-Loop
The FastAPI backend:
- Initializes the MCP client on startup and cleans it up on shutdown.
- Starts consultations with an initial case and runs the workflow until it pauses.
- Resumes consultations either for patient responses or physician treatments.
- Exposes endpoints to inspect the current state and retrieve the final report.

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "FastAPI"
participant Graph as "LangGraph"
participant Supervisor as "Supervisor"
participant Diag as "Diagnostic Agent"
participant Doc as "Physician Review"
participant Report as "Report Agent"
Client->>API : POST /sessions/start
API->>Graph : Run until pause
Graph-->>API : Paused state (waiting for input)
API-->>Client : thread_id and agent response
Client->>API : POST /consultation/resume (patient message)
API->>Graph : Update state with HumanMessage
Graph-->>API : Paused state (waiting for physician)
API-->>Client : Updated agent response
Client->>API : POST /consultation/resume (physician_treatment)
API->>Graph : Update state with physician_treatment
Graph-->>API : Paused state (ready for report)
API-->>Client : Updated agent response
Client->>API : GET /consultation/{thread_id}/report
API-->>Client : Final structured report
```

**Diagram sources**
- [api.py:42-126](file://backend/app/api.py#L42-L126)
- [graph.py:47-51](file://backend/app/graph.py#L47-L51)
- [physician_review.py:4-18](file://backend/app/nodes/physician_review.py#L4-L18)
- [report_agent.py:22-63](file://backend/app/nodes/report_agent.py#L22-L63)

**Section sources**
- [api.py:28-40](file://backend/app/api.py#L28-L40)
- [api.py:42-126](file://backend/app/api.py#L42-L126)

## Dependency Analysis
The Diagnostic Agent depends on:
- State schema for conversation context.
- Tools for asking questions and recommending interim care.
- MCP client for external medical guidelines.
- LangGraph nodes for orchestration and routing.

```mermaid
graph LR
Diag["Diagnostic Agent"] --> State["MedicalState"]
Diag --> Ask["ask_patient tool"]
Diag --> Care["recommend_interim_care tool"]
Diag --> MCP["get_medical_guidelines tool"]
Diag --> Graph["LangGraph Workflow"]
MCP --> MCPSrv["MCP Server"]
```

**Diagram sources**
- [diagnostic_agent.py:409-503](file://backend/app/nodes/diagnostic_agent.py#L409-L503)
- [state.py:5-21](file://backend/app/state.py#L5-L21)
- [patient_tools.py:1-13](file://backend/app/tools/patient_tools.py#L1-L13)
- [care_tools.py:1-11](file://backend/app/tools/care_tools.py#L1-L11)
- [mcp_client.py:61-66](file://backend/app/tools/mcp_client.py#L61-L66)
- [graph.py:1-52](file://backend/app/graph.py#L1-L52)

**Section sources**
- [diagnostic_agent.py:409-503](file://backend/app/nodes/diagnostic_agent.py#L409-L503)
- [graph.py:1-52](file://backend/app/graph.py#L1-L52)

## Performance Considerations
- Asynchronous MCP calls: Using async tools avoids blocking the main event loop and improves responsiveness.
- State updates: Minimizing unnecessary state writes reduces overhead in the workflow.
- Tool usage: Limiting MCP calls to relevant moments (e.g., when symptoms warrant guidance) prevents redundant network calls.
- Message parsing: Efficiently extracting the last user message and building summaries avoids repeated computations.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- MCP client not initialized: Ensure the MCP server path is correct and the client initializes on startup.
- Missing OPENAI_API_KEY: Required for LLM-based fallbacks; configure environment variables.
- Missing physician_treatment during resume: The API requires physician_treatment to resume from physician_review.
- Thread not found: Verify thread_id correctness when querying or updating state.
- No final report: The report is generated only after physician treatment is provided.

**Section sources**
- [api.py:28-40](file://backend/app/api.py#L28-L40)
- [api.py:80-86](file://backend/app/api.py#L80-L86)
- [api.py:127-154](file://backend/app/api.py#L127-L154)
- [api.py:156-167](file://backend/app/api.py#L156-L167)

## Conclusion
The Diagnostic Agent orchestrates a structured, adaptive consultation process, leveraging symptom detection, disease profiling, and MCP-integrated guidelines to produce personalized interim care recommendations. Its integration with LangGraph enables seamless handoffs to physician review and report generation, while the FastAPI backend provides a robust interface for human-in-the-loop workflows and stateful sessions.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Example Symptom Analysis Logic
- Symptom detection: Keywords mapped to symptom categories enable targeted questioning and recommendations.
- Disease profiling: Confidence scoring based on matched keywords and required symptoms helps prioritize likely conditions.
- Risk factor extraction: Presence of exposure or chronic condition indicators influences urgency and recommendations.

**Section sources**
- [diagnostic_agent.py:18-26](file://backend/app/nodes/diagnostic_agent.py#L18-L26)
- [diagnostic_agent.py:76-107](file://backend/app/nodes/diagnostic_agent.py#L76-L107)
- [diagnostic_agent.py:181-187](file://backend/app/nodes/diagnostic_agent.py#L181-L187)

### Risk Assessment Methodologies
- Keyword-based severity indicators (e.g., “very,” “severe”) flag potential urgency.
- Exposure and comorbidity mentions elevate risk classification.
- MCP red flags augment risk assessment with authoritative guidance.

**Section sources**
- [diagnostic_agent.py:177-187](file://backend/app/nodes/diagnostic_agent.py#L177-L187)
- [mcp_client.py:55-66](file://backend/app/tools/mcp_client.py#L55-L66)
- [server.py:14-21](file://mcp_server/server.py#L14-L21)

### Care Recommendations Examples
- Tailored to disease profiles (e.g., flu-like illness, gastroenteritis, migraine).
- General supportive measures (rest, hydration, monitoring) accompany specific interventions.
- Urgent signs prompt immediate medical attention.

**Section sources**
- [diagnostic_agent.py:209-283](file://backend/app/nodes/diagnostic_agent.py#L209-L283)

### Interim Care Summary Generation
- Summarizes detected symptoms, risk factors, disease type, and confidence.
- Provides a concise narrative for downstream physician review and report generation.

**Section sources**
- [diagnostic_agent.py:144-197](file://backend/app/nodes/diagnostic_agent.py#L144-L197)