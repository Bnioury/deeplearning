# Introduction and Purpose

<cite>
**Referenced Files in This Document**
- [README.md](file://README.md)
- [backend/app/graph.py](file://backend/app/graph.py)
- [backend/app/state.py](file://backend/app/state.py)
- [backend/app/nodes/supervisor.py](file://backend/app/nodes/supervisor.py)
- [backend/app/nodes/diagnostic_agent.py](file://backend/app/nodes/diagnostic_agent.py)
- [backend/app/nodes/physician_review.py](file://backend/app/nodes/physician_review.py)
- [backend/app/nodes/report_agent.py](file://backend/app/nodes/report_agent.py)
- [backend/app/api.py](file://backend/app/api.py)
- [frontend/app.py](file://frontend/app.py)
- [mcp_server/server.py](file://mcp_server/server.py)
- [backend/langgraph.json](file://backend/langgraph.json)
- [backend/requirements.txt](file://backend/requirements.txt)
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
This project is an educational exercise that implements a preliminary clinical orientation workflow using cutting-edge technologies. It serves as a learning platform for multi-agent systems, LangGraph orchestration, and healthcare AI applications. The system simulates a multi-agent diagnostic assistant that collects patient symptoms, provides interim care recommendations, and generates a structured medical report under human-in-the-loop supervision.

The academic purpose of this system is to demonstrate:
- How to design and implement multi-agent workflows using LangGraph
- Practical application of healthcare AI for symptom analysis and care recommendations
- Integration of external medical knowledge sources via MCP protocol
- Frontend-backend communication patterns for interactive medical consultations
- Human-in-the-loop intervention in AI-assisted healthcare workflows

**Section sources**
- [README.md:1-52](file://README.md#L1-L52)

## Project Structure
The system follows a modular architecture with clear separation of concerns across backend, frontend, and MCP server components:

```mermaid
graph TB
subgraph "Educational Platform"
A[Multi-Agent Medical Diagnostic System]
B[Learning Objectives]
C[Technology Stack]
end
subgraph "Backend Layer"
D[FastAPI Server]
E[LangGraph Orchestration]
F[Agent Nodes]
G[State Management]
end
subgraph "Frontend Layer"
H[Streamlit Interface]
I[User Interaction]
J[Real-time Updates]
end
subgraph "External Services"
K[MCP Medical Guidelines]
L[LLM Providers]
M[Tool Integrations]
end
A --> D
A --> H
A --> K
D --> E
E --> F
E --> G
F --> L
F --> M
H --> I
H --> J
K --> M
```

**Diagram sources**
- [backend/app/graph.py:1-52](file://backend/app/graph.py#L1-L52)
- [backend/app/api.py:1-168](file://backend/app/api.py#L1-L168)
- [frontend/app.py:1-270](file://frontend/app.py#L1-L270)
- [mcp_server/server.py:1-25](file://mcp_server/server.py#L1-L25)

The system is organized around three primary audiences:
- Students: Learning multi-agent system design and implementation
- Researchers: Exploring healthcare AI applications and workflow orchestration
- Developers: Understanding practical integration of LLMs, state management, and human-in-the-loop systems

**Section sources**
- [README.md:8-16](file://README.md#L8-L16)

## Core Components
The system consists of four primary agent nodes orchestrated through LangGraph:

### Supervisor Node
The supervisor acts as the workflow controller, making routing decisions based on conversation state and predefined business rules. It determines whether to continue questioning, request physician review, or generate reports.

### Diagnostic Agent
This agent performs symptom analysis, asks targeted questions, and provides interim care recommendations. It integrates with medical guidelines and maintains conversation context.

### Physician Review Node
A human-in-the-loop component that waits for physician input before proceeding to report generation. This ensures professional oversight in the workflow.

### Report Agent
Generates structured medical reports combining patient information, interim care recommendations, and physician treatment plans.

**Section sources**
- [backend/app/nodes/supervisor.py:1-32](file://backend/app/nodes/supervisor.py#L1-L32)
- [backend/app/nodes/diagnostic_agent.py:1-503](file://backend/app/nodes/diagnostic_agent.py#L1-L503)
- [backend/app/nodes/physician_review.py:1-18](file://backend/app/nodes/physician_review.py#L1-L18)
- [backend/app/nodes/report_agent.py:1-63](file://backend/app/nodes/report_agent.py#L1-L63)

## Architecture Overview
The system implements a stateful multi-agent workflow with clear separation between orchestration, agent execution, and user interaction:

```mermaid
sequenceDiagram
participant User as "Patient/User"
participant Frontend as "Streamlit Frontend"
participant API as "FastAPI Backend"
participant Graph as "LangGraph Orchestrator"
participant Supervisor as "Supervisor Node"
participant Diagnostic as "Diagnostic Agent"
participant Physician as "Physician Review"
participant Report as "Report Agent"
participant MCP as "MCP Server"
User->>Frontend : Start Consultation
Frontend->>API : POST /sessions/start
API->>Graph : Initialize State
Graph->>Supervisor : Route Decision
Supervisor->>Diagnostic : Start Questionnaire
Diagnostic->>MCP : Request Guidelines
MCP-->>Diagnostic : Medical Guidelines
Diagnostic->>User : Ask Symptom Questions
User->>Frontend : Provide Responses
Frontend->>API : POST /consultation/resume
API->>Graph : Update State
Graph->>Supervisor : Evaluate Progress
Supervisor->>Diagnostic : Continue/Complete
Diagnostic->>Supervisor : Request Review
Supervisor->>Physician : Wait for Input
Physician->>Frontend : Enter Treatment
Frontend->>API : POST /consultation/resume
API->>Graph : Update State
Graph->>Report : Generate Report
Report->>Frontend : Return Structured Report
Frontend-->>User : Display Results
```

**Diagram sources**
- [backend/app/api.py:42-125](file://backend/app/api.py#L42-L125)
- [backend/app/graph.py:9-52](file://backend/app/graph.py#L9-L52)
- [frontend/app.py:60-270](file://frontend/app.py#L60-L270)

The architecture emphasizes:
- State persistence and checkpointing for session continuity
- Asynchronous processing for responsive user experience
- Modular agent design for maintainability and extensibility
- Human-in-the-loop intervention for professional oversight

**Section sources**
- [backend/app/graph.py:1-52](file://backend/app/graph.py#L1-L52)
- [backend/app/state.py:1-21](file://backend/app/state.py#L1-L21)

## Detailed Component Analysis

### State Management System
The system uses a typed state dictionary to maintain conversation context across agent interactions. The state structure supports:
- Message history tracking
- Workflow progression indicators
- Clinical data collection (symptoms, risk factors)
- Treatment recommendations and final reports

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
class StateRouter {
+evaluate_state(state) string
+route_to_next(state) string
+check_completion(state) bool
}
MedicalState --> StateRouter : "used by"
```

**Diagram sources**
- [backend/app/state.py:5-21](file://backend/app/state.py#L5-L21)
- [backend/app/nodes/supervisor.py:6-32](file://backend/app/nodes/supervisor.py#L6-L32)

### Workflow Orchestration
The LangGraph implementation creates a directed acyclic workflow with conditional routing based on state evaluation:

```mermaid
flowchart TD
Start([Consultation Start]) --> Supervisor["Supervisor Evaluation"]
Supervisor --> HasMessages{"Has Messages?"}
HasMessages --> |No| Diagnostic["Diagnostic Agent"]
HasMessages --> |Yes| PhysicianExists{"Physician Treatment?"}
PhysicianExists --> |Yes| Report["Report Generation"]
PhysicianExists --> |No| QuestionCount{"Question Count >= 5?"}
QuestionCount --> |Yes & Interim Care| Physician["Physician Review"]
QuestionCount --> |No| Diagnostic
Physician --> Report
Report --> Finish([Workflow Complete])
```

**Diagram sources**
- [backend/app/graph.py:21-34](file://backend/app/graph.py#L21-L34)
- [backend/app/nodes/supervisor.py:6-32](file://backend/app/nodes/supervisor.py#L6-L32)

**Section sources**
- [backend/app/state.py:1-21](file://backend/app/state.py#L1-L21)
- [backend/app/graph.py:1-52](file://backend/app/graph.py#L1-L52)

## Dependency Analysis
The system relies on several key technologies and their interactions:

```mermaid
graph LR
subgraph "Core Dependencies"
A[LangGraph] --> B[State Management]
A --> C[Conditional Routing]
D[FastAPI] --> E[REST API]
F[Streamlit] --> G[Frontend UI]
end
subgraph "AI/ML Services"
H[LangChain OpenAI] --> I[Chat Models]
J[LangChain Google] --> K[Generative Models]
L[MCP Protocol] --> M[Medical Guidelines]
end
subgraph "External Tools"
N[Symptom Analysis] --> O[Pattern Matching]
P[Care Recommendations] --> Q[Rule-Based Logic]
R[Report Generation] --> S[Structured Output]
end
A --> H
A --> J
A --> L
E --> N
E --> P
E --> R
G --> E
```

**Diagram sources**
- [backend/requirements.txt:1-11](file://backend/requirements.txt#L1-L11)
- [backend/langgraph.json:1-8](file://backend/langgraph.json#L1-L8)

The dependency structure supports:
- Modular architecture allowing independent development and testing
- Technology agnostic design enabling provider switching
- Scalable integration points for additional medical knowledge sources

**Section sources**
- [backend/requirements.txt:1-11](file://backend/requirements.txt#L1-L11)
- [backend/langgraph.json:1-8](file://backend/langgraph.json#L1-L8)

## Performance Considerations
The system is designed for educational demonstration rather than production deployment. Key performance characteristics include:
- Asynchronous processing for responsive user interactions
- State checkpointing for session persistence
- Modular tool architecture for efficient resource utilization
- Frontend polling mechanisms for real-time updates

## Troubleshooting Guide
Common issues and solutions for the educational deployment:

### Environment Setup
- Ensure OPENAI_API_KEY is configured for diagnostic agent functionality
- Verify MCP server availability for medical guideline integration
- Check port availability (default 8000 for backend, 8501 for frontend)

### API Communication
- Confirm backend health check responds with status "ok"
- Verify thread_id persistence across consultation sessions
- Monitor timeout configurations for long-running operations

### Frontend Issues
- Validate API_URL environment variable points to running backend
- Check network connectivity between frontend and backend services
- Ensure proper session state management for multi-screen workflows

**Section sources**
- [README.md:13-52](file://README.md#L13-L52)
- [frontend/app.py:17-41](file://frontend/app.py#L17-L41)

## Conclusion
This Multi-Agent Medical Diagnostic System represents a comprehensive educational platform that demonstrates modern approaches to healthcare AI implementation. Through its modular architecture, the system provides students, researchers, and developers with hands-on experience in:

- Multi-agent system design and orchestration using LangGraph
- Healthcare workflow automation and clinical decision support
- Human-in-the-loop intervention in AI-assisted medical scenarios
- Integration of external knowledge sources via MCP protocol
- Full-stack application development combining backend APIs, frontend interfaces, and stateful workflows

The academic focus ensures that learners understand both the technical implementation and the responsible use of AI in healthcare contexts, while maintaining clear distinctions between educational demonstrations and clinical practice.