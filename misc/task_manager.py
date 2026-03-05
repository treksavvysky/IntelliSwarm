'''
Module: task_manager

The `task_manager` module provides a comprehensive set of functionalities for managing and executing tasks within a Python application. It offers a user-friendly interface and a range of features to create, schedule, monitor, and control tasks, making it accessible to both external applications and end-users.

Key Features:
- Create and define tasks with specific parameters, dependencies, and execution requirements
- Schedule tasks to run at specific times or intervals using flexible scheduling options
- Monitor the status and progress of running tasks, including real-time updates and logs
- Control task execution, including starting, pausing, resuming, and canceling tasks
- Manage task dependencies and ensure proper execution order based on task relationships
- Retrieve task results and outputs upon completion, with options for storage and retrieval
- Provide a user-friendly API for interacting with the task manager, suitable for external applications and end-users
- Offer advanced features such as task prioritization, resource allocation, and error handling

The `task_manager` module provides a robust and flexible framework for managing tasks within a Python application. It offers a high-level API that abstracts the complexities of task scheduling, execution, and monitoring, making it accessible to both developers and end-users.

External applications can easily integrate with the `task_manager` module to programmatically create, schedule, and control tasks. The module provides a clear and intuitive interface for defining task configurations, setting scheduling options, and retrieving task results and logs.

End-users can interact with the `task_manager` module through a user-friendly interface, such as a command-line tool or a web-based dashboard. The module offers features like task listing, status monitoring, and manual control actions, empowering users to manage and oversee tasks efficiently.

The `task_manager` module is designed to be extensible and customizable, all
'''
from fastapi import APIRouter, Request, Body, Path, HTTPException
from pydantic import BaseModel
from app.dependencies import *
from app.utils import file_operations
from app.function_annotations import tags

import json
import uuid
from datetime import datetime

class TaskManager:
    def __init__(self, filename='tasks.json'):
        self.filename = filename
        self.tasks = {}
        self.load_tasks()

    def add_task(self, subject, description, status='pending', date=None):
        task_id = str(uuid.uuid4())
        if date is None:
            date = datetime.now().strftime('%Y-%m-%d')
        self.tasks[task_id] = {'subject': subject, 'description': description, 'status': status, 'date': date}
        self.save_tasks()
        return task_id

    def update_task(self, task_id, subject=None, description=None, status=None, date=None):
        if task_id in self.tasks:
            if subject is not None:
                self.tasks[task_id]['subject'] = subject
            if description is not None:
                self.tasks[task_id]['description'] = description
            if status is not None:
                self.tasks[task_id]['status'] = status
            if date is not None:
                self.tasks[task_id]['date'] = date
            self.save_tasks()
            return True
        return False

    def remove_task(self, task_id):
        if task_id in self.tasks:
            del self.tasks[task_id]
            self.save_tasks()
            return True
        return False

    def list_tasks(self, filter_status=None, filter_subject=None):
        for task_id, info in self.tasks.items():
            if filter_status and info['status'] != filter_status:
                continue
            if filter_subject and filter_subject not in info['subject']:
                continue
            print(f"ID: {task_id}, Subject: {info['subject']}, Description: {info['description']}, Status: {info['status']}, Date: {info['date']}")

    def save_tasks(self):
        with open(self.filename, 'w') as file:
            json.dump(self.tasks, file, indent=4)

    def load_tasks(self):
        try:
            with open(self.filename, 'r') as file:
                self.tasks = json.load(file)
        except (FileNotFoundError, json.JSONDecodeError):
            self.tasks = {}
    
    def get_tasks(self, filter_status=None, filter_subject=None):
        filtered_tasks = []
        for task_id, info in self.tasks.items():
            if filter_status and info['status'] != filter_status:
                continue
            if filter_subject and filter_subject not in info['subject']:
                continue
            filtered_tasks.append({
                'id': task_id,
                'subject': info['subject'],
                'description': info['description'],
                'status': info['status'],
                'date': info['date']
            })
        return filtered_tasks

# Example usage for the Taask
task_manager = TaskManager()
#task_manager.list_tasks()
#

router = APIRouter(
    prefix="/task_manager",
    tags=["task_manager"]
)

@router.get("/")
@tags("public", "endpoint", "testing")
def testing():
    return  'Test OK'

@router.get("/get_task_list")
@tags("public", "endpoint")
def get_task_list(status='all', subject='all'):
    """
    Retrieves a list of tasks from the TaskManager based on filters. If 'all' is specified for status or subject,
    it fetches tasks without applying the respective filter.

    :param status: Filter by task status. Use 'all' to ignore this filter.
    :param subject: Filter by task subject. Use 'all' to ignore this filter.
    :return: A list of dictionaries, each representing a task.
    """    
    # Convert 'all' to None for both status and subject to ignore these filters
    if status == 'all':
        status = None
    if subject == 'all':
        subject = None

    tasks = task_manager.get_tasks(filter_status=status, filter_subject=subject)
    return {"tasks": tasks, "result": "success"}

@router.post('/add_new_task')
@tags("public", "endpoint")
def add_new_task(subject, description, status='pending', date=None):
    """
    Adds a new task to the TaskManager.

    :param subject: The subject or header of the task.
    :param description: The detailed description of the task.
    :param status: The initial status of the task (default is 'pending').
    :param date: The date the task is added or starts (default is None, which sets the current date).
    :return: The unique ID of the added task.
    """
    # Assuming an instance of TaskManager is available as task_manager
    task_id = task_manager.add_task(subject, description, status, date)
    result = f"Task added successfully with ID: {task_id}"
    return {"task_id": task_id, "result": result}

class TaskStatusUpdate(BaseModel):
    status: str


@router.patch("/tasks/{task_id}/status")
@tags("public", "endpoint")
async def update_task_status(status_update: TaskStatusUpdate, task_id: str = Path(...)):
    """
    Updates the status of an existing task in the TaskManager.

    :param task_id: The unique ID of the task to update.
    :param new_status: The new status to set for the task.
    :return: A boolean indicating whether the update was successful.
    """
    success = task_manager.update_task(task_id, status=status_update.status)
    if not success:
        return{"message": "The task was not updated"}
    return {"message": "Task status updated successfully"}

from fastapi import HTTPException

@router.delete("/tasks/{task_id}", status_code=200)
@tags("public", "endpoint")
def delete_task(task_id: str):
    """
    Endpoint to delete a task by ID.
    
    Attempts to delete a task using its unique ID. If the task does not exist,
    it raises an HTTPException with a 404 status code.
    
    :param task_id: The unique ID of the task to be deleted.
    :return: A dictionary with a message indicating the task was deleted successfully.
    :raises HTTPException: If the task with the specified ID does not exist.
    """
    if task_manager.remove_task(task_id):
        return {"message": "Task deleted successfully"}
    else:
        raise HTTPException(status_code=404, detail="Task not found")


