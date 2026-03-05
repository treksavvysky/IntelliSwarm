import re
import os
import json

from app.config import Config

class ProjectManager:
    def __init__(self):
        config = Config()
        self.project_path = config.get_projects_dir()
    
    def create_project(self, project: str):
        # Replace spaces with hyphens in the project name
        project = project.replace(" ", "_")
            # Validate the project name (allow only alphanumeric characters, underscores, and hyphens)
        if not re.match(r'^[\w-]+$', project):
            raise ValueError("Invalid project name. Only alphanumeric characters, underscores, and hyphens are allowed.")
        project_dir = self.get_project_path(project)
        os.makedirs(project_dir, exist_ok=True)
        self.save_messages(project, [])

    def get_project_path(self, project: str):
        return os.path.join(self.project_path, project.lower().replace(" ", "-"))
    
    def save_messages(self, project: str, messages: list):
        messages_file = self.get_messages_file(project)
        with open(messages_file, 'w') as file:
            json.dump(messages, file, indent=2)
    
    def get_messages_file(self, project: str):
        return os.path.join(self.get_project_path(project), "messages.json")

    def new_message(self, content: str, sender: str, recipient: str, message_type: str = "text", user_id: str = None, conversation_id: str = None):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        message = {
            "sender": sender,
            "recipient": recipient,
            "type": message_type,
            "content": content,
            "user_id": user_id,
            "conversation_id": conversation_id,
            "timestamp": timestamp
        }
        # Perform validation checks
        if not content:
            raise ValueError("Message content cannot be empty.")
        return message

    def delete_project(self, project: str):
        project_dir = self.get_project_path(project)
        if os.path.exists(project_dir):
            os.remove(self.get_messages_file(project))
            os.rmdir(project_dir)

    def add_message_to_project(self, project: str, message: dict):
        messages = self.load_messages(project)
        messages.append(message)
        self.save_messages(project, messages)

    def add_message_from_intelliswarm(self, project: str, message: str):
        new_message = self.new_message(content=message)
        emit_agent("server-message", {"messages": new_message})
        self.add_message_to_project(project, new_message)

    def add_message_from_user(self, project: str, message: str):
        new_message = self.new_message(content=message)
        new_message["from_intelliswarm"] = False
        emit_agent("server-message", {"messages": new_message})
        self.add_message_to_project(project, new_message)

    def get_messages(self, project: str):
        return self.load_messages(project)

    def get_latest_message_from_user(self, project: str):
        messages = self.load_messages(project)
        for message in reversed(messages):
            if not message["from_intelliswarm"]:
                return message
        return None

    def get_latest_message_from_intelliswarm(self, project: str):
        messages = self.load_messages(project)
        for message in reversed(messages):
            if message["from_intelliswarm"]:
                return message
        return None

    def get_project_list(self):
        projects = []
        for item in os.listdir(self.project_path):
            if os.path.isdir(os.path.join(self.project_path, item)):
                projects.append(item)
        return projects

    def load_messages(self, project: str):
        messages_file = self.get_messages_file(project)
        if os.path.exists(messages_file):
            with open(messages_file, 'r') as file:
                return json.load(file)
        return []






