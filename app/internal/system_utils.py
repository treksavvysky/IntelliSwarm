'''
The `system_utils` Module of the Internal Package

This module is part of the `internal` package, dedicated to providing system-level utilities for executing bash commands, managing processes, and interacting with the operating system. It serves as a toolkit for Python applications that require direct interaction with the system's shell and underlying OS functionalities.

Features:
- `run_bash_command`: Execute bash commands and scripts, capturing their output and potential errors. This function is designed to safely run shell commands, returning the command's output and error messages, if any.
- Future expansions may include process management utilities (for spawning, monitoring, and terminating processes), file system operations (like file manipulation, searching, and directory management), and system information retrieval (gathering data on system hardware, state, and running processes).

Intended Use:
This module is tailored for internal use within Python applications that need to automate or perform system-level operations, such as running maintenance scripts, automating system configurations, or fetching system information. It abstracts the complexity of interacting with the system shell and provides a Pythonic interface for common system tasks.

Security Note:
While `system_utils` offers functionalities for executing shell commands, it is essential to use these capabilities with caution. Special care must be taken to avoid executing untrusted or user-supplied commands to prevent security vulnerabilities, such as shell injection attacks. Always validate and sanitize inputs when using `system_utils` functions in scenarios involving dynamic command execution.

'''
from fastapi import APIRouter, Request, Body
from app.dependencies import *
from app.utils import file_operations
from app.function_annotations import tags

router = APIRouter(
    prefix="/system_utils",
    tags=["system_utils"]
)

@tags("public", "endpoint", "testing")
@router.get("/")
def testing():
    return  'Test OK'

# added on 2024-03-15 02:05:47
import subprocess


@router.post('/run_bash_command')
@tags("public", "endpoint")
def run_bash_command(request: Request, item: dict = Body(...)):
    '''
Executes a given bash command and returns its output and any error message.
    '''
    command = item['command']
    print(command)
    try:
        # Execute the command, capture the output and error
        completed_process = subprocess.run(command, shell=True, check=True, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        
        # Return the stdout and stderr
        return {'output': completed_process.stdout, 'error': completed_process.stderr}
    except subprocess.CalledProcessError as e:
        # In case of an error (non-zero exit), return the error
        return {'output': e.stdout, 'error': e.stderr}
