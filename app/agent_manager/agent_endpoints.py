'''
API endpoints for the agent model manager
'''
from fastapi import APIRouter, HTTPException, Depends
from enum import Enum
from pydantic import BaseModel
from typing import List, Optional
import json
import os
import yaml

from openai import OpenAI

from app.agent_manager.agent import Agent


api_key = os.getenv('OPENAI_API_KEY')
if api_key is None:
    raise ValueError('The OPENAI_API_KEY environment variable is not set.')
print(f'api key is loaded: {api_key}')

client = OpenAI(api_key=api_key)

router = APIRouter(
    prefix="/agent_manager",
    tags=["agent_manager"]
)

@router.get("/")
def check_api_key():
    if len(api_key)>0:
        return {"api_key_length": len(api_key)}
    else:
        return {"api_key_check": "The OPENAI_API_KEY environment variable is not set."}

@router.get("/openai_test")
def test_openapi():
    completion = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": "Hello!"}
            ]
        )
    return {"chat completeion": completion.choices[0].message}

@router.get("/models")
def list_models():
    return {"models": client.models.list()}

# Pydantic model for request body
class AssistantCreate(BaseModel):
    name: str
    instructions: str
    model: Optional[str] = None
    tools: Optional[List[dict]] = None

# Dependency to get OpenAI client
def get_openai_client():
    return OpenAI(api_key=api_key)

@router.post("/create_assistant")
async def create_assistant(
    assistant_data: AssistantCreate,
    client: OpenAI = Depends(get_openai_client),
    yaml_file: str = "agent.yaml"
):
    try:
        # Prepare assistant creation parameters
        assistant_params = {
            "name": assistant_data.name,
            "instructions": assistant_data.instructions,
            "tools": assistant_data.tools or []
        }
        
        # Add model to parameters only if it's provided, default is gpt-4o-mini
        assistant_params["model"] = assistant_data.model or 'gpt-4o-mini'

        # Create the assistant
        assistant = client.beta.assistants.create(**assistant_params)

        # Prepare data to save
        agent_data = {
            'name': assistant.name,
            'id': assistant.id,
            'instructions': assistant.instructions,
            'tools': [tool.type for tool in assistant.tools]
        }

        # Add model to agent_data only if it was provided
        if assistant.model != 'gpt-4o-mini':
            agent_data['model'] = assistant.model

        # Load existing data from YAML file if it exists
        if os.path.exists(yaml_file):
            with open(yaml_file, 'r') as file:
                existing_data = yaml.safe_load(file) or []
        else:
            existing_data = []

        # Append new agent data
        existing_data.append(agent_data)

        # Save updated data back to YAML file
        with open(yaml_file, 'w') as file:
            yaml.dump(existing_data, file, default_flow_style=False)

        return {"message": f"Assistant '{assistant_data.name}' created and saved to {yaml_file}", "id": assistant.id}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating assistant: {str(e)}")

# Pydantic model for assistant data
class AssistantData(BaseModel):
    id: str
    name: str
    model: str
    instructions: str
    tools: List[dict]

# Dependency to get OpenAI client
def get_openai_client():
    return OpenAI(api_key=api_key)

@router.get("/list_assistants", response_model=List[AssistantData])
async def list_assistants(
    client: OpenAI = Depends(get_openai_client),
    limit: int = 20,
    order: str = "desc"
):
    try:
        assistants = client.beta.assistants.list(
            limit=limit,
            order=order
        )

        assistant_list = []
        for assistant in assistants:
            assistant_data = AssistantData(
                id=assistant.id,
                name=assistant.name,
                model=assistant.model,
                instructions=assistant.instructions,
                tools=[{"type": tool.type} for tool in assistant.tools]
            )
            assistant_list.append(assistant_data)

        return assistant_list

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error listing assistants: {str(e)}")


# Pydantic models for request/response bodies
class Tool(BaseModel):
    type: str
    function: Optional[dict] = None

class AgentCreate(BaseModel):
    name: str
    instructions: str
    description: str
    model: str
    tools: List[Tool]
    file_ids: Optional[List[str]] = None

class AgentUpdate(BaseModel):
    instructions: Optional[str] = None
    description: Optional[str] = None
    model: Optional[str] = None
    tools: Optional[List[Tool]] = None
    file_ids: Optional[List[str]] = None
    state: Optional[str] = None

class AgentResponse(BaseModel):
    id: str
    name: str
    instructions: str
    description: str
    model: str
    tools: List[Tool]
    file_ids: List[str]
    state: str

# Helper function to load agents from JSON file
def load_agents():
    if os.path.exists('agents.json'):
        with open('agents.json', 'r') as f:
            return json.load(f)
    return {}

# Helper function to save agents to JSON file
def save_agents(agents):
    with open('agents.json', 'w') as f:
        json.dump(agents, f, indent=2)

# Create or update agent
@router.post("/agents/", response_model=AgentResponse)
async def create_or_update_agent(agent: AgentCreate):
    agents = load_agents()
    agent_dict = agent.dict()
    agent_dict['id'] = agent.name  # Use name as ID for simplicity
    agent_dict['state'] = 'active'  # Set initial state
    agents[agent.name] = agent_dict
    save_agents(agents)
    return AgentResponse(**agent_dict)

# Get agent details
@router.get("/agents/{agent_name}", response_model=AgentResponse)
async def get_agent(agent_name: str):
    agents = load_agents()
    if agent_name not in agents:
        raise HTTPException(status_code=404, detail="Agent not found")
    return AgentResponse(**agents[agent_name])

# List all agents
@router.get("/agents/", response_model=List[AgentResponse])
async def list_agents():
    agents = load_agents()
    return [AgentResponse(**agent) for agent in agents.values()]

class AgentState(str, Enum):
    active = "active"
    idle = "idle"
    busy = "busy"
    paused = "paused"
    offline = "offline"
    initializing = "initializing"
    error = "error"
    updating = "updating"
    maintenance = "maintenance"
    learning = "learning"

class AgentStateUpdate(BaseModel):
    state: AgentState

@router.patch("/agents/{agent_name}/state")
async def update_agent_state(agent_name: str, state_update: AgentStateUpdate):
    agents = load_agents()
    if agent_name not in agents:
        raise HTTPException(status_code=404, detail="Agent not found")
    agents[agent_name]['state'] = state_update.state.value
    save_agents(agents)
    return {"message": f"Agent {agent_name} state updated to {state_update.state}"}

# Query agent capabilities
@router.get("/agents/{agent_name}/capabilities")
async def get_agent_capabilities(agent_name: str):
    agents = load_agents()
    if agent_name not in agents:
        raise HTTPException(status_code=404, detail="Agent not found")
    tools = agents[agent_name]['tools']
    capabilities = []
    for tool in tools:
        capabilities.append(tool.get('type', 'unknown'))
        if tool.get('type') == 'function' and 'function' in tool:
            function = tool['function']
            if isinstance(function, dict) and 'name' in function:
                capabilities.append(function['name'])
    return {"agent": agent_name, "capabilities": capabilities}

# Task allocation (simplified version)
@router.post("/allocate_task")
async def allocate_task(task: str):
    agents = load_agents()
    # Simple allocation strategy: assign to the first active agent with a 'function' tool
    for agent in agents.values():
        if agent['state'] == 'active' and any(tool['type'] == 'function' for tool in agent['tools']):
            return {"task": task, "allocated_to": agent['name']}
    raise HTTPException(status_code=404, detail="No suitable agent found for the task")