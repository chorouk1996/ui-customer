"""Chat router - API endpoints for chat interactions with the ADK agent."""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List, Dict, Any

from agent.adk_agent import get_adk_agent, ADKAgent

router = APIRouter(prefix="/api/chat", tags=["chat"])


class ChatMessage(BaseModel):
    """Chat message request model."""
    message: str
    conversation_id: Optional[str] = None


class ChatResponse(BaseModel):
    """Chat response model."""
    response: str
    tool_calls: List[Dict[str, Any]] = []
    error: Optional[str] = None


class ToolsResponse(BaseModel):
    """Response model for available tools."""
    tools: List[Dict[str, Any]]


@router.post("/message", response_model=ChatResponse)
async def send_message(chat_message: ChatMessage):
    """
    Send a message to the AI agent and get a response.
    
    The agent can use various tools to:
    - Search and manage customers
    - Add notes and interactions
    - Get statistics and insights
    """
    try:
        agent = get_adk_agent()
        result = await agent.process_message(
            user_message=chat_message.message,
            conversation_id=chat_message.conversation_id
        )
        return ChatResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/clear")
async def clear_conversation(conversation_id: Optional[str] = None):
    """Clear the conversation history."""
    try:
        agent = get_adk_agent()
        agent.clear_history(conversation_id)
        return {"message": "Conversation history cleared"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/tools", response_model=ToolsResponse)
async def get_available_tools():
    """Get the list of available tools that the agent can use."""
    try:
        agent = get_adk_agent()
        tools = agent.get_available_tools()
        return ToolsResponse(tools=tools)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
