# Technology Stack

<cite>
**Referenced Files in This Document**
- [README.md](file://README.md)
- [backend/requirements.txt](file://backend/requirements.txt)
- [frontend/requirements.txt](file://frontend/requirements.txt)
- [mcp_server/requirements.txt](file://mcp_server/requirements.txt)
- [backend/app/api.py](file://backend/app/api.py)
- [backend/app/graph.py](file://backend/app/graph.py)
- [backend/app/state.py](file://backend/app/state.py)
- [backend/app/nodes/supervisor.py](file://backend/app/nodes/supervisor.py)
- [backend/app/tools/mcp_client.py](file://backend/app/tools/mcp_client.py)
- [frontend/app.py](file://frontend/app.py)
- [mcp_server/server.py](file://mcp_server/server.py)
- [backend/langgraph.json](file://backend/langgraph.json)
</cite>

## Table of Contents
1. [Introduction](#introduction)
2. [Project Structure](#project-structure)
3. [Core Technologies](#core-technologies)
4. [Architecture Overview](#architecture-overview)
5. [Detailed Component Analysis](#detailed-component-analysis)
6. [Dependency Management](#dependency-management)
7. [Installation and Environment Setup](#installation-and-environment-setup)
8. [Modular Architecture](#modular-architecture)
9. [Technology Rationale for Medical AI](#technology-rationale-for-medical-ai)
10. [Compatibility and Version Considerations](#compatibility-and-version-considerations)
11. [Performance Considerations](#performance-considerations)
12. [Troubleshooting Guide](#troubleshooting-guide)
13. [Conclusion](#conclusion)

## Introduction
This document describes the technology stack powering the Multi-Agent Medical Diagnostic System. The system integrates Python-based backend services, workflow orchestration, a Streamlit-based frontend, and the MCP protocol for standardized medical guidelines integration. It emphasizes modularity, independent component development, and practical deployment considerations tailored for medical AI applications.

## Project Structure
The repository is organized into three primary modules:
- Backend: FastAPI application with LangGraph workflow orchestration and LangChain integrations
- Frontend: Streamlit application for user interaction
- MCP Server: Standalone service exposing medical guidelines via the MCP protocol

```mermaid
graph TB
subgraph "Backend"
API["FastAPI app<br/>/api.py"]
Graph["LangGraph workflow<br/>/graph.py"]
State["State model<br/>/state.py"]
Supervisor["Supervisor node<br/>/nodes/supervisor.py"]
MCPClient["MCP client<br/>/tools/mcp_client.py"]
end
subgraph "Frontend"
Streamlit["Streamlit app<br/>/app.py"]
end
subgraph "MCP Server"
MCPServer["MCP server<br/>/server.py"]
end
Streamlit --> API
API --> Graph
Graph --> Supervisor
Supervisor --> MCPClient
MCPClient --> MCPServer
```

**Diagram sources**
- [backend/app/api.py:1-168](file://backend/app/api.py#L1-L168)
- [backend/app/graph.py:1-52](file://backend/app/graph.py#L1-L52)
- [backend/app/state.py:1-21](file://backend/app/state.py#L1-L21)
- [backend/app/nodes/supervisor.py:1-32](file://backend/app/nodes/supervisor.py#L1-L32)
- [backend/app/tools/mcp_client.py:1-66](file://backend/app/tools/mcp_client.py#L1-L66)
- [frontend/app.py:1-270](file://frontend/app.py#L1-L270)
- [mcp_server/server.py:1-25](file://mcp_server/server.py#L1-L25)

**Section sources**
- [README.md:8-11](file://README.md#L8-L11)

## Core Technologies
The system is built around four core technologies:

- Python 3.10+: The runtime environment for all components, ensuring modern language features and compatibility with contemporary libraries.
- FastAPI: Asynchronous web framework for building robust APIs with automatic OpenAPI documentation and excellent performance.
- LangGraph: Workflow orchestration engine enabling multi-agent collaboration with stateful, interruptible execution.
- Streamlit: Rapidly build interactive medical UIs with minimal code.
- MCP Protocol: Standardized protocol for integrating external knowledge and guidelines into the diagnostic workflow.

Benefits for medical AI applications:
- FastAPI enables scalable, production-ready APIs with strong type safety and async support.
- LangGraph provides deterministic, inspectable workflows suitable for clinical decision support.
- Streamlit offers intuitive, reproducible dashboards ideal for healthcare professionals and patients.
- MCP ensures standardized, auditable integration of evidence-based guidelines.

**Section sources**
- [README.md:13-16](file://README.md#L13-L16)
- [backend/requirements.txt:1-11](file://backend/requirements.txt#L1-L11)
- [frontend/requirements.txt:1-4](file://frontend/requirements.txt#L1-L4)
- [mcp_server/requirements.txt:1-3](file://mcp_server/requirements.txt#L1-L3)

## Architecture Overview
The system follows a distributed, modular architecture:
- Backend FastAPI exposes REST endpoints for session lifecycle management and consultation state inspection.
- LangGraph orchestrates a multi-agent workflow with a supervisor routing decisions, a diagnostic agent collecting information, a physician review stage, and a report agent generating structured reports.
- Streamlit frontend provides a guided user experience with retry logic, timeouts, and clear state transitions.
- MCP server delivers standardized medical guidelines and red flags, integrated via an MCP client within the diagnostic agent.

```mermaid
sequenceDiagram
participant User as "User"
participant Streamlit as "Streamlit Frontend"
participant API as "FastAPI Backend"
participant Graph as "LangGraph Workflow"
participant Agent as "Diagnostic Agent"
participant MCP as "MCP Server"
User->>Streamlit : Start consultation
Streamlit->>API : POST /sessions/start
API->>Graph : Run workflow with initial case
Graph->>Agent : Collect patient information
Agent->>MCP : Request guidelines for symptom
MCP-->>Agent : Guidelines and red flags
Agent-->>Graph : Updated state with collected data
Graph-->>API : Intermediate state
API-->>Streamlit : AI response and next steps
User->>Streamlit : Provide answers or physician input
Streamlit->>API : POST /consultation/resume
API->>Graph : Continue workflow
Graph-->>API : Final report when ready
API-->>Streamlit : Report retrieval endpoint
```

**Diagram sources**
- [backend/app/api.py:42-125](file://backend/app/api.py#L42-L125)
- [backend/app/graph.py:8-52](file://backend/app/graph.py#L8-L52)
- [backend/app/nodes/supervisor.py:6-31](file://backend/app/nodes/supervisor.py#L6-L31)
- [backend/app/tools/mcp_client.py:13-66](file://backend/app/tools/mcp_client.py#L13-L66)
- [mcp_server/server.py:6-22](file://mcp_server/server.py#L6-L22)
- [frontend/app.py:68-177](file://frontend/app.py#L68-L177)

## Detailed Component Analysis

### Backend API Layer (FastAPI)
The backend API manages session lifecycle and consultation state:
- Health check endpoint for readiness verification
- Session start and resume endpoints with robust error handling
- Real-time state inspection and report retrieval
- Automatic MCP client initialization and cleanup during application events

Key capabilities:
- Asynchronous streaming of workflow updates
- Type-safe request/response models using Pydantic
- Integration with LangGraph for stateful orchestration
- Optional MCP integration for evidence-based guidance

**Section sources**
- [backend/app/api.py:1-168](file://backend/app/api.py#L1-L168)

### LangGraph Workflow Orchestration
The workflow defines a state machine with four nodes:
- Supervisor: Rule-based routing based on state conditions
- Diagnostic Agent: Information gathering and interim care synthesis
- Physician Review: Human-in-the-loop intervention
- Report Agent: Structured report generation

```mermaid
flowchart TD
Start(["Workflow Start"]) --> Supervisor["Supervisor Node"]
Supervisor --> |Next: diagnostic_agent| Diagnostic["Diagnostic Agent"]
Supervisor --> |Next: physician_review| Physician["Physician Review"]
Supervisor --> |Next: report_agent| Report["Report Agent"]
Supervisor --> |Next: FINISH| End(["Finish"])
Diagnostic --> Supervisor
Physician --> Supervisor
Report --> Supervisor
```

**Diagram sources**
- [backend/app/graph.py:8-52](file://backend/app/graph.py#L8-L52)
- [backend/app/nodes/supervisor.py:6-31](file://backend/app/nodes/supervisor.py#L6-L31)

**Section sources**
- [backend/app/graph.py:1-52](file://backend/app/graph.py#L1-L52)
- [backend/app/state.py:1-21](file://backend/app/state.py#L1-L21)

### MCP Protocol Integration
The MCP client establishes a persistent connection to the MCP server:
- Asynchronous initialization and cleanup
- Structured tool definition for guideline retrieval
- Integration with LangGraph tools for evidence-based prompts

```mermaid
sequenceDiagram
participant API as "FastAPI Startup"
participant Client as "MCP Client"
participant Server as "MCP Server"
API->>Client : init_mcp_client(server_script_path)
Client->>Server : Spawn stdio transport and initialize session
Server-->>Client : Session ready
Client-->>API : Initialization complete
```

**Diagram sources**
- [backend/app/api.py:28-40](file://backend/app/api.py#L28-L40)
- [backend/app/tools/mcp_client.py:13-27](file://backend/app/tools/mcp_client.py#L13-L27)
- [mcp_server/server.py:23-25](file://mcp_server/server.py#L23-L25)

**Section sources**
- [backend/app/tools/mcp_client.py:1-66](file://backend/app/tools/mcp_client.py#L1-L66)
- [mcp_server/server.py:1-25](file://mcp_server/server.py#L1-L25)

### Frontend (Streamlit)
The Streamlit application provides:
- Health check connectivity to the backend
- Guided consultation screens with clear state transitions
- Robust retry logic and timeout handling
- Structured display of messages and reports

```mermaid
flowchart TD
Home["Home Screen"] --> Start["Start Consultation"]
Start --> Active["Active Consultation"]
Active --> PhysicianReview["Physician Review"]
PhysicianReview --> Report["Final Report"]
```

**Diagram sources**
- [frontend/app.py:43-270](file://frontend/app.py#L43-L270)

**Section sources**
- [frontend/app.py:1-270](file://frontend/app.py#L1-L270)

## Dependency Management
Each module maintains its own requirements file, enabling independent development and deployment:

- Backend dependencies include LangGraph, LangChain integrations, FastAPI, Uvicorn, Pydantic, MCP, HTTPX, and python-dotenv.
- Frontend dependencies include Streamlit, Requests, and python-dotenv.
- MCP server depends on the MCP library and Pydantic.

Version requirements:
- Python 3.10+ is required across all components.
- Specific versions are not pinned in the requirements files, allowing flexibility while maintaining compatibility with the documented features.

```mermaid
graph LR
Backend["Backend Requirements<br/>backend/requirements.txt"] --> LangGraph["LangGraph"]
Backend --> FastAPI["FastAPI"]
Backend --> LangChain["LangChain Integrations"]
Backend --> MCPDep["MCP"]
Backend --> Pydantic["Pydantic"]
Frontend["Frontend Requirements<br/>frontend/requirements.txt"] --> Streamlit["Streamlit"]
Frontend --> Requests["Requests"]
MCP["MCP Server Requirements<br/>mcp_server/requirements.txt"] --> MCPDep
MCP --> Pydantic
```

**Diagram sources**
- [backend/requirements.txt:1-11](file://backend/requirements.txt#L1-L11)
- [frontend/requirements.txt:1-4](file://frontend/requirements.txt#L1-L4)
- [mcp_server/requirements.txt:1-3](file://mcp_server/requirements.txt#L1-L3)

**Section sources**
- [backend/requirements.txt:1-11](file://backend/requirements.txt#L1-L11)
- [frontend/requirements.txt:1-4](file://frontend/requirements.txt#L1-L4)
- [mcp_server/requirements.txt:1-3](file://mcp_server/requirements.txt#L1-L3)

## Installation and Environment Setup
Prerequisites:
- Python 3.10 or newer
- OpenAI API key configured in environment variables

Environment setup:
- Backend: Install dependencies and run with Uvicorn on port 8000
- Frontend: Install dependencies and run Streamlit
- MCP Server: Install dependencies and run the server script

LangGraph Studio integration:
- The backend includes a langgraph.json configuration for reading the workflow graph and environment variables.

**Section sources**
- [README.md:13-16](file://README.md#L13-L16)
- [README.md:17-45](file://README.md#L17-L45)
- [README.md:47-52](file://README.md#L47-L52)
- [backend/langgraph.json:1-8](file://backend/langgraph.json#L1-L8)

## Modular Architecture
The system is designed for independent development and deployment:
- Backend: Self-contained FastAPI application with LangGraph workflow and MCP integration
- Frontend: Standalone Streamlit application communicating via HTTP
- MCP Server: Independent service providing standardized guidelines

This modularity enables:
- Independent scaling of components
- Separate development cycles for UI, backend, and guidelines servers
- Easy replacement or extension of individual modules

**Section sources**
- [README.md:8-11](file://README.md#L8-L11)
- [backend/app/api.py:28-40](file://backend/app/api.py#L28-L40)
- [frontend/app.py:12-15](file://frontend/app.py#L12-L15)

## Technology Rationale for Medical AI
- Python 3.10+: Modern language with excellent async support and ecosystem maturity
- FastAPI: High-performance, type-safe APIs with automatic documentation
- LangGraph: Deterministic, inspectable workflows essential for clinical auditability
- Streamlit: Minimal-code UI suitable for rapid iteration and stakeholder feedback
- MCP: Standardized protocol for integrating evidence-based guidelines with audit trails

These choices balance developer productivity, system reliability, and clinical safety requirements.

## Compatibility and Version Considerations
- Python 3.10+ is required for all components
- LangGraph and LangChain versions should be compatible with the installed Python version
- FastAPI and Uvicorn versions should remain compatible with the Python runtime
- Streamlit should be compatible with the Python version and network libraries
- MCP protocol requires consistent client and server implementations

**Section sources**
- [README.md:13-16](file://README.md#L13-L16)
- [backend/requirements.txt:1-11](file://backend/requirements.txt#L1-L11)
- [frontend/requirements.txt:1-4](file://frontend/requirements.txt#L1-L4)
- [mcp_server/requirements.txt:1-3](file://mcp_server/requirements.txt#L1-L3)

## Performance Considerations
- Asynchronous processing in FastAPI and LangGraph reduces latency under concurrent load
- Streamlit frontend is lightweight and responsive for typical medical use cases
- MCP client uses persistent sessions to minimize overhead
- Network timeouts and retries in the frontend improve resilience

## Troubleshooting Guide
Common issues and resolutions:
- Backend not reachable: Verify Uvicorn is running on the expected port and environment variables are set
- Frontend connection failures: Confirm API_URL environment variable and backend availability
- MCP integration errors: Ensure the MCP server script path is correct and the server is running
- Workflow interruptions: Check LangGraph state and ensure physician review is triggered appropriately

**Section sources**
- [frontend/app.py:17-41](file://frontend/app.py#L17-L41)
- [backend/app/api.py:28-40](file://backend/app/api.py#L28-L40)
- [backend/app/tools/mcp_client.py:13-27](file://backend/app/tools/mcp_client.py#L13-L27)

## Conclusion
The Multi-Agent Medical Diagnostic System leverages a modern, modular technology stack optimized for medical AI applications. Python 3.10+, FastAPI, LangGraph, Streamlit, and MCP collectively enable a robust, auditable, and extensible platform for clinical decision support. The clear separation of concerns and standardized protocols facilitate independent development, deployment, and future enhancements.