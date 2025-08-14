from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import asyncio
import os
from dotenv import load_dotenv
from agents.agent_manager import AgentManager
from agents.session_memory import SessionMemory
import logging

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="RoundTable Psychology API",
    description="Multi-agent AI psychology advice platform",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize agent manager and session memory
agent_manager = AgentManager()
session_memory = SessionMemory()

class ChatRequest(BaseModel):
    message: str
    mode: str = "parallel"
    session_id: Optional[str] = None

class AgentResponse(BaseModel):
    agent: str
    text: str

class ChatResponse(BaseModel):
    responses: List[AgentResponse]
    session_id: str

@app.get("/")
async def root():
    return {
        "message": "RoundTable Psychology API",
        "version": "1.0.0",
        "status": "healthy"
    }

@app.get("/health")
async def health_check():
    try:
        # Test if agents can be initialized
        agent_info = agent_manager.get_agent_info()
        return {
            "status": "healthy", 
            "agents": ["Empathy Ellie", "Dr. Logic", "Coach Alex"],
            "agent_info": agent_info
        }
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        return {
            "status": "degraded",
            "error": str(e),
            "agents": ["Empathy Ellie", "Dr. Logic", "Coach Alex"]
        }

@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    try:
        # Validate mode
        if request.mode not in ["parallel", "roundtable"]:
            raise HTTPException(status_code=400, detail="Invalid mode. Must be 'parallel' or 'roundtable'")
        
        # Get or create session
        session_id = request.session_id or session_memory.create_session()
        
        # Add user message to session memory
        session_memory.add_message(session_id, "user", request.message)
        
        # Get conversation history for context
        conversation_history = session_memory.get_conversation(session_id)
        
        logger.info(f"Processing chat request for session {session_id} in {request.mode} mode")
        
        # Get agent responses based on mode
        if request.mode == "parallel":
            responses = await agent_manager.get_parallel_responses(
                request.message, 
                conversation_history
            )
        else:  # roundtable mode
            responses = await agent_manager.get_roundtable_responses(
                request.message, 
                conversation_history
            )
        
        # Add agent responses to session memory
        for response in responses:
            session_memory.add_message(session_id, "agent", response["text"], response["agent"])
        
        logger.info(f"Successfully generated {len(responses)} responses for session {session_id}")
        
        # Convert dictionary responses to AgentResponse objects
        agent_responses = [
            AgentResponse(agent=response["agent"], text=response["text"])
            for response in responses
        ]
        
        return ChatResponse(responses=agent_responses, session_id=session_id)
        
    except Exception as e:
        logger.error(f"Error processing chat request: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.get("/sessions/{session_id}")
async def get_session(session_id: str):
    try:
        conversation = session_memory.get_conversation(session_id)
        return {
            "session_id": session_id,
            "conversation": conversation,
            "message_count": len(conversation)
        }
    except KeyError:
        raise HTTPException(status_code=404, detail="Session not found")

@app.delete("/sessions/{session_id}")
async def delete_session(session_id: str):
    try:
        session_memory.delete_session(session_id)
        return {"message": "Session deleted successfully"}
    except KeyError:
        raise HTTPException(status_code=404, detail="Session not found")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000) 