from typing import TypedDict, Annotated, Sequence, Callable
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, ToolMessage
from langchain_ollama import ChatOllama
from app.tools import get_all_tools, list_emails, read_email, send_email, delete_email, mark_as_read, search_emails  
import operator
import os
import asyncio
from langchain_core.messages import HumanMessage

class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], operator.add]
    access_token: str

class EmailAgent:
    def __init__(self, model_name: str = None):
        self.model_name = model_name or os.getenv("OLLAMA_MODEL", "qwen2.5:3b")
        self.llm = ChatOllama(
            model=self.model_name,
            temperature=0,
            base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        )
        # tools available for direct invocation - use tool.name or fallback to func.__name__
        def _tool_key(t):
            return getattr(t, "name", None) or (getattr(t, "func", None).__name__ if getattr(t, "func", None) else None)

        self.tools = { _tool_key(t): t for t in get_all_tools() if _tool_key(t) }

    async def process_message(self, message: str, email: str, app_password: str) -> str:
        """Simple intent routing: call IMAP tool(s) then ask LLM to format result"""
        text = message.lower()
        try:
            if "show" in text or "latest" in text or "inbox" in text or "emails" in text:
                # call list_emails tool
                res = await list_emails.ainvoke({"email": email, "app_password": app_password, "max_results": 20})
                prompt = f"User asked: {message}\n\nHere are the raw emails:\n{res}\n\nPlease produce a concise, friendly summary for the user."
                llm_resp = await self.llm.ainvoke([HumanMessage(content=prompt)])
                return llm_resp if isinstance(llm_resp, str) else getattr(llm_resp, "content", str(llm_resp))
            # add other simple intents: read, delete, send, search
            if text.startswith("read") or "read email" in text:
                # expect a UID supplied or fallback to latest
                # naive: read latest
                # fetch latest UID by using search with 1
                list_res = await list_emails.ainvoke({"email": email, "app_password": app_password, "max_results": 1})
                prompt = f"User asked: {message}\n\nLatest email:\n{list_res}\n\nPlease show the full content."
                llm_resp = await self.llm.ainvoke([HumanMessage(content=prompt)])
                return llm_resp if isinstance(llm_resp, str) else getattr(llm_resp, "content", str(llm_resp))
            # fallback: let LLM respond without mailbox data
            llm_resp = await self.llm.ainvoke([HumanMessage(content=message)])
            return llm_resp if isinstance(llm_resp, str) else getattr(llm_resp, "content", str(llm_resp))
        except Exception as e:
            return f"Error processing request: {str(e)}"

# Global agent instance
_agent_instance = None

def get_agent() -> EmailAgent:
    """Get or create the global agent instance"""
    global _agent_instance
    if _agent_instance is None:
        _agent_instance = EmailAgent()
    return _agent_instance
