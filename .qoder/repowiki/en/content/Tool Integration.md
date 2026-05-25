# Tool Integration

<cite>
**Referenced Files in This Document**
- [mcp_client.py](file://backend/app/tools/mcp_client.py)
- [care_tools.py](file://backend/app/tools/care_tools.py)
- [patient_tools.py](file://backend/app/tools/patient_tools.py)
- [server.py](file://mcp_server/server.py)
- [diagnostic_agent.py](file://backend/app/nodes/diagnostic_agent.py)
- [graph.py](file://backend/app/graph.py)
- [state.py](file://backend/app/state.py)
- [api.py](file://backend/app/api.py)
- [physician_review.py](file://backend/app/nodes/physician_review.py)
- [report_agent.py](file://backend/app/nodes/report_agent.py)
- [supervisor.py](file://backend/app/nodes/supervisor.py)
- [requirements.txt](file://backend/requirements.txt)
- [requirements.txt](file://mcp_server/requirements.txt)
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
This document explains the tool integration architecture and the MCP protocol implementation used to extend functionality in a multi-agent medical consultation workflow. It covers:
- Modular tool system design and standardized interfaces
- External service communication via MCP
- Tool invocation patterns and error handling
- Care tools and patient tools use cases
- Integration with the main workflow
- Guidelines for adding custom tools and MCP services
- Performance considerations and best practices

## Project Structure
The system is composed of:
- Backend orchestration with LangGraph and FastAPI
- Tools for patient interaction, interim care, and MCP-based medical guidelines
- An MCP server providing standardized tool execution
- Workflow nodes for supervision, diagnostics, physician review, and reporting

```mermaid
graph TB
subgraph "Backend"
API["FastAPI app<br/>API endpoints"]
Graph["LangGraph workflow"]
State["State schema"]
Tools["Tools<br/>care_tools.py<br/>patient_tools.py<br/>mcp_client.py"]
Nodes["Nodes<br/>diagnostic_agent.py<br/>physician_review.py<br/>report_agent.py<br/>supervisor.py"]
end
subgraph "MCP Server"
MCP["MCP server<br/>server.py"]
end
API --> Graph
Graph --> Nodes
Nodes --> Tools
Tools --> MCP
API -.-> MCP
```

**Diagram sources**
- [api.py:14-168](file://backend/app/api.py#L14-L168)
- [graph.py:1-52](file://backend/app/graph.py#L1-L52)
- [state.py:5-21](file://backend/app/state.py#L5-L21)
- [mcp_client.py:1-66](file://backend/app/tools/mcp_client.py#L1-L66)
- [care_tools.py:1-11](file://backend/app/tools/care_tools.py#L1-L11)
- [patient_tools.py:1-13](file://backend/app/tools/patient_tools.py#L1-L13)
- [diagnostic_agent.py:409-503](file://backend/app/nodes/diagnostic_agent.py#L409-L503)
- [physician_review.py:4-18](file://backend/app/nodes/physician_review.py#L4-L18)
- [report_agent.py:22-63](file://backend/app/nodes/report_agent.py#L22-L63)
- [supervisor.py:6-32](file://backend/app/nodes/supervisor.py#L6-L32)
- [server.py:1-25](file://mcp_server/server.py#L1-L25)

**Section sources**
- [README.md:8-11](file://README.md#L8-L11)
- [requirements.txt](file://backend/requirements.txt)
- [requirements.txt](file://mcp_server/requirements.txt)

## Core Components
- MCP client: Initializes and manages an MCP session, exposes an async tool wrapper for retrieving medical guidelines.
- MCP server: Implements a single tool to provide medical guidelines and red flags based on symptoms.
- Tools:
  - Patient tool: Records a question prompt and marks the workflow for user input.
  - Care tool: Records interim care recommendations.
- Workflow nodes:
  - Diagnostic agent: Orchestrates questioning, invokes tools, and prepares interim care.
  - Physician review: Human-in-the-loop node that consumes physician treatment.
  - Report agent: Generates a structured final report.
  - Supervisor: Routes the workflow based on state transitions.
- API: Starts/stops sessions, resumes conversations, and integrates MCP initialization.

**Section sources**
- [mcp_client.py:13-66](file://backend/app/tools/mcp_client.py#L13-L66)
- [server.py:6-22](file://mcp_server/server.py#L6-L22)
- [care_tools.py:3-11](file://backend/app/tools/care_tools.py#L3-L11)
- [patient_tools.py:3-13](file://backend/app/tools/patient_tools.py#L3-L13)
- [diagnostic_agent.py:409-503](file://backend/app/nodes/diagnostic_agent.py#L409-L503)
- [physician_review.py:4-18](file://backend/app/nodes/physician_review.py#L4-L18)
- [report_agent.py:22-63](file://backend/app/nodes/report_agent.py#L22-L63)
- [supervisor.py:6-32](file://backend/app/nodes/supervisor.py#L6-L32)
- [api.py:28-40](file://backend/app/api.py#L28-L40)

## Architecture Overview
The system uses a streaming LangGraph workflow to orchestrate agents. Tools are bound to the diagnostic agent and invoked during turns. The MCP client communicates with the MCP server to fetch medical guidelines asynchronously.

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "FastAPI"
participant Graph as "LangGraph"
participant Diag as "Diagnostic Agent"
participant Tools as "Tools"
participant MCP as "MCP Server"
Client->>API : "POST /consultation/start"
API->>Graph : "Run workflow"
Graph->>Diag : "Invoke node"
Diag->>Tools : "Bind tools and call"
Tools->>MCP : "call_tool('get_medical_guidelines')"
MCP-->>Tools : "Guidelines and red flags"
Tools-->>Diag : "Tool result"
Diag-->>Graph : "Update state and messages"
Graph-->>API : "Stream final state"
API-->>Client : "Response"
```

**Diagram sources**
- [api.py:42-69](file://backend/app/api.py#L42-L69)
- [graph.py:47-51](file://backend/app/graph.py#L47-L51)
- [diagnostic_agent.py:473-502](file://backend/app/nodes/diagnostic_agent.py#L473-L502)
- [mcp_client.py:55-65](file://backend/app/tools/mcp_client.py#L55-L65)
- [server.py:6-22](file://mcp_server/server.py#L6-L22)

## Detailed Component Analysis

### MCP Protocol Implementation
- Initialization: The backend initializes an MCP client pointing to the MCP server script. The client sets up a stdio transport and an MCP session, then initializes the session.
- Tool invocation: The diagnostic agent invokes the MCP tool via an async wrapper. The wrapper calls the MCP session to execute the tool and returns the textual content from the result.
- Error handling: If the MCP session is not initialized, the tool returns an error message. Exceptions during tool execution are caught and returned as tool messages.

```mermaid
sequenceDiagram
participant Diag as "Diagnostic Agent"
participant Tool as "StructuredTool(get_medical_guidelines)"
participant MCP as "MCP Client"
participant Srv as "MCP Server"
Diag->>Tool : "ainvoke({symptom})"
Tool->>MCP : "call_tool('get_medical_guidelines', {symptom})"
MCP->>Srv : "Execute tool"
Srv-->>MCP : "Result(text)"
MCP-->>Tool : "Result(text)"
Tool-->>Diag : "Text content"
```

**Diagram sources**
- [diagnostic_agent.py:492-498](file://backend/app/nodes/diagnostic_agent.py#L492-L498)
- [mcp_client.py:55-65](file://backend/app/tools/mcp_client.py#L55-L65)
- [server.py:6-22](file://mcp_server/server.py#L6-L22)

**Section sources**
- [mcp_client.py:13-27](file://backend/app/tools/mcp_client.py#L13-L27)
- [mcp_client.py:55-65](file://backend/app/tools/mcp_client.py#L55-L65)
- [diagnostic_agent.py:492-498](file://backend/app/nodes/diagnostic_agent.py#L492-L498)
- [server.py:6-22](file://mcp_server/server.py#L6-L22)

### Medical Guidelines Service Integration
- Tool definition: The MCP server defines a single tool that takes a symptom string and returns guidelines and red flags. The implementation includes keyword-based matching for common symptoms.
- Invocation pattern: The diagnostic agent binds the MCP tool alongside other tools. When the agent chooses to call the tool, it passes the symptom argument and receives a textual response.

```mermaid
flowchart TD
Start(["Symptom Provided"]) --> Normalize["Normalize symptom text"]
Normalize --> CheckCough["Contains 'cough'/'respiratory'?"]
CheckCough --> |Yes| ReturnCough["Return respiratory guidelines and red flags"]
CheckCough --> |No| CheckFever["Is 'fever'?"]
CheckFever --> |Yes| ReturnFever["Return fever guidelines and red flags"]
CheckFever --> |No| CheckHeadache["Is 'headache'?"]
CheckHeadache --> |Yes| ReturnHeadache["Return headache guidelines and red flags"]
CheckHeadache --> |No| ReturnDefault["Return default monitoring and red flags"]
```

**Diagram sources**
- [server.py:13-21](file://mcp_server/server.py#L13-L21)

**Section sources**
- [server.py:6-22](file://mcp_server/server.py#L6-L22)
- [diagnostic_agent.py:492-498](file://backend/app/nodes/diagnostic_agent.py#L492-L498)

### Tool Invocation Patterns
- Patient tool: Used to mark a question for the user. The agent emits a tool call; the workflow expects a subsequent HumanMessage with the patient’s response.
- Care tool: Used to record interim care recommendations produced by the diagnostic agent.
- MCP tool: Called asynchronously by the diagnostic agent; the result is appended as a ToolMessage to continue the conversation.

```mermaid
sequenceDiagram
participant Agent as "Diagnostic Agent"
participant ToolAsk as "ask_patient"
participant ToolCare as "recommend_interim_care"
participant ToolMCP as "get_medical_guidelines"
Agent->>ToolAsk : "Call with {question}"
ToolAsk-->>Agent : "Waiting for patient response"
Agent->>ToolCare : "Call with {recommendation}"
ToolCare-->>Agent : "Interim care recorded"
Agent->>ToolMCP : "Call with {symptom}"
ToolMCP-->>Agent : "Guidelines and red flags"
```

**Diagram sources**
- [diagnostic_agent.py:481-502](file://backend/app/nodes/diagnostic_agent.py#L481-L502)
- [patient_tools.py:3-13](file://backend/app/tools/patient_tools.py#L3-L13)
- [care_tools.py:3-11](file://backend/app/tools/care_tools.py#L3-L11)
- [mcp_client.py:55-65](file://backend/app/tools/mcp_client.py#L55-L65)

**Section sources**
- [diagnostic_agent.py:416-416](file://backend/app/nodes/diagnostic_agent.py#L416)
- [diagnostic_agent.py:481-502](file://backend/app/nodes/diagnostic_agent.py#L481-L502)
- [patient_tools.py:3-13](file://backend/app/tools/patient_tools.py#L3-L13)
- [care_tools.py:3-11](file://backend/app/tools/care_tools.py#L3-L11)

### Care Tools and Patient Tools
- Care tool: Accepts a recommendation string and records it in the state for later inclusion in the report.
- Patient tool: Acts as a placeholder to signal that the agent wants to ask a question. The actual user input is expected in a subsequent HumanMessage.

**Section sources**
- [care_tools.py:3-11](file://backend/app/tools/care_tools.py#L3-L11)
- [patient_tools.py:3-13](file://backend/app/tools/patient_tools.py#L3-L13)
- [diagnostic_agent.py:486-491](file://backend/app/nodes/diagnostic_agent.py#L486-L491)

### Workflow Integration
- Supervisor routing: Decides whether to loop back to the diagnostic agent, route to physician review, or to the report agent based on state values.
- Human-in-the-loop: The workflow interrupts before the physician review node. The API endpoint allows resuming by injecting physician treatment.
- Report generation: The report agent composes a structured report using state values and optional LLM assistance.

```mermaid
flowchart TD
S["Supervisor"] --> Q{"question_count >= 5<br/>and interim_care exists?"}
Q --> |Yes| P{"physician_treatment provided?"}
P --> |No| IR["Interrupt before physician_review"]
P --> |Yes| RA["Go to report_agent"]
Q --> |No| DA["Back to diagnostic_agent"]
```

**Diagram sources**
- [supervisor.py:24-28](file://backend/app/nodes/supervisor.py#L24-L28)
- [graph.py:47-51](file://backend/app/graph.py#L47-L51)
- [api.py:80-102](file://backend/app/api.py#L80-L102)
- [physician_review.py:4-18](file://backend/app/nodes/physician_review.py#L4-L18)

**Section sources**
- [supervisor.py:6-32](file://backend/app/nodes/supervisor.py#L6-L32)
- [graph.py:47-51](file://backend/app/graph.py#L47-L51)
- [api.py:80-125](file://backend/app/api.py#L80-L125)
- [physician_review.py:4-18](file://backend/app/nodes/physician_review.py#L4-L18)
- [report_agent.py:22-63](file://backend/app/nodes/report_agent.py#L22-L63)

## Dependency Analysis
- Backend depends on LangGraph, LangChain, FastAPI, and the MCP library.
- The MCP server depends on the MCP framework and Pydantic.
- The diagnostic agent depends on tools and the MCP client.
- The API depends on the graph and MCP client lifecycle.

```mermaid
graph LR
API["backend/app/api.py"] --> Graph["backend/app/graph.py"]
Graph --> Nodes["nodes/*.py"]
Nodes --> Tools["tools/*.py"]
Tools --> MCP["mcp_server/server.py"]
API --> MCP
BackendDeps["backend/requirements.txt"] --> API
MCPDeps["mcp_server/requirements.txt"] --> MCP
```

**Diagram sources**
- [api.py:14-168](file://backend/app/api.py#L14-L168)
- [graph.py:1-52](file://backend/app/graph.py#L1-L52)
- [requirements.txt](file://backend/requirements.txt)
- [requirements.txt](file://mcp_server/requirements.txt)

**Section sources**
- [requirements.txt](file://backend/requirements.txt)
- [requirements.txt](file://mcp_server/requirements.txt)

## Performance Considerations
- Asynchronous tool calls: The MCP tool is invoked asynchronously to avoid blocking the main event loop. Ensure the environment supports async execution consistently.
- Streaming workflow: Use streaming to progressively render responses and reduce latency.
- Tool batching: Group related tool calls when appropriate to minimize round-trips.
- Caching: Consider caching frequent MCP responses keyed by symptom to reduce repeated calls.
- Resource cleanup: Properly initialize and close the MCP session to prevent resource leaks.

## Troubleshooting Guide
- MCP client not initialized: If the MCP session is missing, tool invocations return an error message. Verify startup initialization and path resolution.
- Missing physician treatment: Resuming from physician review requires a treatment value; otherwise, the API raises an error.
- Tool exceptions: Wrap tool calls in try-catch blocks and propagate errors as ToolMessages for visibility.
- Environment variables: Ensure required keys are present for LLMs used by nodes.

**Section sources**
- [mcp_client.py:36-37](file://backend/app/tools/mcp_client.py#L36-L37)
- [api.py:82-83](file://backend/app/api.py#L82-L83)
- [diagnostic_agent.py:497-498](file://backend/app/nodes/diagnostic_agent.py#L497-L498)

## Conclusion
The tool integration architecture leverages a modular design with standardized tool interfaces and an MCP-based external service for medical guidelines. The LangGraph workflow coordinates agents and tools, enabling a human-in-the-loop flow with structured reporting. Following the guidelines below ensures extensibility, reliability, and maintainability.

## Appendices

### Adding Custom Tools
- Define a LangChain tool with a clear signature and description.
- Expose either a synchronous decorator or an async coroutine.
- Bind the tool to the agent and handle results in the node logic.
- Update the supervisor and API logic if routing or state updates change.

**Section sources**
- [care_tools.py:3-11](file://backend/app/tools/care_tools.py#L3-L11)
- [patient_tools.py:3-13](file://backend/app/tools/patient_tools.py#L3-L13)
- [diagnostic_agent.py:416-416](file://backend/app/nodes/diagnostic_agent.py#L416-L416)

### Implementing New MCP Services
- Create a new tool function on the MCP server with a descriptive docstring and typed parameters.
- Register the tool with the MCP decorator.
- Test locally and integrate with the backend client.

**Section sources**
- [server.py:6-22](file://mcp_server/server.py#L6-L22)
- [mcp_client.py:13-27](file://backend/app/tools/mcp_client.py#L13-L27)

### Maintaining Tool Compatibility
- Keep tool signatures stable and document changes.
- Provide backward-compatible defaults in MCP tool logic.
- Use state fields to track tool outputs and avoid brittle assumptions.

**Section sources**
- [state.py:5-21](file://backend/app/state.py#L5-L21)
- [diagnostic_agent.py:492-498](file://backend/app/nodes/diagnostic_agent.py#L492-L498)