from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from pydantic import BaseModel
from typing import Optional
import msal
import os
from dotenv import load_dotenv
from app.agent import get_agent
from typing_extensions import TypedDict
from typing import Annotated, Sequence
from app.agent import BaseMessage, HumanMessage
import operator

load_dotenv()

app = FastAPI(title="MS Mail Manager API")

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[os.getenv("FRONTEND_URL", "http://localhost:5173")],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configuration
CLIENT_ID = os.getenv("CLIENT_ID")
TENANT_ID = os.getenv("TENANT_ID")
CLIENT_SECRET = os.getenv("CLIENT_SECRET")
REDIRECT_URI = os.getenv("REDIRECT_URI")
SCOPES = os.getenv("GRAPH_USER_SCOPES", "").split(",")
AUTHORITY = f"https://login.microsoftonline.com/{TENANT_ID}"

# In-memory token storage (use Redis in production)
tokens_store = {}

class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None
    email: Optional[str] = None
    app_password: Optional[str] = None

class TokenResponse(BaseModel):
    access_token: str
    session_id: str

@app.get("/")
async def root():
    return {"message": "MS Mail Manager API is running"}

@app.get("/auth/login")
async def login():
    """Initiate OAuth flow"""
    msal_app = msal.ConfidentialClientApplication(
        CLIENT_ID,
        authority=AUTHORITY,
        client_credential=CLIENT_SECRET
    )
    
    auth_url = msal_app.get_authorization_request_url(
        scopes=SCOPES,
        redirect_uri=REDIRECT_URI
    )
    
    return {"auth_url": auth_url}

@app.get("/auth/callback")
async def callback(code: str, state: Optional[str] = None):
    """Handle OAuth callback"""
    msal_app = msal.ConfidentialClientApplication(
        CLIENT_ID,
        authority=AUTHORITY,
        client_credential=CLIENT_SECRET
    )
    
    result = msal_app.acquire_token_by_authorization_code(
        code,
        scopes=SCOPES,
        redirect_uri=REDIRECT_URI
    )
    
    if "error" in result:
        raise HTTPException(status_code=400, detail=result.get("error_description"))
    
    # Generate session ID and store token
    import uuid
    session_id = str(uuid.uuid4())
    tokens_store[session_id] = result
    
    # Redirect back to frontend with session
    frontend_url = os.getenv("FRONTEND_URL", "http://localhost:5173")
    return RedirectResponse(url=f"{frontend_url}/auth/success?session={session_id}")

@app.get("/auth/token/{session_id}")
async def get_token(session_id: str):
    """Get access token for session"""
    if session_id not in tokens_store:
        raise HTTPException(status_code=404, detail="Session not found")
    
    token_data = tokens_store[session_id]
    
    return {
        "access_token": token_data.get("access_token"),
        "expires_in": token_data.get("expires_in")
    }

@app.post("/chat")
async def chat(request: ChatRequest):
    """Process natural language email commands (supports IMAP creds or MSAL session)"""
    agent = get_agent()

    # If IMAP credentials provided, use IMAP flow
    if request.email and request.app_password:
        response = await agent.process_message(request.message, request.email, request.app_password)
        return {"response": response}

    # Otherwise fallback to existing token/session-based flow
    if not request.session_id or request.session_id not in tokens_store:
        raise HTTPException(status_code=401, detail="Not authenticated")

    token_data = tokens_store[request.session_id]
    msal_app = msal.ConfidentialClientApplication(
        CLIENT_ID, authority=AUTHORITY, client_credential=CLIENT_SECRET
    )

    # Refresh token if needed
    if token_data.get("expires_in", 0) < 300:  # <5 min left
        result = msal_app.acquire_token_silent(SCOPES, account=token_data.get("account"))
        if "access_token" in result:
            tokens_store[request.session_id] = result
            token_data = result
        else:
            raise HTTPException(status_code=401, detail="Token refresh failed")

    access_token = token_data.get("access_token")
    if not access_token:
        raise HTTPException(status_code=401, detail="No access token")

    # Keep legacy behavior: agent may implement token flow if desired
    response = await agent.process_message(request.message, access_token, None)
    return {"response": response}

@app.get("/auth/user/{session_id}")
async def get_user(session_id: str):
    """Get current user information"""
    if session_id not in tokens_store:
        raise HTTPException(status_code=404, detail="Session not found")
    
    token_data = tokens_store[session_id]
    access_token = token_data.get("access_token")
    try:
        
        import httpx
        async with httpx.AsyncClient() as client:
            response = await client.get(
                "https://graph.microsoft.com/v1.0/me",
                headers={"Authorization": f"Bearer {access_token}"}
            )
            response.raise_for_status()
            user = response.json()

            return {
                "id": user.get("id"),
                "displayName": user.get("displayName"),
                "email": user.get("mail"),
                "userPrincipalName": user.get("userPrincipalName")
            }
    except httpx.HTTPStatusError as e:
        raise HTTPException(status_code=e.response.status_code, detail=f"Graph API error: {e.response.text}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Unexpected error: {str(e)}")

@app.delete("/auth/logout/{session_id}")
async def logout(session_id: str):
    """Logout and clear session"""
    if session_id in tokens_store:
        del tokens_store[session_id]
    return {"message": "Logged out successfully"}

class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], operator.add]
    email: str
    app_password: str

# Update tool_node
async def tool_node(self, state: AgentState):
    # ...existing code...
    full_args = {"email": state["email"], "app_password": state["app_password"], **tool_args}
    # ...existing code...

# Update process_message
async def process_message(self, message: str, email: str, app_password: str) -> str:
    initial_state = AgentState(
        messages=[HumanMessage(content=message)],
        email=email,
        app_password=app_password
    )
    # ...existing code...

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("BACKEND_PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port, reload=True)
