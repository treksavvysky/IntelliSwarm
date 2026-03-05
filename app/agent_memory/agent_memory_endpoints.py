'''
endpoints for package: agent_memory



'''
# created on 2024-03-18
from fastapi import APIRouter, Request, Body, HTTPException
from pydantic import BaseModel, Field
from typing import Dict, Any
import os
import sys

# add for each module with functions
from app.agent_memory import memory_manager
from app.function_annotations import tags

router = APIRouter(
    prefix="/memories",
    tags=["agent_memory_manager_v2"]
)

@router.get("/")
@tags("endpoint", "public")
def testing():
    result = "memory systes ready status"
    return  {"result": result}

class LogInteractionRequest(BaseModel):
    agent_name: str
    memory_type: str
    log_entry: str

#    details: Dict[str, Any]
@router.post("/log-interaction")
@tags("endpoint", "public")
def log_interaction(request: LogInteractionRequest):
    try:
        result = memory_manager.log_agent_interaction(
            agent_name=request.agent_name,
            memory_type=request.memory_type,
            details=request.log_entry
        )
                    # interaction_details=request.interaction_details,
        return {"result": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Logging failed: {str(e)}")


# i don't know why this didn't update
