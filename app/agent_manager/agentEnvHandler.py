from app.agent_manager.agent import Agent
import yaml

def saveId(agent: Agent):
    agentsIdsFile = 'agentsIds.env'
    with open(agentsIdsFile, 'r') as file:
        data = yaml.safe_load(file) or []

    data.extend([{"name": agent.name, "id": agent.id}])
    with open(agentsIdsFile, 'w') as file:
        yaml.dump(data, file)