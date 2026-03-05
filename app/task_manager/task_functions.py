'''
main functions for the task manager
'''
from app.utils import file_operations
from app.function_annotations import tags

import uuid
import json
from datetime import datetime
from app.utils import logging

class TaskManager:
    def __init__(self, filename='tasks.json'):
        self.filename = filename
        self.tasks = {}
        self.load_tasks()

    def add_task(self, subject, description, status='pending', tasklist='master', date=None, priority=None, ethical_constraints=None, assigned_agent=None):
        task_id = str(uuid.uuid4())
        if date is None:
            date = logging.current_datetime().split()[0]
        self.tasks[task_id] = {
            'subject': subject,
            'description': description,
            'status': status,
            'date': date,
            'tasklist': tasklist,
            'priority': priority,
            'ethical_constraints': ethical_constraints,
            'assigned_agent': assigned_agent,
            'comments': []
        }
        self.save_tasks()
        return task_id

    def update_task(self, task_id, **kwargs):
        if task_id in self.tasks:
            for key, value in kwargs.items():
                # if key in self.tasks[task_id]:
                self.tasks[task_id][key] = value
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
            print(f"ID: {task_id}, Subject: {info['subject']}, Description: {info['description']}, Status: {info['status']}, Date: {info['date']}, Comments: {info['comments']}")

    def save_tasks(self):
        with open(self.filename, 'w') as file:
            json.dump(self.tasks, file, indent=4)

    def load_tasks(self):
        try:
            with open(self.filename, 'r') as file:
                self.tasks = json.load(file)
            for task_id, info in self.tasks.items():
                if 'comments' not in info:
                    info['comments'] = []
        except (FileNotFoundError, json.JSONDecodeError):
            self.tasks = {}

    def get_tasks(self, filter_status=None, filter_subject=None, filter_priority=None, filter_agent=None):
        filtered_tasks = []
        for task_id, info in self.tasks.items():
            if filter_agent and info.get('assigned_agent') != filter_agent:
                continue
            if filter_priority is not None and info.get('priority') != filter_priority:
                continue
            if filter_status and info.get('status') != filter_status:
                continue
            if filter_subject and filter_subject not in info.get('subject', ''):
                continue
            filtered_tasks.append({
                'id': task_id,
                'subject': info.get('subject', ''),
                'description': info.get('description', ''),
                'status': info.get('status', 'pending'),
                'date': info.get('date', ''),
                'priority': info.get('priority'),
                'ethical_constraints': info.get('ethical_constraints', []),
                'assigned_agent': info.get('assigned_agent'),
                'comments': info.get('comments', [])
            })
        return filtered_tasks

    def add_comment(self, task_id, comment):
        if task_id in self.tasks:
            timestamp = logging.current_datetime()
            self.tasks[task_id]['comments'].append({'comment': comment, 'timestamp': timestamp})
            self.save_tasks()
            return True
        return False

task_manager = TaskManager()
personal_task_manager = TaskManager(filename='personal_tasks.json')

@tags("public", "agent tool")
def get_task_list(status='all', subject='all', task_list=None, priority=None, assigned_agent=None):
    """
    Retrieves a list of tasks from the TaskManager based on filters. If 'all' is specified for status or subject,
    it fetches tasks without applying the respective filter.

    :param status: Filter by task status. Use 'all' to ignore this filter.
    :param subject: Filter by task subject. Use 'all' to ignore this filter.
    :param task_list: Specifies which task list to query ('personal' or default).
    :param priority: Filter by task priority.
    :param assigned_agent: Filter by assigned agent.
    :return: A list of dictionaries, each representing a task.
    """    
    # Convert 'all' to None for both status and subject to ignore these filters
    if status == 'all':
        status = None
    if subject == 'all':
        subject = None

    if task_list == 'personal':
        return personal_task_manager.get_tasks(
            filter_status=status,
            filter_subject=subject,
            filter_priority=priority,
            filter_agent=assigned_agent
        )
    return task_manager.get_tasks(
        filter_status=status,
        filter_subject=subject,
        filter_priority=priority,
        filter_agent=assigned_agent
    )
@tags("public", "agent tool")
def add_new_task(subject, description, status='pending', tasklist='master', date=None, priority=None, ethical_constraints=None, assigned_agent=None):
    """
    Adds a new task to the TaskManager.

    :param subject: The subject or header of the task.
    :param description: The detailed description of the task.
    :param status: The initial status of the task (default is 'pending').
    :param tasklist: The list to which the task belongs (default is 'master').
    :param date: The date the task is added or starts (default is None, which sets the current date).
    :param priority: The priority level of the task (optional).
    :param ethical_constraints: List of ethical constraints for the task (optional).
    :param assigned_agent: the agent assigned to the task (optional).
    :return: The unique ID of the added task.
    """
    if tasklist == 'personal':
        return personal_task_manager.add_task(subject, description, status, tasklist, date, priority, ethical_constraints)
    return task_manager.add_task(subject, description, status, tasklist, date, priority, ethical_constraints)

@tags("public", "agent tool")
def update_task_status(task_id, status, task_list=None):
    """
    Updates the status of an existing task in the TaskManager.

    :param task_id: The unique ID of the task to update.
    :param new_status: The new status to set for the task.
    :return: A boolean indicating whether the update was successful.
    """
    if task_list == 'personal':
        return personal_task_manager.update_task(task_id=task_id, status=status)
    return task_manager.update_task(task_id=task_id, status=status)

@tags("public", "agent tool")
def delete_task(task_id, task_list=None):
    """
    Endpoint to delete a task by ID.
    
    Attempts to delete a task using its unique ID. If the task does not exist,
    it raises an HTTPException with a 404 status code.
    
    :param task_id: The unique ID of the task to be deleted.
    :return: A dictionary with a message indicating the task was deleted successfully.
    :raises HTTPException: If the task with the specified ID does not exist.
    """
    if get_task_list_by_uuid(task_id, task_manager, personal_task_manager) == 'personal':
        return personal_task_manager.remove_task(task_id)
    return task_manager.remove_task(task_id)

def add_comment_to_task(task_id, comment, task_list=None):
    """
    Adds a comment to a specific task using the TaskManager.

    Args:
        task_id (str): The unique identifier (UUID) of the task to add the comment to.
        comment (str): The comment to be added to the task.

    Returns:
        bool: True if the comment was successfully added, False otherwise.

    Raises:
        None

    Example:
        task_manager = TaskManager()
        task_id = "1234567890"
        comment = "This is a sample comment."
        success = add_comment_to_task(task_manager, task_id, comment)
        if success:
            print("Comment added successfully.")
        else:
            print("Failed to add comment.")
    """
    if task_list == 'personal':
        return personal_task_manager.add_comment(task_id, comment)
    return task_manager.add_comment(task_id, comment)

def get_task_list_by_uuid(task_id, main_task_manager, personal_task_manager):
    """
    Determines which task list a task belongs to based on its UUID.

    Args:
        task_id (str): The unique identifier (UUID) of the task.
        main_task_manager (TaskManager): An instance of the TaskManager class for the main task list.
        personal_task_manager (TaskManager): An instance of the TaskManager class for the personal task list.

    Returns:
        str: The name of the task list the task belongs to ('main' or 'personal').
        None: If the task is not found in either task list.

    Raises:
        None

    Example:
        main_task_manager = TaskManager(filename='main_tasks.json')
        personal_task_manager = TaskManager(filename='personal_tasks.json')
        task_id = "1234567890"
        task_list = get_task_list_by_uuid(task_id, main_task_manager, personal_task_manager)
        if task_list:
            print(f"Task {task_id} belongs to the {task_list} task list.")
        else:
            print(f"Task {task_id} not found in any task list.")
    """
    if task_id in personal_task_manager.tasks:
        return 'personal'
    elif task_id in main_task_manager.tasks:
        return 'main'
    else:
        return None

@tags("public", "agent tool")
def update_task(task_id, **kwargs):
    """
    Updates an existing task in the TaskManager.

    :param task_id: The unique ID of the task to update.
    :param kwargs: The fields to update and their new values.
    :return: A boolean indicating whether the update was successful.
    """
    task_list = get_task_list_by_uuid(task_id, task_manager, personal_task_manager)
    if task_list == 'personal':
        return personal_task_manager.update_task(task_id, **kwargs)
    elif task_list == 'main':
        return task_manager.update_task(task_id, **kwargs)
    else:
        return False