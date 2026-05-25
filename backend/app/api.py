from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime, timedelta
from .graph import graph
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage
from .tools.mcp_client import init_mcp_client, cleanup_mcp_client
from jose import JWTError, jwt
from .database import (
    init_db, create_user, get_user_by_username, verify_password,
    create_session, get_user_sessions, get_all_sessions, delete_session,
    get_all_users, update_user as db_update_user, delete_user as db_delete_user,
    add_message, get_session_messages, get_session_by_thread_id, get_latest_report_message
)
import uuid
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="Medical Diagnostic API")

# ── JWT Configuration ────────────────────────────────────────────────────────
SECRET_KEY = os.getenv("SECRET_KEY", "medassist-secret-key-2024-essifi")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24  # 24 hours

security = HTTPBearer(auto_error=False)


def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    if not credentials:
        raise HTTPException(status_code=401, detail="Not authenticated")
    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        role: str = payload.get("role")
        user_id: int = payload.get("user_id")
        if username is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        return {"username": username, "role": role, "user_id": user_id}
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")


def require_admin(current_user: dict = Depends(get_current_user)):
    if current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    return current_user


def get_optional_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Return current user dict if authenticated, else None (allows unauthenticated access)."""
    if not credentials:
        return None
    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        role: str = payload.get("role")
        user_id: int = payload.get("user_id")
        if username is None:
            return None
        return {"username": username, "role": role, "user_id": user_id}
    except JWTError:
        return None


# ── Pydantic Models ──────────────────────────────────────────────────────────
class SessionStartRequest(BaseModel):
    initial_case: str

class ConsultationResumeRequest(BaseModel):
    thread_id: str
    message: Optional[str] = None
    physician_treatment: Optional[str] = None

class RegisterRequest(BaseModel):
    username: str
    password: str

class LoginRequest(BaseModel):
    username: str
    password: str

class UpdateUserRequest(BaseModel):
    username: Optional[str] = None
    password: Optional[str] = None
    role: Optional[str] = None


# ── Startup / Shutdown ───────────────────────────────────────────────────────
@app.on_event("startup")
async def startup_event():
    # Initialize database tables and seed admin
    init_db()
    # Initialize MCP client using pathlib for robust path resolution
    base_dir = Path(__file__).resolve().parent.parent.parent
    mcp_script_path = str(base_dir / "mcp_server" / "server.py")
    try:
        await init_mcp_client(mcp_script_path)
    except Exception as e:
        print(f"Failed to init MCP: {e}")

@app.on_event("shutdown")
async def shutdown_event():
    await cleanup_mcp_client()


# ── Health Check ─────────────────────────────────────────────────────────────
@app.get("/")
async def health_check():
    return {"status": "ok"}


# ── Auth Endpoints ───────────────────────────────────────────────────────────
@app.post("/auth/register")
async def register(request: RegisterRequest):
    existing = get_user_by_username(request.username)
    if existing:
        raise HTTPException(status_code=400, detail="Username already exists")
    user = create_user(request.username, request.password, role="user")
    return {"message": "Account created successfully", "username": request.username}

@app.post("/auth/login")
async def login(request: LoginRequest):
    user = get_user_by_username(request.username)
    if not user or not verify_password(request.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = create_access_token({"sub": user["username"], "role": user["role"], "user_id": user["id"]})
    return {"access_token": token, "token_type": "bearer", "role": user["role"], "username": user["username"]}

@app.get("/auth/me")
async def get_me(current_user: dict = Depends(get_current_user)):
    return current_user


# ── Chat History Endpoints ──────────────────────────────────────────────────
@app.get("/history")
async def get_history(current_user: dict = Depends(get_current_user)):
    sessions = get_user_sessions(current_user["user_id"])
    return {"sessions": sessions}

@app.get("/history/{session_id}")
async def get_session_history(session_id: int, current_user: dict = Depends(get_current_user)):
    messages = get_session_messages(session_id)
    return {"session_id": session_id, "messages": messages}


# ── Admin CRUD Endpoints ────────────────────────────────────────────────────
@app.get("/admin/users")
async def admin_list_users(admin: dict = Depends(require_admin)):
    return {"users": get_all_users()}

@app.post("/admin/users")
async def admin_create_user(request: RegisterRequest, role: str = "user", admin: dict = Depends(require_admin)):
    if get_user_by_username(request.username):
        raise HTTPException(status_code=400, detail="Username already exists")
    create_user(request.username, request.password, role=role)
    return {"message": f"User {request.username} created"}

@app.put("/admin/users/{user_id}")
async def admin_update_user(user_id: int, request: UpdateUserRequest, admin: dict = Depends(require_admin)):
    db_update_user(user_id, username=request.username, password=request.password, role=request.role)
    return {"message": f"User {user_id} updated"}

@app.delete("/admin/users/{user_id}")
async def admin_delete_user(user_id: int, admin: dict = Depends(require_admin)):
    db_delete_user(user_id)
    return {"message": f"User {user_id} deleted"}

@app.get("/admin/sessions")
async def admin_list_sessions(admin: dict = Depends(require_admin)):
    return {"sessions": get_all_sessions()}

@app.delete("/admin/sessions/{session_id}")
async def admin_delete_session(session_id: int, admin: dict = Depends(require_admin)):
    delete_session(session_id)
    return {"message": f"Session {session_id} deleted"}


# ── Consultation Endpoints (existing, enhanced with chat persistence) ────────
@app.post("/sessions/start")
@app.post("/consultation/start")
async def start_consultation(request: SessionStartRequest, current_user: dict = Depends(get_optional_user)):
    thread_id = str(uuid.uuid4())
    config = {"configurable": {"thread_id": thread_id}}
    
    initial_state = {
        "messages": [HumanMessage(content=request.initial_case)],
        "question_count": 0
    }
    
    # Run the graph until it pauses (either waiting for user or physician)
    final_state = None
    async for event in graph.astream(initial_state, config, stream_mode="values"):
        final_state = event
    
    # Extract the last AI message from final_state
    ai_response = ""
    if final_state and "messages" in final_state:
        for msg in reversed(final_state["messages"]):
            if hasattr(msg, 'content') and (hasattr(msg, 'type') and msg.type == 'ai'):
                ai_response = msg.content
                break
            elif isinstance(msg, dict) and msg.get("role") == "ai":
                ai_response = msg.get("content", "")
                break

    # Save session and messages to database (use user_id=1 default if unauthenticated)
    user_id = current_user["user_id"] if current_user else 1
    session = create_session(user_id, thread_id)
    if session:
        session_id = session["id"]
        add_message(session_id, "user", request.initial_case)
        if ai_response:
            add_message(session_id, "assistant", ai_response)

    return {"thread_id": thread_id, "status": "started", "response": ai_response}

@app.post("/consultation/resume")
async def resume_consultation(request: ConsultationResumeRequest, current_user: dict = Depends(get_optional_user)):
    config = {"configurable": {"thread_id": request.thread_id}}
    
    # Get current state (get_state is synchronous but async version is aget_state)
    state = await graph.aget_state(config)
    if not state.values:
        raise HTTPException(status_code=404, detail="Thread not found")
    
    # If the graph is waiting for physician review
    if state.next and state.next[0] == "physician_review":
        if not request.physician_treatment:
            raise HTTPException(status_code=400, detail="Physician treatment required to resume from physician_review")
        # Update state with physician treatment
        await graph.aupdate_state(config, {"physician_treatment": request.physician_treatment})
        # Resume graph
        final_state = None
        async for event in graph.astream(None, config, stream_mode="values"):
            final_state = event

        # Extract the last AI message from final_state
        ai_response = ""
        if final_state and "messages" in final_state:
            for msg in reversed(final_state["messages"]):
                if hasattr(msg, 'content') and (hasattr(msg, 'type') and msg.type == 'ai'):
                    ai_response = msg.content
                    break
                elif isinstance(msg, dict) and msg.get("role") == "ai":
                    ai_response = msg.get("content", "")
                    break

        # Save physician message and AI response to database
        user_id = current_user["user_id"] if current_user else 1
        sessions = get_user_sessions(user_id)
        matching_session = next((s for s in sessions if s["thread_id"] == request.thread_id), None)
        if matching_session:
            session_id = matching_session["id"]
            add_message(session_id, "physician", request.physician_treatment)
            if ai_response:
                add_message(session_id, "assistant", ai_response)

        return {"status": "resumed_physician", "response": ai_response}
        
    # Otherwise, we assume it's waiting for patient input
    if request.message:
        # We need to simulate the user responding to a tool or just adding a human message
        await graph.aupdate_state(config, {"messages": [HumanMessage(content=request.message)]})
        final_state = None
        async for event in graph.astream(None, config, stream_mode="values"):
            final_state = event

        # Extract the last AI message from final_state
        ai_response = ""
        if final_state and "messages" in final_state:
            for msg in reversed(final_state["messages"]):
                if hasattr(msg, 'content') and (hasattr(msg, 'type') and msg.type == 'ai'):
                    ai_response = msg.content
                    break
                elif isinstance(msg, dict) and msg.get("role") == "ai":
                    ai_response = msg.get("content", "")
                    break

        # Save user message and AI response to database
        user_id = current_user["user_id"] if current_user else 1
        sessions = get_user_sessions(user_id)
        matching_session = next((s for s in sessions if s["thread_id"] == request.thread_id), None)
        if matching_session:
            session_id = matching_session["id"]
            add_message(session_id, "user", request.message)
            if ai_response:
                add_message(session_id, "assistant", ai_response)

        return {"status": "resumed_patient", "response": ai_response}

    return {"status": "no_action"}

@app.get("/consultation/{thread_id}")
async def get_consultation(thread_id: str):
    config = {"configurable": {"thread_id": thread_id}}
    state = await graph.aget_state(config)
    if not state.values:
        raise HTTPException(status_code=404, detail="Thread not found")
    
    # Extract readable messages
    messages = []
    for msg in state.values.get("messages", []):
        if isinstance(msg, HumanMessage):
            messages.append({"role": "patient", "content": msg.content})
        elif isinstance(msg, AIMessage):
            if msg.content:
                messages.append({"role": "agent", "content": msg.content})
            elif msg.tool_calls:
                for tc in msg.tool_calls:
                    if tc["name"] == "ask_patient":
                        messages.append({"role": "agent", "content": tc["args"].get("question", "Question?")})
                        
    return {
        "status": "waiting_physician" if state.next and state.next[0] == "physician_review" else "active",
        "question_count": state.values.get("question_count", 0),
        "interim_care": state.values.get("interim_care"),
        "messages": messages,
        "next": state.next[0] if state.next else "FINISH",
        "final_report": state.values.get("final_report")
    }

@app.get("/consultation/{thread_id}/report")
async def get_report(thread_id: str):
    config = {"configurable": {"thread_id": thread_id}}
    state = await graph.aget_state(config)
    # Try to get final_report from the graph state
    report = None
    if state and getattr(state, 'values', None):
        report = state.values.get("final_report")

    # Fallback: if no report in state, check persisted DB messages for a saved report
    if not report:
        session = get_session_by_thread_id(thread_id)
        if not session:
            raise HTTPException(status_code=404, detail="Thread not found")
        rep = get_latest_report_message(session["id"])
        if rep:
            return {"report": rep["content"]}
        raise HTTPException(status_code=400, detail="Report not generated yet")

    return {"report": report}