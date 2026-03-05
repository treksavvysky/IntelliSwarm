'''
API endpoints for the task manager
'''
from fastapi import APIRouter, Request, Body, Path, HTTPException
from pydantic import BaseModel
from typing import Optional, List
from app.dependencies import *
from app.utils import file_operations
from app.function_annotations import tags
from app.task_manager import task_functions

router = APIRouter(
    prefix="/task_manager",
    tags=["task_manager"]
)

@router.get("/get_task_list")
@tags("public", "endpoint")
def get_task_list(tasklist='main', status='all', subject='all'):
    """
    Retrieves a list of tasks from the TaskManager based on filters. If 'all' is specified for status or subject,
    it fetches tasks without applying the respective filter.

    :param status: Filter by task status. Use 'all' to ignore this filter.
    :param subject: Filter by task subject. Use 'all' to ignore this filter.
    :return: A list of dictionaries, each representing a task.
    """    
    tasks = task_functions.get_task_list(task_list=tasklist, status=status, subject=subject)
    return {"tasks": tasks, "result": "success"}



@router.post('/add_new_task')
@tags("public", "endpoint")
def add_new_task(subject, description, status='pending', tasklist='master', date=None):
    """
    Adds a new task to the TaskManager.

    :param subject: The subject or header of the task.
    :param description: The detailed description of the task.
    :param status: The initial status of the task (default is 'pending').
    :param date: The date the task is added or starts (default is None, which sets the current date).
    :return: The unique ID of the added task.
    """
    # Assuming an instance of TaskManager is available as task_manager
    task_id = task_functions.add_new_task(subject, description, status, tasklist, date)
    result = f"Task added successfully with ID: {task_id}"
    return {"task_id": task_id, "result": result}

#
# added with the assistance of Claude.ai on 7-21-2024
class TaskCreate(BaseModel):
    subject: str
    description: str
    status: Optional[str] = 'pending'
    tasklist: Optional[str] = 'master'
    date: Optional[str] = None
    priority: Optional[int] = None
    ethical_constraints: Optional[List[str]] = None
    assigned_agent: Optional[str] = None

@router.get("/tasks")
@tags("public", "endpoint")
def get_tasks(tasklist: str = 'master', status: Optional[str] = None, subject: Optional[str] = None, 
              priority: Optional[int] = None, assigned_agent: Optional[str] = None):
    """
    Retrieves a list of tasks from the TaskManager based on filters.

    :param tasklist: The task list to query (default is 'master').
    :param status: Filter by task status.
    :param subject: Filter by task subject.
    :param priority: Filter by task priority.
    :param assigned_agent: Filter by assigned agent.
    :return: A list of dictionaries, each representing a task.
    """    
    tasks = task_functions.get_task_list(
        task_list=tasklist,
        status=status,
        subject=subject,
        priority=priority,
        assigned_agent=assigned_agent
    )
    return {"tasks": tasks, "result": "success"}

@router.post('/tasks')
@tags("public", "endpoint")
def create_task(task: TaskCreate):
    """
    Creates a new task in the TaskManager.

    :param task: The task details including subject, description, status, tasklist, date, priority, and ethical constraints.
    :return: The unique ID of the added task and its status.
    """
    task_id = task_functions.add_new_task(**task.dict())
    return {"task_id": task_id, "status": "created"}

class TaskUpdate(BaseModel):
    subject: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    priority: Optional[int] = None
    ethical_constraints: Optional[List[str]] = None
    assigned_agent: Optional[str] = None
    date: Optional[str] = None

@router.patch("/tasks/{task_id}")
@tags("public", "endpoint")
async def update_task(task_update: TaskUpdate, task_id: str = Path(...)):
    """
    Updates an existing task in the TaskManager.

    :param task_id: The unique ID of the task to update.
    :param task_update: The fields to update in the task.
    :return: A message indicating whether the update was successful.
    """
    update_dict = task_update.dict(exclude_unset=True)
    success = task_functions.update_task(task_id, **update_dict)
    if success:
        return {"message": "Task updated successfully"}
    else:
        raise HTTPException(status_code=404, detail="Task not found")

from fastapi import HTTPException

@router.delete("/tasks/{task_id}/delete")
@tags("public", "endpoint")
def delete_task(task_id: str = Path(...)):
    """
    Endpoint to delete a task by ID.
    
    Attempts to delete a task using its unique ID. If the task does not exist,
    it raises an HTTPException with a 404 status code.
    
    :param task_id: The unique ID of the task to be deleted.
    :return: A dictionary with a message indicating the task was deleted successfully.
    :raises HTTPException: If the task with the specified ID does not exist.
    """
    if task_functions.delete_task(task_id):
        return {"message": f"Task {task_id} deleted successfully"}
    return {"error": "status_code=404", "message": "Task not found"}

class NewComment(BaseModel):
    taskcomment: str
    tasklist: str

@router.post('/tasks/{task_id}/addcomment')
@tags("public", "endpoint")
def add_comment_endpoint(comment: NewComment, task_id: str = Path(...)):
    """
    This endpoint adds a calls the task functions to add a comment to a task.
    """
    # Assuming an instance of TaskManager is available as task_manager
    if task_functions.add_comment_to_task(task_id, comment.taskcomment, comment.tasklist):
        result = f"New comment added successfully. ID: {task_id} updated."
        return {"task_id": task_id, "result": result}
    return {"error": "status_code=404", "message": "Task not found"}

