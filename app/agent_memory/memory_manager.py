"""
The `memory_manager` module is part of the `agent_memory` package, designed to handle the retrieval and management of AI agents' memories stored in JSON format. It offers functionalities to safely access and manipulate the memory data of individual agents, ensuring that the operations are performed efficiently and securely.

This module includes the following key function:

- `retrieve_agent_memory(agent_name: str) -> dict`: Retrieves the memory data for a specified AI agent by name. It sanitizes the agent name to remove spaces and special characters, constructing a safe file path to access the agent's memory JSON file. The function returns the memory data as a Python dictionary, or an error message if the file cannot be found or if there's an issue with the JSON data.

The `memory_manager` module is designed with extensibility in mind, allowing for future enhancements such as adding new functionalities for memory updates, deletions, and more complex memory management operations.
"""
#added by Python Code Crafter on 20. March 2024  10:59:16
import json
from app.utils import string_operations
from app.function_annotations import tags

@tags('public', 'agent tool')
def retrieve_agent_memory(agent_name: str) -> dict:
    # Sanitize the agent_name by removing spaces and special characters
    sanitized_agent_name = string_operations.remove_special_chars(agent_name)
    
    file_path = f"agent_memories/{sanitized_agent_name}.json"
    try:
        with open(file_path, 'r') as file:
            memory_data = json.load(file)
        return memory_data
    except FileNotFoundError:
        return {"error": "Memory file not found."}
    except json.JSONDecodeError:
        return {"error": "Error decoding JSON data."}

import os
from datetime import datetime

@tags('public', 'agent tool')
def log_agent_interaction(agent_name: str, memory_type: str, details: str) -> dict:
    sanitized_agent_name = string_operations.remove_special_chars(agent_name)
    log_dir = "agent_logs"
    log_file = f"{log_dir}/{sanitized_agent_name}.log"
    
    os.makedirs(log_dir, exist_ok=True)
    
    log_entry = {
        "timestamp": datetime.now().isoformat(),
        "memory_type": memory_type,
        "details": details
    }
    
    try:
        with open(log_file, 'a') as file:
            file.write(json.dumps(log_entry) + "\n")
        return {"success": True, "message": "Log entry added."}
    except Exception as e:
        return {"error": f"Failed to write log: {str(e)}"}
