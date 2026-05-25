# Getting Started

<cite>
**Referenced Files in This Document**
- [README.md](file://README.md)
- [backend/requirements.txt](file://backend/requirements.txt)
- [frontend/requirements.txt](file://frontend/requirements.txt)
- [mcp_server/requirements.txt](file://mcp_server/requirements.txt)
- [backend/app/api.py](file://backend/app/api.py)
- [backend/app/tools/mcp_client.py](file://backend/app/tools/mcp_client.py)
- [mcp_server/server.py](file://mcp_server/server.py)
- [frontend/app.py](file://frontend/app.py)
- [backend/langgraph.json](file://backend/langgraph.json)
</cite>

## Table of Contents
1. [Introduction](#introduction)
2. [Prerequisites](#prerequisites)
3. [Environment Setup](#environment-setup)
4. [Installation](#installation)
5. [Launch Instructions](#launch-instructions)
6. [Access the System](#access-the-system)
7. [Architecture Overview](#architecture-overview)
8. [Troubleshooting Guide](#troubleshooting-guide)
9. [Production Deployment Considerations](#production-deployment-considerations)
10. [Conclusion](#conclusion)

## Introduction
This guide helps you set up and run the Multi-Agent Medical Diagnostic System locally. It covers prerequisites, environment configuration, installation of all components, and step-by-step launch instructions for the backend (FastAPI), frontend (Streamlit), and MCP server. It also includes practical examples, troubleshooting tips, and optional production deployment considerations.

## Prerequisites
- Python 3.10 or newer
- An OpenAI API key configured as an environment variable named OPENAI_API_KEY
- Basic familiarity with command-line terminals and virtual environments

These requirements are essential for running the backend and frontend components, which rely on OpenAI’s models and LangChain integrations.

**Section sources**
- [README.md:13-16](file://README.md#L13-L16)

## Environment Setup
Follow these steps to prepare your environment:

- Export your OpenAI API key to the environment variable OPENAI_API_KEY. On Unix-like systems, use:
  - export OPENAI_API_KEY="your_key_here"
- On Windows, use:
  - set OPENAI_API_KEY="your_key_here"
- Verify the environment variable is accessible to Python applications by checking that your shell recognizes it.

Notes:
- The backend loads environment variables automatically at startup using a dotenv loader.
- The frontend also loads environment variables for API connectivity.

**Section sources**
- [README.md:20-23](file://README.md#L20-L23)
- [backend/app/api.py:12](file://backend/app/api.py#L12)
- [frontend/app.py:8](file://frontend/app.py#L8)

## Installation
Install dependencies for each component:

- Backend (FastAPI + LangGraph + OpenAI + MCP + Uvicorn)
  - Navigate to the backend directory and install requirements:
    - pip install -r requirements.txt
- Frontend (Streamlit + Requests)
  - Navigate to the frontend directory and install requirements:
    - pip install -r requirements.txt
- MCP Server (MCP + Pydantic)
  - Navigate to the mcp_server directory and install requirements:
    - pip install -r requirements.txt

After installation, you can proceed to launch each component.

**Section sources**
- [README.md:25-45](file://README.md#L25-L45)
- [backend/requirements.txt:1-11](file://backend/requirements.txt#L1-L11)
- [frontend/requirements.txt:1-4](file://frontend/requirements.txt#L1-L4)
- [mcp_server/requirements.txt:1-3](file://mcp_server/requirements.txt#L1-L3)

## Launch Instructions
Start the components in the order below. Each component runs in its own terminal.

- Backend (FastAPI)
  - Change to the backend directory and run:
    - uvicorn app.api:app --reload --port 8000
  - The backend initializes an MCP client automatically during startup and exposes health checks and consultation endpoints.
  - The backend expects the MCP server script path to be resolvable from the project root.

- Frontend (Streamlit)
  - Change to the frontend directory and run:
    - streamlit run app.py
  - The frontend connects to the backend using the API_URL environment variable (default localhost:8000).

- MCP Server (Optional)
  - Change to the mcp_server directory and run:
    - python server.py
  - The backend attempts to initialize the MCP client automatically at startup. If the MCP server is not running, the backend logs a failure but continues.

Notes:
- The backend’s startup event initializes the MCP client using a path resolved from the project root.
- The frontend performs health checks against the backend and displays connection status.

**Section sources**
- [README.md:25-45](file://README.md#L25-L45)
- [backend/app/api.py:28-40](file://backend/app/api.py#L28-L40)
- [backend/app/tools/mcp_client.py:13-24](file://backend/app/tools/mcp_client.py#L13-L24)
- [frontend/app.py:17-41](file://frontend/app.py#L17-L41)

## Access the System
Once all components are running:

- Open the Streamlit frontend in your browser at the address shown by Streamlit (typically http://localhost:8501).
- The frontend will attempt to connect to the backend at http://localhost:8000 by default. If you changed the backend port, update the API_URL environment variable accordingly.
- Use the frontend to start a new consultation, answer questions posed by the system, and complete the physician review and report generation steps.

Practical example:
- Start a consultation by entering an initial case description in the frontend.
- Respond to follow-up questions from the diagnostic agent.
- Complete the physician review step with a treatment recommendation.
- Retrieve the final structured report.

**Section sources**
- [frontend/app.py:12](file://frontend/app.py#L12)
- [frontend/app.py:62-89](file://frontend/app.py#L62-L89)
- [frontend/app.py:147-176](file://frontend/app.py#L147-L176)
- [frontend/app.py:209-229](file://frontend/app.py#L209-L229)
- [frontend/app.py:246-262](file://frontend/app.py#L246-L262)

## Architecture Overview
The system consists of three components orchestrated together:

- Backend (FastAPI): Exposes REST endpoints for starting and resuming consultations, retrieving consultation state, and fetching reports. It integrates LangGraph to orchestrate agents and manages an MCP client for external recommendations.
- Frontend (Streamlit): Provides a user interface for initiating consultations, answering questions, reviewing recommendations, and generating reports.
- MCP Server: Provides a tool for retrieving medical guidelines and red flags based on symptoms.

```mermaid
graph TB
FE["Frontend (Streamlit)"]
BE["Backend (FastAPI)"]
MCPS["MCP Server"]
LC["LangGraph Runtime"]
FE --> BE
BE --> LC
BE --> MCPS
LC --> BE
```

**Diagram sources**
- [backend/app/api.py:1-168](file://backend/app/api.py#L1-L168)
- [frontend/app.py:1-270](file://frontend/app.py#L1-L270)
- [mcp_server/server.py:1-25](file://mcp_server/server.py#L1-L25)

## Troubleshooting Guide
Common issues and resolutions:

- Backend fails to initialize MCP client
  - Symptom: Backend prints a failure message during startup.
  - Cause: The MCP server script path cannot be resolved or the MCP server is not running.
  - Resolution: Ensure the MCP server is running and the path to server.py resolves correctly from the project root. The backend attempts to initialize the MCP client automatically at startup.

- Frontend cannot connect to backend
  - Symptom: The frontend shows a warning that the backend is not connected or indicates a connection error.
  - Cause: The backend is not running or the API_URL environment variable points to a wrong host/port.
  - Resolution: Confirm the backend is running on the expected port and that API_URL is set correctly in the frontend environment.

- Timeout errors from frontend
  - Symptom: The frontend reports timeouts when starting or resuming consultations.
  - Cause: The backend is slow to respond or overloaded.
  - Resolution: Retry the operation, ensure the backend is healthy, and verify network connectivity.

- Missing OPENAI_API_KEY
  - Symptom: The backend or agents fail to use OpenAI models.
  - Cause: The environment variable is not set or not loaded.
  - Resolution: Set OPENAI_API_KEY in your environment and restart the backend.

- MCP tool not available
  - Symptom: The diagnostic agent cannot retrieve medical guidelines.
  - Cause: The MCP client is not initialized or the MCP server is unreachable.
  - Resolution: Start the MCP server and ensure the backend can initialize the MCP client.

**Section sources**
- [backend/app/api.py:28-40](file://backend/app/api.py#L28-L40)
- [backend/app/tools/mcp_client.py:13-24](file://backend/app/tools/mcp_client.py#L13-L24)
- [frontend/app.py:17-41](file://frontend/app.py#L17-L41)
- [frontend/app.py:84-87](file://frontend/app.py#L84-L87)

## Production Deployment Considerations
While the project is designed for local development, consider the following for production-like deployments:

- Environment variables
  - Ensure OPENAI_API_KEY is securely stored and injected into the runtime environment.
  - Configure API_URL in the frontend to point to the production backend URL.

- Backend hosting
  - Replace uvicorn reload mode with a production ASGI server (e.g., Hypercorn, Daphne) and configure workers and logging.
  - Expose only necessary ports and secure endpoints with authentication if required.

- MCP server
  - Run the MCP server as a separate service or container and ensure it is reachable from the backend.
  - Consider process supervision and health checks for the MCP server.

- Frontend hosting
  - Host the Streamlit app behind a reverse proxy or static hosting solution.
  - Secure the frontend with HTTPS and CSP policies.

- Persistence and checkpoints
  - The backend uses an in-memory checkpoint by default. For production, consider persistent storage for conversation threads.

- Monitoring and observability
  - Add metrics, logging, and tracing for the backend, frontend, and MCP server.
  - Monitor API latency, error rates, and model usage.

**Section sources**
- [backend/app/api.py:1-168](file://backend/app/api.py#L1-L168)
- [frontend/app.py:1-270](file://frontend/app.py#L1-L270)
- [mcp_server/server.py:1-25](file://mcp_server/server.py#L1-L25)

## Conclusion
You now have the essentials to set up and run the Multi-Agent Medical Diagnostic System locally. Start the backend, frontend, and optionally the MCP server, configure your OpenAI API key, and interact with the system through the Streamlit interface. For production, adapt the environment configuration, backend hosting, and monitoring practices outlined above.