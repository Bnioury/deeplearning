# System Architecture Overview

<cite>
**Referenced Files in This Document**
- [README.md](file://README.md)
- [backend/app/api.py](file://backend/app/api.py)
- [backend/app/graph.py](file://backend/app/graph.py)
- [backend/app/state.py](file://backend/app/state.py)
- [backend/app/nodes/supervisor.py](file://backend/app/nodes/supervisor.py)
- [backend/app/nodes/diagnostic_agent.py](file://backend/app/nodes/diagnostic_agent.py)
- [backend/app/nodes/physician_review.py](file://backend/app/nodes/physician_review.py)
- [backend/app/nodes/report_agent.py](file://backend/app/nodes/report_agent.py)
- [backend/app/tools/mcp_client.py](file://backend/app/tools/mcp_client.py)
- [backend/app/tools/care_tools.py](file://backend/app/tools/care_tools.py)
- [backend/app/tools/patient_tools.py](file://backend/app/tools/patient_tools.py)
- [frontend/app.py](file://frontend/app.py)
- [mcp_server/server.py](file://mcp_server/server.py)
- [backend/langgraph.json](file://backend/langgraph.json)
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
This document presents the architecture overview of the Multi-Agent Medical Diagnostic System. The system follows a three-tier architecture:
- Frontend: Streamlit-based interactive UI for patient interactions and reporting
- Backend: FastAPI REST API powered by LangGraph workflow orchestration
- External Service: MCP medical guidelines server providing evidence-based recommendations

The backend implements a four-agent workflow (Supervisor, Diagnostic, PhysicianReview, Report) orchestrated via LangGraph, with state management using TypedDict structures and memory checkpoints. The system integrates LangChain tools and an MCP protocol server for medical knowledge.

## Project Structure
The repository is organized into three primary areas:
- backend: FastAPI application with LangGraph workflow, nodes, tools, and state management
- frontend: Streamlit application for user interaction
- mcp_server: Medical guidelines server implementing the MCP protocol

```mermaid
graph TB
subgraph "Frontend"
FE["Streamlit App<br/>frontend/app.py"]
end
subgraph "Backend"
API["FastAPI Server<br/>backend/app/api.py"]
LG["LangGraph Workflow<br/>backend/app/graph.py"]
ST["State Schema<br/>backend/app/state.py"]
SUP["Supervisor Node<br/>backend/app/nodes/supervisor.py"]
DIAG["Diagnostic Agent<br/>backend/app/nodes/diagnostic_agent.py"]
PHX["Physician Review Node<br/>backend/app/nodes/physician_review.py"]
REP["Report Agent<br/>backend/app/nodes/report_agent.py"]
MCP["MCP Client<br/>backend/app/tools/mcp_client.py"]
CARE["Care Tools<br/>backend/app/tools/care_tools.py"]
PAT["Patient Tools<br/>backend/app/tools/patient_tools.py"]
end
subgraph "External Services"
MCPS["MCP Server<br/>mcp_server/server.py"]
end
FE --> API
API --> LG
LG --> ST
LG --> SUP
LG --> DIAG
LG --> PHX
LG --> REP
DIAG --> MCP
DIAG --> CARE
DIAG --> PAT
MCP --> MCPS
```

**Diagram sources**
- [backend/app/api.py:1-168](file://backend/app/api.py#L1-L168)
- [backend/app/graph.py:1-52](file://backend/app/graph.py#L1-L52)
- [backend/app/state.py:1-21](file://backend/app/state.py#L1-L21)
- [backend/app/nodes/supervisor.py:1-32](file://backend/app/nodes/supervisor.py#L1-L32)
- [backend/app/nodes/diagnostic_agent.py:1-503](file://backend/app/nodes/diagnostic_agent.py#L1-L503)
- [backend/app/nodes/physician_review.py:1-18](file://backend/app/nodes/physician_review.py#L1-L18)
- [backend/app/nodes/report_agent.py:1-63](file://backend/app/nodes/report_agent.py#L1-L63)
- [backend/app/tools/mcp_client.py:1-66](file://backend/app/tools/mcp_client.py#L1-L66)
- [backend/app/tools/care_tools.py:1-11](file://backend/app/tools/care_tools.py#L1-L11)
- [backend/app/tools/patient_tools.py:1-13](file://backend/app/tools/patient_tools.py#L1-L13)
- [mcp_server/server.py:1-25](file://mcp_server/server.py#L1-L25)

**Section sources**
- [README.md:1-52](file://README.md#L1-L52)
- [backend/langgraph.json:1-8](file://backend/langgraph.json#L1-L8)

## Core Components
The system comprises four specialized agents orchestrated by a supervisor:
- Supervisor: Routes workflow execution based on state conditions
- Diagnostic Agent: Asks targeted questions, analyzes symptoms, and recommends interim care
- PhysicianReview: Human-in-the-loop node for physician validation and treatment
- ReportAgent: Generates structured final medical reports

State management uses TypedDict structures with LangGraph memory checkpoints for persistence and interruptions.

**Section sources**
- [backend/app/nodes/supervisor.py:6-32](file://backend/app/nodes/supervisor.py#L6-L32)
- [backend/app/nodes/diagnostic_agent.py:409-503](file://backend/app/nodes/diagnostic_agent.py#L409-L503)
- [backend/app/nodes/physician_review.py:4-18](file://backend/app/nodes/physician_review.py#L4-L18)
- [backend/app/nodes/report_agent.py:22-63](file://backend/app/nodes/report_agent.py#L22-L63)
- [backend/app/state.py:5-21](file://backend/app/state.py#L5-L21)

## Architecture Overview
The system implements a three-tier architecture with clear separation of concerns:

```mermaid
graph TB
subgraph "Presentation Layer"
UI["Streamlit UI<br/>frontend/app.py"]
end
subgraph "Application Layer"
API["FastAPI REST API<br/>backend/app/api.py"]
WORKFLOW["LangGraph Workflow<br/>backend/app/graph.py"]
STATE["TypedDict State<br/>backend/app/state.py"]
end
subgraph "Domain Layer"
AGENTS["Four Specialized Agents<br/>Supervisor/Diagnostic/Physician/Report"]
TOOLS["LangChain Tools<br/>MCP Client, Care Tools, Patient Tools"]
end
subgraph "External Services"
MCP["MCP Medical Guidelines Server<br/>mcp_server/server.py"]
end
UI --> API
API --> WORKFLOW
WORKFLOW --> STATE
WORKFLOW --> AGENTS
AGENTS --> TOOLS
TOOLS --> MCP
```

**Diagram sources**
- [frontend/app.py:1-270](file://frontend/app.py#L1-L270)
- [backend/app/api.py:14-168](file://backend/app/api.py#L14-L168)
- [backend/app/graph.py:1-52](file://backend/app/graph.py#L1-L52)
- [backend/app/state.py:1-21](file://backend/app/state.py#L1-L21)
- [mcp_server/server.py:1-25](file://mcp_server/server.py#L1-L25)

### Three-Tier Architecture Details
- **Presentation Tier**: Streamlit provides a conversational interface with retry logic, error handling, and multi-screen UX
- **Application Tier**: FastAPI handles HTTP requests, manages workflow sessions, and coordinates agent interactions
- **Domain Tier**: LangGraph orchestrates agent workflows with state persistence and human-in-the-loop capabilities

### LangGraph Workflow Orchestration
The workflow follows a supervisor-driven pattern:
1. Supervisor determines next agent based on state conditions
2. Diagnostic agent asks up to 5 questions and generates interim care
3. PhysicianReview node awaits human validation
4. ReportAgent generates final structured report

```mermaid
sequenceDiagram
participant Client as "Streamlit UI"
participant API as "FastAPI API"
participant Graph as "LangGraph"
participant Supervisor as "Supervisor Node"
participant Diagnostic as "Diagnostic Agent"
participant Physician as "Physician Review"
participant Report as "Report Agent"
participant MCP as "MCP Server"
Client->>API : POST /sessions/start
API->>Graph : Initialize workflow
Graph->>Supervisor : Route to diagnostic_agent
Supervisor->>Diagnostic : Start questioning
Diagnostic->>MCP : Request medical guidelines
MCP-->>Diagnostic : Guidelines response
Diagnostic-->>Client : Ask patient question
Client->>API : POST /consultation/resume (patient reply)
API->>Graph : Update state with response
Graph->>Supervisor : Route based on state
Supervisor->>Diagnostic : Continue questioning
Diagnostic-->>Client : Interim care recommendation
Client->>API : POST /consultation/resume (physician treatment)
API->>Graph : Update state with treatment
Graph->>Supervisor : Route to physician_review
Supervisor->>Physician : Human-in-the-loop
Physician-->>Client : Acknowledge treatment
Graph->>Supervisor : Route to report_agent
Supervisor->>Report : Generate final report
Report-->>Client : Structured medical report
```

**Diagram sources**
- [backend/app/api.py:42-125](file://backend/app/api.py#L42-L125)
- [backend/app/graph.py:21-34](file://backend/app/graph.py#L21-L34)
- [backend/app/nodes/diagnostic_agent.py:409-503](file://backend/app/nodes/diagnostic_agent.py#L409-L503)
- [backend/app/nodes/physician_review.py:4-18](file://backend/app/nodes/physician_review.py#L4-L18)
- [backend/app/nodes/report_agent.py:22-63](file://backend/app/nodes/report_agent.py#L22-L63)
- [mcp_server/server.py:6-21](file://mcp_server/server.py#L6-L21)

### State Management System
The system uses TypedDict structures for type-safe state management:
- messages: Annotated list with message addition semantics
- next: Literal routing values (diagnostic_agent, physician_review, report_agent, FINISH)
- question_count: Integer counter for patient interaction rounds
- interim_care: String containing temporary care recommendations
- diagnostic_summary: String summary of case analysis
- physician_treatment: String containing physician's validated treatment
- final_report: String containing structured medical report
- symptoms_analysis: List of detected symptoms
- risk_factors: List of identified risk factors
- disease_type: String identifying probable disease
- disease_confidence: Float confidence score

Memory checkpoints enable persistent state across workflow interruptions and resumptions.

**Section sources**
- [backend/app/state.py:5-21](file://backend/app/state.py#L5-L21)
- [backend/app/graph.py:44-51](file://backend/app/graph.py#L44-L51)

### Component Interaction Diagrams
The system maintains clear boundaries between components:

```mermaid
graph LR
subgraph "Frontend-Backend Boundary"
FE["Streamlit Frontend<br/>frontend/app.py"]
API["FastAPI Backend<br/>backend/app/api.py"]
end
subgraph "Backend-Workflow Boundary"
API
LG["LangGraph Engine<br/>backend/app/graph.py"]
end
subgraph "Workflow-Agent Boundaries"
LG
SUP["Supervisor<br/>nodes/supervisor.py"]
DIAG["Diagnostic<br/>nodes/diagnostic_agent.py"]
PHX["Physician Review<br/>nodes/physician_review.py"]
REP["Report<br/>nodes/report_agent.py"]
end
subgraph "Agent-Tool Boundaries"
DIAG
MCP["MCP Client<br/>tools/mcp_client.py"]
CARE["Care Tools<br/>tools/care_tools.py"]
PAT["Patient Tools<br/>tools/patient_tools.py"]
end
subgraph "Tool-External Boundaries"
MCP
MCPS["MCP Server<br/>mcp_server/server.py"]
end
FE --> API
API --> LG
LG --> SUP
LG --> DIAG
LG --> PHX
LG --> REP
DIAG --> MCP
DIAG --> CARE
DIAG --> PAT
MCP --> MCPS
```

**Diagram sources**
- [frontend/app.py:17-41](file://frontend/app.py#L17-L41)
- [backend/app/api.py:28-40](file://backend/app/api.py#L28-L40)
- [backend/app/graph.py:1-52](file://backend/app/graph.py#L1-L52)
- [backend/app/tools/mcp_client.py:13-27](file://backend/app/tools/mcp_client.py#L13-L27)
- [mcp_server/server.py:1-25](file://mcp_server/server.py#L1-L25)

## Detailed Component Analysis

### Supervisor Node
The supervisor implements rule-based routing logic:
- Initial state: routes to diagnostic_agent when no messages exist
- Question threshold: routes to physician_review after 5 questions and interim care
- Physician treatment: routes to report_agent upon treatment validation
- Default loop: returns to diagnostic_agent for continued questioning

```mermaid
flowchart TD
Start(["Supervisor Evaluation"]) --> CheckMessages{"Has Messages?"}
CheckMessages --> |No| RouteDiag["Route to Diagnostic Agent"]
CheckMessages --> |Yes| CheckTreatment{"Physician Treatment?"}
CheckTreatment --> |Yes| CheckReport{"Final Report Generated?"}
CheckReport --> |Yes| Finish["Route to FINISH"]
CheckReport --> |No| RouteReport["Route to Report Agent"]
CheckTreatment --> |No| CheckQuestions{"Question Count >= 5?"}
CheckQuestions --> |Yes| CheckInterim{"Interim Care Available?"}
CheckInterim --> |Yes| RoutePhysician["Route to Physician Review"]
CheckInterim --> |No| RouteDiag
CheckQuestions --> |No| RouteDiag
```

**Diagram sources**
- [backend/app/nodes/supervisor.py:6-32](file://backend/app/nodes/supervisor.py#L6-L32)

**Section sources**
- [backend/app/nodes/supervisor.py:6-32](file://backend/app/nodes/supervisor.py#L6-L32)

### Diagnostic Agent
The diagnostic agent combines rule-based questioning with tool-assisted analysis:
- Intelligent question generation based on symptom detection
- Symptom analysis and disease probability calculation
- Personalized care recommendations
- Medical guidelines integration via MCP

Key capabilities include:
- Symptom keyword detection across multiple languages
- Disease profile matching with confidence scoring
- Structured recommendation generation
- Tool orchestration for patient questions and interim care

**Section sources**
- [backend/app/nodes/diagnostic_agent.py:14-142](file://backend/app/nodes/diagnostic_agent.py#L14-L142)
- [backend/app/nodes/diagnostic_agent.py:409-503](file://backend/app/nodes/diagnostic_agent.py#L409-L503)

### MCP Medical Guidelines Integration
The MCP client provides asynchronous tool integration:
- Dynamic server initialization with stdio transport
- Structured tool wrapping for LangChain compatibility
- Error handling and session lifecycle management
- Protocol compliance with FastMCP server

**Section sources**
- [backend/app/tools/mcp_client.py:13-66](file://backend/app/tools/mcp_client.py#L13-L66)
- [mcp_server/server.py:6-21](file://mcp_server/server.py#L6-L21)

### Frontend-Backend Data Flow
The Streamlit frontend manages multi-stage consultation:
- Health check and API connectivity verification
- Session initialization with UUID thread management
- Real-time conversation display with retry logic
- Human-in-the-loop integration for physician validation
- Structured report presentation

**Section sources**
- [frontend/app.py:17-41](file://frontend/app.py#L17-L41)
- [frontend/app.py:110-177](file://frontend/app.py#L110-L177)
- [frontend/app.py:178-230](file://frontend/app.py#L178-L230)
- [frontend/app.py:231-270](file://frontend/app.py#L231-L270)

## Dependency Analysis
The system exhibits clean architectural boundaries with minimal coupling:

```mermaid
graph TB
subgraph "External Dependencies"
FASTAPI["FastAPI"]
LANGGRAPH["LangGraph"]
LANGCHAIN["LangChain"]
STREAMLIT["Streamlit"]
MCP["MCP Protocol"]
end
subgraph "Internal Modules"
API["API Layer"]
GRAPH["Graph Engine"]
NODES["Agent Nodes"]
TOOLS["Utility Tools"]
STATE["State Management"]
end
API --> FASTAPI
API --> LANGGRAPH
GRAPH --> LANGGRAPH
GRAPH --> STATE
NODES --> LANGCHAIN
NODES --> MCP
TOOLS --> LANGCHAIN
TOOLS --> MCP
```

**Diagram sources**
- [backend/app/api.py:1-168](file://backend/app/api.py#L1-L168)
- [backend/app/graph.py:1-52](file://backend/app/graph.py#L1-L52)
- [backend/app/nodes/diagnostic_agent.py:1-503](file://backend/app/nodes/diagnostic_agent.py#L1-L503)

### Technology Stack Integration
The system integrates multiple technologies through well-defined interfaces:
- LangGraph orchestrates workflow execution with memory checkpoints
- LangChain provides tool abstraction and LLM integration
- FastAPI offers REST API capabilities with Pydantic validation
- Streamlit delivers interactive user experience
- MCP protocol enables external medical knowledge integration

**Section sources**
- [backend/app/api.py:1-168](file://backend/app/api.py#L1-L168)
- [backend/app/graph.py:1-52](file://backend/app/graph.py#L1-L52)
- [frontend/app.py:1-270](file://frontend/app.py#L1-L270)

## Performance Considerations
- Memory checkpoints provide efficient state persistence without database overhead
- Asynchronous MCP calls prevent blocking during external service communication
- Tool-based architecture enables selective agent execution and reduced LLM usage
- Frontend retry logic improves user experience under network variability
- Modular design allows independent scaling of components

## Troubleshooting Guide
Common issues and resolutions:
- API connectivity: Verify backend health endpoint responds before frontend initialization
- MCP server: Ensure server script path resolution and proper environment configuration
- Session management: Check thread_id persistence and UUID generation
- State synchronization: Monitor checkpoint consistency during interruptions
- Tool availability: Validate MCP client initialization and tool registration

**Section sources**
- [frontend/app.py:17-41](file://frontend/app.py#L17-L41)
- [backend/app/api.py:28-40](file://backend/app/api.py#L28-L40)
- [backend/app/tools/mcp_client.py:13-27](file://backend/app/tools/mcp_client.py#L13-L27)

## Conclusion
The Multi-Agent Medical Diagnostic System demonstrates a robust three-tier architecture with clear separation of concerns. The LangGraph-based workflow orchestration provides flexible, stateful agent coordination with human-in-the-loop capabilities. The TypedDict state management ensures type safety while maintaining flexibility for evolving requirements. The MCP integration exemplifies modular design principles, enabling external knowledge sources without tight coupling. This architecture balances modularity, maintainability, and extensibility while meeting the clinical workflow requirements for preliminary medical orientation.