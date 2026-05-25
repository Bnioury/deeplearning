# Configuration and Deployment

<cite>
**Referenced Files in This Document**
- [README.md](file://README.md)
- [backend/requirements.txt](file://backend/requirements.txt)
- [frontend/requirements.txt](file://frontend/requirements.txt)
- [mcp_server/requirements.txt](file://mcp_server/requirements.txt)
- [backend/langgraph.json](file://backend/langgraph.json)
- [backend/app/api.py](file://backend/app/api.py)
- [backend/app/graph.py](file://backend/app/graph.py)
- [backend/app/state.py](file://backend/app/state.py)
- [backend/app/tools/mcp_client.py](file://backend/app/tools/mcp_client.py)
- [mcp_server/server.py](file://mcp_server/server.py)
- [backend/app/nodes/diagnostic_agent.py](file://backend/app/nodes/diagnostic_agent.py)
- [backend/app/nodes/report_agent.py](file://backend/app/nodes/report_agent.py)
- [frontend/app.py](file://frontend/app.py)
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
This document provides comprehensive guidance for configuring, deploying, and operating the Medical Multi-Agent System. It covers environment variables, configuration file formats, runtime settings, production deployment strategies, scaling considerations, infrastructure requirements, monitoring and logging, security for healthcare data, backup and recovery, containerization and cloud deployment patterns, and performance optimization. It also includes troubleshooting steps for common deployment and configuration issues.

## Project Structure
The project is organized into three primary components:
- Backend: FastAPI application orchestrating LangGraph workflows and exposing REST endpoints.
- Frontend: Streamlit web application consuming the backend API.
- MCP Server: Standalone server providing medical guidelines via the MCP protocol.

```mermaid
graph TB
subgraph "Backend"
A_API["FastAPI app<br/>backend/app/api.py"]
A_Graph["LangGraph workflow<br/>backend/app/graph.py"]
A_State["State schema<br/>backend/app/state.py"]
A_MCP_Client["MCP client<br/>backend/app/tools/mcp_client.py"]
A_Env[".env loader<br/>backend/app/api.py"]
end
subgraph "Frontend"
F_App["Streamlit app<br/>frontend/app.py"]
end
subgraph "MCP Server"
M_Server["MCP server<br/>mcp_server/server.py"]
end
F_App --> A_API
A_API --> A_Graph
A_Graph --> A_State
A_API --> A_MCP_Client
A_MCP_Client --> M_Server
A_Env --> A_API
```

**Diagram sources**
- [backend/app/api.py:12-14](file://backend/app/api.py#L12-L14)
- [backend/app/graph.py:1-52](file://backend/app/graph.py#L1-L52)
- [backend/app/state.py:1-21](file://backend/app/state.py#L1-L21)
- [backend/app/tools/mcp_client.py:1-66](file://backend/app/tools/mcp_client.py#L1-L66)
- [mcp_server/server.py:1-25](file://mcp_server/server.py#L1-L25)
- [frontend/app.py:1-20](file://frontend/app.py#L1-L20)

**Section sources**
- [README.md:8-11](file://README.md#L8-L11)
- [backend/requirements.txt:1-11](file://backend/requirements.txt#L1-L11)
- [frontend/requirements.txt:1-4](file://frontend/requirements.txt#L1-L4)
- [mcp_server/requirements.txt:1-3](file://mcp_server/requirements.txt#L1-L3)
- [backend/langgraph.json:1-8](file://backend/langgraph.json#L1-L8)

## Core Components
- Backend API (FastAPI)
  - Exposes endpoints for starting consultations, resuming consultations, retrieving consultation state, and fetching final reports.
  - Initializes and manages the MCP client during startup/shutdown.
  - Uses environment variables for configuration and loads .env via python-dotenv.

- LangGraph Workflow
  - Defines a state machine with nodes for Supervisor, Diagnostic Agent, Physician Review, and Report Agent.
  - Compiles the workflow with memory-based checkpointing and interrupts before the Physician Review node for human-in-the-loop.

- MCP Client
  - Establishes an MCP session to the MCP server using stdio transport.
  - Provides an async tool wrapper to fetch medical guidelines.

- MCP Server
  - Implements a FastMCP server with a single tool returning medical guidelines and red flags for common symptoms.

- Frontend (Streamlit)
  - Connects to the backend API, handles retries and timeouts, and renders a multi-screen UI for the consultation lifecycle.

**Section sources**
- [backend/app/api.py:14-168](file://backend/app/api.py#L14-L168)
- [backend/app/graph.py:1-52](file://backend/app/graph.py#L1-L52)
- [backend/app/state.py:1-21](file://backend/app/state.py#L1-L21)
- [backend/app/tools/mcp_client.py:1-66](file://backend/app/tools/mcp_client.py#L1-L66)
- [mcp_server/server.py:1-25](file://mcp_server/server.py#L1-L25)
- [frontend/app.py:1-270](file://frontend/app.py#L1-L270)

## Architecture Overview
The system integrates a frontend, backend, and MCP server. The backend orchestrates a LangGraph workflow that interacts with the MCP server for medical knowledge retrieval. The frontend communicates with the backend via HTTP.

```mermaid
sequenceDiagram
participant FE as "Frontend (Streamlit)"
participant BE as "Backend (FastAPI)"
participant LG as "LangGraph"
participant MCPC as "MCP Client"
participant MCP as "MCP Server"
FE->>BE : "POST /sessions/start"
BE->>LG : "Run graph until pause"
LG->>MCPC : "Call get_medical_guidelines"
MCPC->>MCP : "stdio call tool"
MCP-->>MCPC : "guidelines"
MCPC-->>LG : "guidelines"
LG-->>BE : "Final state"
BE-->>FE : "{thread_id, response}"
FE->>BE : "GET /consultation/{thread_id}"
BE->>LG : "aget_state"
LG-->>BE : "state"
BE-->>FE : "{status, messages, ...}"
FE->>BE : "POST /consultation/resume"
BE->>LG : "astream resume"
LG->>MCPC : "Call get_medical_guidelines"
MCPC->>MCP : "stdio call tool"
MCP-->>MCPC : "guidelines"
MCPC-->>LG : "guidelines"
LG-->>BE : "Final state"
BE-->>FE : "{status, response}"
```

**Diagram sources**
- [backend/app/api.py:42-125](file://backend/app/api.py#L42-L125)
- [backend/app/graph.py:48-51](file://backend/app/graph.py#L48-L51)
- [backend/app/tools/mcp_client.py:13-59](file://backend/app/tools/mcp_client.py#L13-L59)
- [mcp_server/server.py:6-21](file://mcp_server/server.py#L6-L21)
- [frontend/app.py:67-176](file://frontend/app.py#L67-L176)

## Detailed Component Analysis

### Environment Variables and Configuration Files
- Environment variables
  - OPENAI_API_KEY: Required for OpenAI integrations used by agents.
  - GEMINI_API_KEY: Required for the Report Agent when using Google Generative AI.
  - API_URL: Optional override for the backend API URL in the frontend.

- Configuration file formats
  - .env: Loaded by python-dotenv in backend and frontend to populate environment variables at runtime.
  - langgraph.json: Declares LangGraph Studio dependencies, the graph module path, and the env file location.

- Runtime settings
  - Backend runs on Uvicorn with configurable port.
  - Frontend runs on Streamlit with built-in development server.
  - MCP server runs via Python interpreter targeting server.py.

- Example environment configuration
  - Backend .env entries:
    - OPENAI_API_KEY=sk-...
    - GEMINI_API_KEY=AIza...
  - Frontend .env entries:
    - API_URL=http://localhost:8000

- Dependency management
  - Python virtual environment recommended; install dependencies per requirements.txt in each component.

- Service orchestration
  - Start MCP server first (optional; backend attempts to auto-initialize).
  - Start backend (FastAPI) with Uvicorn.
  - Start frontend (Streamlit) in a separate terminal.

**Section sources**
- [README.md:13-51](file://README.md#L13-L51)
- [backend/langgraph.json:1-8](file://backend/langgraph.json#L1-L8)
- [backend/app/api.py:10-12](file://backend/app/api.py#L10-L12)
- [frontend/app.py:6-8](file://frontend/app.py#L6-L8)
- [backend/requirements.txt:1-11](file://backend/requirements.txt#L1-L11)
- [frontend/requirements.txt:1-4](file://frontend/requirements.txt#L1-L4)
- [mcp_server/requirements.txt:1-3](file://mcp_server/requirements.txt#L1-L3)

### Backend API Configuration
- Startup and shutdown hooks initialize/cleanup the MCP client using a resolved path to the MCP server script.
- Endpoints:
  - GET /: Health check.
  - POST /sessions/start: Starts a new consultation and returns a thread identifier and initial AI response.
  - POST /consultation/resume: Resumes the workflow; supports patient replies and physician treatment injection.
  - GET /consultation/{thread_id}: Returns current state, messages, and next step.
  - GET /consultation/{thread_id}/report: Returns the final structured report.

- Error handling:
  - HTTP 404 for missing threads.
  - HTTP 400 for invalid resume actions (e.g., missing physician treatment when required).

**Section sources**
- [backend/app/api.py:24-168](file://backend/app/api.py#L24-L168)

### LangGraph Workflow and State
- Nodes:
  - Supervisor: Routes workflow based on state transitions.
  - Diagnostic Agent: Asks up to five questions, detects disease type, generates interim care, and prepares for physician review.
  - Physician Review: Human-in-the-loop node that acknowledges physician treatment.
  - Report Agent: Generates a structured final report using either Google Generative AI (if configured) or a deterministic generator.

- State schema:
  - Tracks messages, routing next, question count, interim care, diagnostic summary, physician treatment, final report, and related metadata.

- Persistence and interruption:
  - Compiled with MemorySaver checkpointing and interrupts before physician_review to enable human-in-the-loop.

**Section sources**
- [backend/app/graph.py:1-52](file://backend/app/graph.py#L1-L52)
- [backend/app/state.py:1-21](file://backend/app/state.py#L1-L21)
- [backend/app/nodes/supervisor.py:1-32](file://backend/app/nodes/supervisor.py#L1-L32)
- [backend/app/nodes/diagnostic_agent.py:1-503](file://backend/app/nodes/diagnostic_agent.py#L1-L503)
- [backend/app/nodes/physician_review.py:1-18](file://backend/app/nodes/physician_review.py#L1-L18)
- [backend/app/nodes/report_agent.py:1-63](file://backend/app/nodes/report_agent.py#L1-L63)

### MCP Client and Server
- MCP Client:
  - Initializes an stdio-based ClientSession to the MCP server script.
  - Provides an async tool wrapper to call get_medical_guidelines and return textual content.

- MCP Server:
  - Implements a FastMCP server with a single tool that returns symptom-specific guidelines and red flags.

- Integration:
  - Backend initializes the MCP client on startup and cleans it up on shutdown.
  - Diagnostic Agent invokes the MCP tool to enrich responses with medical guidelines.

**Section sources**
- [backend/app/tools/mcp_client.py:1-66](file://backend/app/tools/mcp_client.py#L1-L66)
- [mcp_server/server.py:1-25](file://mcp_server/server.py#L1-L25)
- [backend/app/api.py:28-40](file://backend/app/api.py#L28-L40)
- [backend/app/nodes/diagnostic_agent.py:416-499](file://backend/app/nodes/diagnostic_agent.py#L416-L499)

### Frontend Configuration
- Loads .env and reads API_URL to determine backend host/port.
- Implements retry logic and timeouts for API calls.
- Renders a multi-screen UI for starting a consultation, answering questions, physician review, and viewing the final report.

**Section sources**
- [frontend/app.py:1-270](file://frontend/app.py#L1-L270)

## Dependency Analysis
The components depend on each other as follows:
- Frontend depends on Backend API endpoints.
- Backend depends on LangGraph workflow and MCP client.
- MCP client depends on MCP server.
- LangGraph workflow depends on state schema and nodes.

```mermaid
graph LR
FE["frontend/app.py"] --> BE["backend/app/api.py"]
BE --> LG["backend/app/graph.py"]
LG --> ST["backend/app/state.py"]
BE --> MCPC["backend/app/tools/mcp_client.py"]
MCPC --> MS["mcp_server/server.py"]
```

**Diagram sources**
- [frontend/app.py:1-20](file://frontend/app.py#L1-L20)
- [backend/app/api.py:1-14](file://backend/app/api.py#L1-L14)
- [backend/app/graph.py:1-10](file://backend/app/graph.py#L1-L10)
- [backend/app/state.py:1-5](file://backend/app/state.py#L1-L5)
- [backend/app/tools/mcp_client.py:1-12](file://backend/app/tools/mcp_client.py#L1-L12)
- [mcp_server/server.py:1-5](file://mcp_server/server.py#L1-L5)

**Section sources**
- [backend/requirements.txt:1-11](file://backend/requirements.txt#L1-L11)
- [frontend/requirements.txt:1-4](file://frontend/requirements.txt#L1-L4)
- [mcp_server/requirements.txt:1-3](file://mcp_server/requirements.txt#L1-L3)

## Performance Considerations
- API and Graph execution
  - Use streaming modes for long-running graph executions to reduce latency and improve responsiveness.
  - Keep tool calls minimal and deterministic where possible; cache repeated MCP responses if feasible.

- Frontend
  - Configure appropriate timeouts and retry delays to balance user experience and backend load.
  - Debounce user inputs to avoid excessive resume calls.

- Model providers
  - Prefer local or regional model endpoints to minimize latency.
  - Implement rate limiting and circuit breakers for external LLM calls.

- Infrastructure
  - Scale backend horizontally behind a load balancer.
  - Use asynchronous workers for I/O-bound tasks (HTTP calls, MCP sessions).

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
- Environment variables missing
  - Symptoms: Backend fails to initialize MCP or Report Agent raises errors.
  - Resolution: Set OPENAI_API_KEY and GEMINI_API_KEY in .env; ensure .env is loaded by both backend and frontend.

- MCP server connectivity
  - Symptoms: MCP client initialization fails or tool calls return errors.
  - Resolution: Verify MCP server is running and reachable; confirm the path resolution matches the actual server.py location.

- Frontend cannot reach backend
  - Symptoms: Health checks fail or API calls time out.
  - Resolution: Confirm API_URL is set correctly; ensure backend is listening on the expected port.

- Thread not found
  - Symptoms: GET /consultation/{thread_id} returns 404.
  - Resolution: Ensure thread_id is valid and the workflow was started successfully.

- Physician review required
  - Symptoms: Resuming from physician_review fails with 400.
  - Resolution: Provide physician_treatment in the resume request payload.

- Report generation unavailable
  - Symptoms: GET /consultation/{thread_id}/report returns 400.
  - Resolution: Ensure the workflow reached the Report Agent and a final report exists.

**Section sources**
- [backend/app/api.py:33-40](file://backend/app/api.py#L33-L40)
- [backend/app/api.py:77-83](file://backend/app/api.py#L77-L83)
- [backend/app/nodes/report_agent.py:25-27](file://backend/app/nodes/report_agent.py#L25-L27)
- [frontend/app.py:50-57](file://frontend/app.py#L50-L57)
- [frontend/app.py:171-176](file://frontend/app.py#L171-L176)

## Conclusion
This guide outlines how to configure, deploy, and operate the Medical Multi-Agent System across environments. By adhering to environment variable standards, leveraging LangGraph Studio with langgraph.json, and following production-grade deployment practices, teams can reliably deliver a scalable, secure, and maintainable solution.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Production Deployment Strategies
- Containerization
  - Build separate containers for backend, frontend, and MCP server.
  - Use multi-stage builds to minimize image sizes.
  - Mount .env files as secrets or configmaps depending on platform.

- Orchestration
  - Deploy with Kubernetes or Docker Compose.
  - Define readiness/liveness probes for backend and frontend.
  - Use persistent volumes for checkpoints if needed.

- Scaling
  - Horizontal scale backend pods behind a load balancer.
  - Use autoscaling based on CPU/memory or request latency.

- Infrastructure requirements
  - Minimum: 2 vCPU, 4 GB RAM per backend pod; GPU optional for LLM inference.
  - Network: Allow inbound traffic on backend port; MCP communication via stdio.

**Section sources**
- [backend/requirements.txt:1-11](file://backend/requirements.txt#L1-L11)
- [frontend/requirements.txt:1-4](file://frontend/requirements.txt#L1-L4)
- [mcp_server/requirements.txt:1-3](file://mcp_server/requirements.txt#L1-L3)

### Monitoring and Logging Setup
- Backend
  - Enable structured logging with log level INFO/WARN/ERROR.
  - Export metrics via Prometheus-compatible endpoints if desired.

- Frontend
  - Capture network errors and timeouts; surface actionable alerts.

- Observability
  - Centralize logs and traces.
  - Instrument key endpoints and MCP calls.

**Section sources**
- [backend/app/api.py:24-26](file://backend/app/api.py#L24-L26)
- [frontend/app.py:17-41](file://frontend/app.py#L17-L41)

### Security Configurations for Healthcare Data
- Data classification
  - Treat inputs and outputs as PHI; apply least privilege and data minimization.

- Transport
  - Enforce TLS termination at ingress; disable insecure connections.

- Secrets management
  - Store API keys in encrypted secret stores; rotate regularly.

- Access control
  - Restrict administrative endpoints; enforce authentication/authorization where applicable.

**Section sources**
- [README.md:5-6](file://README.md#L5-L6)

### Backup and Recovery Procedures
- Data protection
  - Back up workflow checkpoints and configuration files.
  - Maintain offsite backups of environment variables and certificates.

- Disaster recovery
  - Automate restore procedures for containers and persistent storage.
  - Validate recovery by running health checks and end-to-end tests.

**Section sources**
- [backend/app/graph.py:44-51](file://backend/app/graph.py#L44-L51)

### Cloud Deployment Patterns
- Platform-agnostic
  - Use Helm charts or Terraform for infrastructure provisioning.
  - Employ CI/CD pipelines to automate testing and deployments.

- Managed services
  - Consider managed databases for checkpoints if persistence is required.
  - Use managed container platforms for scheduling and scaling.

**Section sources**
- [backend/langgraph.json:1-8](file://backend/langgraph.json#L1-L8)